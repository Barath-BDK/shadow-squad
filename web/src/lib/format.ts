export const eur = (v: number | null | undefined) => (v == null ? '-' : v < 1e7 ? `€${(v / 1e6).toFixed(1)}m` : `€${Math.round(v / 1e6)}m`)
export const pct = (v: number | null | undefined, d = 0) => (v == null ? '-' : `${(v * 100).toFixed(d)}%`)
export const initials = (n: string) => n.replace(/-/g, ' ').split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase()
export const surname = (n: string) => { const p = n.split(' '); return p[p.length - 1].slice(0, 12) }
export const seasonLabel = (s: string | number) => (s === 'live' ? 'Now · after 2025-26' : `${s}-${String(Number(s) + 1).slice(2)}`)
export const LEAGUE_COLOR: Record<string, string> = { 'Premier League': '#b48cff', 'La Liga': '#ff9a5a', Bundesliga: '#ff6b6b', 'Serie A': '#5fb3ff', 'Ligue 1': '#3cf08f' }
export const POS_NAME: Record<string, string> = { GK: 'Goalkeeper', LB: 'Left-back', CB: 'Centre-back', RB: 'Right-back', CDM: 'Defensive mid', CM: 'Central mid', CAM: 'Attacking mid', LW: 'Left winger', ST: 'Striker', RW: 'Right winger' }
// Transfermarkt labels that say more than the ten map positions do
const ALT: Record<string, string> = { 'Left Midfield': 'Left midfield', 'Right Midfield': 'Right midfield', 'Second Striker': 'Second striker' }
export const posText = (s: { pos: string; role?: string | null; detail?: string | null; xy?: unknown }) =>
  [POS_NAME[s.pos] ?? s.pos, s.detail && ALT[s.detail] && `also ${ALT[s.detail]}`, s.role && s.role !== s.pos && `playing ${s.role} here`, s.xy === null && 'on the bench'].filter(Boolean).join(', ')
