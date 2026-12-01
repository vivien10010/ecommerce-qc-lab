---
name: ecommerce-qc
description: Review and improve e-commerce content production artifacts when knowledge bases, content plans, or generated articles require auditable quality checks, source tracing, issue severity, and revision guidance.
---

# E-commerce Content QC

Produce an auditable result-standard review, not a stylistic opinion. When given a knowledge base, content plan, article, or extracted review bundle, determine whether the final artifact is fit for delivery.

## Required outcome

Return both:

1. a concise human-readable QC report;
2. structured findings with `code`, `severity`, `stage`, `location`, `problem`, `evidence`, `fix_suggestion`, and `next_action`.

Use the schemas in `references/output-schema.md`. Never report only prose.

## Non-negotiables

- Treat customer-confirmed facts and customer-designated authority pages as stronger than model reasoning or public search.
- Mark material conflicts as `needs_customer_confirmation`; do not silently choose a source.
- Separate claim extraction from fact judgment. Extract what the artifact says, then compare it to confirmed knowledge.
- Do not invent prices, SKU attributes, delivery promises, warranties, certifications, medical claims, or market availability.
- Flag competitor links, unavailable links, wrong-product links, and images that depict another SKU.
- Check plan alignment, required sections, user intent, approved methods, and owned-page overlap in addition to facts.
- Prefer structured, deterministic comparison when fields can be normalized.

## Workflow

1. Identify the review mode from `artifact.type`: `knowledge`, `plan`, `article`, or `cross_stage`.
2. In knowledge mode, check duplicate facts, same-scope conflicts, source precedence, missing authority, market/currency scope, and effective dates before production.
3. In plan mode, verify product, market, language, required facts, methods, links, images, and owned-page incremental value before generation.
4. Normalize the inputs into product, fact, link, image, method, owned-page, and plan records where possible.
5. Apply `references/standards.md` and `references/ecommerce-taxonomy.md`.
6. For each potential issue, cite the input location and the conflicting or missing evidence.
7. Assign severity using impact on correctness, purchase decision, compliance, safety, delivery, and rework cost.
8. Provide a repair instruction specific enough for a writer to execute.
9. State whether the artifact passes, needs review, needs customer confirmation, or must return for revision.

## Deterministic helper

If the repository is available and the input has already been structured, run:

```bash
python scripts/qc_check.py REVIEW_BUNDLE.json --knowledge KNOWLEDGE_BASE.json
```

Use the script result as the baseline. You may add contextual findings, but do not remove or contradict deterministic blocker/high findings without new customer-confirmed evidence.

## Safety

Use synthetic examples for public documentation. Do not copy customer files into shared repositories. When real data is reviewed, retain it in the approved workspace and report only findings and necessary evidence.
