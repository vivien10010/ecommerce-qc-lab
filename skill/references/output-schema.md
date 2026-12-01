# Output Schema

## Top level

```json
{
  "schema_version": "1.1",
  "artifact_id": "string",
  "reviewed_at": "ISO-8601",
  "overall_status": "pass | review | fail",
  "quality_score": 0,
  "summary": "string",
  "issues": [],
  "passed_checks": ["string"],
  "metrics": {},
  "next_action": "pass | needs_human_review | needs_customer_confirmation | return_for_revision"
}
```

## Issue

```json
{
  "id": "QC-001",
  "code": "ISSUE_CODE",
  "severity": "blocker | high | medium | low",
  "stage": "knowledge | plan | article | cross_stage",
  "location": "string",
  "problem": "string",
  "evidence": {
    "detected": "value or text",
    "expected": "value or text",
    "source_id": "string",
    "source_url": "optional string"
  },
  "fix_suggestion": "specific instruction",
  "root_cause": {
    "primary_stage": "knowledge",
    "possible_stages": ["knowledge", "plan", "article"],
    "system_action": "Resolve the failing production asset."
  },
  "confidence": 1.0,
  "requires_customer_confirmation": false
}
```

## Minimum metrics

```json
{
  "claims_checked": 0,
  "confirmed_claims": 0,
  "conflicting_claims": 0,
  "unverified_claims": 0,
  "links_checked": 0,
  "images_checked": 0,
  "blockers": 0,
  "high_issues": 0
}
```

## Reporting rules

- One issue per actionable finding; do not merge unrelated defects.
- Include evidence for every issue.
- Do not use `confidence` to override customer-confirmed evidence.
- Keep summaries factual and free of blame.
- Keep repair guidance executable by a writer without asking the reviewer for clarification.
