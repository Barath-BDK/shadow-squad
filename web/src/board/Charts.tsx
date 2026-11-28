// Small SVG charts: radar (profiles in position SD units) and a market-value sparkline.
export type Series = { name: string; v: (number | null)[]; color: string; dash?: boolean; fill?: boolean }

export function Radar({ labels, series }: { labels: string[]; series: Series[] }) {
  const N = labels.length, R = 118, c = 160, lim = 2.5
  const pt = (i: number, v: number) => { const a = -Math.PI / 2 + (2 * Math.PI * i) / N; const rr = (R * (Math.max(-lim, Math.min(lim, v)) + lim)) / (2 * lim); return [c + rr * Math.cos(a), c + rr * Math.sin(a)] }
  return (
    <figure>
      <svg viewBox="0 0 320 320" className="w-full max-w-[420px]" role="img" aria-label={`Radar of ${series.map((s) => s.name).join(', ')}`}>
        {[-2, -1, 0, 1, 2].map((g) => <polygon key={g} points={labels.map((_, i) => pt(i, g).join(',')).join(' ')} fill="none" stroke={g === 0 ? 'rgb(120 255 170 / .3)' : 'rgb(120 255 170 / .1)'} strokeWidth={g === 0 ? 1 : 0.8} />)}
        {labels.map((l, i) => { const [x, y] = pt(i, 2.5); const [lx, ly] = pt(i, 3.35); return (
          <g key={l}><line x1={c} y1={c} x2={x} y2={y} stroke="rgb(120 255 170 / .08)" /><text x={lx} y={ly + 3} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="8.5" fill="#85a091">{l.replace(/_/g, ' ')}</text></g>) })}
        {series.map((s) => (
          <polygon key={s.name} points={s.v.map((v, i) => pt(i, v ?? 0).join(',')).join(' ')} fill={s.fill ? s.color : 'none'} fillOpacity={s.fill ? 0.12 : 0} stroke={s.color} strokeWidth={s.dash ? 1.2 : 2} strokeDasharray={s.dash ? '4 3' : undefined} strokeLinejoin="round" />
        ))}
      </svg>
      <figcaption className="mt-2 flex flex-wrap gap-x-4 gap-y-1 font-mono text-[11px] text-mute">
        {series.map((s) => <span key={s.name} className="flex items-center gap-1.5"><span className="inline-block h-[2px] w-4" style={{ background: s.color, opacity: s.dash ? 0.6 : 1 }} />{s.name}</span>)}
      </figcaption>
    </figure>
  )
}

export function Spark({ pts, w = 280, h = 64 }: { pts: [number, number][] | null; w?: number; h?: number }) {
  if (!pts || pts.length < 3) return <p className="font-mono text-[11px] text-mute">No value history.</p>
  const x0 = pts[0][0], x1 = pts[pts.length - 1][0], mx = Math.max(...pts.map((p) => p[1]))
  const P = pts.map(([x, y]) => [4 + ((x - x0) / Math.max(x1 - x0, 1e-6)) * (w - 8), h - 6 - (y / mx) * (h - 14)])
  const d = P.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join('')
  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="w-full" style={{ maxWidth: w }} role="img" aria-label={`Market value from ${Math.floor(x0)} to ${Math.floor(x1)}`}>
      <defs><linearGradient id="sg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#3cf08f" stopOpacity=".28" /><stop offset="1" stopColor="#3cf08f" stopOpacity="0" /></linearGradient></defs>
      <path d={`${d}L${P[P.length - 1][0]},${h}L${P[0][0]},${h}Z`} fill="url(#sg)" /><path d={d} fill="none" stroke="#3cf08f" strokeWidth="1.8" />
      <circle cx={P[P.length - 1][0]} cy={P[P.length - 1][1]} r="3" fill="#d4ff5a" />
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
