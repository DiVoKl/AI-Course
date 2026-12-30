#!/bin/bash
# full run; resumes if bench.py itself stops; then one retry of failed seeds; then the lecturer's baseline for win/tie/loss
O=$1; L=$O/IPC_run.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
run() { py stage2/bench/bench.py run stage2/our_stage2/team09_b.py --tag IPC --seeds 7000 8499 --repeat 1 --jobs 7 --notes "IPC (Igal PC), 7 workers" >> $L 2>&1; }
echo "START $(date '+%F %T')" >> $L
for k in 1 2 3; do run; rc=$?; echo "PASS_END rc=$rc $(date '+%F %T')" >> $L; [ $rc -eq 0 ] && break; done
if grep -qE '^\[.*(error|timeout|None)$' $L; then echo "RETRY $(date '+%F %T')" >> $L; run; echo "RETRY_END rc=$? $(date '+%F %T')" >> $L; else echo "NO_FAILURES" >> $L; fi
echo "LECTURER_START $(date '+%F %T')" >> $L
py stage2/bench/bench.py report IPC --jobs 7 > $O/IPC_bench_report.txt 2>&1; echo "ALL_DONE rc=$? $(date '+%F %T')" >> $L
