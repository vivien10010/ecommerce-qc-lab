# Architecture

The system is intentionally split into four layers: knowledge contracts, extraction, deterministic judgment, and workflow action.

```mermaid
flowchart LR
    A[Confirmed knowledge base] --> D[Structured review bundle]
    B[Approved content plan] --> D
    C[Generated article] --> E[LLM claim extraction]
    E --> D
    D --> F[qc_check.py]
    F --> G[JSON QC report]
    F --> H[Markdown QC report]
    G --> I[Revision / human review / customer confirmation]
    I --> A
```

## Why extraction is separate from judgment

LLMs are good at locating claims in prose, but unreliable as arbiters of truth. Asking a model "is this price correct?" invites hallucination. Asking it to return "this sentence states 1799 USD in the US market" produces a reviewable object.

The deterministic layer then compares:

- numeric values;
- units after conversion;
- currency and market;
- product and variant IDs;
- approved link destinations;
- approved image mappings;
- required plan sections and methods;
- owned-page overlap.

This design creates a stable audit trail and enables regression tests.

## Data contracts

| Contract | Purpose |
|---|---|
| `schema/knowledge-base.schema.json` | Confirmed products, facts, links, images, methods, and owned pages |
| `schema/review-bundle.schema.json` | What the plan/article appears to say |
| `schema/qc-report.schema.json` | Auditable result, severity, evidence, and action |

## Stage-specific modes

`artifact.type` selects the review path:

```text
knowledge → knowledge integrity checks
plan      → plan feasibility checks
article   → generated-artifact checks
cross_stage → all layers with trace-back
```

Knowledge mode detects duplicate facts, same-scope conflicts, source precedence conflicts, missing authorities, ambiguous market/currency scope, and expired/future effective dates. Plan mode verifies that the product, market, language, facts, methods, links, images, and owned-page strategy exist before generation.

## Decision rules

1. Any blocker fails the artifact.
2. Any high issue sends the artifact back for revision unless a human explicitly approves.
3. Unapproved material claims request confirmation rather than relying on model reasoning.
4. Medium and low issues enter review.
5. Clean artifacts pass only when required facts, plan sections, methods, links, and images are all represented.

## Extension points

- Add a language-specific extractor without changing judgment rules.
- Add a live link checker that supplies explicit status values.
- Add versioned fact histories and effective-date checks.
- Add reviewer agreement metrics around the same issue codes.
- Add customer-specific rule packs while preserving the public core.
