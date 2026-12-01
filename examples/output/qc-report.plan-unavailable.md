# E-commerce QC Report

- Artifact: `PLAN-AURA-REVIEW-UNAVAILABLE-001`
- Result: **FAIL** (86/100)
- Next action: `return_for_revision`

## Summary

Return for revision: 1 high issue(s) affect purchase-decision quality.

## Issues

### QC-001 - PLAN_FACT_UNAVAILABLE (high)

- Location: Plan requirement FACT-DOES-NOT-EXIST
- Problem: Plan requires a fact absent from the knowledge base.
- Evidence: `{"available_fact_ids": ["FACT-DELIVERY-AURA-PRO-US", "FACT-PRICE-AURA-PRO-US", "FACT-SIZE-AURA-PRO-QN", "FACT-WARRANTY-AURA-PRO"], "required_fact_id": "FACT-DOES-NOT-EXIST"}`
- Fix: Confirm and add the fact, or remove it from the plan.
- Root cause: `plan` - Confirm the fact or remove it from the plan.

## Passed checks

- Plan checked against product, market, fact, method, link, image, and owned-page libraries

## Metrics

```json
{
  "review_mode": "plan",
  "facts_checked": 0,
  "plan_required_facts_checked": 1,
  "plan_required_methods_checked": 1,
  "claims_checked": 0,
  "confirmed_claims": 0,
  "conflicting_claims": 0,
  "unverified_claims": 0,
  "plan_required_links_checked": 1,
  "plan_required_images_checked": 1,
  "links_checked": 0,
  "images_checked": 0,
  "blockers": 0,
  "high_issues": 1,
  "severity_counts": {
    "blocker": 0,
    "high": 1,
    "medium": 0,
    "low": 0
  }
}
```
