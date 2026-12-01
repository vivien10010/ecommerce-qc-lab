# Examples

## Clean control

```bash
python scripts/qc_check.py examples/input/review_bundle.json \
  --knowledge examples/input/knowledge_base.json \
  --output examples/output/qc-report.json \
  --markdown examples/output/qc-report.md
```

## Price failure

```bash
python scripts/qc_check.py examples/input/review_bundle.price-error.json \
  --knowledge examples/input/knowledge_base.json \
  --output examples/output/qc-report.price-error.json \
  --markdown examples/output/qc-report.price-error.md
```

The price-error report shows a blocker, the confirmed value, the authority source, and a specific revision instruction.

## Multi-issue failure

```bash
python scripts/qc_check.py examples/input/review_bundle.multi-error.json \
  --knowledge examples/input/knowledge_base.json \
  --output examples/output/qc-report.multi-error.json \
  --markdown examples/output/qc-report.multi-error.md
```

This report demonstrates two blockers and two high issues in one artifact: price mismatch, competitor link, wrong-product image, and query mismatch.
