# Evaluation Dataset

`cases.jsonl` contains thirty-three synthetic cases: three clean controls and thirty failure modes. Each line includes a complete knowledge base, review bundle, and expected issue-code set, so the benchmark has no hidden runtime state.

## Coverage

| Case | Expected code |
|---|---|
| clean-pass | none |
| knowledge-clean-pass | none |
| plan-clean-pass | none |
| fact-price-mismatch | `FACT_PRICE_MISMATCH` |
| fact-dimension-mismatch | `FACT_ATTRIBUTE_MISMATCH` |
| unverified-fast-shipping | `FACT_UNVERIFIED_CLAIM` |
| required-fact-missing | `REQUIRED_FACT_MISSING` |
| broken-link | `LINK_BROKEN` |
| competitor-link | `LINK_COMPETITOR` |
| wrong-product-link | `LINK_WRONG_PRODUCT` |
| wrong-product-image | `IMAGE_WRONG_PRODUCT` |
| missing-alt | `IMAGE_ALT_MISSING` |
| query-mismatch | `PLAN_QUERY_MISMATCH` |
| intent-mismatch | `USER_INTENT_MISMATCH` |
| missing-section | `PLAN_MISSING_SECTION` |
| method-not-applied | `METHOD_NOT_APPLIED` |
| owned-page-overlap | `OWNED_PAGE_OVERLAP` |
| currency-mismatch | `MARKET_CURRENCY_MISMATCH` |
| source-precedence-conflict | `SOURCE_PRECEDENCE_CONFLICT` |
| fact-duplicate | `FACT_DUPLICATE` |
| fact-conflict | `FACT_CONFLICT` |
| fact-source-missing | `FACT_SOURCE_MISSING` |
| fact-stale | `FACT_STALE` |
| fact-scope-ambiguous | `FACT_SCOPE_AMBIGUOUS` |
| plan-fact-unavailable | `PLAN_FACT_UNAVAILABLE` |
| plan-product-ambiguous | `PLAN_PRODUCT_AMBIGUOUS` |
| plan-product-unavailable | `PLAN_PRODUCT_UNAVAILABLE` |
| plan-market-missing | `PLAN_MARKET_MISSING` |
| plan-language-mismatch | `PLAN_LANGUAGE_MISMATCH` |
| plan-method-unavailable | `PLAN_METHOD_UNAVAILABLE` |
| plan-link-unavailable | `PLAN_LINK_UNAVAILABLE` |
| plan-image-unavailable | `PLAN_IMAGE_UNAVAILABLE` |
| plan-incremental-value-missing | `PLAN_INCREMENTAL_VALUE_MISSING` |

Run:

```bash
python scripts/run_evals.py evals/cases.jsonl --output evals/results.json
```

The committed `results.json` is a regression baseline. Regenerate it whenever an intentional rule change lands and explain the behavior change in the pull request.
