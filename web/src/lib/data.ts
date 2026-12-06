// Static JSON written by tools/export_web.py. Nothing is computed on a server.
export type ClubRef = { slug: string; club: string; league: string; events?: number }
export type Index = { live: ClubRef[]; backtest: Record<string, ClubRef[]>; generated: string }

export type Cand = {
  id: number; name: string; club: string; league: string; pos: string; age: number | null; value: number | null
  rank: number; lo: number; hi: number; why: string; patterns?: string | null; parts?: Record<string, number | null>
  minutes: number | null; composite: number | null; contract?: string | null
  z: (number | null)[]; zt?: (number | null)[]; spark: [number, number][] | null; signed?: boolean
}
export type Real = { id: number; name: string; from: string; fee: number | null; in_pool: boolean; rank: number | null; pool?: number }
export type Starter = {
  id: number; name: string; pos: string; age: number | null; minutes: number | null; value: number | null
  risk: number | null; left?: boolean; contract?: string | null; composite: number | null; z?: (number | null)[]; spark: [number, number][] | null
  xy?: [number, number] | null; role?: string | null; detail?: string | null // spot on the map, the one of ten positions he fills there, Transfermarkt's own label
}
export type List = { cands: Cand[]; real: Real[]; z: (number | null)[] }
export type ClubFile = { mode: 'live' | 'backtest'; club: string; league: string; season?: number; zlabels: string[]; squad: Starter[]; lists: Record<string, List>; model?: string
  formation?: string; gk?: { id: number; name: string; minutes: number } | null; open?: [string, number, number][] }

const cache = new Map<string, Promise<unknown>>()
function get<T>(url: string): Promise<T> {
  if (!cache.has(url)) cache.set(url, fetch(url).then((r) => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.json() }))
  return cache.get(url) as Promise<T>
}

export const loadIndex = () => get<Index>('/data/index.json')
export const loadMetrics = () => get<Metrics>('/data/metrics.json')

export async function loadClub(season: string, slug: string): Promise<ClubFile> {
  if (season === 'live') {
    const raw = await get<Omit<ClubFile, 'lists'> & { lists: Record<string, Cand[]> }>(`/data/live/${slug}.json`)
    const z = Object.fromEntries(raw.squad.map((s) => [String(s.id), s.z ?? []]))
    return { ...raw, lists: Object.fromEntries(Object.entries(raw.lists).map(([k, c]) => [k, { cands: c, real: [], z: z[k] }])) }
  }
  return get<ClubFile>(`/data/backtest/${season}/${slug}.json`)
}

type Row = Record<string, number | string | null>
export type Metrics = {
  engine_v2: { queries: number; table: Row[]; ci: Record<string, Record<string, [number, number]>>; tests: Record<string, Record<string, [number, number]>>; recall10_by_season: Row[] } | null
  classifiers: { rows: number; base_rate: number; summary: Row[]; k_tiers: number; kmeans_ari: number; rules_depth3_entropy: string } | null
  similarity: Row[] | null
  clustering: { players: number; position: string; table: Row[]; 'fcm_hybrid_share_0.6': number; pca_variance: number } | null
  ga_operators: { instances: number; seeds: number; grid: Row[]; mutation: Row[]; random_search: { success: number; mean_quality_vs_opt: number }; search_space: number; evaluations: number } | null
  live_backtest: Row[]; live_queries: number; summer_2026: Row[]; summer_2026_n: number
  psi: { by_feature: Record<string, number>; flagged_over_0_2?: string[]; max: number }
  master: Row[]
  lake: { lake_rows: Record<string, number>; match_rate_900: number; player_seasons: number; seasons: string }
  live_data: { player_seasons: number; seasons: string; events: number; signings: number }
  portfolio: Record<string, { n: number; mean_return: number; mean_return_ci: [number, number]; hit_rate: number; sharpe: number }>
  translation: Record<string, number>
}
