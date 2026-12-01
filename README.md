# E-commerce QC Lab

A production-oriented quality-control framework for e-commerce content operations. It reviews **knowledge bases, content plans, and generated articles** using a deterministic validation core plus LLM-based claim extraction.

> The repository uses **synthetic smart-mattress examples**. No customer-confidential records are included. The design was informed by production QC patterns, but every fixture is safe to publish.

## Why this exists

Most content QC fails in one of three ways:

1. The desired result is undefined, so reviewers argue about taste instead of checking standards.
2. Constraints are attached to process steps rather than final artifacts, allowing AI output to drift.
3. QC output is prose rather than structured, auditable findings, making regression testing impossible.

This project fixes those failure modes with:

- an explicit **source-of-truth hierarchy**;
- an intermediate **detected-claims representation** for reliable model/human review;
- a deterministic checker for prices, dimensions, policies, links, images, plans, methods, and owned-page overlap;
- a JSON issue schema with severity, evidence, and repair guidance;
- an offline benchmark with expected issue codes and CI.

## Quality-control pipeline

```text
Knowledge base          Content plan           Generated article
     |                       |                       |
     +-----------+-----------+-----------+-----------+
                 |                       |
                 |                LLM claim extraction
                 |                       |
                 +---------> Structured review JSON
                                         |
                                 qc_check.py
                                         |
                              QC report + metrics
```

The LLM does not decide whether a claim is correct. It converts text into structured claims; the deterministic checker compares those claims against the confirmed knowledge base.

## Repository map

```text
MT_DELIVERY.md            Chinese one-page briefing for the internal MT review
START_HERE.md             First-open guide and demo entry points
skill/                    Portable Codex skill instructions
docs/                     Methodology, evaluation, integration, safety
schema/                   JSON Schema contracts for knowledge, review, and report
scripts/
  qc_check.py             Deterministic QC engine
  run_evals.py            Benchmark runner and metrics report
  validate_bundle.py      Input/output contract validation
  validate_schemas.py     JSON Schema validation for public examples
  check_public_safety.py  Blocks accidental customer identifiers
  run_all_checks.py       One-command MT-facing validation suite
examples/
  input/                  Synthetic knowledge base, plan, article, review bundles
  output/                 Example JSON and Markdown reports
evals/cases.jsonl         Offline benchmark with expected issue codes
evals/validation-report.md Latest complete local validation run
templates/                Human-readable report and issue taxonomy templates
.github/workflows/ci.yml  Automated tests
```

## Quickstart

```bash
python scripts/run_all_checks.py
```

Expected benchmark result:

```text
ALL EVALUATION CASES PASSED
Cases: 33 | Exact: 33 | Partial: 0 | Missed: 0
Precision: 1.000 | Recall: 1.000 | F1: 1.000
```

## Install the Codex skill

Clone the repository and expose the bundled skill:

```bash
git clone YOUR_REPOSITORY_URL ecommerce-qc-lab
cd ecommerce-qc-lab
cp -R skill ~/.codex/skills/ecommerce-qc
```

On Windows PowerShell, a junction avoids duplicate copies:

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.codex\skills\ecommerce-qc" -Target "$PWD\skill"
```

The skill entrypoint is `skill/SKILL.md`; its deterministic checker is bundled under `skill/scripts/`.

## MT-facing demo

Open these reports:

```text
examples/output/qc-report.knowledge.md
examples/output/qc-report.plan.md
examples/output/qc-report.md
examples/output/qc-report.price-error.md
examples/output/qc-report.multi-error.md
```

The knowledge-conflict and plan-unavailable reports demonstrate the new layer-specific failure modes. `evals/validation-report.md` records the latest 14-check validation run.

## Three review modes

The `artifact.type` field selects a stage-specific review:

| Mode | Checks |
|---|---|
| `knowledge` | Duplicate facts, conflicting values, source precedence, missing sources, ambiguous market/currency scope, and effective dates |
| `plan` | Product, market, language, required facts, methods, links, images, and owned-page incremental value |
| `article` | Extracted claims, required facts, links, images, plan alignment, methods, and owned-page overlap |
| `cross_stage` | All layers in one trace-back review |

Every issue includes a `root_cause` object with `primary_stage`, `possible_stages`, and `system_action`.

## Source-of-truth hierarchy

From strongest to weakest:

1. Customer-confirmed fact
2. Customer-designated authority page
3. Current brand-owned product page
4. Brand-owned support or policy page
5. Approved market research
6. Public third-party source
7. Model-generated reasoning

A lower-priority source may contextualize a higher-priority source but cannot contradict it. If a conflict is material to a purchase decision, the result is `needs_customer_confirmation`, not a silent choice by the model.

## Issue taxonomy

| Code | Severity default | Meaning |
|---|---:|---|
| `FACT_PRICE_MISMATCH` | blocker | Price, currency, or market conflicts with confirmed fact |
| `FACT_ATTRIBUTE_MISMATCH` | high | Size, model, compatibility, or other product attribute is wrong |
| `FACT_UNVERIFIED_CLAIM` | high | Claim lacks an approved source |
| `REQUIRED_FACT_MISSING` | medium | Important decision fact is absent |
| `LINK_BROKEN` | high | Link is explicitly unavailable |
| `LINK_COMPETITOR` | blocker | Link points to a competitor |
| `LINK_WRONG_PRODUCT` | high | Link points to the wrong product or page |
| `IMAGE_WRONG_PRODUCT` | high | Image belongs to another product |
| `IMAGE_ALT_MISSING` | medium | Accessibility/SEO requirement not met |
| `PLAN_QUERY_MISMATCH` | high | Article no longer answers planned query |
| `USER_INTENT_MISMATCH` | high | Article misses the intended buying stage or persona |
| `PLAN_MISSING_SECTION` | medium | Required plan section is absent |
| `METHOD_NOT_APPLIED` | medium | Approved writing/GEO/SEO method is not followed |
| `OWNED_PAGE_OVERLAP` | high | Content duplicates an existing owned page without incremental value |
| `MARKET_CURRENCY_MISMATCH` | high | Market and currency conflict |
| `FACT_DUPLICATE` | medium | Multiple records define the same fact in one product scope |
| `FACT_CONFLICT` | high | Same-scope knowledge records contain different values |
| `FACT_SOURCE_MISSING` | high | Decision-sensitive fact lacks an approved source |
| `FACT_STALE` | high | Fact is expired or not yet effective |
| `FACT_SCOPE_AMBIGUOUS` | medium | Market, currency, language, channel, or SKU scope is unclear |
| `SOURCE_PRECEDENCE_CONFLICT` | high | Conflicting sources require precedence or customer confirmation |
| `PLAN_PRODUCT_AMBIGUOUS` | high | Plan does not identify an exact product, SKU, or variant |
| `PLAN_PRODUCT_UNAVAILABLE` | high | Planned product is absent from the knowledge base |
| `PLAN_MARKET_MISSING` | high | Plan lacks target market |
| `PLAN_LANGUAGE_MISMATCH` | medium | Query/article language does not match market requirement |
| `PLAN_FACT_UNAVAILABLE` | high | Plan requires a missing fact |
| `PLAN_METHOD_UNAVAILABLE` | high | Plan requires a missing method |
| `PLAN_LINK_UNAVAILABLE` | high | Plan requires a missing link |
| `PLAN_IMAGE_UNAVAILABLE` | high | Plan requires a missing image |
| `PLAN_INCREMENTAL_VALUE_MISSING` | medium | Planned topic overlaps an owned page without incremental value |

Severity can be escalated when the mistake affects safety, legality, price, delivery, or a customer guarantee.

## Structured output

```json
{
  "overall_status": "fail",
  "quality_score": 58,
  "summary": "Blocker: US price conflicts with the customer-confirmed pricing page.",
  "issues": [
    {
      "code": "FACT_PRICE_MISMATCH",
      "severity": "blocker",
      "stage": "article",
      "location": "Intro / claim C001",
      "problem": "Detected US price 1799.0 USD; confirmed value is 1899.0 USD.",
      "evidence": {
        "detected": "1799.0 USD",
        "expected": "1899.0 USD",
        "source_id": "FACT-PRICE-AURA-PRO-US"
      },
      "fix_suggestion": "Change the price to USD 1,899 and state that it applies to the US store."
    }
  ],
  "passed_checks": ["No competitor links", "Required comparison section present"],
  "next_action": "return_for_revision"
}
```

## Use in an existing production system

1. Export confirmed knowledge into `knowledge_base.json`.
2. After plan and article generation, ask the model to extract claims, links, images, sections, and applied methods into `review_bundle.json`.
3. Run `qc_check.py`.
4. Route `blocker` and `high` issues to revision.
5. Run in shadow mode and compare model findings with historical customer/internal QC.
6. Promote checks to automatic blocking only after precision and recall are stable.

## Safety and data governance

- Do not publish customer documents or raw workspace exports.
- Keep private fixtures outside Git.
- Redact customer names, URLs, personnel, and contract terms before sharing examples.
- Never let an unverified model inference override a customer-confirmed fact.
- Record source IDs and review timestamps for every material claim.

## Roadmap

- [ ] Language-specific claim extractors
- [ ] Link availability checker with caching
- [ ] Versioned fact histories
- [ ] Reviewer agreement metrics
- [ ] Shadow-mode comparison report
- [ ] Multi-market price and compliance rules

## License

MIT

