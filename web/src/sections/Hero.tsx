import { useLayoutEffect, useRef } from 'react'
import { animate, stagger } from 'animejs'
import { Ball } from '@/components/Ball'
import { SlideMark, useSlide } from '@/components/Slide'
import { PAGES, useGo, type Page } from '@/lib/nav'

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
  const [row, pos] = useSlide<HTMLDivElement>(page)
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-line bg-pitch/70 backdrop-blur-md">
      <nav className="mx-auto flex max-w-[1320px] flex-wrap items-center gap-x-8 px-5 md:h-14 md:flex-nowrap md:px-8" aria-label="Main">
        <TabLink to="home" className="group flex h-12 items-center gap-2 font-mono text-[15px] font-medium tracking-tight text-chalk md:h-auto" aria-label="Shadow Squad board">
          <Ball size={19} fill="#030806" ink="#3cf08f" className="transition-transform duration-700 ease-out group-hover:rotate-[360deg]" />
          shadow<span className="text-signal">squad</span>
        </TabLink>
        <div ref={row} className="relative -mx-5 flex w-[calc(100%+40px)] items-center gap-6 overflow-x-auto border-t border-line px-5 py-2.5 font-mono text-[15px] whitespace-nowrap md:mx-0 md:ml-auto md:w-auto md:gap-7 md:overflow-visible md:border-0 md:p-0 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
          <SlideMark pos={pos} className="-bottom-px h-0.5 bg-signal md:-bottom-[15px]" />
          <TabLink to="home" data-k="home" aria-current={page === 'home' ? 'page' : undefined} className={tabCls(page === 'home')}>Board</TabLink>
          {PAGES.map((p) => <TabLink key={p.id} to={p.id} data-k={p.id} aria-current={page === p.id ? 'page' : undefined} className={tabCls(page === p.id)}>{p.label}</TabLink>)}
        </div>
      </nav>
    </header>
  )
}
const tabCls = (on: boolean) => `relative py-1 transition-colors duration-300 ${on ? 'text-chalk' : 'text-mute hover:text-chalk'}`

const GUIDE = ['Pick a club', 'Click a player on the pitch', 'See who could replace him']

// Home header: what this is in one line, then the three steps. The board sits right under it.
export function Hero() {
  const title = useRef<HTMLHeadingElement>(null)
  useLayoutEffect(() => {
    const el = title.current; if (!el) return
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return  // nothing is hidden by CSS, so it simply shows
    el.querySelectorAll<HTMLElement>('.ch').forEach((c) => (c.style.opacity = '0')); document.querySelectorAll<HTMLElement>('.hero-fade').forEach((c) => (c.style.opacity = '0')) // start state before first paint
    animate(el.querySelectorAll('.ch'), { opacity: [0, 1], translateY: ['0.6em', '0em'], rotateX: [-70, 0], duration: 1000, delay: stagger(18, { start: 0 }), ease: 'outExpo' })
    animate('.hero-fade', { opacity: [0, 1], translateY: [12, 0], duration: 900, delay: stagger(70, { start: 150 }), ease: 'outExpo' })
  }, [])
  return (
    <section id="top" className="relative px-5 pb-5 pt-28 md:px-8 md:pt-20">
      <div className="mx-auto flex w-full max-w-[1320px] flex-wrap items-end justify-between gap-x-10 gap-y-5">
        <div>
          <p className="hero-fade mb-2 flex flex-wrap items-center gap-x-2 whitespace-nowrap font-mono text-[14px] text-mute">
            <span className="size-1.5 rounded-full bg-signal shadow-[0_0_10px_#3cf08f]" /><span className="text-signal">ASBD course project</span><span>· IIITDM Kancheepuram</span>
          </p>
          <h1 ref={title} className="font-display text-[clamp(40px,5vw,72px)] font-black uppercase leading-[0.88] text-chalk [perspective:600px]" aria-label="Who replaces them?">
            {['WHO', 'REPLACES', 'THEM?'].map((w, k) => (
              <span key={k} aria-hidden className={`mr-[0.18em] inline-block whitespace-nowrap ${w === 'THEM?' ? 'text-signal' : ''}`}>
                {w.split('').map((c, j) => <span key={j} className="ch inline-block will-change-transform">{c}</span>)}
              </span>
            ))}
          </h1>
        </div>
        <ol className="hero-fade flex flex-wrap gap-x-8 gap-y-3" aria-label="How to use the board">
          {GUIDE.map((t, i) => (
            <li key={t} className="flex items-center gap-3">
              <span className="grid size-9 shrink-0 place-items-center rounded-full border-2 border-signal font-display text-[20px] font-bold text-signal">{i + 1}</span>
              <span className="font-display text-[24px] font-bold uppercase leading-none text-chalk">{t}</span>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
