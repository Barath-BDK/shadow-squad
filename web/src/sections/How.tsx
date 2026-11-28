import { Marquee } from '@/components/ui/marquee'
import type { Metrics } from '@/lib/data'
import { useReveal } from '@/lib/motion'
import { SectionHead } from '@/board/Board'

export const ALGOS = ['Spark Parquet lake', 'Entity resolution (Jaro-Winkler)', 'Euclidean LSH', 'MinHash LSH', 'PrefixSpan', 'Bisecting k-means', 'PageRank', 'Power-iteration clustering', 'ALS', 'Linear SVM', 'MLP', 'k-NN outliers', 'Count-Min Sketch',
  'A-Close / CHARM', 'Pincer-Search / GenMax', 'Distributed DBSCAN', 'HDBSCAN', 'OPTICS', 'k-medoids', 'Fuzzy c-means', 'k-prototypes', 'Gower', 'HEOM', 'LambdaMART', 'Discrete-time hazard', 'Cox PH', 'Conformal prediction', 'Causal forest',
  'Hedonic pricing', 'Counterfactual attacks', 'Genetic algorithm', 'Integer programming', 'SHAP']

export function How({ m }: { m: Metrics | null }) {
  const ref = useReveal<HTMLOListElement>([m])
  const n = (v: number | undefined) => (v == null ? '–' : v.toLocaleString())
  const steps = [
    ['Lake', 'Seven public datasets (FBref, Understat, Transfermarkt) written to Parquet with PySpark, and players matched across sources.',
      `${n(m?.lake.lake_rows.tm_transfers)} transfers, ${n(m?.lake.lake_rows.tm_valuations)} market valuations; ${m ? Math.round(m.lake.match_rate_900 * 1000) / 10 : '–'}% of 900-minute players matched.`],
    ['Mine', 'Each data-mining task of the course runs in Spark on football questions: similar players, career paths, roles, the transfer network, which clubs buy which types.',
      'LSH, PrefixSpan, bisecting k-means, PageRank, ALS, closed and maximal itemsets, distributed DBSCAN.'],
    ['Rank', 'For a departing starter, every candidate gets scores (translated profile, trajectory, hazard, price, club taste) and a learned ranker. Engine v2 averages that ranker with market value and move-up hazard.',
      'The ranker alone lost to two one-line baselines; the fixed blend does not.'],
    ['Prove', 'Every summer is ranked by models that never saw it, and the list is checked against who the club really signed.',
      `${n(m?.engine_v2?.queries)} replacement queries (2020-2024), ${n(m?.live_queries)} signings for the live engine, ${n(m?.summer_2026_n)} from summer 2026.`],
  ]
  return (
    <section id="how" className="relative px-5 py-24 md:px-8">
      <div className="mx-auto max-w-[1320px]">
        <SectionHead n="02" kicker="Pipeline" title="From public data to a ranked list." sub="Everything a list for season t uses was fitted on seasons up to t: style models, standardisation, archetypes, PageRank, taste and hazard."
          takeaway="Seven public datasets → Spark Parquet lake → data mining → engine v2 → walk-forward check against real signings. No list ever sees data from after its own summer." />
        <ol ref={ref} className="grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-4">
          {steps.map(([t, d, k], i) => (
            <li key={t} className="reveal flex flex-col bg-pitch/85 p-6 backdrop-blur-sm">
              <span className="font-mono text-[12px] text-signal">0{i + 1}</span>
              <h3 className="mt-6 font-display text-[54px] font-black uppercase leading-none text-chalk">{t}</h3>
              <p className="mt-4 text-[15px] leading-relaxed text-chalk/80">{d}</p>
              <p className="mt-auto border-t border-line pt-4 font-mono text-[11.5px] leading-relaxed text-mute">{k}</p>
            </li>
          ))}
        </ol>
      </div>
      <div className="relative mt-16 [mask-image:linear-gradient(90deg,transparent,#000_12%,#000_88%,transparent)]">
        <Marquee pauseOnHover className="[--duration:60s] [--gap:2.5rem]">
          {ALGOS.map((a) => <span key={a} className="font-display text-[34px] font-bold uppercase text-chalk/25 transition-colors hover:text-signal">{a}<span className="ml-10 text-signal/40">/</span></span>)}
        </Marquee>
      </div>
    </section>
  )
}
