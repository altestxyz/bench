RUNS ?= results/runs_table.csv
SUMMARY ?= results/summary.json
.PHONY: test report verify secrets
test:
	python -m pytest -q
report:
	python -m bench.report $(RUNS) $(SUMMARY)
verify:
	python -m bench.verify $(RUNS) $(SUMMARY)
secrets:
	python scripts/check_secrets.py
