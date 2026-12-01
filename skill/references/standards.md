# QC Standards

## Source precedence

1. `customer_confirmed`
2. `customer_authority_page`
3. `brand_product_page`
4. `brand_policy_page`
5. `approved_research`
6. `public_source`
7. `model_reasoning`

A source can supplement but not contradict a higher-priority source. Conflicts involving purchase, legality, safety, delivery, warranty, certification, or market availability require customer confirmation.

## What must be checked

### Knowledge-base layer

- product identity, SKU, model, variant, and market;
- price, currency, tax inclusion, and effective date;
- dimensions, weight, materials, compatibility, and included accessories;
- delivery, warranty, returns, installation, and prohibited promises;
- source URL, verification status, version, and owner;
- stale or conflicting values;
- user pain points, buying stages, and language/market fit;
- approved writing, GEO, and SEO methods;
- owned pages and incremental writing space.

### Plan layer

- query, target persona, market, language, and buying stage;
- product/variant selected for the article;
- required sections, facts, links, and images;
- approved methods and prohibited claims;
- overlap with existing owned pages.

### Article layer

- every material claim against the confirmed fact base;
- plan/query and user-intent alignment;
- required sections and methods;
- price, SKU, size, compatibility, market, currency, and policy accuracy;
- link availability, competitor exposure, and destination relevance;
- image identity, context, rights, and alt text;
- duplicate or low-incremental-value owned-page content;
- actionable revision guidance.

## Severity

- `blocker`: false or unsafe claim, wrong price/guarantee, legal/medical risk, competitor link, wrong product identity, or missing required customer-approved fact.
- `high`: likely purchase-decision error, major plan drift, unavailable link, wrong image, or duplicate owned-page topic without incremental value.
- `medium`: required method or section omitted, missing non-critical detail, alt text missing, or unclear comparison.
- `low`: wording, rhythm, formatting, or minor style issue.

## Next action

- `pass`: no blocker/high issue and medium/low issues are acceptable.
- `needs_human_review`: uncertainty requires an experienced reviewer.
- `needs_customer_confirmation`: material source conflict or missing authority.
- `return_for_revision`: any blocker or high issue.
