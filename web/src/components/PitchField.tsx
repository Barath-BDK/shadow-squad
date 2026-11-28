import { useEffect, useRef } from 'react'

// Football background: a top-down pitch (mowing stripes, chalk lines) where two sides hold their shape around the ball and
// pass it; each pass leaves a fading trail, so a passing network builds up. No cursor tracking. One still frame under reduced motion.
type P = { hx: number; hy: number; x: number; y: number; ph: number }
const F433 = [[.05, .5], [.2, .15], [.18, .38], [.18, .62], [.2, .85], [.38, .3], [.34, .5], [.38, .7], [.6, .18], [.64, .5], [.6, .82]]
const F442 = [[.05, .5], [.2, .15], [.18, .38], [.18, .62], [.2, .85], [.4, .15], [.37, .4], [.37, .6], [.4, .85], [.58, .4], [.58, .6]]

export function PitchField() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const c = ref.current!; const ctx = c.getContext('2d')!
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let W = 0, H = 0, d = 1
    const size = () => { d = Math.min(devicePixelRatio, 1.5); W = innerWidth; H = innerHeight; c.width = W * d; c.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0) }
    size(); addEventListener('resize', size)
    // team A attacks right (formation x as is), team B attacks left (mirrored)
    const mk = (f: number[][], mirror: boolean): P[] => f.map(([x, y]) => { const hx = mirror ? 1 - x : x; return { hx, hy: y, x: hx, y, ph: Math.random() * 6.28 } })
    const A = mk(F433, false), B = mk(F442, true)
    let team = A, from = 9, to = 6, t0 = 0, dur = 900; const trails: { a: [number, number]; b: [number, number]; age: number; home: boolean }[] = []
    const ball = { x: A[9].x, y: A[9].y }
    const pick = () => {
      if (Math.random() < 0.12) { team = team === A ? B : A; from = 5 + Math.floor(Math.random() * 6) }      // turnover
      else from = to
      const cand = team.map((_, i) => i).filter((i) => i !== from && i !== 0)
      to = cand[Math.floor(Math.random() * cand.length)]
      dur = 700 + Math.hypot(team[to].x - team[from].x, team[to].y - team[from].y) * 1800
    }
    let raf = 0, last = 0
    const draw = (now: number) => {
      if (!still) raf = requestAnimationFrame(draw)
      if (now - last < 33 && !still) return      // ~30 fps is plenty for a background
      last = now
      // pitch geometry: wide, slightly larger than the viewport, drifting with scroll
      const pw = Math.max(W * 1.08, H * 1.55), ph = pw / 1.55, ox = (W - pw) / 2, oy = (H - ph) / 2 - (scrollY * 0.06) % 40
      const X = (u: number) => ox + u * pw, Y = (v: number) => oy + v * ph
      ctx.fillStyle = '#030806'; ctx.fillRect(0, 0, W, H)
      for (let i = 0; i < 14; i++) if (i % 2) { ctx.fillStyle = 'rgba(60,240,143,0.035)'; ctx.fillRect(X(i / 14), oy, pw / 14, ph) }
      ctx.strokeStyle = 'rgba(120,255,170,0.22)'; ctx.lineWidth = 1.6
      ctx.strokeRect(X(0.02), Y(0.03), pw * 0.96, ph * 0.94)
      ctx.beginPath(); ctx.moveTo(X(0.5), Y(0.03)); ctx.lineTo(X(0.5), Y(0.97)); ctx.stroke()
      ctx.beginPath(); ctx.arc(X(0.5), Y(0.5), ph * 0.13, 0, 6.283); ctx.stroke()
      for (const s of [0, 1]) {
        const gx = s ? 0.98 : 0.02, dir = s ? -1 : 1
        ctx.strokeRect(Math.min(X(gx), X(gx + dir * 0.16)), Y(0.21), pw * 0.16, ph * 0.58)
        ctx.strokeRect(Math.min(X(gx), X(gx + dir * 0.055)), Y(0.37), pw * 0.055, ph * 0.26)
        ctx.beginPath(); ctx.arc(X(gx + dir * 0.11), Y(0.5), ph * 0.13, s ? Math.PI - 0.93 : -0.93, s ? Math.PI + 0.93 : 0.93); ctx.stroke()
        ctx.fillStyle = 'rgba(120,255,170,0.25)'; ctx.beginPath(); ctx.arc(X(gx + dir * 0.11), Y(0.5), 2, 0, 6.283); ctx.fill()
      }
      // ball and passes
      if (!t0) t0 = now
      let k = Math.min(1, (now - t0) / dur)
      if (k >= 1) { trails.push({ a: [team[from].x, team[from].y], b: [team[to].x, team[to].y], age: 0, home: team === A }); if (trails.length > 26) trails.shift(); pick(); t0 = now; k = 0 }
      const e = k < 0.5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2
      ball.x = team[from].x + (team[to].x - team[from].x) * e; ball.y = team[from].y + (team[to].y - team[from].y) * e
      // shape follows the ball
      const tt = now / 1000
      for (const [T, side] of [[A, 1], [B, -1]] as const) for (const p of T) {
        const shift = (ball.x - 0.5) * 0.35 + side * 0.03, tx = p.hx === 0.05 || p.hx === 0.95 ? p.hx : p.hx + shift, ty = p.hy + (ball.y - 0.5) * 0.25
        p.x += (tx + Math.sin(tt * 0.7 + p.ph) * 0.012 - p.x) * 0.03; p.y += (ty + Math.cos(tt * 0.6 + p.ph) * 0.015 - p.y) * 0.03
      }
      for (const tr of trails) {
        tr.age += 0.012; const a = Math.max(0, 0.5 - tr.age * 0.5)
        ctx.strokeStyle = tr.home ? `rgba(60,240,143,${a})` : `rgba(232,240,234,${a * 0.7})`; ctx.lineWidth = 1.2
        ctx.beginPath(); ctx.moveTo(X(tr.a[0]), Y(tr.a[1])); ctx.lineTo(X(tr.b[0]), Y(tr.b[1])); ctx.stroke()
      }
      ctx.setLineDash([3, 5]); ctx.strokeStyle = team === A ? 'rgba(60,240,143,0.25)' : 'rgba(232,240,234,0.2)'
      ctx.beginPath(); ctx.moveTo(X(team[from].x), Y(team[from].y)); ctx.lineTo(X(ball.x), Y(ball.y)); ctx.stroke(); ctx.setLineDash([])
      for (const p of A) { ctx.fillStyle = 'rgba(60,240,143,0.4)'; ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 6, 0, 6.283); ctx.fill() }
      for (const p of B) { ctx.strokeStyle = 'rgba(232,240,234,0.35)'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 6, 0, 6.283); ctx.stroke() }
      ctx.fillStyle = 'rgba(232,240,234,0.55)'; ctx.beginPath(); ctx.arc(X(ball.x), Y(ball.y), 3, 0, 6.283); ctx.fill()
      // keep text readable: darken the left side and the bottom
      const v = ctx.createLinearGradient(0, 0, W, 0); v.addColorStop(0, 'rgba(3,8,6,0.62)'); v.addColorStop(0.55, 'rgba(3,8,6,0.4)'); v.addColorStop(1, 'rgba(3,8,6,0.3)')
      ctx.fillStyle = v; ctx.fillRect(0, 0, W, H)
      // and calm the content column, so no player or ball ever sits behind text; the motion stays visible in the margins
      const pad = W >= 768 ? 32 : 20, cw = Math.min(W - 2 * pad, 1320), l = (W - cw) / 2, r = l + cw, f = 80
      const veil = ctx.createLinearGradient(l - f, 0, r + f, 0), e0 = f / (cw + 2 * f)
      veil.addColorStop(0, 'rgba(3,8,6,0)'); veil.addColorStop(e0, 'rgba(3,8,6,0.62)'); veil.addColorStop(1 - e0, 'rgba(3,8,6,0.62)'); veil.addColorStop(1, 'rgba(3,8,6,0)')
      ctx.fillStyle = veil; ctx.fillRect(l - f, 0, cw + 2 * f, H)
    }
    if (still) draw(performance.now()); else raf = requestAnimationFrame(draw)
    const vis = () => { cancelAnimationFrame(raf); if (!document.hidden && !still) raf = requestAnimationFrame(draw) }
    const onScroll = () => { if (still) draw(performance.now()) }
    document.addEventListener('visibilitychange', vis); addEventListener('scroll', onScroll, { passive: true })
    return () => { cancelAnimationFrame(raf); removeEventListener('resize', size); document.removeEventListener('visibilitychange', vis); removeEventListener('scroll', onScroll) }
  }, [])
  return <canvas ref={ref} aria-hidden className="fixed inset-0 -z-10 h-screen w-screen bg-pitch" />
}
