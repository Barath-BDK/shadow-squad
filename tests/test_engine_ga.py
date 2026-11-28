"""Self-checks for the v2 changes: GA operators keep chromosomes valid and find a known optimum; the blend is a per-query percentile average."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, pandas as pd
import ga as GA

rng = np.random.default_rng(0); a, b = np.zeros(12, int), np.ones(12, int)
for how in ('one-point', 'two-point', 'uniform'):
    c, d = GA.cross(a, b, rng, how); assert ((c + d) == 1).all(), how            # every bit comes from exactly one parent
f = np.array([1.0, 5.0, 3.0, 2.0])
for how in ('roulette', 'rank', 'tournament'):
    s = GA.select(f, np.random.default_rng(1), how); assert s.shape == (4,) and s.min() >= 0 and s.max() < 4, how
onemax = lambda P: P.sum(1).astype(float)
for sel in ('roulette', 'rank', 'tournament'):
    for cx in ('one-point', 'two-point', 'uniform'):
        _, best, _ = GA.run(onemax, 16, pop=40, gens=60, seed=3, selection=sel, crossover=cx); assert best >= 15, (sel, cx, best)

import engine as E
X = pd.DataFrame({'qid': ['a', 'a', 'a', 'b', 'b'], 'log_value': [7, 6, 5, 6, 7], 'hazard': [.3, .2, np.nan, .1, .2]})
s = E.blend(X, [3, 2, 1, 1, 2]); assert s.iloc[0] == 1.0 and s.iloc[4] == 1.0 and s.iloc[2] < s.iloc[1], s.tolist()
print('ok')

# vectorised squad fitness equals the per-chromosome definition
r = np.random.default_rng(5); J, K, bits = 3, 16, 4; q = r.random((J, K)); pr = r.random((J, K)) * 50; pid = r.integers(0, 20, (J, K)); Pp = r.integers(0, 2, (50, J * bits)); fv = GA.squad_fitness(q, pr, pid, 60.0, bits)(Pp)
for n, ch in enumerate(Pp):
    idx = np.minimum(GA.decode(ch, J, bits), K - 1); ar = np.arange(J); cost = pr[ar, idx].sum()
    assert abs(fv[n] - (q[ar, idx].sum() - 3.0 * max(0.0, cost - 60.0) / 60.0 * J - (J - len(set(pid[ar, idx].tolist()))))) < 1e-9
print('fitness ok')
