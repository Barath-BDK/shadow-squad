import type { Metrics } from '@/lib/data'
import { PAGES } from '@/lib/nav'
import { useReveal } from '@/lib/motion'
import { SectionHead } from '@/board/Board'
import { TabLink } from './Hero'
import { ALGOS } from './How'

// After the board: one card per tab, saying what question that tab answers and the number that sums it up.
export function Overview({ m }: { m: Metrics | null }) {
  const ref = useReveal<HTMLDivElement>([m])
  const e = m?.engine_v2; const pct = (k: string, name: string) => { const v = e?.table.find((r) => String(r.method).startsWith(name))?.[k]; return v == null ? '–' : `${Math.round(Number(v) * 100)}%` }
  const card: Record<string, [string, string, string]> = {
    pipeline: ['How is a list built?', '4 stages', 'lake, mine, rank, prove'],
    results: ['Does it work?', `${pct('R@25', 'Engine v2')} in the top 25`, `${e?.queries ?? '–'} past replacements`],
    topics: ['What from the course is used?', `${ALGOS.length} techniques`, 'each with its result'],
  }
  return (
    <section className="relative px-5 pb-24 pt-6 md:px-8">
      <div ref={ref} className="mx-auto max-w-[1320px]">
        <SectionHead n="→" kicker="Behind the board" title="Read further." />
        <div className="grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-3">
          {PAGES.map((p) => {
            const [q, big, small] = card[p.id]
            return (
              <TabLink key={p.id} to={p.id} className="reveal group relative flex min-h-[240px] flex-col bg-pitch/85 p-6 backdrop-blur-sm transition-colors hover:bg-turf2/90">
                <span className="flex items-center justify-between font-mono text-[15px] text-signal"><span>{p.n} · {p.label}</span><span className="text-mute transition-all group-hover:translate-x-1 group-hover:text-signal">Open tab →</span></span>
                <h3 className="mt-6 font-display text-[38px] font-black uppercase leading-[0.95] text-chalk">{q}</h3>
                <div className="mt-auto border-t border-line pt-4">
                  <div className="font-display text-[30px] font-bold leading-none text-chalk">{big}</div>
                  <div className="mt-1 font-mono text-[14px] text-mute">{small}</div>
                </div>
                <span className="absolute inset-x-0 bottom-0 h-0.5 origin-left scale-x-0 bg-signal transition-transform duration-500 group-hover:scale-x-100" />
              </TabLink>
            )
          })}
        </div>
      </div>
    </section>
  )
}
