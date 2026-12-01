# Contributing

## Principles

- Standards and evidence come before opinions.
- Deterministic checks are preferred when a claim can be structured.
- Every issue must be reproducible from an input artifact.
- Synthetic fixtures only; never commit customer data.

## Before submitting

```bash
python scripts/validate_bundle.py examples/input/review_bundle.json
python scripts/run_evals.py evals/cases.jsonl
```

Add a benchmark case for every new rule. Include the minimum knowledge base, the detected claim or artifact, every expected issue code, and a short reason a human should accept the finding.

## Issue triage

`blocker` means the artifact must not be delivered. `high` means it should not be delivered without explicit human approval. `medium` and `low` are improvement requests.
