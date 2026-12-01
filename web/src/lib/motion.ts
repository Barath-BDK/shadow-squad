import { useEffect, useLayoutEffect, useRef } from 'react'
import Lenis from 'lenis'
import { animate, stagger } from 'animejs'

let lenis: Lenis | null = null
export function useLenis() {
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
    lenis = new Lenis({ autoRaf: true, lerp: 0.09, anchors: { offset: -64 } })
    return () => { lenis?.destroy(); lenis = null }
  }, [])
}
export const toTop = () => { if (lenis) lenis.scrollTo(0, { immediate: true, force: true }); else scrollTo(0, 0) }
export const scrollToId = (id: string, offset = -64) => {
  const el = document.getElementById(id); if (!el) return
  const top = el.getBoundingClientRect().top + scrollY + offset // an exact pixel target; Lenis' element target overshot on phones
  if (lenis) lenis.scrollTo(top); else scrollTo({ top, behavior: 'smooth' })
}

// Children marked .reveal ease in each time `deps` change (first load, a new player, a new sort). Nothing is ever
// left hidden waiting for a scroll: the old version kept items at opacity 0 until an IntersectionObserver fired,
// which on phones (tall lists, list below the pitch) meant cards vanished and popped back in.
export function useReveal<T extends HTMLElement>(deps: unknown[] = []) {
  const ref = useRef<T>(null)
  useLayoutEffect(() => {
    const root = ref.current; if (!root || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const items = root.querySelectorAll<HTMLElement>('.reveal'); if (!items.length) return
    items.forEach((e) => (e.style.opacity = '0.2'))
    const a = animate(items, { opacity: [0.2, 1], translateY: [14, 0], duration: 520, delay: stagger(40), ease: 'outQuart' })
    return () => { a.complete() } // a quick second change snaps the first one to its end state, never to hidden
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
  return ref
}
