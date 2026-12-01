#!/usr/bin/env python3
"""Deterministic e-commerce content QC engine.

A model or reviewer first extracts article claims into a structured review
bundle. This module compares those structured claims with a confirmed knowledge
base. It deliberately avoids parsing arbitrary prose: separation of extraction
from judgment makes the review auditable and regression-testable.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.1"
SEVERITY_WEIGHT = {"blocker": 30, "high": 14, "medium": 6, "low": 2}
DEFAULT_SEVERITY = {
    "FACT_PRICE_MISMATCH": "blocker",
    "FACT_ATTRIBUTE_MISMATCH": "high",
    "FACT_UNVERIFIED_CLAIM": "high",
    "REQUIRED_FACT_MISSING": "medium",
    "LINK_BROKEN": "high",
    "LINK_COMPETITOR": "blocker",
    "LINK_WRONG_PRODUCT": "high",
    "IMAGE_WRONG_PRODUCT": "high",
    "IMAGE_ALT_MISSING": "medium",
    "PLAN_QUERY_MISMATCH": "high",
    "USER_INTENT_MISMATCH": "high",
    "PLAN_MISSING_SECTION": "medium",
    "METHOD_NOT_APPLIED": "medium",
    "OWNED_PAGE_OVERLAP": "high",
    "MARKET_CURRENCY_MISMATCH": "high",
    "FACT_DUPLICATE": "medium",
    "FACT_CONFLICT": "high",
    "FACT_SOURCE_MISSING": "high",
    "FACT_STALE": "high",
    "FACT_SCOPE_AMBIGUOUS": "medium",
    "SOURCE_PRECEDENCE_CONFLICT": "high",
    "PLAN_PRODUCT_AMBIGUOUS": "high",
    "PLAN_PRODUCT_UNAVAILABLE": "high",
    "PLAN_MARKET_MISSING": "high",
    "PLAN_LANGUAGE_MISMATCH": "medium",
    "PLAN_FACT_UNAVAILABLE": "high",
    "PLAN_METHOD_UNAVAILABLE": "high",
    "PLAN_LINK_UNAVAILABLE": "high",
    "PLAN_IMAGE_UNAVAILABLE": "high",
    "PLAN_INCREMENTAL_VALUE_MISSING": "medium",
}
STAGE_BY_CODE = {
    "FACT_DUPLICATE": "knowledge",
    "FACT_CONFLICT": "knowledge",
    "FACT_SOURCE_MISSING": "knowledge",
    "FACT_STALE": "knowledge",
    "FACT_SCOPE_AMBIGUOUS": "knowledge",
    "SOURCE_PRECEDENCE_CONFLICT": "knowledge",
    "PLAN_PRODUCT_AMBIGUOUS": "plan",
    "PLAN_PRODUCT_UNAVAILABLE": "plan",
    "PLAN_MARKET_MISSING": "plan",
    "PLAN_LANGUAGE_MISMATCH": "plan",
    "PLAN_FACT_UNAVAILABLE": "plan",
    "PLAN_METHOD_UNAVAILABLE": "plan",
    "PLAN_LINK_UNAVAILABLE": "plan",
    "PLAN_IMAGE_UNAVAILABLE": "plan",
    "PLAN_INCREMENTAL_VALUE_MISSING": "plan",
    "FACT_PRICE_MISMATCH": "article",
    "FACT_ATTRIBUTE_MISMATCH": "article",
    "FACT_UNVERIFIED_CLAIM": "cross_stage",
    "REQUIRED_FACT_MISSING": "article",
    "LINK_BROKEN": "article",
    "LINK_COMPETITOR": "article",
    "LINK_WRONG_PRODUCT": "article",
    "IMAGE_WRONG_PRODUCT": "article",
    "IMAGE_ALT_MISSING": "article",
    "PLAN_QUERY_MISMATCH": "article",
    "USER_INTENT_MISMATCH": "article",
    "PLAN_MISSING_SECTION": "article",
    "METHOD_NOT_APPLIED": "article",
    "OWNED_PAGE_OVERLAP": "article",
    "MARKET_CURRENCY_MISMATCH": "article",
}
ROOT_CAUSE_BY_CODE = {
    "FACT_DUPLICATE": ("knowledge", ["knowledge", "plan"], "Merge duplicate records and keep one canonical fact."),
    "FACT_CONFLICT": ("knowledge", ["knowledge", "plan", "article"], "Resolve the conflicting values and version the canonical fact."),
    "FACT_SOURCE_MISSING": ("knowledge", ["knowledge"], "Attach an approved source before production use."),
    "FACT_STALE": ("knowledge", ["knowledge", "plan", "article"], "Refresh or expire the outdated fact."),
    "FACT_SCOPE_AMBIGUOUS": ("knowledge", ["knowledge", "plan"], "Define market, language, channel, SKU, and effective scope."),
    "SOURCE_PRECEDENCE_CONFLICT": ("knowledge", ["knowledge", "article"], "Apply source precedence or obtain customer confirmation."),
    "PLAN_PRODUCT_AMBIGUOUS": ("plan", ["plan", "article"], "Specify the exact product, SKU, and variant before generation."),
    "PLAN_PRODUCT_UNAVAILABLE": ("plan", ["knowledge", "plan"], "Add the product record or select an approved product."),
    "PLAN_MARKET_MISSING": ("plan", ["plan"], "Add the target market before query or fact selection."),
    "PLAN_LANGUAGE_MISMATCH": ("plan", ["plan"], "Align query language with the target market."),
    "PLAN_FACT_UNAVAILABLE": ("plan", ["knowledge", "plan"], "Confirm the fact or remove it from the plan."),
    "PLAN_METHOD_UNAVAILABLE": ("plan", ["knowledge", "plan"], "Add the method to the library or remove the requirement."),
    "PLAN_LINK_UNAVAILABLE": ("plan", ["knowledge", "plan"], "Add the link record or remove it from the plan."),
    "PLAN_IMAGE_UNAVAILABLE": ("plan", ["knowledge", "plan"], "Add the image record or remove it from the plan."),
    "PLAN_INCREMENTAL_VALUE_MISSING": ("plan", ["plan", "article"], "Define incremental value relative to owned pages."),
    "FACT_PRICE_MISMATCH": ("article", ["knowledge", "plan", "article"], "Correct the price and trace the source of the stale value."),
    "FACT_ATTRIBUTE_MISMATCH": ("article", ["knowledge", "plan", "article"], "Correct the attribute and verify SKU/variant identity."),
    "FACT_UNVERIFIED_CLAIM": ("cross_stage", ["knowledge", "plan", "article"], "Route the claim to confirmation before publication."),
    "REQUIRED_FACT_MISSING": ("article", ["plan", "article"], "Add the required confirmed fact."),
    "LINK_BROKEN": ("article", ["knowledge", "plan", "article"], "Replace or repair the unavailable destination."),
    "LINK_COMPETITOR": ("article", ["knowledge", "plan", "article"], "Remove the competitor destination."),
    "LINK_WRONG_PRODUCT": ("article", ["knowledge", "plan", "article"], "Replace the link with the correct product destination."),
    "IMAGE_WRONG_PRODUCT": ("article", ["knowledge", "plan", "article"], "Replace the image with the correct SKU asset."),
    "IMAGE_ALT_MISSING": ("article", ["article"], "Add accurate alt text."),
    "PLAN_QUERY_MISMATCH": ("article", ["plan", "article"], "Realign title and opening with the approved query."),
    "USER_INTENT_MISMATCH": ("article", ["knowledge", "plan", "article"], "Rebuild the article around the intended buying stage."),
    "PLAN_MISSING_SECTION": ("article", ["plan", "article"], "Add the approved section or update the plan."),
    "METHOD_NOT_APPLIED": ("article", ["knowledge", "plan", "article"], "Apply the approved experience method."),
    "OWNED_PAGE_OVERLAP": ("article", ["knowledge", "plan", "article"], "Narrow the angle and state incremental value."),
    "MARKET_CURRENCY_MISMATCH": ("article", ["knowledge", "plan", "article"], "Use the market-specific currency and fact version."),
}
def root_cause_for(code: str) -> dict[str, Any]:
    primary, possible, action = ROOT_CAUSE_BY_CODE.get(code, ("cross_stage", ["knowledge", "plan", "article"], "Trace and repair the failing production asset."))
    return {"primary_stage": primary, "possible_stages": possible, "system_action": action}

ISSUE_CODES = set(DEFAULT_SEVERITY)
CONFIRMED_STATUSES = {
    "customer_confirmed",
    "customer_authority_page",
    "brand_product_page",
    "brand_policy_page",
    "approved_research",
}
UNAPPROVED_SOURCE_STATUSES = {
    "public_source_unapproved",
    "model_reasoning",
    "unverified",
}


@dataclass
class Context:
    knowledge: dict[str, Any]
    bundle: dict[str, Any]
    issues: list[dict[str, Any]]
    passed: list[str]


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


def token_set(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9]+", norm(value)) if len(token) > 2}


def similarity(left: str, right: str) -> float:
    left_tokens, right_tokens = token_set(left), token_set(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / min(len(left_tokens), len(right_tokens))


def to_cm(value: float, unit: str) -> float | None:
    normalized = norm(unit)
    if normalized in {"cm", "centimeter", "centimeters"}:
        return float(value)
    if normalized in {"in", "inch", "inches", '"'}:
        return float(value) * 2.54
    return None


def display(value: Any) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def plural(count: int, singular: str, plural_form: str | None = None) -> str:
    return singular if count == 1 else (plural_form or f"{singular}s")


def add_issue(
    context: Context,
    code: str,
    location: str,
    problem: str,
    evidence: dict[str, Any],
    fix: str,
    severity: str | None = None,
    confidence: float = 1.0,
) -> None:
    if code not in ISSUE_CODES:
        raise ValueError(f"Unknown issue code: {code}")
    resolved_severity = severity or DEFAULT_SEVERITY[code]
    if resolved_severity not in SEVERITY_WEIGHT:
        raise ValueError(f"Invalid severity: {resolved_severity}")
    context.issues.append(
        {
            "id": f"QC-{len(context.issues) + 1:03d}",
            "code": code,
            "severity": resolved_severity,
            "stage": STAGE_BY_CODE.get(code, "article"),
            "location": location,
            "problem": problem,
            "evidence": evidence,
            "fix_suggestion": fix,
            "confidence": confidence,
            "root_cause": root_cause_for(code),
            "requires_customer_confirmation": code in {
                "FACT_UNVERIFIED_CLAIM",
                "MARKET_CURRENCY_MISMATCH",
                "FACT_CONFLICT",
                "SOURCE_PRECEDENCE_CONFLICT",
            },
        }
    )


def fact_index(knowledge: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {fact["id"]: fact for fact in knowledge.get("facts", []) if fact.get("id")}


def source_precedence(knowledge: dict[str, Any], fact: dict[str, Any]) -> int:
    precedence = knowledge.get("source_precedence", [])
    status = norm(fact.get("status"))
    return precedence.index(status) if status in precedence else len(precedence)


def parse_review_date(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def review_date(context: Context) -> datetime | None:
    return parse_review_date(context.bundle.get("review_as_of") or context.bundle.get("artifact", {}).get("as_of"))


def fact_is_expired(fact: dict[str, Any], as_of: datetime | None) -> bool:
    expired_at = parse_review_date(fact.get("effective_to"))
    return as_of is not None and expired_at is not None and as_of > expired_at


def fact_is_future(fact: dict[str, Any], as_of: datetime | None) -> bool:
    effective_from = parse_review_date(fact.get("effective_from"))
    return as_of is not None and effective_from is not None and effective_from > as_of


def effective_intervals_overlap(left: dict[str, Any], right: dict[str, Any]) -> bool:
    """Treat a missing boundary as open; non-overlapping versions are not conflicts."""
    left_start = parse_review_date(left.get("effective_from"))
    left_end = parse_review_date(left.get("effective_to"))
    right_start = parse_review_date(right.get("effective_from"))
    right_end = parse_review_date(right.get("effective_to"))
    if left_start and right_end and left_start > right_end:
        return False
    if right_start and left_end and right_start > left_end:
        return False
    return True


def fact_scope_key(fact: dict[str, Any]) -> tuple[str, str, str, str, str, str]:
    return (
        norm(fact.get("product_id")),
        norm(fact.get("type")),
        norm(fact.get("attribute")),
        norm(fact.get("market")),
        norm(fact.get("channel")),
        norm(fact.get("language")),
    )


def match_fact(knowledge: dict[str, Any], claim: dict[str, Any]) -> dict[str, Any] | None:
    explicit_id = claim.get("fact_id")
    if explicit_id:
        return fact_index(knowledge).get(explicit_id)

    product_id = norm(claim.get("product_id"))
    claim_type = norm(claim.get("type"))
    market = norm(claim.get("market"))
    candidates: list[dict[str, Any]] = []

    for fact in knowledge.get("facts", []):
        if product_id and norm(fact.get("product_id")) != product_id:
            continue
        if claim_type and norm(fact.get("type")) != claim_type:
            continue
        if not market or norm(fact.get("market")) in {market, ""}:
            candidates.append(fact)

    exact_market = [fact for fact in candidates if market and norm(fact.get("market")) == market]
    pool = exact_market or candidates
    if not pool:
        return None
    return sorted(pool, key=lambda fact: source_precedence(knowledge, fact))[0]


def values_equal(claim: dict[str, Any], fact: dict[str, Any]) -> bool:
    actual, expected = claim.get("value"), fact.get("value")
    fact_type = norm(fact.get("type"))
    if actual is None or expected is None:
        return actual == expected

    if fact_type == "price":
        try:
            return float(actual) == float(expected)
        except (TypeError, ValueError):
            return norm(actual) == norm(expected)

    if fact_type in {"dimension", "length", "width", "height", "thickness", "weight"}:
        try:
            actual_cm = to_cm(float(actual), claim.get("unit", ""))
            expected_cm = to_cm(float(expected), fact.get("unit", ""))
            if actual_cm is not None and expected_cm is not None:
                return abs(actual_cm - expected_cm) < 0.05
        except (TypeError, ValueError):
            pass
        return norm(actual) == norm(expected) and norm(claim.get("unit")) == norm(fact.get("unit"))

    if isinstance(expected, list):
        actual_values = actual if isinstance(actual, list) else [actual]
        return {norm(value) for value in actual_values} == {norm(value) for value in expected}
    return norm(actual) == norm(expected)


def check_claims(context: Context) -> None:
    claims = context.bundle.get("detected", {}).get("claims", [])
    for index, claim in enumerate(claims, start=1):
        location = claim.get("location") or f"Claim {index}"
        fact = match_fact(context.knowledge, claim)
        claim_type = norm(claim.get("type"))

        if norm(claim.get("source_status")) in UNAPPROVED_SOURCE_STATUSES:
            add_issue(
                context,
                "FACT_UNVERIFIED_CLAIM",
                location,
                "Material claim is backed by an unapproved source.",
                {"detected": claim.get("value"), "source_status": claim.get("source_status")},
                "Remove the claim or obtain customer/authority confirmation before publication.",
                severity=claim.get("severity"),
            )

        if fact is None:
            if claim_type in {"price", "shipping", "warranty", "medical", "certification"}:
                add_issue(
                    context,
                    "FACT_UNVERIFIED_CLAIM",
                    location,
                    "Sensitive e-commerce claim has no matching confirmed fact.",
                    {"detected": claim.get("value"), "claim_type": claim.get("type")},
                    "Route the claim to knowledge-base confirmation; do not publish it provisionally.",
                    severity=claim.get("severity"),
                )
            continue

        if norm(fact.get("status")) not in CONFIRMED_STATUSES:
            add_issue(
                context,
                "FACT_UNVERIFIED_CLAIM",
                location,
                f"The matching knowledge fact is not approved ({fact.get('status')}).",
                {"fact_id": fact.get("id"), "status": fact.get("status")},
                "Confirm the fact and record its authority source before reuse.",
                severity=claim.get("severity"),
            )

        if not values_equal(claim, fact):
            code = "FACT_PRICE_MISMATCH" if claim_type == "price" else "FACT_ATTRIBUTE_MISMATCH"
            suffix_field = "currency" if claim_type == "price" else "unit"
            actual_suffix = f" {claim.get(suffix_field)}" if claim.get(suffix_field) else ""
            expected_suffix = f" {fact.get(suffix_field)}" if fact.get(suffix_field) else ""
            add_issue(
                context,
                code,
                location,
                f"Detected {display(claim.get('value'))}{actual_suffix} conflicts with confirmed {display(fact.get('value'))}{expected_suffix}.",
                {
                    "detected": claim.get("value"),
                    "expected": fact.get("value"),
                    "fact_id": fact.get("id"),
                    "source_id": fact.get("source_id"),
                    "source_url": fact.get("source_url"),
                },
                f"Replace with the confirmed value {display(fact.get('value'))}{expected_suffix}. Preserve market and currency qualifiers.",
                severity=claim.get("severity") or fact.get("severity"),
            )

        actual_currency, expected_currency = norm(claim.get("currency")), norm(fact.get("currency"))
        if actual_currency and expected_currency and actual_currency != expected_currency:
            add_issue(
                context,
                "MARKET_CURRENCY_MISMATCH",
                location,
                f"Currency {actual_currency.upper()} conflicts with confirmed currency {expected_currency.upper()}.",
                {"detected": actual_currency, "expected": expected_currency, "fact_id": fact.get("id")},
                f"Use {expected_currency.upper()} for this market or add a separately confirmed market fact.",
                severity=claim.get("severity"),
            )

        actual_market, expected_market = norm(claim.get("market")), norm(fact.get("market"))
        if actual_market and expected_market and actual_market != expected_market:
            add_issue(
                context,
                "MARKET_CURRENCY_MISMATCH",
                location,
                f"Claim is scoped to {actual_market}, but the confirmed fact applies to {expected_market}.",
                {"detected": actual_market, "expected": expected_market, "fact_id": fact.get("id")},
                "Use a market-specific confirmed fact or remove the unsupported regional statement.",
                severity=claim.get("severity"),
            )

    if claims:
        context.passed.append(f"Checked {len(claims)} structured material claims against the knowledge base")


def check_required_facts(context: Context) -> None:
    required_ids = context.bundle.get("plan", {}).get("required_fact_ids", [])
    present_ids = {
        claim.get("fact_id")
        for claim in context.bundle.get("detected", {}).get("claims", [])
        if claim.get("fact_id")
    }
    for claim in context.bundle.get("detected", {}).get("claims", []):
        if not claim.get("fact_id"):
            matched = match_fact(context.knowledge, claim)
            if matched and matched.get("id"):
                present_ids.add(matched["id"])

    for fact_id in required_ids:
        if fact_id not in present_ids:
            add_issue(
                context,
                "REQUIRED_FACT_MISSING",
                f"Plan requirement {fact_id}",
                "A fact required by the content plan is absent from the article review bundle.",
                {"expected_fact_id": fact_id},
                "Add the confirmed fact or update the approved plan requirement.",
            )
    if required_ids and set(required_ids).issubset(present_ids):
        context.passed.append("All required facts are represented")


def check_links(context: Context) -> None:
    links = context.bundle.get("detected", {}).get("links", [])
    known_links = {link.get("id"): link for link in context.knowledge.get("links", [])}
    competitor_domains = {norm(domain) for domain in context.knowledge.get("competitor_domains", [])}

    for index, link in enumerate(links, start=1):
        location = link.get("location") or f"Link {index}"
        known = known_links.get(link.get("link_id"), {})
        status = norm(link.get("status") or known.get("status"))
        url = link.get("url") or known.get("url") or ""
        host = url.split("/")[2] if "://" in url and len(url.split("/")) > 2 else ""

        if status in {"404", "unavailable", "error"}:
            add_issue(
                context,
                "LINK_BROKEN",
                location,
                "Link is unavailable or returns an explicit error status.",
                {"url": url, "status": status},
                "Replace with the current brand-owned destination or remove the link.",
            )

        if any(domain and domain in norm(host) for domain in competitor_domains):
            add_issue(
                context,
                "LINK_COMPETITOR",
                location,
                "Link exposes readers to a competitor domain.",
                {"url": url, "competitor_domain": host},
                "Remove the competitor link. If comparison is required, use a customer-approved neutral authority.",
            )

        product_id = norm(link.get("product_id"))
        expected_products = {norm(value) for value in known.get("product_ids", []) if norm(value)}
        if product_id and expected_products and product_id not in expected_products:
            add_issue(
                context,
                "LINK_WRONG_PRODUCT",
                location,
                "Link destination does not include the product discussed in the surrounding context.",
                {"detected_product_id": link.get("product_id"), "expected_product_ids": known.get("product_ids")},
                "Use the confirmed product page for this SKU or model.",
            )

    if links:
        context.passed.append(
            f"Checked {len(links)} {plural(len(links), 'link')} for availability, ownership, and product match"
        )


def check_images(context: Context) -> None:
    images = context.bundle.get("detected", {}).get("images", [])
    known_images = {image.get("id"): image for image in context.knowledge.get("images", [])}
    for index, image in enumerate(images, start=1):
        location = image.get("location") or f"Image {index}"
        known = known_images.get(image.get("image_id"), {})
        detected_product = norm(image.get("product_id"))
        approved_products = {norm(value) for value in known.get("product_ids", []) if norm(value)}
        if detected_product and approved_products and detected_product not in approved_products:
            add_issue(
                context,
                "IMAGE_WRONG_PRODUCT",
                location,
                "Image is approved for a different product or variant.",
                {
                    "image_id": image.get("image_id"),
                    "detected_product_id": image.get("product_id"),
                    "approved_product_ids": known.get("product_ids"),
                },
                "Replace with an approved image of the correct SKU or model.",
            )
        if not norm(image.get("alt_text")):
            add_issue(
                context,
                "IMAGE_ALT_MISSING",
                location,
                "Image has no alt text.",
                {"image_id": image.get("image_id")},
                "Add concise alt text naming the correct product and visible comparison.",
            )
    if images:
        context.passed.append(
            f"Checked {len(images)} {plural(len(images), 'image')} for product identity and alt text"
        )


def check_plan_alignment(context: Context) -> None:
    plan = context.bundle.get("plan", {})
    detected = context.bundle.get("detected", {})
    planned_query, detected_query = plan.get("query", ""), detected.get("query", "")
    query_score = similarity(planned_query, detected_query)
    if planned_query and detected_query and query_score < 0.55:
        add_issue(
            context,
            "PLAN_QUERY_MISMATCH",
            "Article title/query",
            "The article query no longer matches the planned query closely enough.",
            {"planned": planned_query, "detected": detected_query, "similarity": round(query_score, 3)},
            "Rewrite the title and opening to answer the planned query, or create a new approved plan.",
        )
    elif planned_query:
        context.passed.append("Article query aligns with the plan")

    planned_intents = {norm(value) for value in plan.get("intent_tags", [])}
    detected_intents = {norm(value) for value in detected.get("intent_tags", [])}
    if planned_intents and not planned_intents.intersection(detected_intents):
        add_issue(
            context,
            "USER_INTENT_MISMATCH",
            "Article intent",
            "None of the planned buyer intents is present in the article.",
            {"planned": sorted(planned_intents), "detected": sorted(detected_intents)},
            "Refocus the article on the planned buying stage and persona.",
        )
    elif planned_intents:
        context.passed.append("Buyer intent aligns with the plan")

    sections = {norm(section) for section in detected.get("sections", [])}
    for required in plan.get("required_sections", []):
        if norm(required) not in sections:
            add_issue(
                context,
                "PLAN_MISSING_SECTION",
                f"Required section: {required}",
                "A section required by the approved plan is absent.",
                {"expected_section": required, "detected_sections": detected.get("sections", [])},
                f"Add the `{required}` section or obtain plan approval to remove it.",
            )

    applied_methods = {norm(value) for value in detected.get("applied_methods", [])}
    for method_id in plan.get("required_method_ids", []):
        if norm(method_id) not in applied_methods:
            add_issue(
                context,
                "METHOD_NOT_APPLIED",
                f"Required method: {method_id}",
                "An approved experience-method constraint was not applied.",
                {"expected_method_id": method_id, "applied_methods": detected.get("applied_methods", [])},
                "Apply the approved method or update the plan with an explicit reason.",
            )


def check_owned_pages(context: Context) -> None:
    detected_topic = norm(context.bundle.get("detected", {}).get("owned_page_topic"))
    incremental_value = norm(context.bundle.get("detected", {}).get("incremental_value"))
    for page in context.knowledge.get("owned_pages", []):
        overlap_score = similarity(detected_topic, page.get("topic", ""))
        if detected_topic and overlap_score >= 0.65:
            if not incremental_value:
                add_issue(
                    context,
                    "OWNED_PAGE_OVERLAP",
                    "Owned-page space",
                    "Article overlaps an existing owned page and does not state incremental value.",
                    {
                        "existing_page_id": page.get("id"),
                        "existing_topic": page.get("topic"),
                        "detected_topic": detected_topic,
                        "similarity": round(overlap_score, 3),
                    },
                    "Narrow the angle, add a decision framework or market-specific comparison, and link the existing page as background.",
                )
            else:
                context.passed.append("Owned-page overlap has a stated incremental value")


def check_knowledge_base(context: Context) -> None:
    """Validate the knowledge layer independently, before article generation."""
    facts = context.knowledge.get("facts", [])
    as_of = review_date(context)
    grouped: dict[tuple[str, str, str, str, str, str], list[dict[str, Any]]] = {}
    for fact in facts:
        grouped.setdefault(fact_scope_key(fact), []).append(fact)

    for scope, grouped_facts in grouped.items():
        group = [
            fact
            for fact in grouped_facts
            if all(effective_intervals_overlap(fact, other) for other in grouped_facts if fact is not other)
        ]
        values = [fact.get("value") for fact in group]
        if len(group) > 1:
            location = f"Knowledge facts for {scope[0] or 'unknown product'} / {scope[1] or 'unknown type'}"
            if all(norm(value) == norm(values[0]) for value in values):
                add_issue(
                    context,
                    "FACT_DUPLICATE",
                    location,
                    "Multiple knowledge records define the same value for one product scope.",
                    {"fact_ids": [fact.get("id") for fact in group], "scope": list(scope), "value": values[0]},
                    "Merge the records and retain one canonical ID with source and version metadata.",
                )
            elif len({norm(fact.get("status")) for fact in group}) > 1:
                ranked = sorted(group, key=lambda fact: source_precedence(context.knowledge, fact))
                winner = ranked[0]
                add_issue(
                    context,
                    "SOURCE_PRECEDENCE_CONFLICT",
                    location,
                    "Conflicting values exist, so production must follow the highest-priority approved source.",
                    {
                        "fact_ids": [fact.get("id") for fact in group],
                        "winning_fact_id": winner.get("id"),
                        "winning_status": winner.get("status"),
                        "winning_value": winner.get("value"),
                        "conflicting_values": values,
                    },
                    "Use the highest-priority fact, version the outcome, and ask the customer to confirm the conflict.",
                )
            else:
                add_issue(
                    context,
                    "FACT_CONFLICT",
                    location,
                    "Knowledge records conflict within the same source level and product scope.",
                    {"fact_ids": [fact.get("id") for fact in group], "scope": list(scope), "conflicting_values": values},
                    "Ask the knowledge owner to resolve the conflict before any production use.",
                )

    for fact in facts:
        fact_id = fact.get("id") or "unknown-fact"
        fact_type = norm(fact.get("type"))
        sensitive = fact_type in {"price", "shipping", "warranty", "medical", "certification", "return_policy"}
        if (sensitive or fact.get("required_for_decision")) and not norm(fact.get("source_id")) and not norm(fact.get("source_url")):
            add_issue(
                context,
                "FACT_SOURCE_MISSING",
                f"Knowledge fact {fact_id}",
                "A decision-sensitive fact has no approved source identifier or URL.",
                {"fact_id": fact_id, "type": fact.get("type"), "required_for_decision": bool(fact.get("required_for_decision"))},
                "Attach a customer-confirmed or brand-authority source before reuse.",
            )
        if fact_type == "price" and (not norm(fact.get("market")) or not norm(fact.get("currency"))):
            add_issue(
                context,
                "FACT_SCOPE_AMBIGUOUS",
                f"Knowledge fact {fact_id}",
                "Price fact lacks market or currency scope.",
                {"fact_id": fact_id, "market": fact.get("market"), "currency": fact.get("currency")},
                "Add market, currency, channel, language, and effective dates.",
            )
        if fact_is_expired(fact, as_of):
            add_issue(
                context,
                "FACT_STALE",
                f"Knowledge fact {fact_id}",
                "Fact is expired at the review date.",
                {"fact_id": fact_id, "effective_to": fact.get("effective_to"), "review_as_of": context.bundle.get("review_as_of")},
                "Refresh the fact, archive the old version, and update dependent plans/articles.",
            )
        if fact_is_future(fact, as_of):
            add_issue(
                context,
                "FACT_STALE",
                f"Knowledge fact {fact_id}",
                "Fact is not effective yet at the review date.",
                {"fact_id": fact_id, "effective_from": fact.get("effective_from"), "review_as_of": context.bundle.get("review_as_of")},
                "Delay production use until the effective date or use the current fact version.",
            )

    if facts:
        context.passed.append(f"Checked {len(facts)} knowledge facts for duplicates, conflicts, scope, source, and effective dates")


def check_plan_artifact(context: Context) -> None:
    """Validate a plan before article generation."""
    plan = context.bundle.get("plan", {})
    artifact = context.bundle.get("artifact", {})
    products = {norm(product.get("id")) for product in context.knowledge.get("products", [])}
    fact_ids = set(fact_index(context.knowledge))
    method_ids = {norm(method.get("id")) for method in context.knowledge.get("methods", [])}
    link_ids = {norm(link.get("id")) for link in context.knowledge.get("links", [])}
    image_ids = {norm(image.get("id")) for image in context.knowledge.get("images", [])}
    product_id = norm(plan.get("product_id"))
    market = norm(plan.get("market") or artifact.get("market"))
    language = norm(plan.get("language") or artifact.get("language"))

    if not product_id:
        add_issue(
            context,
            "PLAN_PRODUCT_AMBIGUOUS",
            "Plan product scope",
            "Plan does not identify the exact product, SKU, or variant.",
            {"product_id": plan.get("product_id")},
            "Add product_id, SKU, variant, and market before generating an article.",
        )
    elif product_id not in products:
        add_issue(
            context,
            "PLAN_PRODUCT_UNAVAILABLE",
            "Plan product scope",
            "Plan references a product that is absent from the knowledge base.",
            {"product_id": plan.get("product_id"), "available_product_ids": sorted(products)},
            "Add the product record or select an approved product.",
        )

    if not market:
        add_issue(
            context,
            "PLAN_MARKET_MISSING",
            "Plan market scope",
            "Plan lacks an explicit target market.",
            {"artifact_market": artifact.get("market"), "plan_market": plan.get("market")},
            "Add the target market before query, pricing, policy, or link selection.",
        )

    expected_language = norm(plan.get("market_language"))
    if expected_language and language and expected_language != language:
        add_issue(
            context,
            "PLAN_LANGUAGE_MISMATCH",
            "Plan language",
            "Plan language does not match the language required for the target market.",
            {"plan_language": plan.get("language"), "expected_language": plan.get("market_language"), "market": market},
            "Align query, article language, and market-specific terminology.",
        )

    for fact_id in plan.get("required_fact_ids", []):
        if fact_id not in fact_ids:
            add_issue(
                context,
                "PLAN_FACT_UNAVAILABLE",
                f"Plan requirement {fact_id}",
                "Plan requires a fact absent from the knowledge base.",
                {"required_fact_id": fact_id, "available_fact_ids": sorted(fact_ids)},
                "Confirm and add the fact, or remove it from the plan.",
            )

    for method_id in plan.get("required_method_ids", []):
        if norm(method_id) not in method_ids:
            add_issue(
                context,
                "PLAN_METHOD_UNAVAILABLE",
                f"Plan requirement {method_id}",
                "Plan requires a method absent from the experience-method library.",
                {"required_method_id": method_id, "available_method_ids": sorted(method_ids)},
                "Add the method to the library or remove it from the plan.",
            )

    for link in plan.get("required_links", []):
        link_id = link.get("link_id") if isinstance(link, dict) else link
        if norm(link_id) and norm(link_id) not in link_ids:
            add_issue(
                context,
                "PLAN_LINK_UNAVAILABLE",
                f"Plan link {link_id}",
                "Plan references a link absent from the link library.",
                {"required_link_id": link_id, "available_link_ids": sorted(link_ids)},
                "Add and verify the destination, or remove the link requirement.",
            )

    for image in plan.get("required_images", []):
        image_id = image.get("image_id") if isinstance(image, dict) else image
        if norm(image_id) and norm(image_id) not in image_ids:
            add_issue(
                context,
                "PLAN_IMAGE_UNAVAILABLE",
                f"Plan image {image_id}",
                "Plan references an image absent from the image library.",
                {"required_image_id": image_id, "available_image_ids": sorted(image_ids)},
                "Add an approved asset or remove the image requirement.",
            )

    detected_topic = norm(plan.get("owned_page_topic"))
    if detected_topic:
        for page in context.knowledge.get("owned_pages", []):
            if similarity(detected_topic, page.get("topic", "")) >= 0.65 and not norm(plan.get("incremental_value")):
                add_issue(
                    context,
                    "PLAN_INCREMENTAL_VALUE_MISSING",
                    "Plan owned-page space",
                    "Plan overlaps an owned page but does not state incremental value.",
                    {"existing_page_id": page.get("id"), "existing_topic": page.get("topic"), "planned_topic": plan.get("owned_page_topic")},
                    "Narrow the query/angle and define incremental value before generation.",
                )

    context.passed.append("Plan checked against product, market, fact, method, link, image, and owned-page libraries")


def calculate_metrics(context: Context) -> dict[str, Any]:
    severity_counts = {severity: 0 for severity in SEVERITY_WEIGHT}
    for finding in context.issues:
        severity_counts[finding["severity"]] += 1
    conflicting_codes = {"FACT_PRICE_MISMATCH", "FACT_ATTRIBUTE_MISMATCH", "MARKET_CURRENCY_MISMATCH"}
    unverified_count = sum(finding["code"] == "FACT_UNVERIFIED_CLAIM" for finding in context.issues)
    conflict_count = sum(finding["code"] in conflicting_codes for finding in context.issues)
    mode = norm(context.bundle.get("artifact", {}).get("type", "article"))
    claims_count = len(context.bundle.get("detected", {}).get("claims", [])) if mode in {"article", "cross_stage"} else 0
    plan = context.bundle.get("plan", {})
    return {
        "review_mode": mode,
        "facts_checked": len(context.knowledge.get("facts", [])) if mode in {"knowledge", "cross_stage"} else 0,
        "plan_required_facts_checked": len(plan.get("required_fact_ids", [])) if mode in {"plan", "cross_stage"} else 0,
        "plan_required_methods_checked": len(plan.get("required_method_ids", [])) if mode in {"plan", "cross_stage"} else 0,
        "claims_checked": claims_count,
        "confirmed_claims": max(0, claims_count - unverified_count - conflict_count),
        "conflicting_claims": conflict_count,
        "unverified_claims": unverified_count,
        "plan_required_links_checked": len(plan.get("required_links", [])) if mode in {"plan", "cross_stage"} else 0,
        "plan_required_images_checked": len(plan.get("required_images", [])) if mode in {"plan", "cross_stage"} else 0,
        "links_checked": len(context.bundle.get("detected", {}).get("links", [])) if mode in {"article", "cross_stage"} else 0,
        "images_checked": len(context.bundle.get("detected", {}).get("images", [])) if mode in {"article", "cross_stage"} else 0,
        "blockers": severity_counts["blocker"],
        "high_issues": severity_counts["high"],
        "severity_counts": severity_counts,
    }


def summarize(issues: list[dict[str, Any]]) -> str:
    if not issues:
        return "No issues were found by the deterministic e-commerce QC checks."
    blockers = sum(issue["severity"] == "blocker" for issue in issues)
    high_issues = sum(issue["severity"] == "high" for issue in issues)
    needs_confirmation = any(
        issue["code"] in {"FACT_UNVERIFIED_CLAIM", "FACT_CONFLICT", "SOURCE_PRECEDENCE_CONFLICT"}
        and issue["severity"] in {"blocker", "high"}
        for issue in issues
    )
    if needs_confirmation:
        return f"Customer/source confirmation required: {blockers} blocker and {high_issues} high issue(s) must be resolved."
    if blockers:
        return f"Fail: {blockers} blocker and {high_issues} high issue(s) must be resolved before delivery."
    if high_issues:
        return f"Return for revision: {high_issues} high issue(s) affect purchase-decision quality."
    return f"Review: {len(issues)} medium/low issue(s) should be improved before delivery."


def choose_next_action(issues: list[dict[str, Any]]) -> str:
    confirmation_codes = {"FACT_UNVERIFIED_CLAIM", "FACT_CONFLICT", "SOURCE_PRECEDENCE_CONFLICT"}
    if any(issue["code"] in confirmation_codes and issue["severity"] in {"blocker", "high"} for issue in issues):
        return "needs_customer_confirmation"
    if any(issue["severity"] in {"blocker", "high"} for issue in issues):
        return "return_for_revision"
    return "needs_human_review" if issues else "pass"


def run_review(knowledge: dict[str, Any], bundle: dict[str, Any]) -> dict[str, Any]:
    context = Context(knowledge=knowledge, bundle=bundle, issues=[], passed=[])
    artifact_type = norm(bundle.get("artifact", {}).get("type", "article"))

    if artifact_type == "knowledge":
        check_knowledge_base(context)
    elif artifact_type == "plan":
        check_plan_artifact(context)
    elif artifact_type == "cross_stage":
        check_knowledge_base(context)
        check_plan_artifact(context)
        check_claims(context)
        check_required_facts(context)
        check_links(context)
        check_images(context)
        check_plan_alignment(context)
        check_owned_pages(context)
    else:
        check_claims(context)
        check_required_facts(context)
        check_links(context)
        check_images(context)
        check_plan_alignment(context)
        check_owned_pages(context)

    severity_counts = {severity: 0 for severity in SEVERITY_WEIGHT}
    for finding in context.issues:
        severity_counts[finding["severity"]] += 1
    penalty = sum(SEVERITY_WEIGHT[finding["severity"]] for finding in context.issues)
    has_blocking_severity = severity_counts["blocker"] > 0 or severity_counts["high"] > 0
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact_id": bundle.get("artifact", {}).get("id", "unknown"),
        "review_mode": artifact_type,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "overall_status": "fail" if has_blocking_severity else ("review" if context.issues else "pass"),
        "quality_score": max(0, min(100, 100 - penalty)),
        "summary": summarize(context.issues),
        "issues": context.issues,
        "passed_checks": context.passed,
        "metrics": calculate_metrics(context),
        "next_action": choose_next_action(context.issues),
    }


def markdown_report(report: dict[str, Any]) -> str:
    lines = [
        "# E-commerce QC Report",
        "",
        f"- Artifact: `{report['artifact_id']}`",
        f"- Result: **{report['overall_status'].upper()}** ({report['quality_score']}/100)",
        f"- Next action: `{report['next_action']}`",
        "",
        f"## Summary\n\n{report['summary']}",
        "",
        "## Issues",
        "",
    ]
    if not report["issues"]:
        lines.append("No deterministic issues found.")
    else:
        for item in report["issues"]:
            lines.extend(
                [
                    f"### {item['id']} - {item['code']} ({item['severity']})",
                    "",
                    f"- Location: {item['location']}",
                    f"- Problem: {item['problem']}",
                    f"- Evidence: `{json.dumps(item['evidence'], ensure_ascii=False, sort_keys=True)}`",
                    f"- Fix: {item['fix_suggestion']}",
                    f"- Root cause: `{item.get('root_cause', {}).get('primary_stage', 'cross_stage')}` - {item.get('root_cause', {}).get('system_action', '')}",
                    "",
                ]
            )
    lines.extend(["## Passed checks", ""])
    lines.extend(f"- {check}" for check in report["passed_checks"])
    lines.extend(["", "## Metrics", "", "```json", json.dumps(report["metrics"], ensure_ascii=False, indent=2), "```", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", help="Structured review bundle JSON")
    parser.add_argument("--knowledge", required=True, help="Confirmed knowledge-base JSON")
    parser.add_argument("--output", help="Write JSON report to this path")
    parser.add_argument("--markdown", help="Write Markdown report to this path")
    args = parser.parse_args()

    report = run_review(load_json(args.knowledge), load_json(args.bundle))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    if args.markdown:
        Path(args.markdown).parent.mkdir(parents=True, exist_ok=True)
        Path(args.markdown).write_text(markdown_report(report), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
