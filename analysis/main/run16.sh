#!/usr/bin/env bash
set -uo pipefail
INF=data/values_harmonized_2013_2022_2024.csv
run(){ echo "== $* ($(date +%T))"; "$@" > "logs/$(echo "$*" | tr ' /=' '___' | cut -c1-80).log" 2>&1 || echo "FAILED: $*"; }
mkdir -p logs
for S in official raking design10 designall; do
  export WEIGHT_SCHEME=$S
  run ../.venv/bin/python code/descriptives.py
  run ../.venv/bin/python code/displacement.py
  run ../.venv/bin/python code/political_panel.py
  run ../.venv/bin/python code/political_panel_B.py
done
for S in official raking; do
  export WEIGHT_SCHEME=$S
  run ../.venv/bin/python code/run_kob.py $INF 0 1 1000;       run ../.venv/bin/python code/merge_kob_shards.py kob
  run ../.venv/bin/python code/run_kob_noinc.py $INF 0 1 1000; run ../.venv/bin/python code/merge_kob_shards.py noinc
  run ../.venv/bin/python code/decomp_dfl_cohort.py $INF
done
export WEIGHT_SCHEME=official
run ../.venv/bin/python code/main_text_results.py
run ../.venv/bin/python code/robustness_checks.py
run ../.venv/bin/python code/plain_shares.py
run ../.venv/bin/python code/sources_of_change.py
run ../.venv/bin/python code/sources_shapley.py
run ../.venv/bin/python code/compare_weight_schemes.py
echo DONE $(date +%T)
