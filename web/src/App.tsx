import { useEffect, useState } from 'react'
import { PitchField } from '@/components/PitchField'
import { Hero, Nav } from '@/sections/Hero'
import { How } from '@/sections/How'
import { Evidence } from '@/sections/Evidence'
import { Methods } from '@/sections/Methods'
import { Board } from '@/board/Board'
import { loadIndex, loadMetrics, type Index, type Metrics } from '@/lib/data'
import { useLenis } from '@/lib/motion'

export default function App() {
  useLenis()
  const [index, setIndex] = useState<Index | null>(null); const [metrics, setMetrics] = useState<Metrics | null>(null)
  useEffect(() => { loadIndex().then(setIndex).catch(() => {}); loadMetrics().then(setMetrics).catch(() => {}) }, [])
  return (
    <div className="grain relative min-h-screen text-chalk">
      <a href="#board" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[60] focus:rounded-sm focus:bg-signal focus:px-3 focus:py-2 focus:text-pitch">Skip to the board</a>
      <PitchField />
      <Nav />
      <main>
        <Hero index={index} metrics={metrics} />
        <Board index={index} />
        <How m={metrics} />
        <Evidence m={metrics} />
        <Methods m={metrics} />
      </main>
      <footer className="border-t border-line px-5 py-10 md:px-8">
        <div className="mx-auto flex max-w-[1320px] flex-wrap items-end justify-between gap-6">
          <div>
            <div className="font-display text-[64px] font-black uppercase leading-none text-chalk/90">Shadow<span className="text-signal">squad</span></div>
            <p className="mt-2 text-[13.5px] text-mute">Analysis and Systems of Big Data · IIITDM Kancheepuram · end-semester project</p>
          </div>
          <p className="max-w-[52ch] font-mono text-[11px] leading-relaxed text-mute">Data: FBref, Understat and Transfermarkt public dumps. Market values are crowd estimates. Lists are research output, not transfer advice. {index && `Data files built ${index.generated}.`}</p>
        </div>
      </footer>
    </div>
  )
}
