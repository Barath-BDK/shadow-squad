import { useEffect, useRef, useState } from 'react'
import { loadClub, type ClubFile, type Index } from '@/lib/data'
import { eur, posText, seasonLabel, surname } from '@/lib/format'
import { Pitch } from './Pitch'
import { ShadowList } from './ShadowList'
import { Compare } from './Compare'
import { Rebuild } from './Rebuild'
import { Spark } from './Charts'
import { SlideMark, useSlide } from '@/components/Slide'
import { Uses } from './Uses'
import { scrollToId } from '@/lib/motion'


type Tab = 'list' | 'compare' | 'rebuild'
const qs = () => new URLSearchParams(location.search)

export function Board({ index }: { index: Index | null }) {
  const [season, setSeason] = useState(() => qs().get('season') ?? 'live')
  const clubs = !index ? [] : season === 'live' ? index.live : index.backtest[season] ?? []
  const [slug, setSlug] = useState(() => qs().get('club') ?? 'ac-milan')
  const [file, setFile] = useState<ClubFile | null>(null); const [err, setErr] = useState<string | null>(null)
  const [sid, setSid] = useState<number | null>(() => Number(qs().get('starter')) || null)
  const [cid, setCid] = useState<number | null>(null)
  const [tab, setTab] = useState<Tab>(() => (['list', 'compare', 'rebuild'].includes(qs().get('view') ?? '') ? (qs().get('view') as Tab) : 'list'))

  useEffect(() => { if (clubs.length && !clubs.some((c) => c.slug === slug)) setSlug(clubs[0].slug) }, [season, index]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!clubs.some((c) => c.slug === slug)) return
    let off = false; setErr(null)
    loadClub(season, slug).then((f) => {
      if (off) return
      setFile(f); const best = [...f.squad].sort((a, b) => (b.risk ?? 0) - (a.risk ?? 0))[0]
      setSid((s) => (s && f.squad.some((x) => x.id === s) ? s : best.id)); setCid(null)
    }).catch((e) => !off && setErr(String(e)))
    return () => { off = true }
  }, [season, slug, index]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { // shareable state in the URL, like the Streamlit version
    const p = new URLSearchParams({ season, club: slug, view: tab, ...(sid ? { starter: String(sid) } : {}) }); history.replaceState(null, '', `?${p}${location.hash}`)
  }, [season, slug, tab, sid])

  const [tabRow, tabPos] = useSlide<HTMLDivElement>(tab)
  const strip = useRef<HTMLDivElement>(null)
  useEffect(() => { // keep the chosen player's chip in view in the phone strip
    const row = strip.current, el = row?.querySelector<HTMLElement>('[aria-pressed=true]'); if (!row || !el) return
    row.scrollTo({ left: el.offsetLeft - (row.clientWidth - el.offsetWidth) / 2, behavior: 'smooth' })
  }, [sid, tab])
  // On a phone the list sits under the pitch: after a tap on the pitch, glide down to the player and his list.
  const pick = (id: number, fromPitch = true) => { setSid(id); setCid(null); if (fromPitch && innerWidth < 1024) setTimeout(() => scrollToId('picked', innerWidth < 768 ? -108 : -140), 60) }
  const live = season === 'live'; const starter = file?.squad.find((s) => s.id === sid) ?? null; const list = starter && file ? file.lists[String(starter.id)] : null
  const seasons = index ? ['live', ...Object.keys(index.backtest).sort().reverse()] : ['live']

  return (
    <section id="board" className="relative px-5 pb-24 md:px-8">
      <div className="mx-auto max-w-[1320px]">
        <div className="z-30 -mx-5 mb-6 md:sticky md:top-14 border-y border-line bg-pitch/80 px-5 py-3 backdrop-blur-md md:mx-0 md:rounded-sm md:border md:px-4">
          <div className="flex flex-wrap items-center gap-3">
            <Select label="Season" value={season} onChange={(v) => { setSeason(v); setSid(null) }} options={seasons.map((s) => [s, s === 'live' ? 'Now (live)' : `${seasonLabel(s)} backtest`])} />
            <Select label="Club" value={slug} onChange={(v) => { setSlug(v); setSid(null) }} options={clubs.map((c) => [c.slug, `${c.club} · ${c.league}`])} wide />
            <div ref={tabRow} role="tablist" aria-label="View" className="relative flex w-full rounded-sm border border-line p-0.5 font-mono text-[15px] md:ml-auto md:w-auto">
              <SlideMark pos={tabPos} className="inset-y-0.5 rounded-[2px] bg-signal" />
              {([['list', 'Shadow list'], ['compare', 'Compare'], ['rebuild', 'Budget rebuild']] as const).map(([k, l]) => (
                <button key={k} data-k={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)} className={`relative flex-1 whitespace-nowrap rounded-[2px] px-2 py-2 transition-colors duration-300 md:flex-none md:px-3 md:py-1.5 ${tab === k ? 'text-pitch' : 'text-mute hover:text-chalk'}`}>{l}</button>
              ))}
            </div>
          </div>
        </div>
        {err && <p className="text-gold">Could not load this club ({err}).</p>}
        {file && starter && list && (
          <div className="grid gap-8 lg:grid-cols-[380px_1fr]">
            <aside className="xl:sticky xl:top-[132px] xl:self-start">
              <div className="mb-3 flex items-baseline justify-between">
                <h3 className="font-display text-[40px] font-bold leading-none text-chalk">{file.club}</h3>
                <span className={`rounded-sm px-2 py-0.5 font-mono text-[14px] ${live ? 'bg-signal text-pitch' : 'border border-mute/50 text-mute'}`}>{live ? 'LIVE' : `BACKTEST ${seasonLabel(season)}`}</span>
              </div>
              <div className="overflow-hidden rounded-sm border border-line"><Pitch file={file} sel={starter.id} onPick={pick} live={live} /></div>
              <p className="mt-2 text-[15px] leading-snug text-mute">{live ? 'Brighter circle = more likely to leave' : 'Filled circle = left that summer'}</p>
              <div id="picked" className="mt-5 rounded-sm border border-line bg-turf/70 p-4 backdrop-blur-sm">
                <div className="text-[15px] text-signal">Selected player</div><div className="font-display text-[32px] font-bold leading-tight text-chalk">{starter.name}</div>
                <div className="text-[16px] text-mute">{posText(starter)}{starter.age != null && ` · ${Math.round(starter.age)}`} · {eur(starter.value)}</div>
                {live ? <div className="mt-3 flex items-baseline gap-2"><span className="font-display text-[44px] font-bold leading-none text-signal">{Math.round((starter.risk ?? 0) * 100)}%</span><span className="text-[17px] text-chalk/85">chance he leaves</span></div>
                  : <p className="mt-3 font-display text-[26px] font-bold leading-none text-chalk">{starter.left ? 'Left that summer' : 'Stayed'}</p>}
                {live && <Uses className="mt-3" items={starter.pos === 'GK' ? ['Keeper risk model'] : ['Hazard model', 'Spark Parquet lake']} />}
                <div className="mt-4 text-[16px] font-semibold text-chalk">Market value history</div><div className="mt-1"><Spark pts={starter.spark} w={330} h={56} /></div>
              </div>
            </aside>
            <div className="min-w-0">
              {tab !== 'rebuild' && (
                <div ref={strip} className="sticky top-[100px] z-20 -mx-5 mb-4 flex gap-2 overflow-x-auto border-y border-line bg-pitch/90 px-5 py-2 backdrop-blur-md [scrollbar-width:none] md:top-[132px] lg:hidden [&::-webkit-scrollbar]:hidden" aria-label="Switch player">
                  {file.squad.map((s) => (
                    <button key={s.id} onClick={() => pick(s.id, false)} aria-pressed={s.id === starter.id}
                      className={`shrink-0 rounded-full border px-3 py-1.5 text-[15px] transition-colors duration-300 ${s.id === starter.id ? 'border-signal bg-signal text-pitch' : 'border-line text-chalk/80'}`}>
                      {surname(s.name)}{live && <span className="ml-1.5 font-mono text-[14px] opacity-70">{Math.round((s.risk ?? 0) * 100)}%</span>}
                    </button>
                  ))}
                </div>
              )}
              <div key={tab} className="fade-rise">
              {tab === 'list' && <ShadowList list={list} starter={starter} live={live} onCompare={(id) => { setCid(id); setTab('compare') }} />}
              {tab === 'compare' && <Compare file={file} list={list} starter={starter} cid={cid ?? list.cands[0]?.id} setCid={setCid} />}
              {tab === 'rebuild' && <Rebuild key={`${season}-${slug}`} file={file} />}
              </div>
            </div>
          </div>
        )}
        {!file && !err && <div className="h-[520px] animate-pulse rounded-sm border border-line bg-turf/40" />}
      </div>
    </section>
  )
}

function Select({ label, value, onChange, options, wide }: { label: string; value: string; onChange: (v: string) => void; options: string[][]; wide?: boolean }) {
  return (
    <label className="flex w-full items-center gap-2 font-mono text-[14px] text-mute md:w-auto"><span className="w-14 shrink-0 md:w-auto">{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)} className={`rounded-sm border border-line bg-turf px-2.5 py-1.5 font-sans text-[16px] normal-case tracking-normal text-chalk outline-none focus:border-signal min-w-0 flex-1 md:flex-none ${wide ? 'md:min-w-[260px]' : ''}`}>
        {options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select>
    </label>
  )
}

export function SectionHead({ n, kicker, title, sub, takeaway }: { n: string; kicker: string; title: string; sub?: string; takeaway?: React.ReactNode }) {
  return (
    <div className="mb-10">
      <div className="grid gap-4 md:grid-cols-[1fr_1fr] md:items-end">
        <div>
          <div className="mb-3 flex items-center gap-3 font-mono text-[15px] text-signal"><span>{n}</span><span className="h-px w-10 bg-signal/50" /><span className="">{kicker}</span></div>
          <h2 className="font-display text-[clamp(44px,6.5vw,92px)] font-black uppercase leading-[0.88] text-chalk">{title}</h2>
        </div>
        {sub && <p className="max-w-[54ch] text-[17px] leading-relaxed text-mute md:justify-self-end">{sub}</p>}
      </div>
      {takeaway && (
        <p className="mt-8 grid gap-1 border-l-2 border-signal bg-turf/75 px-5 py-4 backdrop-blur-sm md:grid-cols-[120px_1fr] md:gap-6">
          <span className="font-mono text-[14px] text-signal">In one line</span>
          <span className="text-[17px] leading-relaxed text-chalk">{takeaway}</span>
        </p>
      )}
    </div>
  )
}
