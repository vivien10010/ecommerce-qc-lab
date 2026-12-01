# Changelog

## 0.2.0 - 2026-11-14

### Added

- Independent `knowledge` review mode for duplicate, conflicting, stale, ambiguous, and source-missing facts.
- Independent `plan` review mode for product, market, language, facts, methods, links, images, and owned-page space.
- Source-precedence resolution and customer-confirmation actions.
- Fact scope and effective-date fields: channel, language, effective dates, version, and replacement ID.
- Root-cause object on every issue with primary stage, possible stages, and system action.
- Fifteen new regression cases; benchmark expanded from 16 to 33 cases and now covers every issue code.
- Knowledge and plan schema/report examples.
- Contract version 1.1.


## 0.1.1 - 2026-11-14

### Added

- Chinese `MT_DELIVERY.md` briefing with reporting narrative, evidence, boundary, and next-phase plan.
- One-command full validation suite: `scripts/run_all_checks.py`.
- Multi-issue demonstration covering price, competitor link, image, and query failures.
- Generated `evals/validation-report.md` showing an 8/8 passing local validation run.

### Changed

- Extended JSON Schema validation to the multi-issue input and report.
- Improved README entry points for first-time reviewers.

## 0.1.0 - 2026-11-13

### Added

- Three-layer e-commerce QC methodology: knowledge, plan, article.
- Deterministic validator for facts, links, images, plan alignment, methods, and owned-page overlap.
- JSON Schema contracts for knowledge, review bundles, and reports.
- Structured JSON issue schema and Markdown report template.
- Architecture, production-pilot, integration, evaluation, and data-safety documentation.
- Public-safety scanner to block accidental customer identifiers.
- Sixteen-case synthetic benchmark with exact issue-code expectations.
- Portable Codex skill entrypoint.
- CI workflow for schema, benchmark, and report generation.

