@echo off
cd /d "%~dp0"
cd java
if exist classes rmdir /s /q classes
mkdir classes
javac -d classes -cp "lib/*" src/org/flscap/*.java || exit /b 1
jar cf lib/flscap-sim.jar -C classes .
cd ..
python tests/test_nn_gradcheck.py || exit /b 1
python scripts/run_jobs.py jobs/train_main.txt 2 || exit /b 1
python scripts/tune_lambda.py || exit /b 1
python -m flscap.runner eval --agent Static Greedy GA PSO DQN PPO COS-DQN OA-DQN OA-DQN+Pred FL-SCAP-noStress FL-SCAP-noUnc FL-SCAP-noSafe FL-SCAP --seeds 0 1 2 3 4 --out results/eval_main.csv || exit /b 1
python scripts/analyze.py results/eval_main.csv
python scripts/obj1_reproduction.py
pause
