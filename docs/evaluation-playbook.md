# Evaluation playbook

This repository separates model extraction from deterministic judgment, so the checker can be regression-tested.

## Build a safe golden set

1. Select a representative e-commerce category.
2. Export the minimum confirmed facts, plan, and owned-page records.
3. Redact customer identifiers and replace names, URLs, and prices with synthetic equivalents.
4. Ask an experienced reviewer to label issue codes and severity.
5. Add both clean and defective artifacts.
6. Store expected issue codes in `evals/cases.jsonl`.

## Benchmark metrics

For each case:

- exact: predicted issue-code set equals expected set;
- partial: intersection is non-empty;
- missed: no expected issue is found.

Aggregate metrics:

```text
precision = true_positive_codes / predicted_codes
recall    = true_positive_codes / expected_codes
f1        = 2 * precision * recall / (precision + recall)
```

Also report separately:

- blocker recall;
- false-positive rate;
- evidence validity;
- repair usefulness;
- stability across repeated extraction runs.

## Recommended acceptance gates

Before production shadow mode:

- blocker recall: 100%
- high-issue recall: >= 85%
- precision: >= 80%
- clean-case false positives: <= 10%

Before automatic blocking:

- same result across three extraction runs;
- evidence valid for at least 95% of blocker/high findings;
- reviewer accepts at least 90% of repair instructions;
- no customer-visible data leakage.

## Injection checklist

Create at least one case for:

- price mismatch;
- market/currency mismatch;
- size/model mismatch;
- unverified delivery or medical claim;
- required fact omission;
- broken link;
- competitor link;
- wrong-product link;
- wrong-product image;
- query mismatch;
- missing required section;
- method not applied;
- owned-page overlap.
