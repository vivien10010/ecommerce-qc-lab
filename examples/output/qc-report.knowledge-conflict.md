# E-commerce QC Report

- Artifact: `KB-AURA-REVIEW-CONFLICT-001`
- Result: **FAIL** (86/100)
- Next action: `needs_customer_confirmation`

## Summary

Customer/source confirmation required: 0 blocker and 1 high issue(s) must be resolved.

## Issues

### QC-001 - SOURCE_PRECEDENCE_CONFLICT (high)

- Location: Knowledge facts for aura-pro / price
- Problem: Conflicting values exist, so production must follow the highest-priority approved source.
- Evidence: `{"conflicting_values": [1899, 1699], "fact_ids": ["FACT-PRICE-AURA-PRO-US", "FACT-PRICE-AURA-PRO-US-LEGACY"], "winning_fact_id": "FACT-PRICE-AURA-PRO-US", "winning_status": "customer_confirmed", "winning_value": 1899}`
- Fix: Use the highest-priority fact, version the outcome, and ask the customer to confirm the conflict.
- Root cause: `knowledge` - Apply source precedence or obtain customer confirmation.

## Passed checks

- Checked 5 knowledge facts for duplicates, conflicts, scope, source, and effective dates

## Metrics

```json
{
  "review_mode": "knowledge",
  "facts_checked": 5,
  "plan_required_facts_checked": 0,
  "plan_required_methods_checked": 0,
  "claims_checked": 0,
  "confirmed_claims": 0,
  "conflicting_claims": 0,
  "unverified_claims": 0,
  "plan_required_links_checked": 0,
  "plan_required_images_checked": 0,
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
