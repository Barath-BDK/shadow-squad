import { useEffect, useState } from 'react'
import { loadClub, type ClubFile, type Index } from '@/lib/data'
import { eur, POS_NAME, seasonLabel } from '@/lib/format'
import { Pitch } from './Pitch'
import { ShadowList } from './ShadowList'
import { Compare } from './Compare'
import { Rebuild } from './Rebuild'
import { Spark } from './Charts'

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

  const live = season === 'live'; const starter = file?.squad.find((s) => s.id === sid) ?? null; const list = starter && file ? file.lists[String(starter.id)] : null
  const seasons = index ? ['live', ...Object.keys(index.backtest).sort().reverse()] : ['live']

  return (
    <section id="board" className="relative px-5 py-24 md:px-8">
      <div className="mx-auto max-w-[1320px]">
        <SectionHead n="01" kicker="The board · working system" title="Pick a club. Click a starter." />
        <ol className="-mt-4 mb-8 grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-3">
          {GUIDE.map(([t, d], i) => (
            <li key={t} className="flex gap-4 bg-pitch/80 p-4 backdrop-blur-sm">
              <span className="grid size-7 shrink-0 place-items-center rounded-full border border-signal/60 font-mono text-[12px] text-signal">{i + 1}</span>
              <span><b className="font-display text-[19px] font-bold uppercase tracking-wide text-chalk">{t}</b><span className="mt-1 block text-[13.5px] leading-snug text-chalk/75">{d}</span></span>
            </li>
          ))}
        </ol>
        <div className="z-30 -mx-5 mb-6 md:sticky md:top-14 border-y border-line bg-pitch/80 px-5 py-3 backdrop-blur-md md:mx-0 md:rounded-sm md:border md:px-4">
          <div className="flex flex-wrap items-center gap-3">
            <Select label="Season" value={season} onChange={(v) => { setSeason(v); setSid(null) }} options={seasons.map((s) => [s, s === 'live' ? 'Now (live)' : `${seasonLabel(s)} backtest`])} />
            <Select label="Club" value={slug} onChange={(v) => { setSlug(v); setSid(null) }} options={clubs.map((c) => [c.slug, `${c.club} · ${c.league}`])} wide />
            <div role="tablist" aria-label="View" className="ml-auto flex rounded-sm border border-line p-0.5 font-mono text-[12px]">
              {([['list', 'Shadow list'], ['compare', 'Compare'], ['rebuild', 'Budget rebuild']] as const).map(([k, l]) => (
                <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)} className={`rounded-[2px] px-3 py-1.5 transition-colors ${tab === k ? 'bg-signal text-pitch' : 'text-mute hover:text-chalk'}`}>{l}</button>
              ))}
            </div>
          </div>
        </div>
        {err && <p className="text-gold">Could not load this club ({err}).</p>}
        {file && starter && list && (
          <div className="grid gap-8 lg:grid-cols-[380px_1fr]">
            <aside className="lg:sticky lg:top-[132px] lg:self-start">
              <div className="mb-3 flex items-baseline justify-between">
                <h3 className="font-display text-[34px] font-bold leading-none text-chalk">{file.club}</h3>
                <span className={`rounded-sm px-2 py-0.5 font-mono text-[10.5px] ${live ? 'bg-signal text-pitch' : 'border border-mute/50 text-mute'}`}>{live ? 'LIVE' : `BACKTEST ${seasonLabel(season)}`}</span>
              </div>
              <div className="overflow-hidden rounded-sm border border-line"><Pitch squad={file.squad} sel={starter.id} onPick={(id) => { setSid(id); setCid(null) }} live={live} /></div>
              <p className="mt-2 text-[12.5px] leading-snug text-mute">{live ? 'Fuller circle = higher estimated chance he is gone by next season.' : 'Filled circles: starters who played under 450 league minutes for the club the next season.'}</p>
              <div className="mt-5 rounded-sm border border-line bg-turf/70 p-4 backdrop-blur-sm">
                <div className="font-display text-[26px] font-bold leading-tight text-chalk">{starter.name}</div>
                <div className="text-[13.5px] text-mute">{POS_NAME[starter.pos] ?? starter.pos}{starter.age != null && `, age ${Math.round(starter.age)}`}{starter.minutes != null && `, ${starter.minutes.toLocaleString()} min`}, {eur(starter.value)}</div>
                {live ? <p className="mt-3 text-[13.5px] text-chalk/85">Departure risk <b className="text-signal">{Math.round((starter.risk ?? 0) * 100)}%</b>. Contract until {starter.contract ?? 'unknown'} (context only; the risk model cannot use contracts because past contract dates are not in the data).</p>
                  : <p className="mt-3 text-[13.5px] text-chalk/85">{starter.left ? 'He left or lost his place that summer.' : 'He stayed and played the next season.'}</p>}
                <div className="mt-3"><Spark pts={starter.spark} w={330} h={48} /></div>
              </div>
            </aside>
            <div className="min-w-0">
              {tab === 'list' && <ShadowList list={list} starter={starter} live={live} onCompare={(id) => { setCid(id); setTab('compare') }} />}
              {tab === 'compare' && <Compare file={file} list={list} starter={starter} cid={cid ?? list.cands[0]?.id} setCid={setCid} />}
              {tab === 'rebuild' && <Rebuild key={`${season}-${slug}`} file={file} />}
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
    <label className="flex items-center gap-2 font-mono text-[11px] uppercase tracking-wider text-mute">
      {label}
      <select value={value} onChange={(e) => onChange(e.target.value)} className={`rounded-sm border border-line bg-turf px-2.5 py-1.5 font-sans text-[14px] normal-case tracking-normal text-chalk outline-none focus:border-signal ${wide ? 'min-w-[260px]' : ''}`}>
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
          <div className="mb-3 flex items-center gap-3 font-mono text-[12px] text-signal"><span>{n}</span><span className="h-px w-10 bg-signal/50" /><span className="uppercase tracking-[0.14em]">{kicker}</span></div>
          <h2 className="font-display text-[clamp(44px,6.5vw,92px)] font-black uppercase leading-[0.88] text-chalk">{title}</h2>
        </div>
        {sub && <p className="max-w-[54ch] text-[16px] leading-relaxed text-mute md:justify-self-end">{sub}</p>}
      </div>
      {takeaway && (
        <p className="mt-8 grid gap-1 border-l-2 border-signal bg-turf/75 px-5 py-4 backdrop-blur-sm md:grid-cols-[120px_1fr] md:gap-6">
          <span className="font-mono text-[11.5px] uppercase tracking-[0.14em] text-signal">In one line</span>
          <span className="text-[16.5px] leading-relaxed text-chalk">{takeaway}</span>
        </p>
      )}
    </div>
  )
}

// Three steps that tell a first-time visitor how to use the board.
const GUIDE = [
  ['Season', 'Now is the live board (data to July 2026). A past season replays that summer with models that never saw it, and shows who the club really signed.'],
  ['Starter', 'Pick a club, then click a player on the pitch. In live mode a fuller circle means he is more likely to leave.'],
  ['Read', 'Shadow list: ranked replacements and why. Compare: a candidate against the starter. Budget rebuild: a genetic algorithm picks a squad under a budget.'],
]
