"""Figures shared by the explanation notebook and the Streamlit app."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt, shap
import engine as E
from common import BLUE, ORANGE, GREY, INK, PAL

NICE = {'log_value': 'market value (log10 EUR)', 'value_gap': 'value gap to the starter', 'sim_translated': 'translated similarity', 'traj_sim': 'trajectory similarity', 'pipeline_rank': 'club pipeline PageRank (log)',
        'club_taste': 'club taste for his archetype (ALS)', 'hazard': 'move-up hazard', 'age_num': 'age', 'composite_perf_index': 'composite index', 'pattern_match': 'pattern-match score (closed itemsets)'}


def radar(lake, row, S, t):
    """Candidate raw vs candidate translated into the buying club vs the departed starter's actual numbers, in SD units of the position."""
    fp = [row['fine_pos']]; xi, si = lake.idx[(row['player_id'], t)], lake.idx[(S, t)]
    raw = lake.zraw(lake.RAWV[[xi]], fp, t)[0]; tr = lake.zraw(np.array([[row['tr_' + m] for m in E.MET]], float), fp, t)[0]; st = lake.zraw(lake.RAWV[[si]], fp, t)[0]
    ang = np.linspace(0, 2 * np.pi, len(E.MET), endpoint=False); cl = lambda v: np.append(np.clip(v, -2.5, 2.5), np.clip(v[0], -2.5, 2.5)); a = np.append(ang, ang[0])
    fig, ax = plt.subplots(figsize=(4.6, 4.6), subplot_kw={'polar': True})
    ax.plot(a, cl(st), color=INK, lw=2, label=f"{lake.F['player'].iat[si]} at the club (actual)"); ax.fill(a, cl(st), color=INK, alpha=.06)
    ax.plot(a, cl(raw), color=GREY, lw=1.3, ls='--', label=f"{row['player']} raw, at {row['squad']}"); ax.plot(a, cl(tr), color=ORANGE, lw=2, label=f"{row['player']} translated into the club")
    ax.set_xticks(ang, E.MET, fontsize=7); ax.set_ylim(-2.6, 2.6); ax.set_yticks([-2, -1, 0, 1, 2], ['-2', '', '0', '', '+2'], fontsize=6); ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.06), fontsize=7, frameon=False)
    fig.tight_layout(); return fig


def explain(model, X):
    """SHAP explanation of the bagged ranker: the mean of its members' TreeExplainer values."""
    exs = [shap.TreeExplainer(m)(X) for m in model.ms]; ex = exs[0]; ex.values = np.mean([e.values for e in exs], axis=0); ex.base_values = np.mean([e.base_values for e in exs], axis=0); return ex


def waterfall(model, X, i):
    """SHAP waterfall of one candidate's ranking score (TreeExplainer on the LambdaMART model)."""
    ex = explain(model, X[E.FEATS]); ex.feature_names = [NICE[f] for f in E.FEATS]
    plt.figure(); shap.plots.waterfall(ex[i], max_display=9, show=False); fig = plt.gcf(); fig.set_size_inches(6.4, 3.8); fig.tight_layout(); return fig


WORD = {'sim_translated': 'his numbers, translated into this club, match the starter', 'traj_sim': 'his last seasons developed like the starter\'s', 'pipeline_rank': 'his club is a regular seller to bigger clubs', 'club_taste': 'the club has bought this type of player before',
        'hazard': 'he is at the stage where players get bought', 'log_value': 'the market already rates him', 'value_gap': 'he is priced close to the starter', 'age_num': 'his age fits', 'composite_perf_index': 'his overall output is high for the position', 'pattern_match': 'his traits match what past signings at this position had'}
NEG = [('matches', 'does not match'), ('match ', 'do not match '), (' is high', ' is not high'), ('fits', 'does not fit'), ('already rates', 'does not yet rate'), (' is priced close', ' is not priced close'),
       ('is a regular', 'is not a regular'), ('has bought', 'has not bought'), ('is at the stage', 'is not yet at the stage'), ('developed like', 'did not develop like')]
PART = {'ltr': 'the learned ranker', 'log_value': 'his market value', 'hazard': 'his move-up hazard'}


def shortlist(lake, models, C, t, S, P, n=15):
    """Top-n engine v2 list for one (club, season, starter) with the rank interval across the bagged members, the blend parts and a plain-language reason (SHAP on the learned ranker)."""
    X = E.rank(lake, models, C, t, S, P, top=10 ** 6); key = X['model_used'].iat[0]; m = models[int(key) if key != 'all' else 'all']
    mr = np.stack([E.blend(X, mm.predict(X[E.FEATS])).rank(ascending=False, method='min').to_numpy() for mm in m.ms], 1); X['rank'] = np.arange(1, len(X) + 1)
    X['rank_lo'] = np.quantile(mr, .1, axis=1).round().astype(int); X['rank_hi'] = np.quantile(mr, .9, axis=1).round().astype(int)
    for c in E.BLEND: X['pct_' + c] = X[c].rank(pct=True).fillna(0.0)
    X = X.head(n).copy(); ex = explain(m, X[E.FEATS]); order = np.argsort(-ex.values, axis=1); why = []
    for i in range(len(X)):
        lead = max(E.BLEND, key=lambda c: X['pct_' + c].iat[i]); pos = [WORD[E.FEATS[j]] for j in order[i, :3] if ex.values[i, j] > 0]; neg = E.FEATS[order[i, -1]]; nw = WORD[neg]
        for a, b in NEG: nw = nw.replace(a, b)
        why.append(f'Carried most by {PART[lead]}. ' + (('The ranker likes him mainly because ' + ', and '.join(pos[:2]) + ('; also ' + pos[2] if len(pos) > 2 else '') + '.') if pos else 'No single ranker score stands out.')
                   + (f' Held back because {nw}.' if ex.values[i, order[i, -1]] < -0.05 and neg != lead else ''))
    X['why'] = why; X['patterns'] = [f'Matches {int(a)} of the {int(b)} maximal trait profiles past signings at this position had: {c}' if pd.notna(a) and a > 0 else '' for a, b, c in zip(X.get('n_maximal_matched', np.nan), X.get('n_maximal_total', np.nan), X.get('maximal_matched', ''))]
    X['age'] = X['age_num']; X['ref_value'] = X['S_value']; return X
