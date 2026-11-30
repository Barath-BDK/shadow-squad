import type { Metrics } from '@/lib/data'
import { useReveal } from '@/lib/motion'
import { SectionHead } from '@/board/Board'
import { ALGOS } from './How'

type Row = Record<string, number | string | null>
const TIER = ['#3cf08f', '#d4ff5a', '#f0b43c', '#ff6b6b', '#5fb3ff']

function HBars({ rows, k, label, color, max }: { rows: Row[]; k: string; label: string; color: (r: Row) => string; max?: number }) {
  const mx = max ?? Math.max(...rows.map((r) => Number(r[k]) || 0))
  return (
    <ul className="space-y-1.5">
      {rows.map((r) => (
        <li key={String(r[label])} className="grid grid-cols-[minmax(0,1fr)_120px_40px] items-center gap-3 text-[15px]">
          <span className="truncate text-chalk/85" title={String(r[label])}>{String(r[label])}</span>
          <span className="h-1.5 overflow-hidden rounded-full bg-chalk/10"><span className="block h-full rounded-full" style={{ width: `${Math.max(0, (Number(r[k]) / mx) * 100)}%`, background: color(r) }} /></span>
          <span className="text-right font-mono text-[14px] text-mute">{Number(r[k]).toFixed(2)}</span>
        </li>
      ))}
    </ul>
  )
}

function Card({ area, algos, where, children, wide, span = '' }: { area: string; algos: string; where: string; children?: React.ReactNode; wide?: boolean; span?: string }) {
  return (
    <article className={`reveal flex flex-col bg-pitch/85 p-6 backdrop-blur-sm ${wide ? 'md:col-span-2' : span}`}>
      <h3 className="font-display text-[30px] font-black uppercase leading-none text-chalk">{area}</h3>
      <p className="mt-3 font-mono text-[14px] leading-relaxed text-signal">{algos}</p>
      <p className="mt-3 text-[16px] leading-relaxed text-chalk/80">{where}</p>
      {children && <div className="mt-5 border-t border-line pt-4">{children}</div>}
    </article>
  )
}

export function Methods({ m }: { m: Metrics | null }) {
  const ref = useReveal<HTMLDivElement>([m])
  const cl = m?.classifiers; const sim = m?.similarity; const cu = m?.clustering; const ga = m?.ga_operators
  const gaGrid = ga?.grid.filter((r) => Number(r.elitism) === 2) ?? []
  const cell = (s: string, c: string) => Number(gaGrid.find((r) => r.selection === s && r.crossover === c)?.success ?? 0)
  return (
    <section id="methods" className="relative px-5 py-24 md:px-8">
      <div ref={ref} className="mx-auto max-w-[1320px]">
        <SectionHead n="04" kicker="Course topics" title="Where each topic is used."
          takeaway={`${ALGOS.length} techniques from the syllabus, each with its result.`} />
        <div className="grid gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-2 xl:grid-cols-3">
          <Card area="Classification" algos="Decision tree (Gini, entropy, depth sweep, rules) · naive Bayes · k-NN · linear and RBF SVM · random forest · logistic regression · MLP · Spark LinearSVC and MLP"
            where="Will a young player reach an elite club next season? Models ranked by MCC." wide>
            {cl && <HBars rows={cl.summary.slice(0, 10)} k="MCC" label="model" color={(r) => TIER[(Number(r.tier) || 1) - 1]} />}
          </Card>
          <Card area="Similarity" algos="Euclidean · Manhattan · cosine · Pearson · Jaccard · simple matching · Gower · HEOM · Euclidean and MinHash LSH"
            where="Who looks most like the departing player? The engine beats every pure measure.">
            {sim && <HBars rows={[...sim].sort((a, b) => Number(b['R@25']) - Number(a['R@25'])).slice(0, 7)} k="R@25" label="method" color={(r) => (String(r.method).includes('Engine') ? '#3cf08f' : String(r.method).includes('mixed') ? '#d4ff5a' : '#4d7a62')} max={1} />}
          </Card>
          <Card area="Clustering" algos="k-means · Ward · Gaussian mixture · bisecting k-means (Spark) · DBSCAN (distributed in Spark) · OPTICS · HDBSCAN · k-medoids · fuzzy c-means · k-prototypes"
            where="Which roles exist inside a position? Agreement with the Spark archetypes:">
            {cu && <HBars rows={cu.table.filter((r) => Number(r.clusters) > 1)} k="ARI_vs_archetypes" label="algorithm" color={() => '#3cf08f'} max={1} />}
          </Card>
          <Card area="Frequent patterns" algos="Apriori · FP-Growth · DHP · DIC · Eclat · Partition · A-Close and CHARM (closed) · Pincer-Search and GenMax (maximal) · longest itemsets · PrefixSpan"
            where="Which traits and career paths did past signings share?" />
          <Card area="Genetic algorithms" algos="Binary encoding · roulette, rank and tournament selection · one-point, two-point and uniform crossover · bit-flip mutation · elitism · random-search baseline · exact ILP"
            where="The budget rebuild: how often each setup finds the true optimum.">
            {ga && (
              <table className="w-full text-center font-mono text-[14px]">
                <thead><tr className="text-mute"><th></th>{['one-point', 'two-point', 'uniform'].map((c) => <th key={c} className="pb-1 font-normal">{c}</th>)}</tr></thead>
                <tbody>{['roulette', 'rank', 'tournament'].map((s) => (
                  <tr key={s}><td className="pr-2 text-left text-mute">{s}</td>{['one-point', 'two-point', 'uniform'].map((c) => { const v = cell(s, c); return <td key={c} className="p-0.5"><div className="rounded-[2px] py-1.5 text-pitch" style={{ background: `rgb(60 240 143 / ${0.25 + 0.75 * (v - 0.85) / 0.15})` }}>{Math.round(v * 100)}%</div></td> })}</tr>
                ))}</tbody>
              </table>
            )}
          </Card>
          <Card span="md:col-span-2 xl:col-span-1" area="Big Data systems" algos="PySpark 4 · Parquet lake · Spark MLlib · GraphFrames · Structured Streaming with Count-Min Sketch · DuckDB SQL · dashboards (Streamlit, this site)"
            where="Every mining task ran in Spark. This site is the dashboard." />
          <Card area="Beyond the course" algos="LambdaMART learning-to-rank · discrete-time hazard and Cox PH · split conformal prediction · causal forest · hedonic pricing · counterfactual attacks · integer programming · SHAP"
            where="Ranking, survival, guaranteed list sizes, pricing and the exact optimum." wide />
        </div>
      </div>
    </section>
  )
}
