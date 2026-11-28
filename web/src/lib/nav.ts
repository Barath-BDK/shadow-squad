import { createContext, useContext } from 'react'

// The home page is the project overview with the board on it; the three tabs hold the detail behind it.
export const PAGES = [
  { id: 'pipeline', label: 'Pipeline', n: '02', title: 'Pipeline' },
  { id: 'results', label: 'Results', n: '03', title: 'Results' },
  { id: 'topics', label: 'Course topics', n: '04', title: 'Course topics' },
] as const
export type Page = 'home' | (typeof PAGES)[number]['id']
export const pageFromPath = (path = location.pathname): Page => PAGES.find((p) => path.replace(/\/+$/, '') === `/${p.id}`)?.id ?? 'home'

export const GoCtx = createContext<(p: Page) => Promise<void> | void>(() => {})
export const useGo = () => useContext(GoCtx)
