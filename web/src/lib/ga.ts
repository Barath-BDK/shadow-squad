// Port of src/ga.py: binary chromosomes, roulette / rank / tournament selection, one-point / two-point / uniform crossover,
// bit-flip mutation, elitism. The fitness is the budget squad rebuild of the dashboard; exact() enumerates every squad for the true optimum.
export type Sel = 'roulette' | 'rank' | 'tournament'
export type Cx = 'one-point' | 'two-point' | 'uniform'
export type Problem = { q: number[][]; price: number[][]; pid: number[][]; budget: number }

function rng(seed: number) { // mulberry32: fixed seed, same run every time
  let a = seed >>> 0
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
}

export function decode(ch: Uint8Array, J: number, bits: number, K: number) {
  const idx: number[] = []
  for (let j = 0; j < J; j++) { let v = 0; for (let b = 0; b < bits; b++) v += ch[j * bits + b] << b; idx.push(Math.min(v, K - 1)) }
  return idx
}

export function fitness(p: Problem, idx: number[]) {
  const J = idx.length; let q = 0, cost = 0; const ids = new Set<number>()
  idx.forEach((k, j) => { q += p.q[j][k]; cost += p.price[j][k]; ids.add(p.pid[j][k]) })
  return q - (3 * Math.max(0, cost - p.budget) / Math.max(p.budget, 1)) * J - (J - ids.size)
}

export function run(p: Problem, opt: { pop?: number; gens?: number; pc?: number; pm?: number; elite?: number; seed?: number; sel?: Sel; cx?: Cx } = {}) {
  const J = p.q.length, K = p.q[0].length, bits = Math.max(1, Math.ceil(Math.log2(K))), n = J * bits
  const { pop = 60, gens = 40, pc = 0.8, pm = 1 / n, elite = 2, seed = 42, sel = 'roulette', cx = 'one-point' } = opt
  const r = rng(seed); let P = Array.from({ length: pop }, () => Uint8Array.from({ length: n }, () => (r() < 0.5 ? 1 : 0)))
  const hist: { best: number; mean: number }[] = []; let best = P[0], bestF = -Infinity
  const pick = (f: number[]) => {
    const out: number[] = []
    if (sel === 'tournament') { for (let i = 0; i < pop; i++) { let b = Math.floor(r() * pop); for (let k = 1; k < 3; k++) { const c = Math.floor(r() * pop); if (f[c] > f[b]) b = c } out.push(b) } return out }
    let w: number[]
    if (sel === 'rank') { const order = f.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0]); w = new Array(pop); order.forEach(([, i], k) => (w[i] = k + 1)) }
    else { const mn = Math.min(...f); w = f.map((v) => v - mn + 1e-9) }
    const tot = w.reduce((a, b) => a + b, 0)
    for (let i = 0; i < pop; i++) { let x = r() * tot, k = 0; while (x > w[k] && k < pop - 1) { x -= w[k]; k++ } out.push(k) }
    return out
  }
  for (let g = 0; g <= gens; g++) {
    const f = P.map((ch) => fitness(p, decode(ch, J, bits, K))); let bi = 0
    f.forEach((v, i) => { if (v > f[bi]) bi = i })
    if (f[bi] > bestF) { bestF = f[bi]; best = P[bi].slice() }
    hist.push({ best: bestF, mean: f.reduce((a, b) => a + b, 0) / pop })
    if (g === gens) break
    const mates = pick(f).map((i) => P[i].slice())
    for (let a = 0; a + 1 < pop; a += 2) {
      if (r() >= pc) continue
      const m = new Uint8Array(n)
      if (cx === 'uniform') for (let b = 0; b < n; b++) m[b] = r() < 0.5 ? 1 : 0
      else if (cx === 'two-point') { let i = 1 + Math.floor(r() * (n - 1)), j = 1 + Math.floor(r() * (n - 1)); if (i > j) [i, j] = [j, i]; for (let b = i; b < j; b++) m[b] = 1 }
      else for (let b = 1 + Math.floor(r() * (n - 1)); b < n; b++) m[b] = 1
      for (let b = 0; b < n; b++) if (m[b]) { const t = mates[a][b]; mates[a][b] = mates[a + 1][b]; mates[a + 1][b] = t }
    }
    for (const ch of mates) for (let b = 0; b < n; b++) if (r() < pm) ch[b] ^= 1
    const top = f.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]).slice(0, elite)
    top.forEach(([, i], k) => (mates[k] = P[i].slice())); P = mates
  }
  return { idx: decode(best, J, bits, K), fit: bestF, hist }
}

export function exact(p: Problem) { // every squad: K^J combinations (65,536 for four slots of 16)
  const J = p.q.length, K = p.q[0].length; let bestF = -Infinity, best: number[] = []; const idx = new Array(J).fill(0)
  const total = K ** J
  for (let c = 0; c < total; c++) {
    let x = c; for (let j = 0; j < J; j++) { idx[j] = x % K; x = Math.floor(x / K) }
    let cost = 0; for (let j = 0; j < J; j++) cost += p.price[j][idx[j]]
    if (cost > p.budget || new Set(idx.map((k, j) => p.pid[j][k])).size < J) continue      // same constraints as the ILP: budget, nobody twice
    const f = fitness(p, idx); if (f > bestF) { bestF = f; best = idx.slice() }
  }
  return { idx: best, fit: bestF }
}
