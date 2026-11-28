import type { Index, Metrics } from '@/lib/data'
import { PAGES } from '@/lib/nav'
import { useReveal } from '@/lib/motion'
import { SectionHead } from '@/board/Board'
import { TabLink } from './Hero'
import { ALGOS } from './How'

// Home page "matchday programme": one card per tab with the gist and the number that matters, so the front page stands on its own.
export function Overview({ index, m }: { index: Index | null; m: Metrics | null }) {
  const ref = useReveal<HTMLDivElement>([m, index])
  const pct = (k: string, name: string) => { const v = m?.engine_v2?.table.find((r) => String(r.method).startsWith(name))?.[k]; return v == null ? '–' : `${Math.round(Number(v) * 100)}%` }
  const seasons = index ? Object.keys(index.backtest).length : 0
  const card: Record<string, [string, string, string]> = {
    board: ['Pick a club, click a starter, get his shadow list. Compare any candidate on a radar, or rebuild the squad on a budget with a genetic algorithm that runs in your browser.',
      `${index?.live.length ?? '–'} clubs live`, `+ ${seasons || '–'} backtest summers`],
    how: ['Lake, mine, rank, prove. Seven public datasets go into a Spark Parquet lake; mining, a learned ranker and a hazard model score every candidate, and only earlier seasons are ever used.',
      '4 steps', 'Parquet to proof'],
    evidence: [`Every summer from 2020 to 2024 was ranked by models that never saw it. Engine v2 put ${pct('R@10', 'Engine v2')} of real signings in its top 10, against ${pct('R@10', 'Engine v1')} for the ranker alone.`,
      `${pct('R@25', 'Engine v2')} in the top 25`, `${m?.engine_v2?.queries ?? '–'} real replacements`],
    methods: ['Each topic from the ASBD lectures and labs answers a real question here: classifier choice by MCC, Gower and HEOM similarity, six clustering methods, GA operators against the exact optimum.',
      `${ALGOS.length} techniques`, 'results shown, good or bad'],
  }
  return (
    <section className="relative px-5 pb-24 pt-10 md:px-8">
      <div ref={ref} className="mx-auto max-w-[1320px]">
        <SectionHead n="00" kicker="Matchday programme" title="Four tabs. Pick one." sub="The board is the product; the other three tabs say how it was built, how well it works and which course topics it uses." />
        <div className="grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-2 xl:grid-cols-4">
          {PAGES.map((p) => {
            const [text, big, small] = card[p.id]
            return (
              <TabLink key={p.id} to={p.id} className="reveal group relative flex min-h-[340px] flex-col bg-pitch/85 p-6 backdrop-blur-sm transition-colors hover:bg-turf2/90">
                <span className="flex items-center justify-between font-mono text-[12px] text-signal"><span>{p.n}</span><span className="text-mute transition-all group-hover:translate-x-1 group-hover:text-signal">Open →</span></span>
                <h3 className="mt-6 font-display text-[44px] font-black uppercase leading-none text-chalk">{p.label}</h3>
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
