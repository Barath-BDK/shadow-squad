import { useLayoutEffect, useRef, useState } from 'react'

type Pos = { x: number; w: number }

// A highlight that glides to the active item of a tab row instead of jumping. Items mark themselves with data-k;
// the row needs `relative` so offsetLeft is measured from it.
export function useSlide<T extends HTMLElement>(active: string) {
  const ref = useRef<T>(null)
  const [pos, setPos] = useState<Pos | null>(null)
  useLayoutEffect(() => {
    const row = ref.current; if (!row) return
    const measure = () => { const el = row.querySelector<HTMLElement>(`[data-k="${active}"]`); if (el) setPos({ x: el.offsetLeft, w: el.offsetWidth }) }
    measure()
    const ro = new ResizeObserver(measure); ro.observe(row) // fonts loading or a resize change the widths
    return () => ro.disconnect()
  }, [active])
  return [ref, pos] as const
}

export function SlideMark({ pos, className }: { pos: Pos | null; className: string }) {
  if (!pos) return null
  return (
    <span aria-hidden style={{ width: pos.w, transform: `translateX(${pos.x}px)` }}
      className={`pointer-events-none absolute left-0 transition-[transform,width] duration-[420ms] ease-[cubic-bezier(.22,1,.36,1)] motion-reduce:transition-none ${className}`} />
  )
}
