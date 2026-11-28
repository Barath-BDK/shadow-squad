import { useEffect, useRef } from 'react'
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
export const scrollToId = (id: string) => {
  const el = document.getElementById(id); if (!el) return
  if (lenis) lenis.scrollTo(el, { offset: -64 }); else el.scrollIntoView({ behavior: 'smooth' })
}

// Children marked .reveal fade and rise in, staggered, the first time the container enters the viewport.
export function useReveal<T extends HTMLElement>(deps: unknown[] = []) {
  const ref = useRef<T>(null)
  useEffect(() => {
    const root = ref.current; if (!root) return
    const items = root.querySelectorAll<HTMLElement>('.reveal')
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { items.forEach((e) => (e.style.opacity = '1')); return }
    const io = new IntersectionObserver((es) => {
      if (!es.some((e) => e.isIntersecting)) return
      io.disconnect(); animate(items, { opacity: [0, 1], translateY: [28, 0], duration: 900, delay: stagger(70), ease: 'outExpo' })
    }, { threshold: 0.12 })
    io.observe(root); return () => io.disconnect()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
  return ref
}
