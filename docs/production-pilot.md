# Production pilot runbook

This runbook turns the framework into a measurable one-week pilot without exposing customer data or changing live production artifacts.

## Day 1: select and scope

Choose one active product-heavy e-commerce project. It should contain:

- confirmed product facts;
- historical article QC records;
- planning feedback;
- link library;
- product image library;
- approved GEO/SEO methods;
- owned-page inventory.

Create two working copies:

```text
private_workspace/     real data, no public sharing
public_snapshot/       synthetic-redacted benchmark
```

## Day 2: define golden facts

Select 20-40 material facts:

- 5 prices;
- 5 dimensions/specifications;
- 5 warranty/return/shipping policies;
- 5 product identity/SKU facts;
- 5 market/language restrictions;
- 5 approved benefit or certification claims.

For each, record:

| Field | Example |
|---|---|
| fact_id | `FACT-PRICE-PRODUCT-US` |
| source_id | customer pricing approval |
| source status | `customer_confirmed` |
| value | `1899` |
| currency/unit | `USD` |
| market | `US` |
| retrieval date | ISO date |

## Day 3: build article cases

Use 5-10 historical articles:

- 2 clean/control articles;
- 3 articles with known internal/client QC findings;
- 2-5 injected-error copies.

Keep the original artifact ID, reviewer finding, issue code, and accepted repair.

## Day 4: run shadow review

For each case:

```bash
python scripts/qc_check.py CASE_BUNDLE.json --knowledge KB.json
```

Compare predicted codes with expected codes. Do not count a finding as correct if evidence points to the wrong sentence or source.

Record:

- true positives;
- false positives;
- false negatives;
- blocker recall;
- evidence validity;
- repair usefulness.

## Day 5: operations review

Produce a one-page result:

| Layer | Checked | Passed | Blocker | High | Medium | Notes |
|---|---:|---:|---:|---:|---:|---|

Recommend one deployment mode:

- offline: not stable enough for reviewers;
- shadow: promising, collect more cases;
- assisted: attach report to human review;
- selective automation: only stable blocker checks.

## Exit criteria

A pilot is successful when it produces:

1. a versioned benchmark;
2. a confusion matrix by issue code;
3. at least three concrete improvement actions;
4. a data-safety review;
5. a deployment recommendation accepted by the content owner.
