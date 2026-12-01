# Three-layer methodology

E-commerce content quality cannot be fixed only at the final article. Errors originate in knowledge, survive planning, and become visible in prose. The framework therefore reviews three connected layers and traces article defects backward.

```text
Knowledge QC -> Plan QC -> Article QC
        ^                         |
        +------- trace-back ------+
```

## Layer 1: knowledge QC

Knowledge QC asks whether the production system has trustworthy raw material.

A fact is usable only when it has:

- a normalized attribute name;
- a value and unit;
- market, language, and currency where relevant;
- source URL or customer document ID;
- verification status;
- version or retrieval date;
- owner or approving role;
- conflict resolution behavior.

The strongest result is not "looks correct"; it is "traceable to a customer-confirmed source under the applicable market."

## Layer 2: plan QC

Plan QC checks whether the intended artifact follows the knowledge base before expensive generation occurs.

A plan is fit for generation when:

- query, persona, market, language, and buying stage are explicit;
- the product/variant is identified;
- required facts and prohibited claims are listed;
- sections, links, images, and methods are selected;
- overlap with owned pages has a stated incremental value;
- missing knowledge is routed to a confirmation step.

Plan QC prevents model drift. A plan that invents an unapproved benefit should fail before an article exists.

## Layer 3: article QC

Article QC checks the deliverable against the plan and the knowledge base.

It does not ask merely whether the text is fluent. It asks:

- Are all material claims supported?
- Is every product attribute correct for the market?
- Does the article answer the planned query and buyer intent?
- Are required sections and methods present?
- Are links valid, relevant, and non-competitive?
- Do images show the correct product/variant?
- Does the article add value beyond existing owned pages?
- Can a writer repair every issue from the report?

## Cross-stage trace-back

For each article issue, classify the root cause:

| Symptom | Possible origin |
|---|---|
| wrong price | knowledge conflict, stale authority, extraction error |
| wrong SKU | knowledge identity error, plan error, article hallucination |
| user-intent mismatch | query research, plan drift, generation drift |
| missing method | method library omitted, plan omitted, article ignored plan |
| competitor link | link library, plan, article |
| duplicate owned page | website structure library or plan |

This turns QC from a stylistic review into a production-system improvement loop.
