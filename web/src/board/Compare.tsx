import type { ClubFile, List, Starter } from '@/lib/data'
import { eur, LEAGUE_COLOR } from '@/lib/format'
import { Radar, Spark } from './Charts'
import { Uses } from './Uses'

export function Compare({ file, list, starter, cid, setCid }: { file: ClubFile; list: List; starter: Starter; cid: number; setCid: (id: number) => void }) {
  const c = list.cands.find((x) => x.id === cid) ?? list.cands[0]
  if (!c) return null
  const series = [
    { name: `${starter.name} (starter)`, v: list.z, color: '#e8f0ea', fill: true },
    ...(c.zt ? [{ name: `${c.name}, raw`, v: c.z, color: '#85a091', dash: true }, { name: `${c.name}, translated into ${file.club}`, v: c.zt, color: '#3cf08f' }] : [{ name: c.name, v: c.z, color: '#3cf08f' }]),
  ]
  return (
    <div className="grid gap-8 xl:grid-cols-[1fr_1.05fr]">
      <div>
        <label className="mb-3 block font-display text-[26px] font-bold leading-none text-chalk" htmlFor="cand">Candidate</label>
        <select id="cand" value={c.id} onChange={(e) => setCid(Number(e.target.value))} className="mb-5 w-full rounded-sm border border-line bg-turf px-3 py-2 text-[16px] text-chalk outline-none focus:border-signal">
          {list.cands.map((x) => <option key={x.id} value={x.id}>{x.rank}. {x.name} ({x.club})</option>)}
        </select>
        {list.z.length > 0 ? <>
          <Radar labels={file.zlabels} series={series} />
          <p className="mt-3 text-[16px] text-mute">Further out = better</p>
          <Uses className="mt-3" items={['Position z-scores', 'Style translation', 'Spark archetypes']} />
        </> : <p className="text-[17px] leading-relaxed text-mute">Our statistics cover outfield play only, so keepers are compared on price, minutes and value history.</p>}
      </div>
      <div>
        <div className="font-display text-[44px] font-bold leading-none text-chalk">{c.name}</div>
        <div className="mt-2 flex items-center gap-2 text-[16px] text-mute"><span className="inline-block size-2 rounded-full" style={{ background: LEAGUE_COLOR[c.league] ?? '#85a091' }} />{c.club}{c.age != null && ` · age ${Math.round(c.age)}`} · rank <b className="text-signal">#{c.rank}</b></div>
        <p className="mt-5 max-w-[60ch] text-[17px] leading-relaxed text-chalk/90">{c.why}</p>
        <dl className="mt-6 grid grid-cols-3 border-y border-line">
          {[[eur(c.value), 'his market value'], [eur(starter.value), "the starter's"], [c.minutes != null ? c.minutes.toLocaleString() : '-', 'league minutes']].map(([v, l]) => (
            <div key={l} className="py-4 pr-3"><dd className="font-display text-[30px] font-bold leading-none text-chalk">{v}</dd><dt className="mt-1 text-[15px] text-mute">{l}</dt></div>
          ))}
        </dl>
        <div className="mt-6"><div className="mb-1 font-display text-[26px] font-bold leading-none text-chalk">Market value history</div><Spark pts={c.spark} w={420} h={80} /></div>
      </div>
    </div>
  )
}
