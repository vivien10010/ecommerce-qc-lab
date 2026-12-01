#!/usr/bin/env python3
"""Generate synthetic public fixtures and the deterministic benchmark."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def base_knowledge() -> dict[str, Any]:
    return {
        "schema_version": "1.1",
        "brand": {"name": "Aura Sleep Labs", "domain": "aurasleep.example"},
        "market": "US",
        "currency": "USD",
        "source_precedence": [
            "customer_confirmed",
            "customer_authority_page",
            "brand_product_page",
            "brand_policy_page",
            "approved_research",
            "public_source",
            "model_reasoning",
        ],
        "products": [
            {
                "id": "aura-pro",
                "name": "Aura Pro Smart Mattress",
                "sku": "AUR-PRO-QN",
                "market": "US",
                "variants": ["Queen", "King"],
            },
            {
                "id": "aura-lite",
                "name": "Aura Lite Mattress",
                "sku": "AUR-LITE-QN",
                "market": "US",
                "variants": ["Queen"],
            },
        ],
        "facts": [
            {
                "id": "FACT-PRICE-AURA-PRO-US",
                "product_id": "aura-pro",
                "type": "price",
                "value": 1899,
                "currency": "USD",
                "market": "US",
                "status": "customer_confirmed",
                "source_id": "CUSTOMER-PRICING-2026-11",
                "source_url": "https://aurasleep.example/pricing",
                "required_for_decision": True,
                "channel": "official_store",
                "language": "en-US",
                "effective_from": "2026-11-01",
                "effective_to": None,
                "version": 3,
            },
            {
                "id": "FACT-SIZE-AURA-PRO-QN",
                "product_id": "aura-pro",
                "type": "dimension",
                "attribute": "queen_size",
                "value": [152, 203, 28],
                "unit": "cm",
                "market": "US",
                "status": "brand_product_page",
                "source_id": "PRODUCT-PAGE-AURA-PRO",
                "source_url": "https://aurasleep.example/products/aura-pro",
            },
            {
                "id": "FACT-WARRANTY-AURA-PRO",
                "product_id": "aura-pro",
                "type": "warranty",
                "value": "10 years",
                "market": "US",
                "status": "brand_policy_page",
                "source_id": "SUPPORT-WARRANTY",
                "source_url": "https://aurasleep.example/support/warranty",
            },
            {
                "id": "FACT-DELIVERY-AURA-PRO-US",
                "product_id": "aura-pro",
                "type": "shipping",
                "value": "3-5 business days",
                "market": "US",
                "status": "customer_confirmed",
                "source_id": "CUSTOMER-OPS-2026-11",
            },
        ],
        "links": [
            {
                "id": "LINK-AURA-PRO",
                "url": "https://aurasleep.example/products/aura-pro",
                "status": "200",
                "product_ids": ["aura-pro"],
                "owner": "brand",
            },
            {
                "id": "LINK-WARRANTY",
                "url": "https://aurasleep.example/support/warranty",
                "status": "200",
                "product_ids": ["aura-pro", "aura-lite"],
                "owner": "brand",
            },
        ],
        "images": [
            {
                "id": "IMG-AURA-PRO-QUEEN",
                "url": "https://assets.aurasleep.example/aura-pro-queen.jpg",
                "product_ids": ["aura-pro"],
                "status": "approved",
            },
            {
                "id": "IMG-AURA-LITE-QUEEN",
                "url": "https://assets.aurasleep.example/aura-lite-queen.jpg",
                "product_ids": ["aura-lite"],
                "status": "approved",
            },
        ],
        "methods": [
            {
                "id": "METHOD-FAQ",
                "type": "format",
                "requirement": "Answer the top three buyer objections in an FAQ.",
            },
            {
                "id": "METHOD-DECISION-AID",
                "type": "experience_method",
                "requirement": "Include a side-sleeper fit checklist.",
            },
        ],
        "owned_pages": [
            {
                "id": "PAGE-SMART-MATTRESS-GUIDE",
                "topic": "smart mattress buying guide",
                "url": "https://aurasleep.example/guides/smart-mattress",
            },
            {
                "id": "PAGE-MATTRESS-CARE",
                "topic": "mattress care and cleaning",
                "url": "https://aurasleep.example/guides/care",
            },
        ],
        "competitor_domains": ["sleepzilla.example", "nightfoam.example"],
    }


def base_bundle() -> dict[str, Any]:
    return {
        "schema_version": "1.1",
        "artifact": {
            "id": "ART-AURA-SIDE-SLEEPERS-001",
            "type": "article",
            "title": "Best Smart Mattress for Side Sleepers: Aura Pro Fit Check",
            "market": "US",
            "language": "en-US",
        },
        "plan": {
            "id": "PLAN-AURA-SIDE-SLEEPERS-001",
            "query": "best smart mattress for side sleepers",
            "intent_tags": ["side_sleepers", "comparison"],
            "required_sections": ["Buying checklist", "Comparison", "FAQ"],
            "required_fact_ids": [
                "FACT-PRICE-AURA-PRO-US",
                "FACT-SIZE-AURA-PRO-QN",
                "FACT-WARRANTY-AURA-PRO",
            ],
            "required_method_ids": ["METHOD-FAQ"],
            "product_id": "aura-pro",
            "market": "US",
            "language": "en-US",
            "market_language": "en-US",
            "required_links": [{"link_id": "LINK-AURA-PRO"}],
            "required_images": [{"image_id": "IMG-AURA-PRO-QUEEN"}],
        },
        "detected": {
            "query": "best smart mattress for side sleepers",
            "intent_tags": ["side_sleepers", "comparison"],
            "sections": ["Buying checklist", "Comparison", "FAQ"],
            "applied_methods": ["METHOD-FAQ"],
            "owned_page_topic": "smart mattress side sleeper fit",
            "incremental_value": "Queen/King fit checklist for side sleepers with confirmed US price and warranty",
            "claims": [
                {
                    "fact_id": "FACT-PRICE-AURA-PRO-US",
                    "type": "price",
                    "product_id": "aura-pro",
                    "value": 1899,
                    "currency": "USD",
                    "market": "US",
                    "location": "Intro / price callout",
                    "source_status": "customer_confirmed",
                },
                {
                    "fact_id": "FACT-SIZE-AURA-PRO-QN",
                    "type": "dimension",
                    "product_id": "aura-pro",
                    "value": [152, 203, 28],
                    "unit": "cm",
                    "market": "US",
                    "location": "Queen fit table",
                    "source_status": "brand_product_page",
                },
                {
                    "fact_id": "FACT-WARRANTY-AURA-PRO",
                    "type": "warranty",
                    "product_id": "aura-pro",
                    "value": "10 years",
                    "market": "US",
                    "location": "Warranty section",
                    "source_status": "brand_policy_page",
                },
            ],
            "links": [
                {
                    "link_id": "LINK-AURA-PRO",
                    "url": "https://aurasleep.example/products/aura-pro",
                    "status": "200",
                    "product_id": "aura-pro",
                    "location": "Product CTA",
                }
            ],
            "images": [
                {
                    "image_id": "IMG-AURA-PRO-QUEEN",
                    "product_id": "aura-pro",
                    "alt_text": "Aura Pro Queen mattress shown on a neutral bedroom set",
                    "location": "Hero image",
                }
            ],
        },
    }


def mutate(bundle: dict[str, Any], path: list[Any], key: str, value: Any) -> dict[str, Any]:
    result = copy.deepcopy(bundle)
    target: Any = result
    for part in path:
        target = target[part]
    target[key] = value
    return result


def remove(bundle: dict[str, Any], matcher: dict[str, Any], list_path: list[str]) -> dict[str, Any]:
    result = copy.deepcopy(bundle)
    target_list = result
    for part in list_path:
        target_list = target_list[part]
    kept = [item for item in target_list if not all(item.get(k) == v for k, v in matcher.items())]
    target_list[:] = kept
    return result


def case(
    case_id: str,
    description: str,
    code: str | None,
    bundle: dict[str, Any],
    knowledge: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "id": case_id,
        "description": description,
        "knowledge": knowledge or base_knowledge(),
        "bundle": bundle,
        "expected_codes": [] if code is None else [code],
    }


def knowledge_bundle(knowledge: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": "1.1",
        "artifact": {"id": "KB-AURA-REVIEW-001", "type": "knowledge", "market": "US"},
        "review_as_of": "2026-11-14",
        "plan": {"query": "", "intent_tags": [], "required_sections": [], "required_fact_ids": [], "required_method_ids": []},
        "detected": {"claims": [], "links": [], "images": [], "sections": []},
    }


def plan_bundle(clean: dict[str, Any]) -> dict[str, Any]:
    bundle = copy.deepcopy(clean)
    bundle["artifact"] = {"id": "PLAN-AURA-REVIEW-001", "type": "plan", "title": clean["artifact"]["title"], "market": "US", "language": "en-US"}
    bundle["review_as_of"] = "2026-11-14"
    return bundle


def with_fact(knowledge: dict[str, Any], fact: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(knowledge)
    result["facts"].append(fact)
    return result


def modify_plan(bundle: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(bundle)
    result["plan"].update(updates)
    return result


def main() -> None:
    input_dir = ROOT / "examples" / "input"
    output_dir = ROOT / "examples" / "output"
    eval_dir = ROOT / "evals"
    for directory in (input_dir, output_dir, eval_dir):
        directory.mkdir(parents=True, exist_ok=True)

    knowledge = base_knowledge()
    clean = base_bundle()
    (input_dir / "knowledge_base.json").write_text(json.dumps(knowledge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (input_dir / "review_bundle.json").write_text(json.dumps(clean, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (input_dir / "knowledge_bundle.json").write_text(json.dumps(knowledge_bundle(knowledge), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (input_dir / "plan_bundle.json").write_text(json.dumps(plan_bundle(clean), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (input_dir / "article.md").write_text(
        """# Best Smart Mattress for Side Sleepers: Aura Pro Fit Check\n\nThe Aura Pro Queen costs USD 1,899 in the US store. Its confirmed Queen dimensions are 152 x 203 x 28 cm, and the warranty covers 10 years.\n\n## Buying checklist\n- Sleep position: side\n- Fit: Queen or King\n- Budget: USD 1,899 (US)\n\n## Comparison\n| Model | Best for | US price |\n|---|---|---:|\n| Aura Pro | Side sleepers who want adjustability | USD 1,899 |\n| Aura Lite | Value-focused shoppers | See current listing |\n\n## FAQ\n1. Is Aura Pro suitable for side sleepers? The fit checklist helps evaluate shoulder and hip alignment.\n2. What is the warranty? The confirmed warranty is 10 years.\n3. What size should I choose? The Queen is 152 x 203 x 28 cm.\n""",
        encoding="utf-8",
    )

    cases: list[dict[str, Any]] = [
        case("clean-pass", "All required facts, links, images, sections, and methods align.", None, clean),
        case("fact-price-mismatch", "US price conflicts with customer-confirmed pricing.", "FACT_PRICE_MISMATCH", mutate(clean, ["detected", "claims", 0], "value", 1799)),
        case("fact-dimension-mismatch", "Queen dimensions conflict with the product page.", "FACT_ATTRIBUTE_MISMATCH", mutate(clean, ["detected", "claims", 1], "value", [153, 203, 28])),
    ]

    shipping = copy.deepcopy(clean)
    shipping["detected"]["claims"].append({
        "type": "shipping",
        "product_id": "aura-pro",
        "value": "3-5 business days",
        "market": "US",
        "location": "Delivery promise",
        "source_status": "public_source_unapproved",
    })
    cases.append(case("unverified-fast-shipping", "Unapproved one-day delivery promise.", "FACT_UNVERIFIED_CLAIM", shipping))

    missing = remove(clean, {"fact_id": "FACT-WARRANTY-AURA-PRO"}, ["detected", "claims"])
    cases.append(case("required-fact-missing", "Warranty required by plan is missing.", "REQUIRED_FACT_MISSING", missing))
    cases.append(case("broken-link", "Product link reports 404.", "LINK_BROKEN", mutate(clean, ["detected", "links", 0], "status", "404")))
    competitor = mutate(clean, ["detected", "links", 0], "url", "https://sleepzilla.example/mattress")
    competitor["detected"]["links"][0]["link_id"] = ""
    cases.append(case("competitor-link", "Product CTA links to competitor.", "LINK_COMPETITOR", competitor))
    cases.append(case("wrong-product-link", "Aura Pro context links to Aura Lite destination.", "LINK_WRONG_PRODUCT", mutate(clean, ["detected", "links", 0], "product_id", "aura-lite")))
    cases.append(case("wrong-product-image", "Aura Pro article uses Aura Lite image.", "IMAGE_WRONG_PRODUCT", mutate(clean, ["detected", "images", 0], "product_id", "aura-lite")))
    cases.append(case("missing-alt", "Hero image lacks alt text.", "IMAGE_ALT_MISSING", mutate(clean, ["detected", "images", 0], "alt_text", "")))
    cases.append(case("query-mismatch", "Article no longer answers planned query.", "PLAN_QUERY_MISMATCH", mutate(clean, ["detected"], "query", "how to clean a coffee maker")))
    cases.append(case("intent-mismatch", "Planned buyer intent disappears.", "USER_INTENT_MISMATCH", mutate(clean, ["detected"], "intent_tags", ["general wellness"])))
    cases.append(case("missing-section", "Required FAQ section is absent.", "PLAN_MISSING_SECTION", mutate(clean, ["detected"], "sections", ["Buying checklist", "Comparison"])))
    cases.append(case("method-not-applied", "Approved FAQ method is not applied.", "METHOD_NOT_APPLIED", mutate(clean, ["detected"], "applied_methods", [])))
    overlap = mutate(clean, ["detected"], "owned_page_topic", "smart mattress buying guide")
    overlap["detected"]["incremental_value"] = ""
    cases.append(case("owned-page-overlap", "Duplicates existing buying guide without incremental value.", "OWNED_PAGE_OVERLAP", overlap))
    currency = mutate(clean, ["detected", "claims", 0], "currency", "EUR")
    cases.append(case("currency-mismatch", "US price is incorrectly expressed in EUR.", "MARKET_CURRENCY_MISMATCH", currency))

    # Knowledge-layer controls.
    kb_clean = knowledge_bundle(knowledge)
    cases.append(case("knowledge-clean-pass", "Knowledge facts are scoped, sourced, current, and non-conflicting.", None, kb_clean))

    conflicting_knowledge = with_fact(knowledge, {
        "id": "FACT-PRICE-AURA-PRO-US-LEGACY",
        "product_id": "aura-pro",
        "type": "price",
        "attribute": "",
        "value": 1699,
        "currency": "USD",
        "market": "US",
        "channel": "official_store",
        "language": "en-US",
        "status": "brand_product_page",
        "source_id": "OLD-PRODUCT-PAGE",
        "effective_from": "2026-08-01",
        "effective_to": None,
        "version": 1,
    })
    cases.append(case("source-precedence-conflict", "Customer-confirmed and legacy product-page prices conflict.", "SOURCE_PRECEDENCE_CONFLICT", knowledge_bundle(conflicting_knowledge), conflicting_knowledge))

    stale_knowledge = copy.deepcopy(knowledge)
    stale_knowledge["facts"][0]["effective_to"] = "2026-11-01"
    cases.append(case("fact-stale", "Customer-confirmed price is expired at review date.", "FACT_STALE", knowledge_bundle(stale_knowledge), stale_knowledge))

    ambiguous_knowledge = copy.deepcopy(knowledge)
    ambiguous_knowledge["facts"][0]["market"] = ""
    ambiguous_knowledge["facts"][0]["currency"] = ""
    cases.append(case("fact-scope-ambiguous", "Price fact lacks market and currency scope.", "FACT_SCOPE_AMBIGUOUS", knowledge_bundle(ambiguous_knowledge), ambiguous_knowledge))

    # Plan-layer controls.
    plan_clean = plan_bundle(clean)
    cases.append(case("plan-clean-pass", "Plan product, market, facts, methods, links, and images are available.", None, plan_clean))
    cases.append(case("plan-fact-unavailable", "Plan requires a fact missing from the knowledge base.", "PLAN_FACT_UNAVAILABLE", modify_plan(plan_clean, {"required_fact_ids": ["FACT-DOES-NOT-EXIST"]})))
    cases.append(case("plan-product-ambiguous", "Plan does not identify product or SKU.", "PLAN_PRODUCT_AMBIGUOUS", modify_plan(plan_clean, {"product_id": ""})))
    overlap_plan = modify_plan(plan_clean, {
        "owned_page_topic": "smart mattress buying guide",
        "incremental_value": "",
    })
    cases.append(case("plan-incremental-value-missing", "Plan overlaps an owned page without incremental value.", "PLAN_INCREMENTAL_VALUE_MISSING", overlap_plan))

    # Exhaustive coverage for the remaining v0.2 issue codes.
    duplicate_knowledge = with_fact(knowledge, {
        "id": "FACT-PRICE-AURA-PRO-US-DUPLICATE",
        "product_id": "aura-pro", "type": "price", "attribute": "", "value": 1899,
        "currency": "USD", "market": "US", "channel": "official_store", "language": "en-US",
        "status": "brand_product_page", "source_id": "PRODUCT-PAGE-AURA-PRO",
        "effective_from": "2026-11-01", "effective_to": None, "version": 2,
    })
    cases.append(case("fact-duplicate", "Two active records define the same price value.", "FACT_DUPLICATE", knowledge_bundle(duplicate_knowledge), duplicate_knowledge))

    same_level_conflict = with_fact(knowledge, {
        "id": "FACT-SIZE-AURA-PRO-QN-CONFLICT",
        "product_id": "aura-pro", "type": "dimension", "attribute": "queen_size",
        "value": [153, 203, 28], "unit": "cm", "market": "US",
        "status": "brand_product_page", "source_id": "ANOTHER-PRODUCT-PAGE",
        "effective_from": "2026-11-01", "effective_to": None, "version": 2,
    })
    cases.append(case("fact-conflict", "Same-source-level facts conflict in one product scope.", "FACT_CONFLICT", knowledge_bundle(same_level_conflict), same_level_conflict))

    missing_source = copy.deepcopy(knowledge)
    missing_source["facts"][0]["source_id"] = ""
    missing_source["facts"][0]["source_url"] = ""
    cases.append(case("fact-source-missing", "Decision-sensitive price fact has no authority source.", "FACT_SOURCE_MISSING", knowledge_bundle(missing_source), missing_source))

    cases.append(case("plan-product-unavailable", "Plan references an unknown product.", "PLAN_PRODUCT_UNAVAILABLE", modify_plan(plan_clean, {"product_id": "aura-unknown"})))
    market_missing = modify_plan(plan_clean, {"market": ""})
    market_missing["artifact"]["market"] = ""
    cases.append(case("plan-market-missing", "Plan has no target market.", "PLAN_MARKET_MISSING", market_missing))
    cases.append(case("plan-language-mismatch", "Plan language conflicts with market language.", "PLAN_LANGUAGE_MISMATCH", modify_plan(plan_clean, {"language": "zh-CN", "market_language": "en-US"})))
    cases.append(case("plan-method-unavailable", "Plan requires an unknown method.", "PLAN_METHOD_UNAVAILABLE", modify_plan(plan_clean, {"required_method_ids": ["METHOD-DOES-NOT-EXIST"]})))
    cases.append(case("plan-link-unavailable", "Plan requires an unknown link.", "PLAN_LINK_UNAVAILABLE", modify_plan(plan_clean, {"required_links": [{"link_id": "LINK-DOES-NOT-EXIST"}]})))
    cases.append(case("plan-image-unavailable", "Plan requires an unknown image.", "PLAN_IMAGE_UNAVAILABLE", modify_plan(plan_clean, {"required_images": [{"image_id": "IMG-DOES-NOT-EXIST"}]})))

    with (eval_dir / "cases.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for item in cases:
            handle.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()

