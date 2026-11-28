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
  const card: Record<string, [string, string, string, string]> = {
    pipeline: ['How is a list built?', 'Seven public datasets go into a Spark Parquet lake; mining, a learned ranker and a departure hazard score every candidate. A list for a season only ever uses earlier seasons.', '4 stages', 'lake, mine, rank, prove'],
    results: ['Does it work?', `Ranked blind, summers 2020 to 2024. Engine v2 put ${pct('R@10', 'Engine v2')} of real signings in its top 10 (${pct('R@10', 'Engine v1')} for the ranker alone), with confidence intervals, significance tests and the flaws found.`, `${pct('R@25', 'Engine v2')} in the top 25`, `${e?.queries ?? '–'} held-out replacements`],
    topics: ['What from the course is used?', 'Each topic from the ASBD lectures and labs, where it is used in the project and what it found: classifier choice by MCC, Gower and HEOM, six clustering methods, GA operators against the exact optimum.', `${ALGOS.length} techniques`, 'results shown, good or bad'],
  }
  return (
    <section className="relative px-5 pb-24 pt-6 md:px-8">
      <div ref={ref} className="mx-auto max-w-[1320px]">
        <SectionHead n="→" kicker="Behind the board" title="Read further." sub="Three tabs hold the detail a grader needs: how the system is built, how well it does on summers it never saw, and which syllabus topics it uses." />
        <div className="grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-3">
          {PAGES.map((p) => {
            const [q, text, big, small] = card[p.id]
            return (
              <TabLink key={p.id} to={p.id} className="reveal group relative flex min-h-[320px] flex-col bg-pitch/85 p-6 backdrop-blur-sm transition-colors hover:bg-turf2/90">
                <span className="flex items-center justify-between font-mono text-[12px] text-signal"><span>{p.n} · {p.label}</span><span className="text-mute transition-all group-hover:translate-x-1 group-hover:text-signal">Open tab →</span></span>
                <h3 className="mt-6 font-display text-[38px] font-black uppercase leading-[0.95] text-chalk">{q}</h3>
                <p className="mt-4 text-[15px] leading-relaxed text-chalk/80">{text}</p>
                <div className="mt-auto border-t border-line pt-4">
                  <div className="font-display text-[30px] font-bold leading-none text-chalk">{big}</div>
                  <div className="mt-1 font-mono text-[11.5px] text-mute">{small}</div>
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
