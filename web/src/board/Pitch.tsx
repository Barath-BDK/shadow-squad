import type { ClubFile, Starter } from '@/lib/data'
import { surname } from '@/lib/format'

// The line-up comes from tools/export_web.py (src/formation.py): each starter's spot on a 4-3-3, 4-2-3-1 or 4-4-2,
// the club's own goalkeeper, and any slot no regular fits. x 0..1 left to right, y 0..1 from the goal we attack.
const X = (x: number) => 14 + x * 332
const Y = (y: number) => 14 + y * 364

export function Pitch({ file, sel, onPick, live }: { file: ClubFile; sel: number; onPick: (id: number) => void; live: boolean }) {
  const on = file.squad.filter((s) => s.xy)
  const bench = file.squad.filter((s) => !s.xy)
  const label = (s: Starter) => `${s.name}, ${s.role ?? s.pos}${live ? `, departure risk ${Math.round((s.risk ?? 0) * 100)}%` : s.left ? ', left that summer' : ', stayed'}`
  const ln = { stroke: 'rgb(120 255 170 / .22)', strokeWidth: 1.2, fill: 'none' }
  return (
    <div>
      <svg viewBox="0 0 360 392" className="w-full" role="group" aria-label={`Squad in a ${file.formation ?? ''} on the pitch. Fuller circles mean higher departure risk.`}>
        <defs>
          <pattern id="mow" width="360" height="56" patternUnits="userSpaceOnUse"><rect width="360" height="28" fill="#07150e" /><rect y="28" width="360" height="28" fill="#081a11" /></pattern>
          <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <rect x="0" y="0" width="360" height="392" rx="6" fill="url(#mow)" />
        <rect x="14" y="14" width="332" height="364" {...ln} /><line x1="14" y1="196" x2="346" y2="196" {...ln} /><circle cx="180" cy="196" r="36" {...ln} />
        <rect x="96" y="14" width="168" height="56" {...ln} /><rect x="96" y="322" width="168" height="56" {...ln} /><rect x="144" y="14" width="72" height="20" {...ln} /><rect x="144" y="358" width="72" height="20" {...ln} />
        {file.formation && <text x="24" y="40" fontFamily="JetBrains Mono" fontSize="14" fill="#8fa898">{file.formation}</text>}

        {file.open?.map(([role, x, y], i) => (
          <g key={`open-${i}`} aria-label={`${role}: no regular in the data`}>
            <title>No regular {role} among the starters in the data</title>
            <circle cx={X(x)} cy={Y(y)} r={14} fill="none" stroke="#8fa898" strokeDasharray="3 3" strokeWidth="1.2" />
            <text x={X(x)} y={Y(y) + 4.5} textAnchor="middle" fontFamily="JetBrains Mono" fontSize="12.5" fill="#8fa898">{role}</text>
          </g>
        ))}

        {file.gk && (
          <g aria-label={`Goalkeeper ${file.gk.name}`}>
            <title>{file.gk.name}, goalkeeper (keepers are outside the scouting engine)</title>
            <circle cx={X(0.5)} cy={Y(0.92)} r={14} fill="#e8f0ea" fillOpacity=".12" stroke="#e8f0ea" strokeOpacity=".7" strokeWidth="1.2" />
            <text x={X(0.5)} y={Y(0.92) + 4.5} textAnchor="middle" fontFamily="JetBrains Mono" fontWeight="500" fontSize="12.5" fill="#e8f0ea">GK</text>
            <text x={X(0.5) + 22} y={Y(0.92) + 5} fontFamily="Barlow" fontSize="13" fill="#c9d6cd">{surname(file.gk.name)}</text>
          </g>
        )}

        {on.map((s) => {
          const k = Math.max(0, Math.min(1, s.risk ?? 0)); const me = s.id === sel; const x = X(s.xy![0]); const y = Y(s.xy![1])
          return (
            <g key={s.id} role="button" tabIndex={0} aria-pressed={me} aria-label={label(s)}
              onClick={() => onPick(s.id)} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onPick(s.id))} className="cursor-pointer outline-none [&:focus-visible_circle.ring]:stroke-lime">
              <title>{s.name}</title>
              <circle cx={x} cy={y + 8} r={26} fill="transparent" />
              {me && <circle cx={x} cy={y} r={22} fill="none" stroke="#3cf08f" strokeOpacity=".35" strokeWidth="1"><animate attributeName="r" values="18;26;18" dur="2.4s" repeatCount="indefinite" /><animate attributeName="stroke-opacity" values=".5;0;.5" dur="2.4s" repeatCount="indefinite" /></circle>}
              <circle className="ring" cx={x} cy={y} r={me ? 17 : 14} fill="#3cf08f" fillOpacity={0.1 + 0.85 * k} stroke={me ? '#d4ff5a' : '#3cf08f'} strokeWidth={me ? 2.2 : 1.2} filter={me ? 'url(#glow)' : undefined} />
              <text x={x} y={y + 4.5} textAnchor="middle" fontFamily="JetBrains Mono" fontWeight="500" fontSize="12.5" fill={k > 0.5 ? '#03130a' : '#e8f0ea'}>{s.role ?? s.pos}</text>
              <text x={x} y={y + 31} textAnchor="middle" fontFamily="Barlow" fontSize="12.5" fill={me ? '#d4ff5a' : '#c9d6cd'}>{surname(s.name)}</text>
            </g>
          )
        })}
      </svg>

      {bench.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 border-t border-line bg-turf/60 px-3 py-2.5">
          <span className="mr-1 font-mono text-[14px] text-mute">Bench</span>
          {bench.map((s) => {
            const me = s.id === sel
            return (
              <button key={s.id} onClick={() => onPick(s.id)} aria-pressed={me} aria-label={label(s)}
                className={`rounded-full border px-3 py-1 text-[15px] transition-colors duration-300 ${me ? 'border-lime bg-signal/20 text-chalk' : 'border-line text-chalk/80 hover:text-chalk'}`}>
                {surname(s.name)} <span className="font-mono text-[14px] opacity-70">{s.pos}</span>
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}
