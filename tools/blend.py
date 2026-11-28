"""Engine v2: rank-blend of the LambdaMART score with the two strongest single signals (market value, move-up hazard).
Weights for test season Y are chosen only on test seasons before Y (walk-forward); 2020 has no earlier season and uses equal weights."""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
from eval_local import true_rank, summary
P = pd.read_parquet(os.path.join(os.path.dirname(__file__), 'eval_pairs.parquet'))
SIG = ['model', 'log_value', 'hazard', 'sim_translated', 'traj_sim']
for c in SIG: P['pct_' + c] = P.groupby('qid')[c].rank(pct=True).fillna(0.0)
grid = [w for w in itertools.product(np.arange(0, 1.01, 0.1), repeat=3) if abs(sum(w) - 1) < 1e-9]
def score(w, D): return w[0] * D['pct_model'] + w[1] * D['pct_log_value'] + w[2] * D['pct_hazard']
def obj(w, D): r = true_rank(D, score(w, D)); return (1 / r).mean() + (r <= 10).mean()
ranks, chosen = [], {}
for Y in sorted(P['t'].unique()):
    past = P[P['t'] < Y]; w = (1/3, 1/3, 1/3) if past.empty else max(grid, key=lambda w: obj(w, past)); chosen[int(Y)] = tuple(round(x, 1) for x in w)
    te = P[P['t'] == Y]; ranks.append(true_rank(te, score(w, te)))
print('weights chosen walk-forward (model, value, hazard):', chosen)
r = pd.concat(ranks); rows = [summary(r, 'Blend, walk-forward weights'), summary(true_rank(P, P['model']), 'Shipped model'), summary(true_rank(P, P['log_value']), 'Market value'), summary(true_rank(P, P['hazard']), 'Hazard')]
best = max(grid, key=lambda w: obj(w, P)); rows.append(summary(true_rank(P, score(best, P)), f'Blend, in-sample best {tuple(round(x,1) for x in best)} (optimistic)'))
eq = (1/3,)*3; rows.append(summary(true_rank(P, score(eq, P)), 'Blend, equal weights'))
print(pd.DataFrame(rows).round(3).to_string())
# paired comparison against market value: permutation (sign-flip) test on reciprocal rank
a = 1 / r.sort_index(); b = 1 / true_rank(P, P['log_value']).sort_index(); d = (a - b).to_numpy(); rng = np.random.default_rng(42)
null = np.abs((d * rng.choice([-1, 1], (10000, len(d)))).mean(1)); print('blend vs market value: mean diff MRR', d.mean().round(4), 'p =', (null >= abs(d.mean())).mean())
eqr = true_rank(P, score(eq, P)).sort_index()
for nm, col in (('market value', 'log_value'), ('hazard', 'hazard'), ('shipped model', 'model')):
    o = true_rank(P, P[col]).sort_index()
    for lab, f in (('MRR', lambda x: 1 / x), ('R@10', lambda x: (x <= 10).astype(float))):
        d = (f(eqr) - f(o)).to_numpy(); null = np.abs((d * rng.choice([-1, 1], (10000, len(d)))).mean(1)); print(f'equal blend vs {nm} {lab}: diff {d.mean():+.3f}, sign-flip p = {(null >= abs(d.mean())).mean():.3f}')
