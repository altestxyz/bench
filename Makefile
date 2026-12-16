RUNS ?= results/runs_table.csv
SUMMARY ?= results/summary.json
.PHONY: test report verify secrets
test:
	python -m pytest -q
report:
	@if [ -f $(RUNS) ]; then python -m bench.report $(RUNS) $(SUMMARY); \
	else echo "No runs table at $(RUNS) yet. Pass RUNS=path/to/runs_table.csv (see README)."; fi
verify:
	@if [ -f $(RUNS) ]; then python -m bench.verify $(RUNS) $(SUMMARY); \
	else echo "No runs table at $(RUNS) yet: nothing to verify. Pass RUNS=... SUMMARY=... (see README)."; fi
secrets:
	python scripts/check_secrets.py
