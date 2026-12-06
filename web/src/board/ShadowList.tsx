import { useState } from 'react'
import { BorderBeam } from '@/components/ui/border-beam'
import type { Cand, List, Starter } from '@/lib/data'
import { eur, initials, LEAGUE_COLOR } from '@/lib/format'
import { useReveal } from '@/lib/motion'
import { SlideMark, useSlide } from '@/components/Slide'
import { Uses } from './Uses'

type Sort = 'fit' | 'value' | 'cheap'

export function ShadowList({ list, starter, live, onCompare }: { list: List; starter: Starter; live: boolean; onCompare: (id: number) => void }) {
  const [sort, setSort] = useState<Sort>('fit')
  const rows = [...list.cands].sort((a, b) => (sort === 'fit' ? a.rank - b.rank : sort === 'value' ? (b.value ?? 0) - (a.value ?? 0) : (a.value ?? 9e9) - (b.value ?? 9e9))).slice(0, 10)
  const ref = useReveal<HTMLOListElement>([starter.id, sort, list])
  const [sortRow, sortPos] = useSlide<HTMLDivElement>(sort)
  return (
    <div>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div className="max-w-[60ch]">
          <h3 className="font-display text-[34px] font-bold leading-none text-chalk">Who could replace <span className="text-signal">{starter.name}</span></h3>
          <Uses className="mt-3" items={starter.pos === 'GK' ? ['Keeper model (logistic regression)', 'Walk-forward training'] : ['Spark Parquet lake', 'LSH candidates', 'PageRank', 'ALS taste', 'Frequent itemsets', 'LambdaMART']} />
        </div>
        <div ref={sortRow} role="radiogroup" aria-label="Sort the list" className="relative flex rounded-sm border border-line p-0.5 font-mono text-[14px]">
          <SlideMark pos={sortPos} className="inset-y-0.5 rounded-[2px] bg-signal" />
          {([['fit', 'Fit'], ['value', 'Value'], ['cheap', 'Cheapest']] as const).map(([k, l]) => (
            <button key={k} data-k={k} role="radio" aria-checked={sort === k} onClick={() => setSort(k)} className={`relative rounded-[2px] px-2.5 py-1 transition-colors duration-300 ${sort === k ? 'text-pitch' : 'text-mute hover:text-chalk'}`}>{l}</button>
          ))}
        </div>
      </div>
      {!live && list.real.length > 0 && <RealBox list={list} />}
      <ol ref={ref} className="space-y-2.5">
        {rows.map((c) => <Card key={c.id} c={c} onCompare={onCompare} />)}
      </ol>
    </div>
  )
}

function RealBox({ list }: { list: List }) {
  return (
    <div className="mb-4 space-y-1 rounded-sm border border-gold/30 bg-gold/[.06] px-4 py-3 text-[17px] text-chalk">
      {list.real.map((r) => (
        <p key={r.id}><span className="text-gold">Real signing:</span> <b>{r.name}</b>{r.fee ? ` (${eur(r.fee)})` : ''} ·{' '}
          {r.in_pool ? (r.rank ? <>the engine had him <b className="text-gold">#{r.rank}</b></> : 'in the pool, not in the list') : 'outside the candidate pool'}
        </p>
      ))}
    </div>
  )
}

function Card({ c, onCompare }: { c: Cand; onCompare: (id: number) => void }) {
  const first = c.rank === 1
  return (
    <li className="reveal group relative overflow-hidden rounded-sm border border-line bg-turf/80 backdrop-blur-sm transition-colors hover:border-signal/40">
      {first && <BorderBeam size={120} duration={7} colorFrom="#3cf08f" colorTo="#d4ff5a" borderWidth={1.5} />}
      <button onClick={() => onCompare(c.id)} className="grid w-full grid-cols-[56px_1fr_auto] gap-x-4 gap-y-1 px-4 py-3.5 text-left" aria-label={`Rank ${c.rank}, ${c.name}. Compare with the starter.`}>
        <div className="row-span-2">
          <div className={`font-display text-[38px] font-bold leading-none ${first ? 'text-lime' : c.signed ? 'text-gold' : 'text-signal'}`}>{c.rank}</div>
        </div>
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <span className="grid size-6 shrink-0 place-items-center rounded-full bg-signal/15 font-mono text-[14px] text-signal">{initials(c.name)}</span>
            <span className="truncate font-display text-[23px] font-bold leading-tight text-chalk">{c.name}</span>
            {c.signed && <span className="rounded-sm bg-gold px-1.5 py-0.5 font-mono text-[14px] font-medium text-pitch">SIGNED</span>}
          </div>
          <div className="mt-0.5 flex items-center gap-1.5 text-[16px] text-mute">
            <span className="inline-block size-2 rounded-full" style={{ background: LEAGUE_COLOR[c.league] ?? '#85a091' }} />{c.club} · {c.league} · {c.age != null ? `age ${Math.round(c.age)}` : ''}
          </div>
        </div>
        <div className="text-right">
          <div className="font-display text-[22px] font-bold leading-none text-chalk">{eur(c.value)}</div>
          <div className="mt-1 font-mono text-[14px] text-mute">market value</div>
        </div>
        <p className="col-span-2 col-start-2 mt-1.5 text-[16px] leading-relaxed text-chalk/85">{c.why}</p>
      </button>
    </li>
  )
}
