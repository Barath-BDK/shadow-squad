import { useEffect, useState } from 'react'
import { PitchField } from '@/components/PitchField'
import { useKickoff } from '@/components/Kickoff'
import { BoardLink, Hero, Nav, TabLink, TEAM } from '@/sections/Hero'
import { Overview } from '@/sections/Overview'
import { How } from '@/sections/How'
import { Evidence } from '@/sections/Evidence'
import { Methods } from '@/sections/Methods'
import { Board } from '@/board/Board'
import { loadIndex, loadMetrics, type Index, type Metrics } from '@/lib/data'
import { scrollToId, useLenis } from '@/lib/motion'
import { GoCtx, PAGES, pageFromPath, type Page } from '@/lib/nav'

export default function App() {
  useLenis()
  const [index, setIndex] = useState<Index | null>(null); const [metrics, setMetrics] = useState<Metrics | null>(null)
  useEffect(() => { loadIndex().then(setIndex).catch(() => {}); loadMetrics().then(setMetrics).catch(() => {}) }, [])
  const [page, setPage] = useState<Page>(() => pageFromPath())
  const { go, overlay } = useKickoff(page, setPage)
  useEffect(() => { const pop = () => go(pageFromPath(), false); addEventListener('popstate', pop); return () => removeEventListener('popstate', pop) }, [go])
  useEffect(() => { document.title = page === 'home' ? 'Shadow Squad · ASBD project: who leaves, who replaces them' : `${PAGES.find((p) => p.id === page)?.label} · Shadow Squad` }, [page])
  const [toBoard] = useState(() => location.pathname.startsWith('/board') || location.hash === '#board') // old /board links and /#board land on the board
  useEffect(() => {
    if (!toBoard) return
    if (location.pathname !== '/') history.replaceState(null, '', `/${location.search}`)
    const t = setTimeout(() => scrollToId('board'), 600); return () => clearTimeout(t)
  }, [toBoard])
  const i = PAGES.findIndex((p) => p.id === page); const next = PAGES[i + 1]
  const big = 'font-display text-[clamp(40px,6vw,80px)] font-black uppercase leading-none'

  return (
    <GoCtx.Provider value={go}>
      <div className="grain relative min-h-screen text-chalk">
        <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[60] focus:rounded-sm focus:bg-signal focus:px-3 focus:py-2 focus:text-pitch">Skip to content</a>
        <PitchField />
        <Nav page={page} />
        <main id="main" className={page === 'home' ? '' : 'pt-14'}>
          {page === 'home' && <><Hero index={index} metrics={metrics} /><Board index={index} /><Overview m={metrics} /></>}
          {page === 'pipeline' && <How m={metrics} />}
          {page === 'results' && <Evidence m={metrics} />}
          {page === 'topics' && <Methods m={metrics} />}
          {page !== 'home' && (
            <div className="px-5 pb-20 md:px-8">
              <div className="mx-auto grid max-w-[1320px] gap-px overflow-hidden rounded-sm border border-line bg-line md:grid-cols-2">
                <BoardLink className="group flex items-end justify-between gap-6 bg-pitch/85 p-6 backdrop-blur-sm">
                  <span><span className="font-mono text-[12px] uppercase tracking-[0.14em] text-signal">01 · Overview</span><span className={`${big} mt-2 block text-chalk/70 transition-colors group-hover:text-chalk`}>Back to the board</span></span>
                  <span className={`${big} text-signal transition-transform group-hover:-translate-y-1`}>↑</span>
                </BoardLink>
                <TabLink to={next?.id ?? 'home'} className="group flex items-end justify-between gap-6 bg-pitch/85 p-6 backdrop-blur-sm">
                  <span><span className="font-mono text-[12px] uppercase tracking-[0.14em] text-signal">{next ? `Next · ${next.n}` : 'Full time · 01'}</span><span className={`${big} mt-2 block text-chalk/70 transition-colors group-hover:text-chalk`}>{next ? next.title : 'Overview'}</span></span>
                  <span className={`${big} text-signal transition-transform group-hover:translate-x-2`}>→</span>
                </TabLink>
              </div>
            </div>
          )}
        </main>
        <footer className="border-t border-line px-5 py-10 md:px-8">
          <div className="mx-auto flex max-w-[1320px] flex-wrap items-end justify-between gap-6">
            <div>
              <div className="font-display text-[64px] font-black uppercase leading-none text-chalk/90">Shadow<span className="text-signal">squad</span></div>
              <p className="mt-2 text-[13.5px] text-mute">Analysis and Systems of Big Data · IIITDM Kancheepuram · end-semester project</p>
              <p className="mt-1 text-[13.5px] text-mute">{TEAM.join(' · ')}</p>
              <nav aria-label="Footer" className="mt-4 flex flex-wrap gap-x-5 gap-y-2 font-mono text-[12px] text-mute">
                <TabLink to="home" className="hover:text-chalk">Overview</TabLink>
                {PAGES.map((p) => <TabLink key={p.id} to={p.id} className="hover:text-chalk">{p.label}</TabLink>)}
              </nav>
            </div>
            <p className="max-w-[52ch] font-mono text-[11px] leading-relaxed text-mute">Data: FBref, Understat and Transfermarkt public dumps. Market values are crowd estimates. Lists are research output, not transfer advice. {index && `Data files built ${index.generated}.`}</p>
          </div>
        </footer>
        {overlay}
      </div>
    </GoCtx.Provider>
  )
}
