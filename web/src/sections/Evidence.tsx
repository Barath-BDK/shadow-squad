import type { Metrics } from '@/lib/data'
import { useReveal } from '@/lib/motion'
import { SectionHead } from '@/board/Board'

const COL: Record<string, string> = { 'Engine v2 (equal blend)': '#3cf08f', 'Move-up hazard alone': '#b48cff', 'Highest market value': '#5fb3ff', 'Engine v1 (LambdaMART alone)': '#85a091' }

function CIPlot({ m, k: key = 'R@10', ticks = [0, 0.2, 0.4, 0.6] }: { m: NonNullable<Metrics['engine_v2']>; k?: string; ticks?: number[] }) {
  const rows = m.table.filter((r) => String(r.method) !== 'Blend, weights tuned walk-forward')
  const W = 640, row = 34, mx = ticks[ticks.length - 1], x = (v: number) => 230 + (v / mx) * (W - 270)
  return (
    <svg viewBox={`0 0 ${W} ${rows.length * row + 34}`} className="w-full" role="img" aria-label={`${key} with 95% bootstrap intervals for each method`}>
      {ticks.map((t) => <g key={t}><line x1={x(t)} x2={x(t)} y1="4" y2={rows.length * row + 8} stroke="rgb(120 255 170 / .1)" /><text x={x(t)} y={rows.length * row + 26} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="10" fill="#85a091">{t.toFixed(1)}</text></g>)}
      {rows.map((r, i) => {
        const k = String(r.method); const ci = m.ci[k]?.[`${key}_ci`] ?? [0, 0]; const v = Number(r[key]); const y = 18 + i * row; const c = COL[k] ?? '#4d6b5b'; const main = k.startsWith('Engine v2')
        return (
          <g key={k}>
            <text x="0" y={y + 4} fontFamily="Barlow" fontSize="13" fill={main ? '#e8f0ea' : '#a9bdb1'} fontWeight={main ? 600 : 400}>{k}</text>
            <line x1={x(ci[0])} x2={x(ci[1])} y1={y} y2={y} stroke={c} strokeWidth="2" strokeOpacity=".55" strokeLinecap="round" />
            <circle cx={x(v)} cy={y} r={main ? 6 : 4.5} fill={c} />
            <text x={x(ci[1]) + 8} y={y + 4} fontFamily="JetBrains Mono" fontSize="10.5" fill={main ? '#3cf08f' : '#85a091'}>{v.toFixed(2)}</text>
          </g>
        )
      })}
    </svg>
  )
}

function Table({ rows, cols }: { rows: Record<string, unknown>[]; cols: [string, string, (v: unknown) => string][] }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[520px] text-left text-[13.5px]">
        <thead className="font-mono text-[10.5px] uppercase tracking-wider text-mute"><tr>{cols.map(([, l]) => <th key={l} className="py-2 pr-3 font-normal">{l}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i} className={`border-t border-line ${String(r.method ?? '').startsWith('Live engine') ? 'text-signal' : 'text-chalk/85'}`}>{cols.map(([k, l, f]) => <td key={l} className="py-2 pr-3">{f(r[k])}</td>)}</tr>)}</tbody>
      </table>
    </div>
  )
}
const f2 = (v: unknown) => (v == null || Number.isNaN(Number(v)) ? '–' : Number(v).toFixed(2))
const f1 = (v: unknown) => (v == null || Number.isNaN(Number(v)) ? '–' : Number(v).toFixed(1))

export function Evidence({ m }: { m: Metrics | null }) {
  const ref = useReveal<HTMLDivElement>([m])
  if (!m) return null
  const e = m.engine_v2; const t = e?.tests ?? {}
  const v1 = t['v2 vs Engine v1 (LambdaMART alone)']; const mv = t['v2 vs Highest market value']
  const v2row = e?.table.find((r) => String(r.method).startsWith('Engine v2')); const pc = (v: unknown) => `${Math.round(Number(v) * 100)}%`
  const tr = m.translation; const psiTop = Object.entries(m.psi.by_feature).sort((a, b) => b[1] - a[1])[0]
  const cols: [string, string, (v: unknown) => string][] = [['method', 'Method', (v) => String(v)], ['median_rank', 'Median rank', f1], ['recall@10', 'Recall@10', f2], ['recall@25', 'Recall@25', f2], ['MRR', 'MRR', f2]]
  const notes = [
    ['Style translation did not earn its keep', `On ${tr.movers?.toLocaleString()} players who changed club, translated numbers predicted next season no better than raw numbers (scaled MAE ${tr.c_translated?.toFixed(4)} vs ${tr.a_raw?.toFixed(4)}). It stays as a display and a feature, not as the headline.`],
    ['v2 is not proven better than market value', mv ? `Against "highest market value" the blend is ahead (+${mv['R@10'][0].toFixed(2)} recall@10) but the sign-flip p-value is ${mv['R@10'][1].toFixed(2)}. Against v1 the recall@25 gain is significant (p ${v1?.['R@25'][1].toFixed(3)}).` : ''],
    ['The live inputs drift', psiTop ? `The 2025-26 rows differ from training on "${psiTop[0].replace(/_/g, ' ')}" (population stability index ${psiTop[1].toFixed(2)}; above 0.25 is a large shift). Live lists that lean on it deserve a second look.` : ''],
    ['Some signings cannot be found', 'Players bought from outside the five leagues, or older than the pool limit, are not candidates. The scores above count only signings that were in the pool; the board says so when a real signing was outside it.'],
  ]
  return (
    <section id="evidence" className="relative px-5 py-24 md:px-8">
      <div ref={ref} className="mx-auto max-w-[1320px]">
        <SectionHead n="03" kicker="Results" title="Does the list find the real signing?" sub="Recall@10 is the share of real signings that appeared in the top 10 of the list made before the window opened. Bars are 95% bootstrap intervals over queries."
          takeaway={v2row && v1 && mv ? `Engine v2 has the real signing in its top 10 for ${pc(v2row['R@10'])} and in its top 25 for ${pc(v2row['R@25'])} of ${e?.queries} held-out replacements. That is significantly better than the learned ranker alone (recall@25 p = ${v1['R@25'][1].toFixed(3)}), but not proven better than simply ranking by market value (p = ${mv['R@10'][1].toFixed(2)}).` : undefined} />
        <div className="grid gap-10 lg:grid-cols-[1.25fr_1fr]">
          <div className="reveal rounded-sm border border-line bg-pitch/80 p-6 backdrop-blur-sm">
            <h3 className="font-mono text-[12px] uppercase tracking-wider text-mute">Replacement queries 2020-2024 · {e?.queries} queries · recall@10</h3>
            <div className="mt-5">{e && <CIPlot m={e} />}</div>
            <h3 className="mt-8 font-mono text-[12px] uppercase tracking-wider text-mute">Same queries · recall@25</h3>
            <div className="mt-5">{e && <CIPlot m={e} k="R@25" ticks={[0, 0.2, 0.4, 0.6, 0.8]} />}</div>
          </div>
          <div className="reveal space-y-8">
            <div><h3 className="mb-2 font-mono text-[12px] uppercase tracking-wider text-mute">Live engine, backtest · {m.live_queries.toLocaleString()} signings</h3><Table rows={m.live_backtest} cols={cols} /></div>
            <div><h3 className="mb-2 font-mono text-[12px] uppercase tracking-wider text-mute">Summer 2026, never seen · {m.summer_2026_n} signings</h3><Table rows={m.summer_2026} cols={cols} /></div>
          </div>
        </div>
        <h3 className="reveal mt-16 font-display text-[40px] font-black uppercase text-chalk">What does not work, said plainly</h3>
        <div className="mt-6 grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-2">
          {notes.map(([h, b]) => <div key={h} className="reveal bg-pitch/85 p-6 backdrop-blur-sm"><h4 className="font-display text-[24px] font-bold text-gold">{h}</h4><p className="mt-2 text-[15px] leading-relaxed text-chalk/80">{b}</p></div>)}
        </div>
      </div>
    </section>
  )
}
