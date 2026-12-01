import type { Starter } from '@/lib/data'
import { initials, surname } from '@/lib/format'

const ROW: Record<string, number> = { ST: 62, W: 120, AM: 160, CM: 212, DM: 252, FB: 290, CB: 344 }

export function Pitch({ squad, sel, onPick, live }: { squad: Starter[]; sel: number; onPick: (id: number) => void; live: boolean }) {
  const groups: Record<string, Starter[]> = {}
  squad.forEach((s) => (groups[s.pos] ??= []).push(s))
  const dots: { s: Starter; x: number; y: number }[] = []
  Object.entries(groups).forEach(([p, g]) => {
    const n = g.length
    const xs = p === 'W' || p === 'FB' ? [70, 290, ...Array.from({ length: Math.max(n - 2, 0) }, (_, i) => 140 + (80 * i) / Math.max(n - 3, 1))].slice(0, n)
      : Array.from({ length: n }, (_, i) => { const gap = Math.min(n <= 2 ? 96 : 72, 300 / Math.max(n - 1, 1)); return 180 - (gap * (n - 1)) / 2 + gap * i })
    g.forEach((s, i) => dots.push({ s, x: xs[i], y: ROW[p] ?? 200 }))
  })
  const ln = { stroke: 'rgb(120 255 170 / .22)', strokeWidth: 1.2, fill: 'none' }
  return (
    <svg viewBox="0 0 360 392" className="w-full" role="group" aria-label="Squad on the pitch. Fuller circles mean higher departure risk.">
      <defs>
        <pattern id="mow" width="360" height="56" patternUnits="userSpaceOnUse"><rect width="360" height="28" fill="#07150e" /><rect y="28" width="360" height="28" fill="#081a11" /></pattern>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
      </defs>
      <rect x="0" y="0" width="360" height="392" rx="6" fill="url(#mow)" />
      <rect x="14" y="14" width="332" height="364" {...ln} /><line x1="14" y1="196" x2="346" y2="196" {...ln} /><circle cx="180" cy="196" r="36" {...ln} />
      <rect x="96" y="14" width="168" height="56" {...ln} /><rect x="96" y="322" width="168" height="56" {...ln} /><rect x="144" y="14" width="72" height="20" {...ln} /><rect x="144" y="358" width="72" height="20" {...ln} />
      {dots.map(({ s, x, y }) => {
        const k = Math.max(0, Math.min(1, s.risk ?? 0)); const on = s.id === sel
        return (
          <g key={s.id} role="button" tabIndex={0} aria-pressed={on} aria-label={`${s.name}, ${s.pos}${live ? `, departure risk ${Math.round(k * 100)}%` : s.left ? ', left that summer' : ', stayed'}`}
            onClick={() => onPick(s.id)} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onPick(s.id))} className="cursor-pointer outline-none [&:focus-visible_circle.ring]:stroke-lime">
            <title>{s.name}</title>
            <circle cx={x} cy={y + 8} r={26} fill="transparent" />
            {on && <circle cx={x} cy={y} r={22} fill="none" stroke="#3cf08f" strokeOpacity=".35" strokeWidth="1"><animate attributeName="r" values="18;26;18" dur="2.4s" repeatCount="indefinite" /><animate attributeName="stroke-opacity" values=".5;0;.5" dur="2.4s" repeatCount="indefinite" /></circle>}
            <circle className="ring" cx={x} cy={y} r={on ? 17 : 14} fill="#3cf08f" fillOpacity={0.1 + 0.85 * k} stroke={on ? '#d4ff5a' : '#3cf08f'} strokeWidth={on ? 2.2 : 1.2} filter={on ? 'url(#glow)' : undefined} />
            <text x={x} y={y + 4} textAnchor="middle" fontFamily="JetBrains Mono" fontWeight="500" fontSize="12.5" fill={k > 0.5 ? '#03130a' : '#e8f0ea'}>{initials(s.name)}</text>
            <text x={x} y={y + 31} textAnchor="middle" fontFamily="Barlow" fontSize="12.5" fill={on ? '#d4ff5a' : '#c9d6cd'}>{surname(s.name)}</text>
          </g>
        )
      })}
    </svg>
  )
}
