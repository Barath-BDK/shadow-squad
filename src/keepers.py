"""Goalkeepers. The engine has no keeper data (Understat and FBref outfield metrics only), so keepers get their own small,
transparent models built from the Transfermarkt files in data/transfermarkt (appearances, players, player_valuations):

* a replacement ranker: logistic regression on every past keeper signing in the five leagues, trained walk-forward
  (a list for window t only sees signings from earlier windows), on the market features the live engine found strongest;
* a departure-risk model: logistic regression on whether a starting keeper played under 450 league minutes for his club
  the next season (the same definition as the outfield risk model).
A season s runs July to June; window s is the summer after season s."""
import glob, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from common import ROOT

LEAGUES = {'GB1': 'Premier League', 'ES1': 'La Liga', 'L1': 'Bundesliga', 'IT1': 'Serie A', 'FR1': 'Ligue 1'}
FEATS = ['same_league', 'hist_league', 'seller_sales', 'age', 'age_sq', 'min_share', 'log_value', 'value_gap']
WORDS = {'same_league': lambda r: 'same league', 'hist_league': lambda r: 'the club buys often from his league', 'seller_sales': lambda r: 'his club sells often to five-league clubs',
         'age': lambda r: f'age {r.age:.0f}', 'age_sq': lambda r: f'age {r.age:.0f}', 'min_share': lambda r: f'played {r.min_share:.0%} of league minutes',
         'log_value': lambda r: f'market value EUR {r.value / 1e6:.0f}m', 'value_gap': lambda r: 'priced close to the current keeper'}
RISK = ['age', 'min_share', 'min_trend', 'log_value', 'value_trend', 'tenure']
POOL_MIN, START_MIN, GONE_MIN = 900, 1350, 450


def _f(n): return sorted(glob.glob(os.path.join(ROOT, 'data', 'transfermarkt', n + '.csv*')))[0]


class Keepers:
    def __init__(self):
        a = pd.read_csv(_f('appearances'), usecols=['player_id', 'player_club_id', 'game_id', 'date', 'competition_id', 'minutes_played'])
        a = a[a['competition_id'].isin(LEAGUES)].copy(); d = pd.to_datetime(a['date']); a['season'] = d.dt.year - (d.dt.month < 7)
        pl = pd.read_csv(_f('players'), usecols=['player_id', 'name', 'sub_position', 'date_of_birth', 'contract_expiration_date', 'current_club_id']).set_index('player_id'); self.pl = pl
        self.gk_ids = set(pl.index[pl['sub_position'] == 'Goalkeeper'])
        self.club_league = a.groupby(['player_club_id', 'season'])['competition_id'].agg(lambda s: s.mode().iat[0])
        self.games = a.groupby(['player_club_id', 'season'])['game_id'].nunique()
        pcs = a.groupby(['player_id', 'player_club_id', 'season'], as_index=False)['minutes_played'].sum().rename(columns={'minutes_played': 'minutes', 'player_club_id': 'club_id'})
        self.pcs = pcs.set_index(['player_id', 'club_id', 'season'])['minutes']
        main = pcs.sort_values('minutes').groupby(['player_id', 'season']).tail(1)      # a player's main club in a season
        # transfers between five-league clubs: main club changes from one season to the next (any position)
        nxt = main.assign(season=main['season'] - 1).rename(columns={'club_id': 'to', 'minutes': 'm2'})
        mv = main.merge(nxt, on=['player_id', 'season']); mv = mv[mv['club_id'] != mv['to']].rename(columns={'club_id': 'frm'})
        mv['frm_league'] = [self.club_league.get((c, s)) for c, s in zip(mv['frm'], mv['season'])]; self.moves = mv
        v = pd.read_csv(_f('player_valuations'), usecols=['player_id', 'date', 'market_value_in_eur', 'current_club_id', 'current_club_name']); v['date'] = pd.to_datetime(v['date'])
        self.club_name = v.groupby('current_club_id')['current_club_name'].agg(lambda s: s.value_counts().index[0])
        self.V = v.sort_values('date')
        g = main[main['player_id'].isin(self.gk_ids)].copy(); g['league'] = [self.club_league.get((c, s)) for c, s in zip(g['club_id'], g['season'])]
        g['min_share'] = g['minutes'] / (90 * np.array([self.games.get((c, s), 38) for c, s in zip(g['club_id'], g['season'])]))
        g['value'] = self._value_at(g['player_id'], g['season']); g['age'] = self._age(g['player_id'], g['season'])
        self.G = g.reset_index(drop=True)      # every keeper-season in the five leagues, at his main club

    def _value_at(self, pids, seasons):
        """Market value on 1 June at the end of the season (last valuation before it)."""
        q = pd.DataFrame({'player_id': np.asarray(pids), 'date': pd.to_datetime((np.asarray(seasons) + 1).astype(str) + '-06-01'), 'i': np.arange(len(pids))}).sort_values('date')
        m = pd.merge_asof(q, self.V[['player_id', 'date', 'market_value_in_eur']], on='date', by='player_id', direction='backward')
        return m.sort_values('i')['market_value_in_eur'].to_numpy(float)

    def _age(self, pids, seasons, at=None):
        dob = pd.to_datetime(pd.Series(np.asarray(pids)).map(self.pl['date_of_birth']), errors='coerce')
        ref = pd.Timestamp(at) if at else pd.to_datetime((np.asarray(seasons) + 1).astype(str) + '-06-01')
        return ((ref - dob).dt.days / 365.25).round(1).to_numpy()

    def starter(self, club_id, season):
        """The club's keeper with the most league minutes that season."""
        g = self.G[(self.G['club_id'] == club_id) & (self.G['season'] == season)]
        return None if g.empty else g.sort_values('minutes').iloc[-1]

    def pairs(self, club_id, t):
        """Candidates for club C in window t: every keeper with 900+ league minutes at another five-league club in season t."""
        P = self.G[(self.G['season'] == t) & (self.G['club_id'] != club_id) & (self.G['minutes'] >= POOL_MIN)].copy()
        cl = self.club_league.get((club_id, t)); ref = self.starter(club_id, t); rv = ref['value'] if ref is not None else np.nan
        past = self.moves[self.moves['season'] < t]
        hl = past[past['to'] == club_id].groupby('frm_league').size(); ss = past.groupby('frm').size()
        P['same_league'] = (P['league'] == cl).astype(float); P['hist_league'] = np.log1p(P['league'].map(hl).fillna(0)); P['seller_sales'] = np.log1p(P['club_id'].map(ss).fillna(0))
        P['age_sq'] = (P['age'] - 27) ** 2; P['log_value'] = np.log10(P['value'].fillna(P['value'].median()) + 1)
        P['value_gap'] = np.abs(P['log_value'] - np.log10((rv if np.isfinite(rv) else P['value'].median()) + 1))
        P['C'] = club_id; P['t'] = t
        return P

    def events(self, t_from=2013, t_to=2024):
        """Past keeper signings: club C's main keeper in season t+1 (900+ minutes) played for another five-league club in season t."""
        rows = []
        for t in range(t_from, t_to + 1):
            nxt = self.G[(self.G['season'] == t + 1) & (self.G['minutes'] >= POOL_MIN)]
            for c, g in nxt.groupby('club_id'):
                n = g.sort_values('minutes').iloc[-1]; P = self.pairs(c, t)
                if n['player_id'] in set(P['player_id']): rows.append(P.assign(y=(P['player_id'] == n['player_id']).astype(int)))
        return pd.concat(rows, ignore_index=True)

    @staticmethod
    def fit(E, seed=0, boot=False):
        if boot:
            q = E['C'].astype(str) + '_' + E['t'].astype(str); u = q.unique(); pick = np.random.default_rng(seed).choice(u, len(u)); E = pd.concat([E[q == k] for k in pick])
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000)).fit(E[FEATS], E['y'])

    def rank(self, club_id, t, models, top=15):
        """Ranked keepers for club C in window t; rank interval = 10th-90th percentile across the bootstrap models; 'why' = largest positive contributions."""
        P = self.pairs(club_id, t)
        if P.empty: return P
        m0 = models[0]; P['score'] = m0.predict_proba(P[FEATS])[:, 1]; P['rank'] = P['score'].rank(ascending=False, method='first').astype(int)
        R = np.column_stack([pd.Series(m.predict_proba(P[FEATS])[:, 1]).rank(ascending=False, method='min').to_numpy() for m in models[1:]])
        P['lo'] = np.percentile(R, 10, axis=1).round().astype(int); P['hi'] = np.percentile(R, 90, axis=1).round().astype(int)
        sc, lr = m0[0], m0[1]; contrib = (P[FEATS].to_numpy() - sc.mean_) / sc.scale_ * lr.coef_[0]
        P['why'] = ['; '.join(dict.fromkeys(WORDS[FEATS[j]](r) for j in np.argsort(-c)[:3] if c[j] > 0)) for c, r in zip(contrib, P.itertuples())]
        return P.sort_values('rank').head(top)

    def models_for(self, E, t, n=11):
        """Walk-forward: models for window t see only signings from earlier windows."""
        Et = E[E['t'] < t]; return [self.fit(Et)] + [self.fit(Et, seed=i, boot=True) for i in range(1, n)]

    def spark(self, pid):
        """One market value per year since 2016, for the value-history chart."""
        g = self.V[(self.V['player_id'] == pid) & (self.V['date'] >= '2016-01-01')]
        if len(g) < 3: return None
        g = g.groupby(g['date'].dt.year).last(); return [[round(float(d.year + (d.month - 1) / 12), 2), int(v)] for d, v in zip(g['date'], g['market_value_in_eur'])]

    # ---------------- departure risk ----------------
    def risk_table(self):
        S = self.G[self.G['minutes'] >= START_MIN].copy()
        S = S.sort_values('minutes').groupby(['club_id', 'season']).tail(1)      # the starting keeper of each club-season
        last = self.G['season'].max(); stay_in = set(self.club_league.index)
        S = S[[(c, s + 1) in stay_in or s == last for c, s in zip(S['club_id'], S['season'])]]      # a relegated club's next season is not observed
        S['gone'] = [int(self.pcs.get((p, c, s + 1), 0) < GONE_MIN) for p, c, s in zip(S['player_id'], S['club_id'], S['season'])]
        prev = self.G.set_index(['player_id', 'season'])
        S['min_trend'] = [r.min_share - prev['min_share'].get((r.player_id, r.season - 1), r.min_share) for r in S.itertuples()]
        pv = self._value_at(S['player_id'], S['season'] - 1); S['log_value'] = np.log10(S['value'].fillna(S['value'].median()) + 1)
        S['value_trend'] = S['log_value'] - np.log10(np.where(np.isfinite(pv), pv, S['value'].fillna(S['value'].median())) + 1)
        stay = self.G.sort_values('season'); S['tenure'] = [int(((stay['player_id'] == p) & (stay['club_id'] == c) & (stay['season'] <= s)).sum()) for p, c, s in zip(S['player_id'], S['club_id'], S['season'])]
        return S

    @staticmethod
    def risk_fit(S): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(S[RISK], S['gone'])

    def evaluate(self, E, S, test=range(2020, 2025)):
        """Walk-forward recall of the replacement ranker against simple rules, and the AUC of the risk model."""
        out = []
        for t in test:
            m = self.fit(E[E['t'] < t]); T = E[E['t'] == t].copy(); T['score'] = m.predict_proba(T[FEATS])[:, 1]; T['q'] = T['C'].astype(str)
            for name, col, asc in (('Keeper model', 'score', False), ('Highest market value', 'log_value', False), ('Closest in value', 'value_gap', True), ('Most minutes', 'min_share', False)):
                rk = T.groupby('q')[col].rank(ascending=asc, method='average'); r = rk[T['y'] == 1]; n = T[T['y'] == 1]['q'].map(T.groupby('q').size())
                out.append({'t': t, 'method': name, 'rank': r.to_numpy(), 'pool': n.to_numpy()})
        R = pd.DataFrame(out).groupby('method').agg(rank=('rank', lambda s: np.concatenate(list(s))), pool=('pool', lambda s: np.concatenate(list(s))))
        tab = pd.DataFrame({'windows': R['rank'].map(len), 'median_rank': R['rank'].map(np.median), 'recall@5': R['rank'].map(lambda r: (r <= 5).mean()), 'recall@10': R['rank'].map(lambda r: (r <= 10).mean()),
                            'mean_pool': R['pool'].map(np.mean)})
        tab.loc['Random list'] = [tab['windows'].iat[0], np.median((R['pool'].iat[0] + 1) / 2), np.mean(np.minimum(5 / R['pool'].iat[0], 1)), np.mean(np.minimum(10 / R['pool'].iat[0], 1)), tab['mean_pool'].iat[0]]
        auc = {t: float(roc_auc_score(S[S['season'] == t]['gone'], self.risk_fit(S[S['season'] <= t - 1]).predict_proba(S[S['season'] == t][RISK])[:, 1])) for t in test}
        return tab.sort_values('recall@10', ascending=False), auc
