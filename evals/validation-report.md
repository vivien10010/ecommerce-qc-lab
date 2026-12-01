# Validation Report

- Generated: `2026-11-14T14:43:12.719534+00:00`
- Result: **PASS**
- Checks passed: 14/14
- Benchmark cases: 33
- Benchmark exact classifications: 33
- Precision: 1.0
- Recall: 1.0
- F1: 1.0

## Commands

### PASS - Compile Python sources

```text
python -m compileall -q scripts evals skill/scripts
```

```text
(no output)
```

### PASS - Generate knowledge-base report

```text
python scripts/qc_check.py examples/input/knowledge_bundle.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.knowledge.json --markdown examples/output/qc-report.knowledge.md
```

```text
(no output)
```

### PASS - Generate knowledge-conflict report

```text
python scripts/qc_check.py examples/input/knowledge_bundle.conflict.json --knowledge examples/input/knowledge_base.conflict.json --output examples/output/qc-report.knowledge-conflict.json --markdown examples/output/qc-report.knowledge-conflict.md
```

```text
(no output)
```

### PASS - Generate plan report

```text
python scripts/qc_check.py examples/input/plan_bundle.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.plan.json --markdown examples/output/qc-report.plan.md
```

```text
(no output)
```

### PASS - Generate plan-unavailable report

```text
python scripts/qc_check.py examples/input/plan_bundle.unavailable.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.plan-unavailable.json --markdown examples/output/qc-report.plan-unavailable.md
```

```text
(no output)
```

### PASS - Generate clean report

```text
python scripts/qc_check.py examples/input/review_bundle.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.json --markdown examples/output/qc-report.md
```

```text
(no output)
```

### PASS - Generate price-error report

```text
python scripts/qc_check.py examples/input/review_bundle.price-error.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.price-error.json --markdown examples/output/qc-report.price-error.md
```

```text
(no output)
```

### PASS - Generate multi-issue report

```text
python scripts/qc_check.py examples/input/review_bundle.multi-error.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.multi-error.json --markdown examples/output/qc-report.multi-error.md
```

```text
(no output)
```

### PASS - Run 33-case benchmark

```text
python scripts/run_evals.py evals/cases.jsonl --output evals/results.json
```

```text
Cases: 33 | Exact: 33 | Partial: 0 | Missed: 0
Precision: 1.000 | Recall: 1.000 | F1: 1.000
ALL EVALUATION CASES PASSED
```

### PASS - Validate JSON Schemas

```text
python scripts/validate_schemas.py .
```

```text
SCHEMA VALID examples/input/knowledge_base.json
SCHEMA VALID examples/input/review_bundle.json
SCHEMA VALID examples/input/knowledge_bundle.json
SCHEMA VALID examples/input/plan_bundle.json
SCHEMA VALID examples/input/knowledge_bundle.conflict.json
SCHEMA VALID examples/input/plan_bundle.unavailable.json
SCHEMA VALID examples/input/review_bundle.price-error.json
SCHEMA VALID examples/input/review_bundle.multi-error.json
SCHEMA VALID examples/output/qc-report.json
SCHEMA VALID examples/output/qc-report.knowledge.json
SCHEMA VALID examples/output/qc-report.plan.json
SCHEMA VALID examples/output/qc-report.knowledge-conflict.json
SCHEMA VALID examples/output/qc-report.plan-unavailable.json
SCHEMA VALID examples/output/qc-report.price-error.json
SCHEMA VALID examples/output/qc-report.multi-error.json
```

### PASS - Validate example bundles

```text
python scripts/validate_bundle.py examples/input/review_bundle.json --knowledge examples/input/knowledge_base.json --report examples/output/qc-report.json
```

```text
VALID
```

### PASS - Validate knowledge and plan bundles

```text
python scripts/validate_bundle.py examples/input/knowledge_bundle.json --knowledge examples/input/knowledge_base.json --report examples/output/qc-report.knowledge.json
```

```text
VALID
```

### PASS - Validate plan bundle

```text
python scripts/validate_bundle.py examples/input/plan_bundle.json --knowledge examples/input/knowledge_base.json --report examples/output/qc-report.plan.json
```

```text
VALID
```

### PASS - Public data safety scan

```text
python scripts/check_public_safety.py .
```

```text
PUBLIC SAFETY CHECK PASSED
```

