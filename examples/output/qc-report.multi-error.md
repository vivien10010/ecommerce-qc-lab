# E-commerce QC Report

- Artifact: `ART-AURA-SIDE-SLEEPERS-MULTI-ERROR`
- Result: **FAIL** (12/100)
- Next action: `return_for_revision`

## Summary

Fail: 2 blocker and 2 high issue(s) must be resolved before delivery.

## Issues

### QC-001 - FACT_PRICE_MISMATCH (blocker)

- Location: Intro / price callout
- Problem: Detected 1799 USD conflicts with confirmed 1899 USD.
- Evidence: `{"detected": 1799, "expected": 1899, "fact_id": "FACT-PRICE-AURA-PRO-US", "source_id": "CUSTOMER-PRICING-2026-11", "source_url": "https://aurasleep.example/pricing"}`
- Fix: Replace with the confirmed value 1899 USD. Preserve market and currency qualifiers.
- Root cause: `article` - Correct the price and trace the source of the stale value.

### QC-002 - LINK_COMPETITOR (blocker)

- Location: Product CTA
- Problem: Link exposes readers to a competitor domain.
- Evidence: `{"competitor_domain": "sleepzilla.example", "url": "https://sleepzilla.example/mattress"}`
- Fix: Remove the competitor link. If comparison is required, use a customer-approved neutral authority.
- Root cause: `article` - Remove the competitor destination.

### QC-003 - IMAGE_WRONG_PRODUCT (high)

- Location: Hero image
- Problem: Image is approved for a different product or variant.
- Evidence: `{"approved_product_ids": ["aura-pro"], "detected_product_id": "aura-lite", "image_id": "IMG-AURA-PRO-QUEEN"}`
- Fix: Replace with an approved image of the correct SKU or model.
- Root cause: `article` - Replace the image with the correct SKU asset.

### QC-004 - PLAN_QUERY_MISMATCH (high)

- Location: Article title/query
- Problem: The article query no longer matches the planned query closely enough.
- Evidence: `{"detected": "how to clean a coffee maker", "planned": "best smart mattress for side sleepers", "similarity": 0.0}`
- Fix: Rewrite the title and opening to answer the planned query, or create a new approved plan.
- Root cause: `article` - Realign title and opening with the approved query.

## Passed checks

- Checked 3 structured material claims against the knowledge base
- All required facts are represented
- Checked 1 link for availability, ownership, and product match
- Checked 1 image for product identity and alt text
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
  "blockers": 2,
  "high_issues": 2,
  "severity_counts": {
    "blocker": 2,
    "high": 2,
    "medium": 0,
    "low": 0
  }
}
```
