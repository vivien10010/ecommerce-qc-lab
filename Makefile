.PHONY: test reports safety clean

test:
	python scripts/run_evals.py evals/cases.jsonl --output evals/results.json

reports:
	python scripts/qc_check.py examples/input/review_bundle.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.json --markdown examples/output/qc-report.md
	python scripts/qc_check.py examples/input/review_bundle.price-error.json --knowledge examples/input/knowledge_base.json --output examples/output/qc-report.price-error.json --markdown examples/output/qc-report.price-error.md

safety:
	python scripts/check_public_safety.py .

clean:
	rm -rf scripts/__pycache__
