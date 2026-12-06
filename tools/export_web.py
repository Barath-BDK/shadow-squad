"""Precompute everything the website shows into static JSON (web/public/data). The site is then plain files: no Python at request time.
Run: .venv/Scripts/python tools/export_web.py   (--formation-only re-does just the positions and line-ups; full run about 15 minutes; backtest lists for every elite club, 2020-2024, every starter)"""
import sys, os, json, re, time, unicodedata; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, pandas as pd
import engine as E, viz
from common import ROOT, MID

OUT = os.path.join(ROOT, 'web', 'public', 'data'); os.makedirs(f'{OUT}/live', exist_ok=True); os.makedirs(f'{OUT}/backtest', exist_ok=True)
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in unicodedata.normalize('NFKD', str(s).lower()) if not unicodedata.combining(c))).strip('-')
def num(v, d=1):
    return None if v is None or (isinstance(v, float) and not np.isfinite(v)) or pd.isna(v) else round(float(v), d)
def clean(o):      # browsers reject the NaN that json.dump writes
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, float) and not np.isfinite(o): return None
    return o
def dump(path, obj):
    with open(path, 'w', encoding='utf-8') as f: json.dump(clean(obj), f, ensure_ascii=False, separators=(',', ':'), allow_nan=False)

VH = pd.read_parquet(E.L('value_history.parquet')); VH['y'] = VH['date'].dt.year + (VH['date'].dt.month - 1) / 12
VHG = {pid: g.sort_values('date') for pid, g in VH.groupby('player_id')}
def spark(pid):
    g = VHG.get(int(pid))
    if g is None or len(g) < 3: return None
    g = g.groupby(g['date'].dt.year).last()      # one point per year keeps the files small
    return [[round(float(a), 2), int(b)] for a, b in zip(g['y'], g['value'])]

def export_lists():
    """Live and backtest club files (the slow part) and the index of clubs."""
    SQ = pd.read_parquet(E.L('live_squads.parquet')); SL = pd.read_parquet(E.L('live_shortlists.parquet')); ZL = [c for c in SL.columns if c.startswith('z_')]
    live_idx = []
    for club, sq in SQ.groupby('club'):
        lists = {}
        for r in sq.itertuples():
            X = SL[SL['qid'] == r.qid].sort_values('rank')
            lists[str(r.player_id)] = [{'id': int(c.player_id), 'name': c.name, 'club': c.club, 'league': c.league, 'pos': c.fine_pos, 'age': num(c.age_today), 'value': num(c.value, 0), 'rank': int(c.rank), 'lo': int(c.rank_lo), 'hi': int(c.rank_hi),
                                         'why': c.reasons, 'contract': None if pd.isna(c.contract_until) else str(c.contract_until)[:10], 'minutes': num(c.minutes, 0), 'composite': num(c.composite), 'z': [num(getattr(c, z), 2) for z in ZL], 'spark': spark(c.player_id)} for c in X.itertuples()]
        squad = [{'id': int(r.player_id), 'name': r.name, 'pos': r.fine_pos, 'age': num(r.age_today), 'minutes': num(r.minutes, 0), 'value': num(r.value, 0), 'risk': num(r.risk, 3), 'contract': None if pd.isna(r.contract_until) else str(r.contract_until)[:10],
                  'composite': num(r.composite), 'z': [num(getattr(r, z), 2) for z in ZL], 'spark': spark(r.player_id)} for r in sq.sort_values('minutes', ascending=False).itertuples()]
        s = slug(club); live_idx.append({'slug': s, 'club': club, 'league': sq['league'].iat[0]})
        dump(f'{OUT}/live/{s}.json', {'mode': 'live', 'club': club, 'league': sq['league'].iat[0], 'zlabels': [z[2:] for z in ZL], 'squad': squad, 'lists': lists})
    print('live clubs', len(live_idx))

    # backtest
    lake = E.Lake(); models = E.load_models(); F = lake.F; EV = pd.read_parquet(E.L('replacement_events')); first = min(k for k in models if k != 'all')
    bt_idx = {}; t0 = time.time(); n = 0
    for t in sorted(y for y in F.loc[F['elite_club'], 'yr'].unique() if y >= first):
        os.makedirs(f'{OUT}/backtest/{t}', exist_ok=True); s_ = F[F['elite_club'] & (F['yr'] == t) & (F['min_num'] >= MID['ELITE_MIN_MIN'])]; bt_idx[int(t)] = []
        for club, sq in s_.groupby('squad'):
            sq = sq.sort_values('min_num', ascending=False).head(14); ev = EV[(EV['t'] == t) & (EV['C'] == int(sq['club_id'].iat[0]))]; gone = set(ev['S']); lists = {}
            for r in sq.itertuples():
                X = viz.shortlist(lake, models, int(r.club_id), int(t), int(r.player_id), r.fine_pos); si = lake.idx[(int(r.player_id), int(t))]; zs = lake.zraw(lake.RAWV[[si]], [r.fine_pos], t)[0]
                rows = []
                for c in X.itertuples():
                    xi = lake.idx[(int(c.player_id), int(t))]; zr = lake.zraw(lake.RAWV[[xi]], [r.fine_pos], t)[0]; ztr = lake.zraw(np.array([[getattr(c, 'tr_' + m) for m in E.MET]], float), [r.fine_pos], t)[0]
                    rows.append({'id': int(c.player_id), 'name': c.player, 'club': c.squad, 'league': c.comp, 'pos': c.fine_pos, 'age': num(c.age), 'value': num(c.value, 0), 'rank': int(c.rank), 'lo': int(c.rank_lo), 'hi': int(c.rank_hi),
                                 'why': c.why, 'patterns': c.patterns or None, 'parts': {k: num(getattr(c, 'pct_' + k), 3) for k in E.BLEND}, 'minutes': num(c.min_num, 0), 'composite': num(c.composite_perf_index),
                                 'z': [num(v, 2) for v in np.clip(zr, -3, 3)], 'zt': [num(v, 2) for v in np.clip(ztr, -3, 3)], 'spark': spark(c.player_id), 'signed': bool(((ev['S'] == r.player_id) & (ev['N'] == c.player_id)).any())})
                real = [{'id': int(e.N), 'name': e.N_name, 'from': e.N_from, 'fee': num(e.fee, 0), 'in_pool': bool(e.N_in_pool), 'rank': next((int(x['rank']) for x in rows if x['id'] == int(e.N)), None) if e.N_in_pool else None} for e in ev[ev['S'] == r.player_id].itertuples()]
                if real and any(x['rank'] is None and x['in_pool'] for x in real):      # signing ranked outside the top 15: look up his full rank
                    full = E.rank(lake, models, int(r.club_id), int(t), int(r.player_id), r.fine_pos, top=10 ** 6)
                    for x in real:
                        if x['rank'] is None and x['in_pool']: hit = np.flatnonzero(full['player_id'].to_numpy() == x['id']); x['rank'] = int(hit[0]) + 1 if len(hit) else None; x['pool'] = len(full)
                lists[str(r.player_id)] = {'cands': rows, 'real': real, 'z': [num(v, 2) for v in np.clip(zs, -3, 3)]}
                n += 1
            squad = [{'id': int(r.player_id), 'name': r.player, 'pos': r.fine_pos, 'age': num(r.age_num), 'minutes': num(r.min_num, 0), 'value': num(r.value, 0), 'left': bool(r.player_id in gone), 'risk': 1.0 if r.player_id in gone else 0.0,
                      'composite': num(r.composite_perf_index), 'spark': spark(r.player_id)} for r in sq.itertuples()]
            s = slug(club); bt_idx[int(t)].append({'slug': s, 'club': club, 'league': sq['comp'].iat[0], 'events': int(len(gone))})
            dump(f'{OUT}/backtest/{t}/{s}.json', {'mode': 'backtest', 'season': int(t), 'club': club, 'league': sq['comp'].iat[0], 'zlabels': E.MET, 'squad': squad, 'lists': lists, 'model': f'trained on summers before {t + 1}'})
        print(f'{t}: {len(bt_idx[int(t)])} clubs, {n} lists so far, {time.time() - t0:.0f} s', flush=True)
    dump(f'{OUT}/index.json', {'live': sorted(live_idx, key=lambda d: (d['league'], d['club'])), 'backtest': {k: sorted(v, key=lambda d: (d['league'], d['club'])) for k, v in bt_idx.items()}, 'generated': time.strftime('%Y-%m-%d')})
    print('done', n, 'lists', round(time.time() - t0), 's')


# ---------------- headline numbers and methods (read from outputs/metrics.json, never typed) ----------------
def export_metrics():
    M = json.load(open(f'{ROOT}/outputs/metrics.json')); master = pd.read_csv(f'{ROOT}/outputs/master_results.csv', encoding='utf-8-sig')
    dump(f'{OUT}/metrics.json', {'engine_v2': M.get('phase7', {}).get('engine_v2'), 'classifiers': M.get('phase7', {}).get('classifiers'), 'similarity': M.get('phase7', {}).get('similarity'), 'clustering': M.get('phase7', {}).get('clustering'),
                                 'ga_operators': M.get('phase7', {}).get('ga_operators'), 'live_backtest': M['live']['backtest']['table'], 'live_queries': M['live']['backtest']['test_queries'], 'summer_2026': M['live']['summer_2026']['table'],
                                 'summer_2026_n': M['live']['summer_2026']['queries'], 'psi': M['live']['psi'], 'master': master[['method', 'median_rank', 'recall@5', 'recall@10', 'recall@25', 'recall@50', 'MRR']].round(4).to_dict('records'),
                                 'lake': {k: M['phase1'][k] for k in ('lake_rows', 'match_rate_900', 'player_seasons', 'seasons')}, 'live_data': {k: M['live']['data'][k] for k in ('player_seasons', 'seasons', 'events', 'signings')},
                                 'portfolio': M['phase4b']['A']['portfolios'], 'translation': {**M['phase4']['translation']['mean_scaled_mae'], 'movers': M['phase4']['translation']['movers']}})


def export_formation():
    """Ten positions (with the side), a formation and the club's goalkeeper, written into every club file in place (seconds, not minutes)."""
    import glob, formation as FM
    tm = FM.TM(); cid = {}
    for c, i in pd.read_parquet(E.L('live_squads.parquet')).groupby('club')['club_id'].first().items(): cid[(slug(c), 'live')] = int(i)
    for r in pd.read_parquet(E.L('features'), columns=['squad', 'yr', 'club_id']).drop_duplicates(['squad', 'yr']).itertuples(): cid[(slug(r.squad), int(r.yr))] = int(r.club_id)
    files = [(f, 'live', 2025) for f in glob.glob(f'{OUT}/live/*.json')] + [(f, int(os.path.basename(os.path.dirname(f))), int(os.path.basename(os.path.dirname(f)))) for f in glob.glob(f'{OUT}/backtest/*/*.json')]
    seen = {}
    for f, key, season in files:
        d = json.load(open(f, encoding='utf-8')); sq = d['squad'] = [s for s in d['squad'] if s['pos'] != 'GK']      # keepers are added back below
        for s in sq: s['pos'] = tm.pos10(s['id'], s['pos'])
        form, slot, empty = FM.line_up([s['pos'] for s in sq], [s['minutes'] or 0 for s in sq]); slots = FM.FORMATIONS[form]
        for s, k in zip(sq, slot):      # pos = his own position, role = the one of the ten he fills on the map, detail = Transfermarkt's own label
            s['xy'] = [slots[k][1], slots[k][2]] if k >= 0 else None; s['role'] = slots[k][0] if k >= 0 else None; s['detail'] = tm.detail(s['id'])
        for L_ in d['lists'].values():
            for c in (L_ if isinstance(L_, list) else L_['cands']): c['pos'] = tm.pos10(c['id'], c['pos'])
        c_id = cid.get((slug(d['club']), key)); d['formation'] = form; d['open'] = [[slots[k][0], slots[k][1], slots[k][2]] for k in empty]; d['gk'] = tm.keeper(c_id, season) if c_id else None
        if c_id: add_keeper(d, c_id, season, key == 'live')
        dump(f, d); seen[form] = seen.get(form, 0) + 1
    print('formations', seen, '| clubs without a keeper:', sum(1 for f, _, _ in files if json.load(open(f, encoding='utf-8'))['gk'] is None))


_K = {}
def add_keeper(d, club_id, t, live):
    """Put the club's starting keeper on the pitch as a selectable player, with a replacement list from the keeper model (src/keepers.py)."""
    import formation as FM, keepers as KP
    if not _K:
        _K['k'] = K = KP.Keepers(); _K['E'] = K.events(); _K['S'] = S = K.risk_table(); _K['m'] = {}
        _K['risk'] = K.risk_fit(S[S['season'] <= 2024]); _K['S'] = S.set_index(['club_id', 'season'])
    K, E, S = _K['k'], _K['E'], _K['S']
    st = K.starter(club_id, t)
    if st is None: return
    pid = int(st['player_id']); models = _K['m'].setdefault(t, K.models_for(E, t))
    P = K.rank(club_id, t, models, top=10 ** 6)
    if live: P = P[P['player_id'].map(K.pl['current_club_id']) == P['club_id']]      # still at the same club after the summer-2026 moves
    P = P.copy(); P['rank'] = np.arange(1, len(P) + 1); top = P.head(15)
    age = (lambda ids: K._age(ids, None, at='2026-11-14')) if live else (lambda ids: K._age(ids, np.full(len(ids), t)))
    risk_row = S.loc[(club_id, t)] if (club_id, t) in S.index else None
    risk = float(_K['risk'].predict_proba(pd.DataFrame([risk_row[KP.RISK].astype(float)]))[0, 1]) if live and risk_row is not None else None
    nxt = K.starter(club_id, t + 1) if not live else None; left = bool(risk_row is not None and risk_row['gone']) if not live else None
    new = int(nxt['player_id']) if nxt is not None and int(nxt['player_id']) != pid and nxt['minutes'] >= KP.POOL_MIN else None
    cands = []
    for c, a_ in zip(top.itertuples(), age(top['player_id'].to_numpy())):
        x = {'id': int(c.player_id), 'name': K.pl['name'].get(c.player_id), 'club': K.club_name.get(c.club_id, ''), 'league': KP.LEAGUES.get(c.league, ''), 'pos': 'GK', 'age': num(a_), 'value': num(c.value, 0),
             'rank': int(c.rank), 'lo': int(c.lo), 'hi': int(c.hi), 'why': re.sub(r'age \d+', f'age {int(a_ + 0.5)}', c.why) if np.isfinite(a_) else c.why, 'minutes': num(c.minutes, 0), 'composite': None, 'z': [], 'spark': K.spark(c.player_id)}
        if live: ce = K.pl['contract_expiration_date'].get(c.player_id); x['contract'] = None if pd.isna(ce) else str(ce)[:10]
        else: x['signed'] = c.player_id == new
        cands.append(x)
    gk = {'id': pid, 'name': K.pl['name'].get(pid), 'pos': 'GK', 'role': 'GK', 'xy': list(FM.GK_XY), 'detail': 'Goalkeeper', 'age': num(age(np.array([pid]))[0]), 'minutes': num(st['minutes'], 0),
          'value': num(st['value'], 0), 'composite': None, 'spark': K.spark(pid)}
    if live:
        gk['risk'] = num(risk, 3); ce = K.pl['contract_expiration_date'].get(pid); gk['contract'] = None if pd.isna(ce) else str(ce)[:10]; d['lists'][str(pid)] = cands
    else:
        gk['left'] = left; gk['risk'] = 1.0 if left else 0.0; real = []
        if left and new is not None:
            hit = P.index[P['player_id'] == new]; frm = K.G[(K.G['player_id'] == new) & (K.G['season'] == t)]
            real = [{'id': new, 'name': K.pl['name'].get(new), 'from': K.club_name.get(int(frm['club_id'].iat[0]), '') if len(frm) else 'outside the five leagues', 'fee': None,
                     'in_pool': bool(len(hit)), 'rank': int(P.loc[hit[0], 'rank']) if len(hit) else None, 'pool': len(P)}]
        d['lists'][str(pid)] = {'cands': cands, 'real': real, 'z': []}
    d['squad'].append(gk); d['gk'] = {'id': pid, 'name': gk['name'], 'minutes': gk['minutes']}


if __name__ == '__main__':
    if '--formation-only' not in sys.argv:
        if '--metrics-only' not in sys.argv: export_lists()
        export_metrics()
    if '--metrics-only' not in sys.argv: export_formation()
