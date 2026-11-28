import { useCallback, useRef, useState } from 'react'
import { animate } from 'animejs'
import { Ball } from './Ball'
import { PAGES, type Page } from '@/lib/nav'
import { toTop } from '@/lib/motion'

// Tab change as a kick-off: a striped turf panel with the halfway line and centre circle sweeps across, the next tab's name sits
// in the centre circle, a ball is played through from left to right, and the panel clears to reveal the new tab.
export function useKickoff(start: Page, setPage: (p: Page) => void) {
  const wipe = useRef<HTMLDivElement>(null), ball = useRef<HTMLDivElement>(null), busy = useRef(false), cur = useRef<Page>(start), boardQuery = useRef('')
  const [label, setLabel] = useState({ n: '01', t: 'The board' })

  const go = useCallback(async (p: Page, push = true) => {
    if (busy.current) return
    if (cur.current === p) { toTop(); return }
    if (cur.current === 'home') boardQuery.current = location.search   // the board keeps its club/season/starter in the home URL
    if (push) history.pushState(null, '', p === 'home' ? `/${boardQuery.current}` : `/${p}`)
    cur.current = p
    const swap = () => { setPage(p); toTop() }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches || !wipe.current || !ball.current) return swap()
    busy.current = true
    const info = PAGES.find((x) => x.id === p); setLabel(info ? { n: info.n, t: info.title } : { n: '01', t: 'The board' })
    animate(ball.current, { x: ['-12vw', '112vw'], rotate: [0, 1080], duration: 1250, ease: 'inOutSine' })
    await animate(wipe.current, { x: ['-101%', '0%'], duration: 430, ease: 'inOutQuart' })
    swap()
    await animate(wipe.current, { x: ['0%', '101%'], duration: 455, delay: 365, ease: 'inOutQuart' })
    busy.current = false
  }, [setPage])

  const overlay = (
    <div aria-hidden className="pointer-events-none fixed inset-0 z-[80] overflow-hidden">
      <div ref={wipe} style={{ transform: 'translateX(-101%)' }}
        className="absolute inset-0 border-x-2 border-chalk/40 bg-turf [background-image:repeating-linear-gradient(90deg,rgba(60,240,143,0.06)_0_8vw,transparent_8vw_16vw)]">
        <div className="absolute inset-y-0 left-1/2 w-0.5 -translate-x-1/2 bg-chalk/30" />
        <div className="absolute left-1/2 top-1/2 grid size-[min(64vw,440px)] -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-chalk/30 bg-turf/80">
          <div className="text-center">
            <div className="font-mono text-[15px] tracking-[0.2em] text-signal">{label.n}</div>
            <div className="mt-2 px-6 font-display text-[clamp(44px,7vw,92px)] font-black uppercase leading-[0.9] text-chalk">{label.t}</div>
          </div>
        </div>
      </div>
      <div ref={ball} className="absolute top-[84%] left-0" style={{ transform: 'translateX(-12vw)' }}>
        <Ball size={46} className="drop-shadow-[0_8px_14px_rgba(0,0,0,0.55)]" />
      </div>
    </div>
  )
  return { go, overlay }
}
