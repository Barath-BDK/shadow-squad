import { useEffect, useRef } from 'react'
import { animate, stagger } from 'animejs'
import { NumberTicker } from '@/components/ui/number-ticker'
import { Ball } from '@/components/Ball'
import { PAGES, useGo, type Page } from '@/lib/nav'
import { scrollToId } from '@/lib/motion'
import type { Index, Metrics } from '@/lib/data'

const LINES = [['WHO', 'LEAVES.'], ['WHO', 'REPLACES', 'THEM.']]
export const TEAM = ['Chris Jason', 'Nishaanth Bhaskhar', 'Barath Dharshan', 'Sooraj Swaminathan']

// Links keep real hrefs (open in a new tab works); a plain click goes through the kick-off transition instead.
export function TabLink({ to, className, children, ...rest }: { to: Page; className?: string; children: React.ReactNode } & React.AnchorHTMLAttributes<HTMLAnchorElement>) {
  const go = useGo()
  const click = (e: React.MouseEvent) => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); go(to) }
  return <a href={to === 'home' ? '/' : `/${to}`} onClick={click} className={className} {...rest}>{children}</a>
}

// The board lives on the home page: from another tab, kick off to home first, then glide down to it.
export function BoardLink({ className, children }: { className?: string; children: React.ReactNode }) {
  const go = useGo()
  const click = async (e: React.MouseEvent) => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return
    e.preventDefault(); if (location.pathname !== '/') await go('home'); scrollToId('board')
  }
  return <a href="/#board" onClick={click} className={className}>{children}</a>
}

export function Nav({ page }: { page: Page }) {
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-pitch/70 backdrop-blur-md">
      <nav className="mx-auto flex h-14 max-w-[1320px] items-center gap-8 px-5 md:px-8" aria-label="Main">
        <TabLink to="home" className="group flex items-center gap-2 font-mono text-[13px] font-medium tracking-tight text-chalk" aria-label="Shadow Squad overview">
          <Ball size={19} fill="#030806" ink="#3cf08f" className="transition-transform duration-700 ease-out group-hover:rotate-[360deg]" />
          shadow<span className="text-signal">squad</span>
        </TabLink>
        <div className="ml-auto hidden items-center gap-7 font-mono text-[12.5px] md:flex">
          <TabLink to="home" aria-current={page === 'home' ? 'page' : undefined} className={tabCls(page === 'home')}>Overview</TabLink>
          {PAGES.map((p) => <TabLink key={p.id} to={p.id} aria-current={page === p.id ? 'page' : undefined} className={tabCls(page === p.id)}>{p.label}</TabLink>)}
        </div>
        <BoardLink className="ml-auto rounded-sm border border-signal/50 px-3 py-1.5 font-mono text-[12px] text-signal transition-colors hover:bg-signal hover:text-pitch md:ml-0">Open the board</BoardLink>
      </nav>
    </header>
  )
}
const tabCls = (on: boolean) => `relative py-1 transition-colors ${on ? 'text-chalk after:absolute after:inset-x-0 after:-bottom-[15px] after:h-0.5 after:bg-signal' : 'text-mute hover:text-chalk'}`

// Project header: what this is, for whom, the question, and the answer, before any scrolling.
export function Hero({ index, metrics }: { index: Index | null; metrics: Metrics | null }) {
  const title = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    const el = title.current; if (!el) return
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    animate(el.querySelectorAll('.ch'), { opacity: [0, 1], translateY: ['0.6em', '0em'], rotateX: [-70, 0], duration: 1100, delay: stagger(24, { start: 150 }), ease: 'outExpo' })
    animate('.hero-fade', { opacity: [0, 1], translateY: [16, 0], duration: 1000, delay: stagger(110, { start: 700 }), ease: 'outExpo' })
  }, [])
  const e = metrics?.engine_v2; const row = (s: string) => e?.table.find((r) => String(r.method).startsWith(s))
  const v2 = row('Engine v2'), v1 = row('Engine v1')
  const pc = (v: unknown) => (v == null ? '–' : `${Math.round(Number(v) * 100)}%`)
  const n = (v: number | undefined) => (v == null ? '–' : v.toLocaleString())
  const glance: [string, string][] = [
    ['Question', 'When an elite club loses a starter, who could replace him? And would that list have named the player the club really signed?'],
    ['Data', `${n(metrics?.live_data.player_seasons)} player-seasons (2014-15 to 2025-26) and ${n(metrics?.lake.lake_rows.tm_transfers)} transfers from FBref, Understat and Transfermarkt, in a PySpark Parquet lake.`],
    ['Method', 'A hazard model estimates who leaves. Every candidate is scored on style, trajectory, price and club taste; engine v2 averages a LambdaMART ranker with market value and that hazard.'],
    ['Test', `Walk-forward: each summer from 2020 to 2024 is ranked by models trained only on earlier summers, then checked against ${n(e?.queries)} real replacement signings.`],
    ['Answer', `The real signing is in the top 10 for ${pc(v2?.['R@10'])} of cases and in the top 25 for ${pc(v2?.['R@25'])} (the learned ranker alone: ${pc(v1?.['R@10'])} and ${pc(v1?.['R@25'])}).`],
  ]
  const stats: [number, string, string][] = [
    [Number(v2?.['R@10'] ?? 0) * 100, '%', 'real signings in the top 10'],
    [Number(v2?.['R@25'] ?? 0) * 100, '%', 'real signings in the top 25'],
    [e?.queries ?? 0, '', 'held-out replacements tested'],
    [index?.live.length ?? 0, '', 'elite clubs on the live board'],
  ]
  return (
    <section id="top" className="relative px-5 pb-14 pt-24 md:px-8 md:pt-28">
      <div className="mx-auto w-full max-w-[1320px]">
        <p className="hero-fade mb-5 flex flex-wrap items-center gap-x-3 gap-y-1 font-mono text-[11.5px] uppercase tracking-[0.12em] text-mute opacity-0">
          <span className="size-1.5 rounded-full bg-signal shadow-[0_0_10px_#3cf08f]" />
          <span className="text-signal">Course project</span><span>Analysis and Systems of Big Data</span><span className="text-line">/</span><span>End-semester</span><span className="text-line">/</span><span>IIITDM Kancheepuram</span>
        </p>
        <div className="grid gap-10 lg:grid-cols-[1.1fr_1fr] lg:items-start">
          <div>
            <h1 ref={title} className="font-display text-[clamp(52px,7.6vw,118px)] font-black uppercase leading-[0.86] tracking-[-0.01em] text-chalk [perspective:600px]" aria-label="Who leaves. Who replaces them.">
              {LINES.map((ws, i) => (
                <span key={i} className="block" aria-hidden>
                  {ws.map((w, k) => (
                    <span key={k} className={`mr-[0.18em] inline-block whitespace-nowrap ${w === 'THEM.' ? 'text-signal' : ''}`}>
                      {w.split('').map((c, j) => <span key={j} className="ch inline-block will-change-transform">{c}</span>)}
                    </span>
                  ))}
                </span>
              ))}
            </h1>
            <p className="hero-fade mt-6 max-w-[40ch] font-display text-[26px] font-bold uppercase leading-tight text-chalk/90 opacity-0 md:text-[30px]">
              Shadow Squad: player replacement scouting for Europe's top five leagues
            </p>
            <p className="hero-fade mt-4 max-w-[60ch] text-[16.5px] leading-relaxed text-chalk/75 opacity-0">
              For any starter at an elite club, the system estimates the chance he leaves and ranks the players who could replace him. Every list is then replayed against the transfers clubs actually made. The board below is the working system, not a mock-up.
            </p>
            <div className="hero-fade mt-7 flex flex-wrap gap-3 opacity-0">
              <BoardLink className="group relative overflow-hidden rounded-sm bg-signal px-5 py-3 font-mono text-[13px] font-medium text-pitch transition-transform active:scale-[.98]">
                <span className="relative z-10">Try the board ↓</span>
                <span className="absolute inset-0 -translate-x-full bg-lime transition-transform duration-500 group-hover:translate-x-0" />
              </BoardLink>
              <TabLink to="results" className="rounded-sm border border-chalk/25 px-5 py-3 font-mono text-[13px] text-chalk transition-colors hover:border-chalk/60">See the results</TabLink>
              <TabLink to="topics" className="rounded-sm border border-chalk/25 px-5 py-3 font-mono text-[13px] text-chalk transition-colors hover:border-chalk/60">Course topics used</TabLink>
            </div>
            <p className="hero-fade mt-6 font-mono text-[11.5px] text-mute opacity-0">Team: {TEAM.join(' · ')}</p>
          </div>
          <aside className="hero-fade rounded-sm border border-line bg-pitch/80 opacity-0 backdrop-blur-md" aria-label="Project at a glance">
            <div className="flex items-center justify-between border-b border-line px-5 py-3 font-mono text-[11.5px] uppercase tracking-[0.14em]">
              <span className="text-signal">Project at a glance</span><span className="text-mute">team sheet</span>
            </div>
            <dl>
              {glance.map(([k, v], i) => (
                <div key={k} className="grid grid-cols-[88px_1fr] gap-4 border-b border-line px-5 py-3.5 last:border-b-0">
                  <dt className="font-mono text-[11.5px] uppercase tracking-wider text-mute"><span className="text-signal">{String(i + 1).padStart(2, '0')}</span> {k}</dt>
                  <dd className={`text-[14.5px] leading-relaxed ${k === 'Answer' ? 'text-chalk' : 'text-chalk/80'}`}>{v}</dd>
                </div>
              ))}
            </dl>
          </aside>
        </div>
        <dl className="hero-fade mt-12 grid grid-cols-2 border-y border-line opacity-0 md:grid-cols-4">
          {stats.map(([v, suf, label], i) => (
            <div key={i} className="border-line py-5 pr-4 md:border-r md:px-5 md:first:pl-0 md:last:border-r-0">
              <dt className="sr-only">{label}</dt>
              <dd className="font-display text-[44px] font-bold leading-none text-chalk md:text-[52px]">
                {v ? <NumberTicker value={v} className="text-chalk" /> : '–'}<span className="text-signal">{suf}</span>
              </dd>
              <p className="mt-2 max-w-[26ch] text-[13.5px] leading-snug text-mute">{label}</p>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}
