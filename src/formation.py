"""Ten display positions, a real formation for a squad, and the club's goalkeeper.
Display only: the engine keeps its seven fine positions (common.FINE_POS), which merge left and right and leave out keepers.
Source: the Transfermarkt players and appearances files (data/transfermarkt, see fetch_data.sh)."""
import glob, os
import numpy as np, pandas as pd
from scipy.optimize import linear_sum_assignment
from common import ROOT

POS10 = {'Goalkeeper': 'GK', 'Left-Back': 'LB', 'Right-Back': 'RB', 'Centre-Back': 'CB', 'Defensive Midfield': 'CDM', 'Central Midfield': 'CM', 'Attacking Midfield': 'CAM',
         'Left Winger': 'LW', 'Left Midfield': 'LW', 'Right Winger': 'RW', 'Right Midfield': 'RW', 'Centre-Forward': 'ST', 'Second Striker': 'ST'}
POS10_NAME = {'GK': 'Goalkeeper', 'LB': 'Left-back', 'CB': 'Centre-back', 'RB': 'Right-back', 'CDM': 'Defensive mid', 'CM': 'Central mid', 'CAM': 'Attacking mid', 'LW': 'Left winger', 'ST': 'Striker', 'RW': 'Right winger'}

# Pitch coordinates: x 0 = left touchline .. 1 = right, y 0 = the goal we attack .. 1 = our own goal.
GK_XY = (0.5, 0.92)
BACK4 = [('LB', .14, .72), ('CB', .38, .78), ('CB', .62, .78), ('RB', .86, .72)]
FORMATIONS = {
    '4-3-3': BACK4 + [('CDM', .5, .635), ('CM', .29, .46), ('CM', .71, .46), ('LW', .16, .22), ('ST', .5, .14), ('RW', .84, .22)],
    '4-2-3-1': BACK4 + [('CDM', .36, .58), ('CDM', .64, .58), ('LW', .16, .34), ('CAM', .5, .37), ('RW', .84, .34), ('ST', .5, .13)],
    '4-4-2': BACK4 + [('LW', .13, .45), ('CM', .38, .51), ('CM', .62, .51), ('RW', .87, .45), ('ST', .37, .15), ('ST', .63, .15)],
}
# How badly a player of one position fits a slot of another (0 = his own position). Unlisted pairs are a poor fit (2.5);
# an attacker is never asked to defend, nor a midfielder to play full-back (both cost more than leaving the slot open).
NEAR = {('CDM', 'CM'): .2, ('CM', 'CAM'): .4, ('LW', 'RW'): .5, ('LB', 'RB'): .6, ('LW', 'CAM'): .8, ('RW', 'CAM'): .8, ('LW', 'ST'): .9, ('RW', 'ST'): .9, ('CDM', 'CAM'): .9,
        ('CB', 'CDM'): 1., ('CAM', 'ST'): 1., ('LB', 'CB'): 1.2, ('RB', 'CB'): 1.2, ('LB', 'LW'): 1.2, ('RB', 'RW'): 1.2, ('CDM', 'LB'): 3.5, ('CDM', 'RB'): 3.5, ('CM', 'LB'): 3.5, ('CM', 'RB'): 3.5}
ATT, DEF = {'LW', 'RW', 'ST', 'CAM'}, {'LB', 'CB', 'RB'}
def misfit(p, s):
    if p == s: return 0.
    if p in ATT and s in DEF: return 4.
    return NEAR.get((p, s), NEAR.get((s, p), 2.5))
PRIOR = {'4-3-3': 0., '4-2-3-1': .3, '4-4-2': .6}      # all else equal, the shape most top clubs play
OPEN = 3.0                                               # cost of leaving a slot empty


def line_up(pos, minutes):
    """Choose the formation the squad fills best and give each slot one player (Hungarian assignment).
    The cost of a player in a slot is his misfit plus up to 1.5 for playing fewer minutes than the club's most-used player,
    so regulars start in their own positions and the rest go to the bench. A slot no one fits stays open.
    Returns (formation, slot index per player with -1 = bench, indices of open slots)."""
    m = np.asarray(minutes, float); w = 1.5 * (1 - m / max(np.nanmax(m), 1)) if len(m) else m; n = len(pos)
    best = None
    for name, slots in FORMATIONS.items():
        C = np.array([[misfit(p, s) + w[i] for s, _, _ in slots] for i, p in enumerate(pos)]).reshape(n, len(slots))
        C = np.vstack([C, np.full((len(slots), len(slots)), OPEN)])      # one "leave it open" row per slot
        r, c = linear_sum_assignment(C); cost = C[r, c].sum() + PRIOR[name]
        if best is None or cost < best[0] - 1e-9: best = (cost, name, r, c)
    _, name, r, c = best; slot = np.full(n, -1); keep = r < n; slot[r[keep]] = c[keep]
    return name, slot, sorted(c[~keep].tolist())


class TM:
    """Transfermarkt positions (with the side) and goalkeeper minutes."""
    def __init__(self):
        f = lambda n: sorted(glob.glob(os.path.join(ROOT, 'data', 'transfermarkt', n + '.csv*')))[0]
        self.pl = pd.read_csv(f('players'), usecols=['player_id', 'name', 'sub_position', 'foot']).set_index('player_id')
        self.pos = self.pl['sub_position'].map(POS10)
        gk = set(self.pos.index[self.pos == 'GK'])
        a = pd.read_csv(f('appearances'), usecols=['player_id', 'player_club_id', 'date', 'player_name', 'minutes_played'])
        a = a[a['player_id'].isin(gk)].copy(); d = pd.to_datetime(a['date']); a['season'] = d.dt.year - (d.dt.month < 7)      # a season runs July to June
        g = a.groupby(['player_club_id', 'season', 'player_id']).agg(minutes=('minutes_played', 'sum'), name=('player_name', 'last')).reset_index()
        self.gk = g.sort_values('minutes').groupby(['player_club_id', 'season']).tail(1).set_index(['player_club_id', 'season'])

    def pos10(self, player_id, fine_pos=None):
        """Ten-position code; if Transfermarkt has no sub-position, fall back on the engine's fine position and the stronger foot."""
        p = self.pos.get(player_id)
        if isinstance(p, str): return p
        left = self.pl['foot'].get(player_id) == 'left'
        return {'FB': 'LB' if left else 'RB', 'W': 'LW' if left else 'RW', 'DM': 'CDM', 'AM': 'CAM'}.get(fine_pos, fine_pos)

    def detail(self, player_id):
        """Transfermarkt's own position label (e.g. Left Midfield, Second Striker), kept next to the ten-position code."""
        v = self.pl['sub_position'].get(player_id); return v if isinstance(v, str) else None

    def keeper(self, club_id, season):
        """The goalkeeper with the most minutes for the club that season (all competitions), or None."""
        try: r = self.gk.loc[(int(club_id), int(season))]
        except KeyError: return None
        return {'id': int(r['player_id']), 'name': r['name'], 'minutes': int(r['minutes'])}


def draw(ax, players, formation, gk=None, title=None, open_=(), risk=True):
    """Draw a line-up on a matplotlib axis. players: dicts with name, pos (the map position), xy (None = bench) and risk; open_: (pos, x, y) slots no regular fits."""
    from matplotlib.patches import Rectangle, Circle
    ax.set_xlim(-.04, 1.04); ax.set_ylim(1.16, -.04); ax.set_aspect(1.1); ax.axis('off')
    ln = dict(fill=False, ec='#9fd3b0', lw=1)
    ax.add_patch(Rectangle((0, 0), 1, 1, fc='#0b2416', ec='#9fd3b0', lw=1.2)); ax.plot([0, 1], [.5, .5], color='#9fd3b0', lw=1); ax.add_patch(Circle((.5, .5), .1, **ln))
    for y0 in (0, .84): ax.add_patch(Rectangle((.25, y0), .5, .16, **ln)); ax.add_patch(Rectangle((.4, 0 if y0 == 0 else .945), .2, .055, **ln))
    def dot(x, y, label, sub, k, edge='#3cf08f', side=False):
        ax.scatter([x], [y], s=430, c=[(0.235, 0.94, 0.56, 0.12 + 0.85 * k)], edgecolors=edge, linewidths=1.3, zorder=3)
        ax.text(x, y, label, ha='center', va='center', fontsize=7.5, color='#03130a' if k > .5 else '#e8f0ea', fontweight='bold', zorder=4)
        if side: ax.text(x + .065, y, sub, ha='left', va='center', fontsize=7.5, color='#dfe9e2', zorder=4)
        else: ax.text(x, y + .065, sub, ha='center', va='top', fontsize=7.5, color='#dfe9e2', zorder=4)
    if gk: dot(*GK_XY, 'GK', gk['name'].split()[-1], 0, edge='#e8f0ea', side=True)
    bench = []
    for p in players:
        if p.get('xy') is None: bench.append(p); continue
        dot(p['xy'][0], p['xy'][1], p['pos'], p['name'].split()[-1], (p.get('risk') or 0) if risk else 0)
    for pos, x, y in open_:
        ax.scatter([x], [y], s=430, facecolors='none', edgecolors='#9fb3a6', linestyles='--', linewidths=1.1, zorder=3); ax.text(x, y, pos, ha='center', va='center', fontsize=7.5, color='#9fb3a6', zorder=4)
    if bench: ax.text(.5, 1.06, 'Bench: ' + ', '.join(f"{b['name'].split()[-1]} ({b['pos']})" for b in bench), ha='center', va='top', fontsize=7, color='#444', wrap=True)
    ax.set_title(f"{title}  ·  {formation}" if title else formation, fontsize=9.5)
