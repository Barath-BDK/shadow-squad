"""Canonical genetic algorithm, as in the lectures: fixed-length binary chromosomes, fitness-proportional (roulette-wheel) selection, single-point crossover, bit-flip mutation. Elitism keeps the best individuals.
The fitness of a whole population is evaluated by one call, so it can be a Spark job."""
import numpy as np


def select(f, rng, how='roulette', k=3):
    """Indices of len(f) parents. roulette: probability proportional to shifted fitness; rank: proportional to rank (1 = worst); tournament: best of k random picks."""
    n = len(f)
    if how == 'tournament': c = rng.integers(0, n, (n, k)); return c[np.arange(n), np.argmax(f[c], 1)]
    w = (np.argsort(np.argsort(f)) + 1.0) if how == 'rank' else (f - f.min() + 1e-9)
    return rng.choice(n, n, p=w / w.sum())


def cross(a, b, rng, how='one-point'):
    """Two children from parents a, b. one-point and two-point swap tails / a middle segment; uniform swaps each bit with probability 0.5."""
    n = len(a); m = np.zeros(n, bool)
    if how == 'uniform': m = rng.random(n) < 0.5
    elif how == 'two-point': i, j = np.sort(rng.choice(np.arange(1, n), 2, replace=False)) if n > 2 else (1, n); m[i:j] = True
    else: m[rng.integers(1, n):] = True
    return np.where(m, b, a), np.where(m, a, b)


def run(fitness, n_bits, pop=60, gens=40, pc=0.8, pm=None, elite=2, seed=42, init=None, selection='roulette', crossover='one-point'):
    """fitness(population as (n, n_bits) 0/1 array) -> array of fitness values (higher is better). Returns best chromosome, best fitness, history of (best, mean) per generation."""
    rng = np.random.default_rng(seed); pm = pm or 1.0 / n_bits; P = rng.integers(0, 2, (pop, n_bits)) if init is None else init.copy(); hist = []; best, best_f = None, -np.inf
    for g in range(gens):
        f = np.asarray(fitness(P), float); i = int(np.argmax(f)); hist.append((float(f.max()), float(f.mean())))
        if f[i] > best_f: best, best_f = P[i].copy(), float(f[i])
        mates = P[select(f, rng, selection)]; kids = mates.copy()
        for a in range(0, pop - 1, 2):
            if rng.random() < pc: kids[a], kids[a + 1] = cross(mates[a], mates[a + 1], rng, crossover)
        kids ^= (rng.random(kids.shape) < pm)                                       # mutation
        kids[:elite] = P[np.argsort(-f)[:elite]]; P = kids
    f = np.asarray(fitness(P), float); i = int(np.argmax(f)); hist.append((float(f.max()), float(f.mean())))
    if f[i] > best_f: best, best_f = P[i].copy(), float(f[i])
    return best, best_f, hist


def decode(ch, n_slots, bits):
    """Each slot's gene is `bits` bits: the index of the chosen option."""
    w = 1 << np.arange(bits); return (ch.reshape(n_slots, bits) * w).sum(1)


def squad_fitness(q, price, pid, budget, bits):
    """Budget squad rebuild. q, price, pid: (slots, options) arrays. Sum of quality, minus penalties for overspending and for picking one player twice."""
    J, K = q.shape; ar = np.arange(J); w = 1 << np.arange(bits)
    def f(P):      # whole population at once
        idx = np.minimum((np.asarray(P).reshape(len(P), J, bits) * w).sum(2), K - 1); cost = price[ar, idx].sum(1); ids = np.sort(pid[ar, idx], 1)
        uniq = 1 + (np.diff(ids, axis=1) != 0).sum(1)
        return q[ar, idx].sum(1) - 3.0 * np.maximum(0.0, cost - budget) / max(budget, 1.0) * J - 1.0 * (J - uniq)
    return f


def squad_ilp(q, price, pid, budget):
    """Exact optimum of the same problem by integer programming (PuLP + CBC)."""
    import pulp
    J, K = q.shape; pr = pulp.LpProblem('rebuild', pulp.LpMaximize); x = {(j, k): pulp.LpVariable(f'x_{j}_{k}', cat='Binary') for j in range(J) for k in range(K)}
    pr += pulp.lpSum(q[j, k] * x[j, k] for j in range(J) for k in range(K))
    for j in range(J): pr += pulp.lpSum(x[j, k] for k in range(K)) == 1
    pr += pulp.lpSum(price[j, k] * x[j, k] for j in range(J) for k in range(K)) <= budget
    for p in set(pid.ravel().tolist()): pr += pulp.lpSum(x[j, k] for j in range(J) for k in range(K) if pid[j, k] == p) <= 1
    st = pr.solve(pulp.PULP_CBC_CMD(msg=0)); feasible = pulp.LpStatus[st] == 'Optimal'
    pick = np.array([next((k for k in range(K) if x[j, k].value() and x[j, k].value() > 0.5), 0) for j in range(J)]); return pick, (float(pulp.value(pr.objective)) if feasible else float('nan')), feasible
