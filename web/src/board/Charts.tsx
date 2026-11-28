import { eur } from '@/lib/format'
// Small SVG charts: radar (profiles in position SD units) and a market-value sparkline.
export type Series = { name: string; v: (number | null)[]; color: string; dash?: boolean; fill?: boolean }

export function Radar({ labels, series }: { labels: string[]; series: Series[] }) {
  const N = labels.length, R = 118, c = 160, lim = 2.5
  const pt = (i: number, v: number) => { const a = -Math.PI / 2 + (2 * Math.PI * i) / N; const rr = (R * (Math.max(-lim, Math.min(lim, v)) + lim)) / (2 * lim); return [c + rr * Math.cos(a), c + rr * Math.sin(a)] }
  return (
    <figure>
      <svg viewBox="0 0 320 320" className="w-full max-w-[420px] overflow-visible" role="img" aria-label={`Radar of ${series.map((s) => s.name).join(', ')}`}>
        {[-2, -1, 0, 1, 2].map((g) => <polygon key={g} points={labels.map((_, i) => pt(i, g).join(',')).join(' ')} fill="none" stroke={g === 0 ? 'rgb(120 255 170 / .3)' : 'rgb(120 255 170 / .1)'} strokeWidth={g === 0 ? 1 : 0.8} />)}
        {labels.map((l, i) => { const [x, y] = pt(i, 2.5); const [lx, ly] = pt(i, 3.35); return (
          <g key={l}><line x1={c} y1={c} x2={x} y2={y} stroke="rgb(120 255 170 / .08)" /><text x={lx} y={ly + 3} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="11" fill="#a9bdb1">{l.replace(/_/g, ' ')}</text></g>) })}
        {series.map((s) => (
          <polygon key={s.name} points={s.v.map((v, i) => pt(i, v ?? 0).join(',')).join(' ')} fill={s.fill ? s.color : 'none'} fillOpacity={s.fill ? 0.12 : 0} stroke={s.color} strokeWidth={s.dash ? 1.2 : 2} strokeDasharray={s.dash ? '4 3' : undefined} strokeLinejoin="round" />
        ))}
      </svg>
      <figcaption className="mt-2 flex flex-wrap gap-x-4 gap-y-1 font-mono text-[14px] text-mute">
        {series.map((s) => <span key={s.name} className="flex items-center gap-1.5"><span className="inline-block h-[2px] w-4" style={{ background: s.color, opacity: s.dash ? 0.6 : 1 }} />{s.name}</span>)}
      </figcaption>
    </figure>
  )
}

const short = (v: number) => (v >= 1e6 ? `€${+(v / 1e6).toFixed(v < 1e7 ? 1 : 0)}m` : `€${Math.round(v / 1e3)}k`)
// Greedy from the right: keep the newest label, drop any that would sit closer than `gap` px to one already kept.
const spaced = (xs: number[], gap: number) => { const keep = new Set<number>(); let last = Infinity; for (let i = xs.length - 1; i >= 0; i--) if (last - xs[i] >= gap) { keep.add(i); last = xs[i] } return keep }

// Market value over time, with the value printed at each point and the years along the bottom.
export function Spark({ pts, w = 280, h = 64 }: { pts: [number, number][] | null; w?: number; h?: number }) {
  if (!pts || pts.length < 2) return <p className="text-[16px] text-mute">No value history</p>
  const top = 26, bot = 26, px = 22, H = h + top + bot
  const x0 = pts[0][0], x1 = pts[pts.length - 1][0], mx = Math.max(...pts.map((p) => p[1]))
  const X = (x: number) => px + ((x - x0) / Math.max(x1 - x0, 1e-6)) * (w - 2 * px), Y = (y: number) => top + h - (y / mx) * h
  const P = pts.map(([x, y]) => [X(x), Y(y)])
  const d = P.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join('')
  const vals = spaced(P.map((p) => p[0]), 40)
  const years = Array.from({ length: Math.floor(x1) - Math.ceil(x0) + 1 }, (_, i) => Math.ceil(x0) + i); const yKeep = spaced(years.map(X), 40)
  return (
    <svg viewBox={`0 0 ${w} ${H}`} className="w-full" style={{ maxWidth: w }} role="img" aria-label={`Market value: ${pts.map(([x, y]) => `${Math.floor(x)} ${eur(y)}`).join(', ')}`}>
      <defs><linearGradient id="sg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#3cf08f" stopOpacity=".22" /><stop offset="1" stopColor="#3cf08f" stopOpacity="0" /></linearGradient></defs>
      <line x1={px} x2={w - px} y1={top + h} y2={top + h} stroke="rgb(120 255 170 / .15)" />
      <path d={`${d}L${P[P.length - 1][0]},${top + h}L${P[0][0]},${top + h}Z`} fill="url(#sg)" /><path d={d} fill="none" stroke="#3cf08f" strokeWidth="2" strokeLinejoin="round" />
      {years.map((yr, i) => yKeep.has(i) && <text key={yr} x={X(yr)} y={H - 6} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="13" fill="#a9bdb1">{yr}</text>)}
      {P.map(([x, y], i) => { const last = i === P.length - 1; return (
        <g key={i}>
          <title>{`${Math.floor(pts[i][0])}: ${eur(pts[i][1])}`}</title>
          <circle cx={x} cy={y} r={last ? 4.5 : 3} fill={last ? '#d4ff5a' : '#3cf08f'} />
          {vals.has(i) && <text x={x} y={y - 10} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="13" fontWeight={last ? 600 : 400} fill={last ? '#d4ff5a' : '#e8f0ea'}>{short(pts[i][1])}</text>}
        </g>) })}
    </svg>
  )
}

export function Bar({ v, color = '#3cf08f', label }: { v: number; color?: string; label: string }) {
  return (
    <div className="flex items-center gap-2" title={label}>
      <div className="h-1.5 w-16 overflow-hidden rounded-full bg-chalk/10"><div className="h-full rounded-full" style={{ width: `${Math.round(v * 100)}%`, background: color }} /></div>
    </div>
  )
}
