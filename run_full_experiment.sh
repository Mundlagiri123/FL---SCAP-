#!/bin/sh
# Everything from scratch: compile, train all learners (5 seeds), validate FL-SCAP's lambdas,
# test all 13 controllers on 35 unseen traces with full FedAvg, statistics, tables, figures.
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
cd java && rm -rf classes && mkdir classes && javac -d classes -cp "lib/*" src/org/flscap/*.java && jar cf lib/flscap-sim.jar -C classes . && cd ..
$PY tests/test_nn_gradcheck.py
$PY scripts/run_jobs.py jobs/train_main.txt 2
$PY scripts/tune_lambda.py
$PY -m flscap.runner eval --agent Static Greedy GA PSO DQN PPO COS-DQN OA-DQN OA-DQN+Pred FL-SCAP-noStress FL-SCAP-noUnc FL-SCAP-noSafe FL-SCAP --seeds 0 1 2 3 4 --out results/eval_main.csv
$PY scripts/analyze.py results/eval_main.csv
$PY scripts/obj1_reproduction.py
