import { useEffect, useRef } from 'react'
import { animate, stagger } from 'animejs'
import { NumberTicker } from '@/components/ui/number-ticker'
import { AnimatedShinyText } from '@/components/ui/animated-shiny-text'
import { Ball } from '@/components/Ball'
import { PAGES, useGo, type Page } from '@/lib/nav'
import type { Index, Metrics } from '@/lib/data'

const LINES = [['WHO', 'LEAVES.'], ['WHO', 'REPLACES'], ['THEM.']]

// Links keep real hrefs (open in a new tab works); a plain click goes through the kick-off transition instead.
export function TabLink({ to, className, children, ...rest }: { to: Page; className?: string; children: React.ReactNode } & React.AnchorHTMLAttributes<HTMLAnchorElement>) {
  const go = useGo()
  const click = (e: React.MouseEvent) => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); go(to) }
  return <a href={to === 'home' ? '/' : `/${to}`} onClick={click} className={className} {...rest}>{children}</a>
}

export function Nav({ page }: { page: Page }) {
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-pitch/70 backdrop-blur-md">
      <nav className="mx-auto flex h-14 max-w-[1320px] items-center gap-8 px-5 md:px-8" aria-label="Main">
        <TabLink to="home" className="group flex items-center gap-2 font-mono text-[13px] font-medium tracking-tight text-chalk" aria-label="Shadow Squad home">
          <Ball size={19} fill="#030806" ink="#3cf08f" className="transition-transform duration-700 ease-out group-hover:rotate-[360deg]" />
          shadow<span className="text-signal">squad</span>
        </TabLink>
        <div className="ml-auto hidden items-center gap-7 font-mono text-[12.5px] md:flex">
          {PAGES.map((p) => (
            <TabLink key={p.id} to={p.id} aria-current={page === p.id ? 'page' : undefined}
              className={`relative py-1 transition-colors ${page === p.id ? 'text-chalk after:absolute after:inset-x-0 after:-bottom-[15px] after:h-0.5 after:bg-signal' : 'text-mute hover:text-chalk'}`}>{p.label}</TabLink>
          ))}
        </div>
        <TabLink to="board" className="ml-auto rounded-sm border border-signal/50 px-3 py-1.5 font-mono text-[12px] text-signal transition-colors hover:bg-signal hover:text-pitch md:ml-0">Open the board</TabLink>
      </nav>
    </header>
  )
}

export function Hero({ index, metrics }: { index: Index | null; metrics: Metrics | null }) {
  const title = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    const el = title.current; if (!el) return
    const chars = el.querySelectorAll('.ch')
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    animate(chars, { opacity: [0, 1], translateY: ['0.6em', '0em'], rotateX: [-70, 0], duration: 1100, delay: stagger(28, { start: 150 }), ease: 'outExpo' })
    animate('.hero-fade', { opacity: [0, 1], translateY: [16, 0], duration: 1000, delay: stagger(120, { start: 900 }), ease: 'outExpo' })
  }, [])
  const v2 = metrics?.engine_v2?.table.find((r) => String(r.method).startsWith('Engine v2'))
  const stats: [number, number, string, string][] = [
    [Number(v2?.['R@10'] ?? 0) * 100, 0, '%', 'of real signings in the top 10 (engine v2, unseen summers)'],
    [metrics?.live_queries ?? 0, 0, '', 'past signings the live engine was tested on'],
    [metrics?.live_data.player_seasons ?? 0, 0, '', 'player-seasons, 2014-15 to 2025-26'],
    [index?.live.length ?? 0, 0, '', 'elite clubs on the live board'],
  ]
  return (
    <section id="top" className="relative flex min-h-[100svh] flex-col justify-end px-5 pb-10 pt-28 md:px-8">
      <div className="mx-auto w-full max-w-[1320px]">
        <div className="hero-fade mb-6 inline-flex items-center gap-2 rounded-full border border-line bg-turf/60 px-3 py-1 font-mono text-[11.5px] text-mute opacity-0">
          <span className="size-1.5 rounded-full bg-signal shadow-[0_0_10px_#3cf08f]" />
          <AnimatedShinyText className="mx-0 max-w-none text-mute [--shiny-width:120px]">Live board · transfers to July 2026</AnimatedShinyText>
        </div>
        <h1 ref={title} className="font-display text-[clamp(64px,12.5vw,196px)] font-black uppercase leading-[0.84] tracking-[-0.01em] text-chalk [perspective:600px]" aria-label="Who leaves. Who replaces them.">
          {LINES.map((ws, i) => (
            <span key={i} className="block" aria-hidden>
              {ws.map((w, k) => (
                <span key={k} className={`mr-[0.18em] inline-block whitespace-nowrap ${i === 2 ? 'text-signal' : ''}`}>
                  {w.split('').map((c, j) => <span key={j} className="ch inline-block will-change-transform">{c}</span>)}
                </span>
              ))}
            </span>
          ))}
        </h1>
        <div className="mt-8 grid gap-8 md:grid-cols-[1fr_auto] md:items-end">
          <p className="hero-fade max-w-[56ch] text-[17px] leading-relaxed text-chalk/80 opacity-0 md:text-[18.5px]">
            Pick an elite club in Europe's top five leagues. Shadow Squad estimates which starters are about to leave, ranks the players who could replace each one, and shows how often that list matched what clubs really did.
          </p>
          <div className="hero-fade flex flex-wrap gap-3 opacity-0">
            <TabLink to="board" className="group relative overflow-hidden rounded-sm bg-signal px-5 py-3 font-mono text-[13px] font-medium text-pitch transition-transform active:scale-[.98]">
              <span className="relative z-10">Open the live board →</span>
              <span className="absolute inset-0 -translate-x-full bg-lime transition-transform duration-500 group-hover:translate-x-0" />
            </TabLink>
            <TabLink to="evidence" className="rounded-sm border border-chalk/25 px-5 py-3 font-mono text-[13px] text-chalk transition-colors hover:border-chalk/60">Does it work?</TabLink>
          </div>
        </div>
        <dl className="hero-fade mt-14 grid grid-cols-2 border-t border-line opacity-0 md:grid-cols-4">
          {stats.map(([v, d, suf, label], i) => (
            <div key={i} className="border-line py-5 pr-4 md:border-r md:px-5 md:first:pl-0 md:last:border-r-0">
              <dt className="sr-only">{label}</dt>
              <dd className="font-display text-[44px] font-bold leading-none text-chalk md:text-[54px]">
                {v ? <NumberTicker value={v} decimalPlaces={d} className="text-chalk" /> : '–'}<span className="text-signal">{suf}</span>
              </dd>
              <p className="mt-2 max-w-[26ch] text-[13.5px] leading-snug text-mute">{label}</p>
            </div>
          ))}
        </dl>
      </div>
    </section>
  )
}
