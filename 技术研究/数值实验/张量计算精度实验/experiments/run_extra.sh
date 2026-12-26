#!/bin/bash
set -e
cd "$(dirname "$0")"
# wait for the 8 core case sets
while [ "$(grep -c 'done in' logs/core_n512.log 2>/dev/null || echo 0)" -lt 8 ]; do
  sleep 60
done
python -m experiments.runner --stage core --n 512 --data DS20 --fmt E5M2 --force > logs/core_ds_e5m2_fix.log 2>&1
python -m experiments.runner --stage dist --n 512 > logs/dist.log 2>&1
python -m experiments.runner --stage tail --n 4096 --fmt E4M3 --data D4,DS20,GLM40 > logs/tail.log 2>&1
for K in $(seq 1024 128 16384); do
  python -m experiments.runner --stage kscan --n 128 --k "$K" --data D1,D4 --fmt E4M3,E5M2 >> logs/kscan.log 2>&1
done
echo DONE > logs/extra.done
