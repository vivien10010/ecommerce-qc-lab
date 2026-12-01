# E-commerce QC Report

- Artifact: `ART-AURA-SIDE-SLEEPERS-PRICE-ERROR`
- Result: **FAIL** (70/100)
- Next action: `return_for_revision`

## Summary

Fail: 1 blocker and 0 high issue(s) must be resolved before delivery.

## Issues

### QC-001 - FACT_PRICE_MISMATCH (blocker)

- Location: Intro / price callout
- Problem: Detected 1799 USD conflicts with confirmed 1899 USD.
- Evidence: `{"detected": 1799, "expected": 1899, "fact_id": "FACT-PRICE-AURA-PRO-US", "source_id": "CUSTOMER-PRICING-2026-11", "source_url": "https://aurasleep.example/pricing"}`
- Fix: Replace with the confirmed value 1899 USD. Preserve market and currency qualifiers.
- Root cause: `article` - Correct the price and trace the source of the stale value.

## Passed checks

- Checked 3 structured material claims against the knowledge base
- All required facts are represented
- Checked 1 link for availability, ownership, and product match
- Checked 1 image for product identity and alt text
- Article query aligns with the plan
- Buyer intent aligns with the plan

## Metrics

```json
{
  "review_mode": "article",
  "facts_checked": 0,
  "plan_required_facts_checked": 0,
  "plan_required_methods_checked": 0,
  "claims_checked": 3,
  "confirmed_claims": 2,
  "conflicting_claims": 1,
  "unverified_claims": 0,
  "plan_required_links_checked": 0,
  "plan_required_images_checked": 0,
  "links_checked": 1,
  "images_checked": 1,
  "blockers": 1,
  "high_issues": 0,
  "severity_counts": {
    "blocker": 1,
    "high": 0,
    "medium": 0,
    "low": 0
  }
}
```
