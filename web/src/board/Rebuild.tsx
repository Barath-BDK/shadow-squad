import { useEffect, useMemo, useRef, useState } from 'react'
import { animate } from 'animejs'
import type { ClubFile } from '@/lib/data'
import { eur } from '@/lib/format'
import { exact, run, type Cx, type Problem, type Sel } from '@/lib/ga'

const MAX_SLOTS = 4

export function Rebuild({ file }: { file: ClubFile }) {
  const live = file.mode === 'live'
  const byRisk = [...file.squad].sort((a, b) => (b.risk ?? 0) - (a.risk ?? 0))
  const left = file.squad.filter((s) => s.left).map((s) => s.id)
  const [chosen, setChosen] = useState<number[]>(() => (live ? byRisk.slice(0, 3).map((s) => s.id) : left.length >= 2 ? left.slice(0, MAX_SLOTS) : byRisk.slice(0, 2).map((s) => s.id)))
  const [sel, setSel] = useState<Sel>('tournament'); const [cx, setCx] = useState<Cx>('one-point'); const [elite, setElite] = useState(2); const [pm, setPm] = useState(0.15)
  const toggle = (id: number) => setChosen((c) => (c.includes(id) ? c.filter((x) => x !== id) : c.length < MAX_SLOTS ? [...c, id] : c))

  const lists = chosen.map((id) => (file.lists[String(id)]?.cands ?? []).filter((c) => c.value != null).slice(0, 16))
  const K = lists.length ? Math.min(...lists.map((l) => l.length)) : 0
  const prob: Problem | null = chosen.length >= 2 && K >= 2 ? {
    q: lists.map(() => Array.from({ length: K }, (_, k) => (K - k) / K)), price: lists.map((l) => l.slice(0, K).map((c) => c.value! / 1e6)),
    pid: lists.map((l) => l.slice(0, K).map((c) => c.id)), budget: 0,
  } : null
  const lo = prob ? prob.price.reduce((s, r) => s + Math.min(...r), 0) : 0
  const hi = prob ? prob.price.reduce((s, r) => s + Math.max(...r), 0) : 0
  const worth = chosen.reduce((s, id) => s + (file.squad.find((x) => x.id === id)?.value ?? 0), 0) / 1e6
  const [budget, setBudget] = useState(0)
  useEffect(() => { if (prob) setBudget(Math.round(Math.min(Math.max(worth || (lo + hi) / 2, Math.ceil(lo)), hi))) }, [chosen.join(','), file.club]) // eslint-disable-line react-hooks/exhaustive-deps

  const res = useMemo(() => {
    if (!prob || budget <= 0) return null
    const p = { ...prob, budget }; const g = run(p, { sel, cx, elite, pm, pop: 60, gens: 40, seed: 42 }); const e = exact(p)
    return { g, e, p }
  }, [prob && prob.pid.flat().join(','), budget, sel, cx, elite, pm]) // eslint-disable-line react-hooks/exhaustive-deps

  const path = useRef<SVGPathElement>(null)
  useEffect(() => { if (path.current) { const L = path.current.getTotalLength(); path.current.style.strokeDasharray = `${L}`; animate(path.current, { strokeDashoffset: [L, 0], duration: 1400, ease: 'outQuart' }) } }, [res])

  const W = 520, H = 150
  const curve = res && res.e.idx.length ? res.g.hist.map((h, i) => [10 + (i / (res.g.hist.length - 1)) * (W - 20), H - 12 - Math.max(0, Math.min(1, h.best / res.e.fit)) * (H - 30)]) : null
  const found = res && res.e.idx.length ? res.g.hist.findIndex((h) => h.best >= res.e.fit - 1e-9) : -1
  const gCost = res ? res.g.idx.reduce((s, k, j) => s + res.p.price[j][k], 0) : 0
  const eCost = res && res.e.idx.length ? res.e.idx.reduce((s, k, j) => s + res.p.price[j][k], 0) : 0

  return (
    <div>
      <p className="mb-4 max-w-[70ch] text-[14.5px] leading-relaxed text-mute">Pick two to four starters to replace and a budget. A genetic algorithm searches for the set of replacements (one per starter, each from his shadow list, nobody twice) with the best summed fit inside the budget; full enumeration gives the true optimum to compare against.</p>
      <div className="mb-5 flex flex-wrap gap-2" role="group" aria-label="Starters to replace">
        {file.squad.map((s) => {
          const on = chosen.includes(s.id)
          return <button key={s.id} onClick={() => toggle(s.id)} aria-pressed={on} className={`rounded-full border px-3 py-1 text-[13px] transition-colors ${on ? 'border-signal bg-signal/15 text-chalk' : 'border-line text-mute hover:text-chalk'}`}>{s.name} <span className="font-mono text-[10.5px] opacity-70">{s.pos}</span></button>
        })}
      </div>
      {!prob ? <p className="text-mute">Pick at least two starters. One position needs no optimiser: take the first name on its list.</p> : (
        <>
          <div className="grid gap-5 md:grid-cols-[1.4fr_1fr]">
            <label className="block">
              <span className="flex justify-between font-mono text-[11px] uppercase tracking-wider text-mute"><span>Budget</span><span className="text-signal">€{budget}m</span></span>
              <input type="range" min={Math.ceil(lo)} max={Math.ceil(hi) + 1} value={budget} onChange={(e) => setBudget(Number(e.target.value))} className="mt-3 w-full accent-[#3cf08f]" />
              <span className="flex justify-between font-mono text-[10.5px] text-mute"><span>€{Math.ceil(lo)}m</span><span>the starters are worth €{Math.round(worth)}m</span><span>€{Math.ceil(hi) + 1}m</span></span>
            </label>
            <div className="grid grid-cols-2 gap-3 font-mono text-[11.5px]">
              <Pick label="Selection" v={sel} set={setSel} opts={['roulette', 'rank', 'tournament']} />
              <Pick label="Crossover" v={cx} set={setCx} opts={['one-point', 'two-point', 'uniform']} />
              <Pick label="Elitism" v={String(elite)} set={(v) => setElite(Number(v))} opts={['0', '2']} />
              <Pick label="Mutation" v={String(pm)} set={(v) => setPm(Number(v))} opts={['0', '0.05', '0.15', '0.3']} />
            </div>
          </div>
          {res && (
            <div className="mt-7 grid gap-6 lg:grid-cols-[1fr_1.1fr]">
              <div>
                <dl className="grid grid-cols-3 gap-3">
                  <Stat v={res.e.idx.length ? `${Math.round((100 * res.g.fit) / res.e.fit)}%` : '-'} l="of the optimum, found by the GA" />
                  <Stat v={`€${Math.round(gCost)}m`} l={`GA spend (optimum €${Math.round(eCost)}m)`} />
                  <Stat v={found >= 0 ? String(found) : '–'} l="generations to the optimum (of 40)" />
                </dl>
                {curve && (
                  <svg viewBox={`0 0 ${W} ${H}`} className="mt-4 w-full" role="img" aria-label="Best fitness per generation as a share of the optimum">
                    <line x1="10" x2={W - 10} y1="18" y2="18" stroke="#d4ff5a" strokeDasharray="3 4" strokeOpacity=".6" /><text x={W - 12} y="13" textAnchor="end" fontFamily="JetBrains Mono" fontSize="9" fill="#d4ff5a">exact optimum</text>
                    <path ref={path} d={curve.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join('')} fill="none" stroke="#3cf08f" strokeWidth="2.2" />
                    <text x="10" y={H - 1} fontFamily="JetBrains Mono" fontSize="9" fill="#85a091">generation 0</text><text x={W - 10} y={H - 1} textAnchor="end" fontFamily="JetBrains Mono" fontSize="9" fill="#85a091">40</text>
                  </svg>
                )}
                {!res.e.idx.length && <p className="mt-3 text-[13px] text-gold">No squad fits this budget without picking someone twice. Raise the budget.</p>}
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-[13.5px]">
                  <thead className="font-mono text-[10.5px] uppercase tracking-wider text-mute"><tr><th className="py-2 pr-3 font-normal">Replaces</th><th className="py-2 pr-3 font-normal">Genetic algorithm</th><th className="py-2 font-normal">Exact optimum</th></tr></thead>
                  <tbody>
                    {chosen.map((id, j) => {
                      const g = lists[j][res.g.idx[j]], e = res.e.idx.length ? lists[j][res.e.idx[j]] : null
                      return (
                        <tr key={id} className="border-t border-line align-top">
                          <td className="py-2.5 pr-3 text-chalk">{file.squad.find((s) => s.id === id)?.name}</td>
                          <td className="py-2.5 pr-3"><span className="text-chalk">{g?.name}</span><span className="block font-mono text-[11px] text-mute">#{g?.rank} · {eur(g?.value)}</span></td>
                          <td className="py-2.5">{e ? <><span className={e.id === g?.id ? 'text-signal' : 'text-lime'}>{e.name}</span><span className="block font-mono text-[11px] text-mute">#{e.rank} · {eur(e.value)}</span></> : '-'}</td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

function Pick<T extends string>({ label, v, set, opts }: { label: string; v: T; set: (v: T) => void; opts: T[] }) {
  return (
    <label className="block"><span className="mb-1 block uppercase tracking-wider text-mute">{label}</span>
      <select value={v} onChange={(e) => set(e.target.value as T)} className="w-full rounded-sm border border-line bg-turf px-2 py-1.5 text-chalk outline-none focus:border-signal">{opts.map((o) => <option key={o} value={o}>{o}</option>)}</select>
    </label>
  )
}
const Stat = ({ v, l }: { v: string; l: string }) => <div className="border-l border-line pl-3"><dd className="font-display text-[32px] font-bold leading-none text-chalk">{v}</dd><dt className="mt-1 text-[12px] leading-snug text-mute">{l}</dt></div>
