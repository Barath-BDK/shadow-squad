import type { ClubFile, List, Starter } from '@/lib/data'
import { eur, LEAGUE_COLOR } from '@/lib/format'
import { Radar, Spark } from './Charts'

export function Compare({ file, list, starter, cid, setCid }: { file: ClubFile; list: List; starter: Starter; cid: number; setCid: (id: number) => void }) {
  const c = list.cands.find((x) => x.id === cid) ?? list.cands[0]
  if (!c) return null
  const series = [
    { name: `${starter.name} (starter)`, v: list.z, color: '#e8f0ea', fill: true },
    ...(c.zt ? [{ name: `${c.name}, raw`, v: c.z, color: '#85a091', dash: true }, { name: `${c.name}, translated into ${file.club}`, v: c.zt, color: '#3cf08f' }] : [{ name: c.name, v: c.z, color: '#3cf08f' }]),
  ]
  return (
    <div className="grid gap-8 lg:grid-cols-[1fr_1.05fr]">
      <div>
        <label className="mb-3 block font-mono text-[11px] uppercase tracking-wider text-mute" htmlFor="cand">Candidate</label>
        <select id="cand" value={c.id} onChange={(e) => setCid(Number(e.target.value))} className="mb-5 w-full rounded-sm border border-line bg-turf px-3 py-2 text-[15px] text-chalk outline-none focus:border-signal">
          {list.cands.map((x) => <option key={x.id} value={x.id}>{x.rank}. {x.name} ({x.club})</option>)}
        </select>
        <Radar labels={file.zlabels} series={series} />
        <p className="mt-3 max-w-[52ch] text-[13px] leading-relaxed text-mute">Per-90 numbers in standard deviations for the position; further out is more. {c.zt ? 'Translated = his numbers rescaled to the buying club\'s style and league, the engine\'s core idea.' : 'Live profiles use Understat numbers, the only source that covers 2025-26.'}</p>
      </div>
      <div>
        <div className="font-display text-[44px] font-bold leading-none text-chalk">{c.name}</div>
        <div className="mt-2 flex items-center gap-2 text-[14.5px] text-mute"><span className="inline-block size-2 rounded-full" style={{ background: LEAGUE_COLOR[c.league] ?? '#85a091' }} />{c.club}, {c.league}{c.age != null && `, age ${Math.round(c.age)}`}. Rank <b className="text-signal">{c.rank}</b> ({c.lo} to {c.hi})</div>
        <p className="mt-5 max-w-[60ch] text-[16px] leading-relaxed text-chalk/90">{c.why}</p>
        {c.patterns && <p className="mt-2 text-[13.5px] text-mute">{c.patterns}</p>}
        <dl className="mt-6 grid grid-cols-3 border-y border-line">
          {[[eur(c.value), 'his market value'], [eur(starter.value), "the starter's"], [c.minutes != null ? c.minutes.toLocaleString() : '-', 'league minutes']].map(([v, l]) => (
            <div key={l} className="py-4 pr-3"><dd className="font-display text-[30px] font-bold leading-none text-chalk">{v}</dd><dt className="mt-1 text-[12.5px] text-mute">{l}</dt></div>
          ))}
        </dl>
        <div className="mt-6"><div className="mb-2 font-mono text-[11px] uppercase tracking-wider text-mute">Market value history</div><Spark pts={c.spark} w={420} h={80} /></div>
        {c.contract && <p className="mt-3 font-mono text-[11.5px] text-mute">Contract until {c.contract}</p>}
      </div>
    </div>
  )
}
