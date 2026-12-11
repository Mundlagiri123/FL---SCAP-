"""Quick check that iFogSim2, the FL-SCAP extension and FedAvg run on this machine.

Runs one test trace (default scenario S6, seed 0) with full FedAvg for Static, Greedy, GA and PSO,
plus every learning controller that has a trained model in results/models/.

    python run_demo.py            # S6, seed 0
    python run_demo.py S7 2       # any scenario S1-S7 and seed
"""
import os, sys, time
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import flscap.runner as R
from flscap.simbridge import IFogSim2
from flscap.env import FogFLEnv
from flscap.scenarios import SCENARIOS
from flscap import config as C

sc = sys.argv[1] if len(sys.argv) > 1 else "S6"
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0
agents = ["Static", "Greedy", "GA", "PSO"] + [a for a in R.LEARNERS if os.path.exists(R.model_path(a, seed))]
print(f"Starting iFogSim2 ... scenario {sc}, test seed {seed}, full FedAvg")
sim = IFogSim2()
cache = {}
rows = []
for name in agents:
    env = FogFLEnv(sim, fl_mode="full", fl_cache=cache)
    env.reset("S1", 0)
    agent, _ = R.load_agent(name, seed, env)
    out, t0 = [], time.time()
    R.run_episode(env, agent, sc, R.TEST_SEED_BASE + seed * 100 + SCENARIOS.index(sc), False, out)
    rct = np.array([o["RCT"] for o in out])
    rows.append(dict(algorithm=name, mean_RCT_s=round(rct.mean(), 3), SLA_rate=round(np.mean(rct > C.T_SLA), 3),
                     dropped=round(np.mean([o["dropped"] for o in out]), 3), final_accuracy=round(out[-1]["ACC"], 4),
                     actions=sum(o["action"] != "noop" for o in out), seconds=round(time.time() - t0)))
    print(f"  {name:16s} mean RCT {rct.mean():.3f} s", flush=True)
sim.close()
print()
print(pd.DataFrame(rows).to_string(index=False))
if len(agents) == 4:
    print("\nNo trained models found in results/models/: train them with run_full_experiment (see README).")
