#!/usr/bin/env bash
# Step 6 batch - run from stage2/our_stage2:  bash measurements/step6/run_step6.sh
G=../../../teachers/stage2/grader_b.py; B=../../../teachers/stage2/baseline_b.py; O=measurements/step6
python -u $G team09_b.py --seeds 1 2 3 --runs 5 --out $O/results_runs5.json > $O/runs5.txt 2>&1 &
declare -A P=( [low_battery]='{"campus": {"cap": 30}}'
               [few_chargers]='{"campus": {"charger_frac": 0.05}}'
               [busy_chargers]='{"robots": 6, "campus": {"charger_frac": 0.05}}'
               [tight_deadlines]='{"tightness": 0.4}'
               [many_orders_downs]='{"orders": 35, "downs": 3}' )
for k in "${!P[@]}"; do
  python -u $G team09_b.py --seeds 1 2 3 --params "${P[$k]}" --out $O/results_stress_${k}.json > $O/stress_${k}.txt 2>&1 &
  python -u $G $B --router team09.py --seeds 1 2 3 --params "${P[$k]}" --out $O/results_stress_${k}_baseline.json > $O/stress_${k}_baseline.txt 2>&1 &
done
wait
python -u ../../../teachers/stage2/break_it_b.py team09_b.py --tries 60 --start-seed 8000 > $O/break_it_60.txt 2>&1; [ -f break_report_b.json ] && mv break_report_b.json $O/break_report_b_random.json
python -u ../../../teachers/stage2/break_it_b.py team09_b.py --tries 10 --start-seed 9000 --params '{"campus": {"cap": 30, "charger_frac": 0.05}, "robots": 6, "tightness": 0.4}' > $O/break_it_combined.txt 2>&1; [ -f break_report_b.json ] && mv break_report_b.json $O/break_report_b_combined.json
echo done
