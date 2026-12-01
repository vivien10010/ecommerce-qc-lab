# Data safety and publication policy

## Allowed in public repositories

- synthetic products, prices, URLs, articles, and images;
- issue taxonomies and schemas;
- aggregate metrics;
- redacted workflow diagrams;
- test fixtures that contain no real customer identifiers.

## Never publish

- customer documents;
- private project IDs;
- internal URLs requiring authentication;
- customer personnel or reviewer names;
- contract terms;
- unpublished product information;
- raw exports from a production workspace.

## Before sharing

1. Replace brand and customer names.
2. Replace domains with `example.com`.
3. Replace SKU and product names with synthetic variants.
4. Replace prices with plausible synthetic values.
5. Confirm no verbatim customer sentence remains.
6. Record the redaction decision in the commit description or internal review note.

## Reviewer responsibility

A QC report may contain sensitive facts even when the article is public. Share findings through approved internal channels, not public issues.
