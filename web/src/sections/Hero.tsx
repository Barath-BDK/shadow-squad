import { useEffect, useRef } from 'react'
import { animate, stagger } from 'animejs'
import { Ball } from '@/components/Ball'
import { PAGES, useGo, type Page } from '@/lib/nav'
import type { Metrics } from '@/lib/data'

export const TEAM = ['Chris Jason', 'Nishaanth Bhaskhar', 'Barath Dharshan', 'Sooraj Swaminathan']

// Links keep real hrefs (open in a new tab works); a plain click goes through the kick-off transition instead.
export function TabLink({ to, className, children, ...rest }: { to: Page; className?: string; children: React.ReactNode } & React.AnchorHTMLAttributes<HTMLAnchorElement>) {
  const go = useGo()
  const click = (e: React.MouseEvent) => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); go(to) }
  return <a href={to === 'home' ? '/' : `/${to}`} onClick={click} className={className} {...rest}>{children}</a>
}

// The board is the top of the home page, so "the board" is just home.
export function BoardLink({ className, children }: { className?: string; children: React.ReactNode }) {
  return <TabLink to="home" className={className}>{children}</TabLink>
}

export function Nav({ page }: { page: Page }) {
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-pitch/70 backdrop-blur-md">
      <nav className="mx-auto flex max-w-[1320px] flex-wrap items-center gap-x-8 px-5 md:h-14 md:flex-nowrap md:px-8" aria-label="Main">
        <TabLink to="home" className="group flex h-12 items-center gap-2 font-mono text-[15px] font-medium tracking-tight text-chalk md:h-auto" aria-label="Shadow Squad board">
          <Ball size={19} fill="#030806" ink="#3cf08f" className="transition-transform duration-700 ease-out group-hover:rotate-[360deg]" />
          shadow<span className="text-signal">squad</span>
        </TabLink>
        <div className="-mx-5 flex w-[calc(100%+40px)] items-center gap-6 overflow-x-auto border-t border-line px-5 py-2.5 font-mono text-[15px] whitespace-nowrap md:mx-0 md:ml-auto md:w-auto md:gap-7 md:overflow-visible md:border-0 md:p-0 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
          <TabLink to="home" aria-current={page === 'home' ? 'page' : undefined} className={tabCls(page === 'home')}>Board</TabLink>
          {PAGES.map((p) => <TabLink key={p.id} to={p.id} aria-current={page === p.id ? 'page' : undefined} className={tabCls(page === p.id)}>{p.label}</TabLink>)}
        </div>
      </nav>
    </header>
  )
}
const tabCls = (on: boolean) => `relative py-1 transition-colors ${on ? 'text-chalk after:absolute after:inset-x-0 after:-bottom-[11px] md:after:-bottom-[15px] after:h-0.5 after:bg-signal' : 'text-mute hover:text-chalk'}`

const GUIDE = [
  ['Pick a club', 'Now is the live board. A past season replays that summer and shows who the club really signed.'],
  ['Click a starter', 'On the pitch. A fuller circle means he is more likely to leave.'],
  ['Read the list', 'Ranked replacements and why. Compare and Budget rebuild are the other views.'],
]

// Compact project header: what this is and how to use the board, in a few lines, so the board itself is on screen at once.
export function Hero({ metrics }: { metrics: Metrics | null }) {
  const title = useRef<HTMLHeadingElement>(null)
  useEffect(() => {
    const el = title.current; if (!el) return
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    animate(el.querySelectorAll('.ch'), { opacity: [0, 1], translateY: ['0.6em', '0em'], rotateX: [-70, 0], duration: 1000, delay: stagger(18, { start: 0 }), ease: 'outExpo' })
    animate('.hero-fade', { opacity: [0, 1], translateY: [12, 0], duration: 900, delay: stagger(70, { start: 150 }), ease: 'outExpo' })
  }, [])
  const e = metrics?.engine_v2; const v2 = e?.table.find((r) => String(r.method).startsWith('Engine v2'))
  return (
    <section id="top" className="relative px-5 pb-6 pt-32 md:px-8 md:pt-24">
      <div className="mx-auto w-full max-w-[1320px]">
        <p className="hero-fade mb-3 flex flex-wrap items-center gap-x-3 gap-y-1 font-mono text-[14px] text-mute opacity-0">
          <span className="size-1.5 rounded-full bg-signal shadow-[0_0_10px_#3cf08f]" />
          <span className="text-signal">Course project</span><span>Analysis and Systems of Big Data</span><span className="text-line">/</span><span>IIITDM Kancheepuram</span>
        </p>
        <div className="grid gap-x-10 gap-y-3 lg:grid-cols-[auto_1fr] lg:items-end">
          <h1 ref={title} className="font-display text-[clamp(40px,5vw,72px)] font-black uppercase leading-[0.88] text-chalk [perspective:600px]" aria-label="Who replaces them?">
            {['WHO', 'REPLACES', 'THEM?'].map((w, k) => (
              <span key={k} aria-hidden className={`mr-[0.18em] inline-block whitespace-nowrap ${w === 'THEM?' ? 'text-signal' : ''}`}>
                {w.split('').map((c, j) => <span key={j} className="ch inline-block will-change-transform">{c}</span>)}
              </span>
            ))}
          </h1>
          <p className="hero-fade max-w-[62ch] text-[18px] leading-relaxed text-chalk/85 opacity-0">
            When an elite club loses a starter, Shadow Squad ranks the players who could replace him.{' '}
            {v2 ? <>Replayed on {e?.queries} past transfers, its top 25 held the real signing in {Math.round(Number(v2['R@25']) * 100)}% of cases. </> : null}
            <TabLink to="results" className="whitespace-nowrap text-signal underline-offset-4 hover:underline">See the results →</TabLink>
          </p>
        </div>
        <ol className="hero-fade mt-5 grid gap-px overflow-hidden rounded-sm border border-line bg-line opacity-0 md:grid-cols-3" aria-label="How to use the board">
          {GUIDE.map(([t, d], i) => (
            <li key={t} className="flex gap-3 bg-pitch/80 px-5 py-4 backdrop-blur-sm">
              <span className="font-display text-[26px] font-bold leading-none text-signal">{i + 1}</span>
              <span><b className="block font-display text-[24px] font-bold uppercase leading-none text-chalk">{t}</b><span className="mt-1.5 block text-[16px] leading-snug text-chalk/75">{d}</span></span>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
