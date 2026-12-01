# Claim-extraction prompt

Use this prompt before running the deterministic checker. Replace bracketed placeholders and keep the output as JSON only.

```text
You are extracting material review claims from an e-commerce article.

Inputs:
- ARTICLE: the article text
- PLAN: the approved plan
- PRODUCT_RECORDS: confirmed products and variants
- METHOD_LIBRARY: approved methods and prohibited claims

Task:
Return JSON that conforms to this shape:
{
  "detected": {
    "query": "",
    "intent_tags": [],
    "sections": [],
    "applied_methods": [],
    "owned_page_topic": "",
    "incremental_value": "",
    "claims": [],
    "links": [],
    "images": []
  }
}

Claim fields:
- fact_id: matching fact ID when unambiguous, otherwise ""
- type: price | dimension | warranty | shipping | certification | medical | attribute | policy
- product_id
- value
- unit or currency where applicable
- market
- location: heading, paragraph, table cell, or sentence locator
- source_status: customer_confirmed | customer_authority_page | brand_product_page | brand_policy_page | approved_research | public_source_unapproved | model_reasoning

Link fields:
- link_id, url, status, product_id, anchor_text, location

Image fields:
- image_id, product_id, alt_text, location

Rules:
1. Extract only what the artifact states; do not infer correctness.
2. Include every price, delivery promise, warranty, certification, medical/benefit claim, size, compatibility claim, and market restriction.
3. Do not normalize a value unless the transformation is exact.
4. If the article omits a plan-required fact, do not fabricate a claim.
5. Preserve currency, unit, language, and market qualifiers.
6. Return JSON only; no commentary.
```

After extraction, run the deterministic checker. The model may identify additional contextual findings, but it must not silently overwrite checker results.
