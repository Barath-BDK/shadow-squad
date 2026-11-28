import { useEffect, useRef } from 'react'
import { animate, stagger } from 'animejs'
import { NumberTicker } from '@/components/ui/number-ticker'
import { AnimatedShinyText } from '@/components/ui/animated-shiny-text'
import { scrollToId } from '@/lib/motion'
import type { Index, Metrics } from '@/lib/data'

const LINES = [['WHO', 'LEAVES.'], ['WHO', 'REPLACES'], ['THEM.']]

export function Nav() {
  const go = (id: string) => (e: React.MouseEvent) => { e.preventDefault(); scrollToId(id) }
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-pitch/70 backdrop-blur-md">
      <nav className="mx-auto flex h-14 max-w-[1320px] items-center gap-8 px-5 md:px-8" aria-label="Main">
        <a href="#top" onClick={go('top')} className="flex items-center gap-2 font-mono text-[13px] font-medium tracking-tight text-chalk">
          <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden><rect x="1" y="1" width="16" height="16" fill="none" stroke="#3cf08f" strokeWidth="1.4" /><circle cx="9" cy="9" r="3" fill="#3cf08f" /><line x1="1" y1="9" x2="17" y2="9" stroke="#3cf08f" strokeWidth="1" /></svg>
          shadow<span className="text-signal">squad</span><span className="animate-pulse text-signal">_</span>
        </a>
        <div className="ml-auto hidden items-center gap-7 font-mono text-[12.5px] text-mute md:flex">
          {[['board', 'Board'], ['how', 'How it works'], ['evidence', 'Evidence'], ['methods', 'Course map']].map(([id, l]) => (
            <a key={id} href={`#${id}`} onClick={go(id)} className="transition-colors hover:text-chalk">{l}</a>
          ))}
        </div>
        <a href="#board" onClick={go('board')} className="ml-auto rounded-sm border border-signal/50 px-3 py-1.5 font-mono text-[12px] text-signal transition-colors hover:bg-signal hover:text-pitch md:ml-0">Open the board</a>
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
            <button onClick={() => scrollToId('board')} className="group relative overflow-hidden rounded-sm bg-signal px-5 py-3 font-mono text-[13px] font-medium text-pitch transition-transform active:scale-[.98]">
              <span className="relative z-10">Open the live board →</span>
              <span className="absolute inset-0 -translate-x-full bg-lime transition-transform duration-500 group-hover:translate-x-0" />
            </button>
            <button onClick={() => scrollToId('evidence')} className="rounded-sm border border-chalk/25 px-5 py-3 font-mono text-[13px] text-chalk transition-colors hover:border-chalk/60">Does it work?</button>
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
