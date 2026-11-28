import { createContext, useContext } from 'react'

// The site is five tabs: the home page (hero + programme) and one page per section, each at its own path.
export const PAGES = [
  { id: 'board', label: 'Board', n: '01', title: 'The board' },
  { id: 'how', label: 'How it works', n: '02', title: 'How it works' },
  { id: 'evidence', label: 'Evidence', n: '03', title: 'Evidence' },
  { id: 'methods', label: 'Course map', n: '04', title: 'Course map' },
] as const
export type Page = 'home' | (typeof PAGES)[number]['id']
export const pageFromPath = (path = location.pathname): Page => PAGES.find((p) => path.replace(/\/+$/, '') === `/${p.id}`)?.id ?? 'home'

export const GoCtx = createContext<(p: Page) => void>(() => {})
export const useGo = () => useContext(GoCtx)
