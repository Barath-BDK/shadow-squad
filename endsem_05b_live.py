# %% [markdown]
# # End-sem 05B. The live engine, the summer-2026 test and the current shortlists
# FBref's advanced statistics stop at 2024-25, so the full engine cannot score the present. The live engine uses only what exists for every season including 2025-26: Understat player-season statistics and Transfermarkt (clubs, minutes, values, transfers).
# The Transfermarkt dump ends in early July 2026 and holds no 2026-27 match. "Now" in this notebook therefore means the state of that dump.
#
# **Contents.** 1. Feature selection · 2. Backtest against simple rules and the full engine · 3. Summer 2026, a window the model never saw · 4. Drift · 5. Current shortlists and departure risk · 6. The squads on a pitch: ten positions and real formations · Summary.
# Every section ends with a chart and a short **What this shows**.

# %%
import sys, os, time, pickle; sys.path.insert(0, 'src')
import pandas as pd, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from common import *
import engine as E, live as LV, viz
M = {}; rng = np.random.default_rng(SEED); TEST = (2020, 2021, 2022, 2023, 2024); KS = (5, 10, 25, 50)
from IPython.display import Image, display
def savefig(name): plt.tight_layout(); plt.savefig(f'outputs/figs/{name}.png'); plt.close(); display(Image(f'outputs/figs/{name}.png'))      # saved for the report, shown here
t0 = time.time(); lv = LV.Live(); D = lv.D; P = lv.events(2014, 2025); build_s = time.time() - t0
M['data'] = {'player_seasons': len(D), 'seasons': '2014-15 to 2025-26', 'match_rate_900_by_season': {int(k): float(v) for k, v in lv.match['matched_900'].items()}, 'match_rate_900_min': float(lv.match['matched_900'].min()), 'events': int(P['qid'].nunique()), 'signings': int(P['y'].sum()),
             'signings_by_window': {int(k) + 1: int(v) for k, v in lv.S.groupby('t').size().items()}, 'mean_candidates': float(P.groupby('qid').size().mean()), 'build_seconds': round(build_s, 1)}
print(M['data'])

# %%
mr = {int(k): v for k, v in M['data']['match_rate_900_by_season'].items()}; sw = {int(k): v for k, v in M['data']['signings_by_window'].items()}
fig, ax = plt.subplots(1, 2, figsize=(12, 3.8))
ax[0].bar([f"{y % 100:02d}-{(y + 1) % 100:02d}" for y in mr], [100 * v for v in mr.values()], color=BLUE); ax[0].set_ylim(90, 100.8); ax[0].set_ylabel('% of 900-minute players linked')
ax[0].set_title('Understat players linked to a Transfermarkt id'); ax[0].tick_params(axis='x', labelsize=8)
ax[1].bar([str(y) for y in sw], list(sw.values()), color=[ORANGE if y == 2026 else GREEN for y in sw]); ax[1].set_ylabel('signings'); ax[1].tick_params(axis='x', labelsize=8)
ax[1].set_title('Summer signings per window (orange = 2026, kept for the test)')
for i, v in enumerate(sw.values()): ax[1].text(i, v + 3, v, ha='center', fontsize=8)
savefig('p5b_data')


# %% [markdown]
# **What this shows.** The live engine works on 17,672 player-seasons from 2014-15 to 2025-26. Linking Understat players to a Transfermarkt id never drops below 95% (2014-15) and sits at 98-100% from 2015-16 on, so a player's club, market value and transfer history are almost always known. The engine learns from 1,529 club-position windows holding 1,717 signings. Each window offers about 228 candidates, so a random list of 10 would hold the real signing only about 4% of the time. The 22 signings of summer 2026 are kept apart as the final test.

# %% [markdown]
# ## 1. Which extra features earn their place?
# Four ideas, all available historically: the selling club finished in the bottom three, how often the buyer has bought from that club or league before, a same-league move, and the candidate's minutes trend. Each is added to the base model and kept only if the walk-forward mean reciprocal rank on 2020-21 to 2024-25 improves with at least 90% bootstrap probability. The summer-2026 window plays no part in this choice.

# %%
def wf(feats, n_models=3): R = E.walk_forward(P[P['t'] <= 2024], feats, TEST, use_candidates=False, n_models=n_models); return LV.true_rank(R, 'score')
cur = wf(LV.BASE); feats = list(LV.BASE); sel = []; bs = rng.integers(0, len(cur), (2000, len(cur)))
for f in LV.EXTRA:
    r_new = wf(feats + [f]).reindex(cur.index); d = (1 / r_new - 1 / cur).to_numpy(); pg = float((d[bs].mean(1) > 0).mean()); keep = bool(d.mean() > 0 and pg >= 0.9)
    sel.append({'feature': f, 'mrr_gain': float(d.mean()), 'p_gain': pg, 'recall10_before': float((cur <= 10).mean()), 'recall10_after': float((r_new <= 10).mean()), 'kept': keep})
    if keep: feats.append(f); cur = r_new
SEL = pd.DataFrame(sel); display(SEL.round(4)); FEATS = feats; M['feature_selection'] = {'base': LV.BASE, 'tested': sel, 'final': FEATS}

# %%
fs = pd.DataFrame(M['feature_selection']['tested'])
fig, ax = plt.subplots(figsize=(10, 3.8))
for i, r in fs.iterrows():
    c = GREEN if r['kept'] else GREY
    ax.annotate('', xy=(i, 100 * r['recall10_after']), xytext=(i, 100 * r['recall10_before']), arrowprops=dict(arrowstyle='-|>', color=c, lw=2.4, mutation_scale=16))
    ax.text(i + .1, 100 * (r['recall10_before'] + r['recall10_after']) / 2, f"{'kept' if r['kept'] else 'dropped'}\np = {r['p_gain']:.2f}", fontsize=8.5, color=c, va='center')
ax.set_xticks(range(len(fs)), fs['feature']); ax.set_xlim(-.4, len(fs) - .3); ax.set_ylim(10, 33); ax.set_ylabel('signings in the top 10 (%)')
ax.set_title('Each candidate feature added in turn: recall@10 before → after (walk-forward, 2020-21 to 2024-25)')
savefig('p5b_features')


# %% [markdown]
# **What this shows.** Recall@10 (the real signing appears in the top 10) climbs from 12.7% with the base features to 30.3% once four market-history features are added. The biggest step is `hist_league` (18.3% to 25.6%): clubs keep buying from the leagues they already buy from. `same_league` adds another 4.7 points. The minutes trend changes nothing (bootstrap probability of a gain 0.06) and is dropped. Who a club already deals with predicts its next signing better than one more playing statistic.

# %% [markdown]
# ## 2. Backtest of the live engine, next to the full FBref engine

# %%
def perm_p(a, b, n=20000): d = a - b; sg = rng.choice([-1, 1], (n, len(d))); return float(((np.abs((sg * d).mean(1)) >= abs(d.mean()) - 1e-12).sum() + 1) / (n + 1))
def table(T, scores, label='Live engine'):
    q = np.array(sorted(T['qid'].unique())); rk = {'Highest market value': LV.true_rank(T, 'value'), 'Best performer (composite)': LV.true_rank(T, 'composite'), 'Value fit (closest in value to the club\'s player)': LV.true_rank(T, 'value_gap', asc=True),
                                                  'Profile similarity to the club\'s player': LV.true_rank(T, 'sim_profile'), label: LV.true_rank(scores, 'score')}
    n_ = T.groupby('qid').size().reindex(q).to_numpy(); b_ = rng.integers(0, len(q), (4000, len(q))); rows = [{'method': 'Random order', 'median_rank': float(np.median((n_ + 1) / 2)), **{f'recall@{k}': float(np.minimum(k / n_, 1).mean()) for k in KS}}]
    for name, r in rk.items():
        r = r.reindex(q).to_numpy(); row = {'method': name, 'median_rank': float(np.median(r)), 'MRR': float((1 / r).mean())}
        for k in KS: h = (r <= k).astype(float); row[f'recall@{k}'] = float(h.mean()); row[f'recall@{k}_lo'], row[f'recall@{k}_hi'] = [float(x) for x in np.percentile(h[b_].mean(1), [2.5, 97.5])]
        if name != label: row['p_vs_engine@10'] = perm_p((rk[label].reindex(q).to_numpy() <= 10).astype(float), (r <= 10).astype(float)); row['p_vs_engine@25'] = perm_p((rk[label].reindex(q).to_numpy() <= 25).astype(float), (r <= 25).astype(float))
        rows.append(row)
    return pd.DataFrame(rows), rk
BT, models = E.walk_forward(P[P['t'] <= 2024], FEATS, TEST, use_candidates=False, keep_models=True); Tb = P[P['t'].isin(TEST)]; TB, rkb = table(Tb, BT); display(TB[['method', 'median_rank'] + [f'recall@{k}' for k in KS]].round(3))
FA = pd.read_parquet('lake/scores_all_signings.parquet'); rf = LV.true_rank(FA, 'score'); rl = rkb['Live engine']; common = rf.index.intersection(rl.index)
cmp_ = {'common_queries': len(common), **{f'full_recall@{k}': float((rf[common] <= k).mean()) for k in (10, 25)}, **{f'live_recall@{k}': float((rl[common] <= k).mean()) for k in (10, 25)}, 'full_median_rank': float(rf[common].median()), 'live_median_rank': float(rl[common].median()),
        'p@10': perm_p((rf[common] <= 10).to_numpy(float), (rl[common] <= 10).to_numpy(float)), 'p@25': perm_p((rf[common] <= 25).to_numpy(float), (rl[common] <= 25).to_numpy(float))}
h24 = Tb[Tb['t'] == 2024]; T24, _ = table(h24, BT[BT['t'] == 2024]); q24 = [q for q in common if q.split('_')[1] == '2024']
M['backtest'] = {'test_queries': int(Tb['qid'].nunique()), 'table': TB.round(4).to_dict('records'), 'vs_full_engine': cmp_, 'holdout_2024': {'queries': int(h24['qid'].nunique()), 'table': T24.round(4).to_dict('records'), 'full_engine_recall@10_common': float((rf[q24] <= 10).mean()), 'live_recall@10_common': float((rl[q24] <= 10).mean()), 'common': len(q24)}}
print(cmp_)

# %%
tb = pd.DataFrame(M['backtest']['table']); vf = M['backtest']['vs_full_engine']
SHORT = {'Random order': 'Random list', 'Highest market value': 'Highest market value', 'Best performer (composite)': 'Best performer', "Value fit (closest in value to the club's player)": 'Closest in value', "Profile similarity to the club's player": 'Plays most alike', 'Live engine': 'Live engine'}
fig, ax = plt.subplots(1, 2, figsize=(12.5, 4), gridspec_kw={'width_ratios': [1.7, 1]}); y = np.arange(len(tb))
ax[0].barh(y + .2, 100 * tb['recall@10'], .4, color=[ORANGE if m == 'Live engine' else '#f2b79f' for m in tb['method']], label='in the top 10')
ax[0].barh(y - .2, 100 * tb['recall@25'], .4, color=[BLUE if m == 'Live engine' else '#a9c8ee' for m in tb['method']], label='in the top 25')
for i, r in tb.iterrows(): ax[0].text(100 * r['recall@10'] + .8, i + .2, f"{r['recall@10']:.0%}", va='center', fontsize=8); ax[0].text(100 * r['recall@25'] + .8, i - .2, f"{r['recall@25']:.0%}", va='center', fontsize=8)
ax[0].set_yticks(y, [SHORT[m] for m in tb['method']]); ax[0].set_xlabel('% of the real signings found'); ax[0].legend(loc='lower right', fontsize=8)
ax[0].set_title(f"{M['backtest']['test_queries']} unseen windows, 2020-21 to 2024-25")
k = np.arange(2); ax[1].bar(k - .2, [100 * vf['full_recall@10'], 100 * vf['full_recall@25']], .4, color=GREY, label='full FBref engine'); ax[1].bar(k + .2, [100 * vf['live_recall@10'], 100 * vf['live_recall@25']], .4, color=ORANGE, label='live engine')
for x_, v in zip(list(k - .2) + list(k + .2), [vf['full_recall@10'], vf['full_recall@25'], vf['live_recall@10'], vf['live_recall@25']]): ax[1].text(x_, 100 * v + 1, f'{v:.0%}', ha='center', fontsize=8.5)
ax[1].set_xticks(k, ['top 10', 'top 25']); ax[1].set_ylabel('% of signings found'); ax[1].legend(fontsize=8); ax[1].set_title(f"Same {vf['common_queries']} windows, both engines")
savefig('p5b_backtest')

# %% [markdown]
# **What this shows.** Over 835 unseen windows (2020-21 to 2024-25) the live engine puts the real signing in its top 10 30% of the time and in its top 25 48% of the time. The best simple rule, picking the player closest in market value, manages 8% and 22%, and a random list 5% and 12%. The engine's median rank for the real signing is 28 of about 228. On the 821 windows both engines can score it also beats the full FBref engine (30% against 14% in the top 10, permutation p < 0.001) even though FBref has far richer statistics: the transfer-market features matter more than detailed numbers. The 2024-25 window alone gives 31%, so the result does not lean on older seasons.

# %% [markdown]
# ## 3. Summer 2026: a window the model never saw
# Everything is frozen at 31 May 2026: statistics from 2025-26, market values dated before 1 June 2026, and a ranker trained on the windows up to summer 2025. Every club-position that made a signing is scored, and the list is compared with the signings recorded in the dump (dated 30 June and 1 July 2026: the deals agreed early in the window).

# %%
m26 = E.fit_ranker(P[P['t'] <= 2024], FEATS); T26 = P[P['t'] == 2025].sort_values(['qid', 'player_id']).copy(); T26['score'] = m26.predict(T26[FEATS]); S26, rk26 = table(T26, T26); display(S26[['method', 'median_rank'] + [f'recall@{k}' for k in KS] + ['p_vs_engine@25']].round(3))
mr = LV.member_ranks(m26, T26, FEATS) if False else None; T26['rank'] = T26.groupby('qid')['score'].rank(ascending=False, method='min'); T26['pool'] = T26.groupby('qid')['score'].transform('size')
for i, mm in enumerate(m26.ms): T26[f'r{i}'] = pd.Series(mm.predict(T26[FEATS]), index=T26.index).groupby(T26['qid']).rank(ascending=False, method='min')
T26['rank_lo'] = T26[[f'r{i}' for i in range(len(m26.ms))]].quantile(0.1, axis=1).round(); T26['rank_hi'] = T26[[f'r{i}' for i in range(len(m26.ms))]].quantile(0.9, axis=1).round()
ev26 = T26[T26['y'] == 1].merge(lv.S[lv.S['t'] == 2025][['qid', 'N', 'fn', 'tn', 'fee', 'd']].rename(columns={'N': 'player_id'}), on=['qid', 'player_id']).sort_values('rank')
ev26['mv_rank'] = [int(T26[T26['qid'] == q]['value'].rank(ascending=False, method='min')[T26[T26['qid'] == q]['player_id'] == p].iat[0]) for q, p in zip(ev26['qid'], ev26['player_id'])]
E26 = ev26[['name', 'fn', 'tn', 'P', 'fee', 'value', 'rank', 'rank_lo', 'rank_hi', 'pool', 'mv_rank']]; display(E26.head(22)); E26.to_csv('outputs/summer_2026_events.csv', index=False)
M['summer_2026'] = {'frozen_at': '2026-05-31', 'signings': len(ev26), 'queries': int(T26['qid'].nunique()), 'mean_candidates': float(T26.groupby('qid').size().mean()), 'window_dates': [str(ev26['d'].min().date()), str(ev26['d'].max().date())], 'table': S26.round(4).to_dict('records'),
                    'events': E26.assign(fee=E26['fee'].fillna(-1)).round(1).to_dict('records'), 'engine_top10': int((ev26['rank'] <= 10).sum()), 'engine_top25': int((ev26['rank'] <= 25).sum()), 'market_value_top10': int((ev26['mv_rank'] <= 10).sum()), 'market_value_top25': int((ev26['mv_rank'] <= 25).sum())}
print({k: v for k, v in M['summer_2026'].items() if k not in ('table', 'events')})

# %% [markdown]
# **What this shows.** Summer 2026 is the honest test: data frozen on 31 May, nothing tuned afterwards. 8 of the 22 early signings (36%) were in the engine's top 10 and 12 (55%) in its top 25; ranking by market value put none in the top 10. With only 22 signings the intervals are wide, but the hit rate matches the backtest (30% and 48%). The chart for this window is drawn in the last cell of section 5.

# %% [markdown]
# ## 4. Drift: do the 2025-26 inputs look like the training data?

# %%
tr_ = P[P['t'] <= 2024]; ps = {f: LV.psi(tr_[f].to_numpy(float), T26[f].to_numpy(float)) for f in FEATS}; M['psi'] = {'by_feature': ps, 'flagged_over_0.2': [f for f, v in ps.items() if v > 0.2], 'max': max(ps.values())}; print({k: round(v, 3) for k, v in ps.items()})

# %%
ps = pd.Series(M['psi']['by_feature']).sort_values()
fig, ax = plt.subplots(figsize=(9, 4)); ax.barh(ps.index, ps.values, color=[ORANGE if v > .2 else (AMBER if v > .1 else GREEN) for v in ps])
ax.axvline(.1, ls='--', color=GREY, lw=1); ax.axvline(.2, ls='--', color=ORANGE, lw=1); ax.text(.105, .2, 'some shift', fontsize=8, color=GREY); ax.text(.205, .2, 'large shift', fontsize=8, color=ORANGE)
for i, v in enumerate(ps): ax.text(v + .01, i, f'{v:.2f}', va='center', fontsize=8)
ax.set_xlabel('population stability index, 2025-26 inputs vs the training seasons'); ax.set_title('How far each input has drifted')
savefig('p5b_drift')

# %% [markdown]
# **What this shows.** Ten of the twelve inputs barely move (PSI under 0.1). Two move a lot: `seller_sales` (1.06) and `hist_league` (0.49). Both are counts of past transfers, and that history grows every summer, so the 2025-26 values are larger than in the early training seasons. This is expected growth, not a broken data feed, and the summer-2026 result shows the ranking still works. A production version would divide these counts by the number of seasons observed.

# %% [markdown]
# ## 5. Current shortlists
# For every elite club of 2025-26: its starters (1,350+ league minutes), each with a departure risk, and a shadow list for each. Departure risk is a gradient-boosted classifier trained on past elite starters (did he play under 450 league minutes for the club the next season?). Contract expiry is shown where Transfermarkt has it, but it is not a model input: the dump only holds today's contract, so it cannot be backtested.
# Candidates are filtered to the present: at a five-league club per Transfermarkt's current club, no move recorded since 1 June 2026, 900+ minutes in 2025-26, age as of today.

# %%
cm = LV.rp('tm_club_minutes'); nxt = cm.groupby(['player_id', 'club_id', 'season'])['minutes'].sum()
St = D[D['elite'] & (D['minutes'] >= 1350)].copy(); St['tenure'] = St.groupby(['player_id', 'club_id']).cumcount() + 1; St['gone'] = [int(nxt.get((p, c, y + 1), 0) < 450) for p, c, y in zip(St['player_id'], St['club_id'], St['yr'])]; St['lv'] = np.log10(St['value'])
RF = ['age', 'min_share', 'min_trend', 'lv', 'value_trend', 'tenure', 'composite']; St[RF] = St[RF].fillna(St[RF].median()); aucs = {}
for Y in TEST:
    g = GradientBoostingClassifier(n_estimators=150, max_depth=2, learning_rate=0.05, random_state=SEED).fit(St[St['yr'] <= Y - 1][RF], St[St['yr'] <= Y - 1]['gone']); te = St[St['yr'] == Y]; aucs[Y] = float(roc_auc_score(te['gone'], g.predict_proba(te[RF])[:, 1]))
risk_m = GradientBoostingClassifier(n_estimators=150, max_depth=2, learning_rate=0.05, random_state=SEED).fit(St[St['yr'] <= 2024][RF], St[St['yr'] <= 2024]['gone']); NOW = St[St['yr'] == 2025].copy(); NOW['risk'] = risk_m.predict_proba(NOW[RF])[:, 1]
pl = lv.pl; NOW['contract_until'] = NOW['player_id'].map(pd.to_datetime(pl['contract_expiration_date'], errors='coerce')).dt.strftime('%Y-%m'); NOW['club'] = NOW['club_id'].map(lv.names); today = pd.Timestamp('2026-11-14')
NOW['age_today'] = ((today - NOW['player_id'].map(pl['dob'])).dt.days / 365.25).round(1); NOW['qid'] = NOW['club_id'].astype(str) + '_2025_' + NOW['player_id'].astype(str)
Q = NOW.rename(columns={'club_id': 'C', 'yr': 't', 'player_id': 'S', 'fine_pos': 'P'})[['qid', 'C', 't', 'S', 'P']]; SH = lv.pairs(Q, ref='starter')
five_now = set(pd.read_csv('data/transfermarkt/clubs.csv').query("domestic_competition_id in ['GB1','ES1','L1','IT1','FR1']")['club_id']); moved = set(lv.T[lv.T['d'] >= '2026-06-01']['player_id'])
SH = SH[SH['player_id'].map(pl['current_club_id']).isin(five_now) & ~SH['player_id'].isin(moved)].sort_values(['qid', 'player_id']).copy(); SH['score'] = m26.predict(SH[FEATS]); SH['rank'] = SH.groupby('qid')['score'].rank(ascending=False, method='min')
for i, mm in enumerate(m26.ms): SH[f'r{i}'] = pd.Series(mm.predict(SH[FEATS]), index=SH.index).groupby(SH['qid']).rank(ascending=False, method='min')
SH['rank_lo'] = SH[[f'r{i}' for i in range(len(m26.ms))]].quantile(0.1, axis=1).round().astype(int); SH['rank_hi'] = SH[[f'r{i}' for i in range(len(m26.ms))]].quantile(0.9, axis=1).round().astype(int); SH = SH[SH['rank'] <= 15].copy()
WORD = {'sim_profile': lambda r: f"plays like the starter (profile similarity {r.sim_profile:.2f})", 'traj_sim': lambda r: "his last seasons developed the same way", 'seller_sales': lambda r: "his club sells often to five-league clubs", 'log_value': lambda r: f"market value EUR {r.value / 1e6:.0f}m",
        'value_gap': lambda r: "priced close to the starter", 'age': lambda r: f"age {r.age:.0f}", 'composite': lambda r: f"output above {r.composite:.0f}% of his position", 'min_share': lambda r: f"played {r.min_share:.0%} of league minutes", 'seller_bottom3': lambda r: "his club finished in the bottom three",
        'hist_club': lambda r: "the club has bought from his club before", 'hist_league': lambda r: "the club buys often from his league", 'same_league': lambda r: "same league", 'min_trend': lambda r: "his minutes are rising"}
ex = viz.explain(m26, SH[FEATS]); order = np.argsort(-ex.values, axis=1)[:, :3]
SH['reasons'] = ['; '.join(WORD[FEATS[j]](r) for j in o if ex.values[i, j] > 0) for i, (o, r) in enumerate(zip(order, SH.itertuples()))]
SH['club'] = SH['club_id'].map(lv.names); SH['age_today'] = ((today - SH['player_id'].map(pl['dob'])).dt.days / 365.25).round(1); SH['contract_until'] = SH['player_id'].map(pd.to_datetime(pl['contract_expiration_date'], errors='coerce')).dt.strftime('%Y-%m')
keep_sq = ['qid', 'club_id', 'club', 'league', 'player_id', 'name', 'fine_pos', 'age_today', 'minutes', 'min_share', 'min_trend', 'value', 'value_trend', 'tenure', 'composite', 'risk', 'contract_until'] + LV.ZL
NOW[keep_sq].to_parquet('lake/live_squads.parquet', index=False); SH[['qid', 'player_id', 'name', 'club', 'league', 'fine_pos', 'age_today', 'value', 'ref_value', 'score', 'rank', 'rank_lo', 'rank_hi', 'reasons', 'contract_until', 'minutes', 'composite', 'sim_profile'] + FEATS[:0] + LV.ZL].to_parquet('lake/live_shortlists.parquet', index=False)
pickle.dump({'model': m26, 'feats': FEATS}, open('lake/live_model.pkl', 'wb')); D[['player_id', 'yr', 'name', 'league', 'club_id', 'fine_pos', 'minutes', 'value'] + LV.ZL].to_parquet('lake/live_players.parquet', index=False)
top_risk = NOW.nlargest(8, 'risk')[['name', 'club', 'fine_pos', 'age_today', 'risk', 'contract_until']]; display(top_risk.round(2))
M['shortlists'] = {'elite_clubs': int(NOW['club_id'].nunique()), 'starters': len(NOW), 'risk_auc_by_season': aucs, 'risk_auc_mean': float(np.mean(list(aucs.values()))), 'base_rate_gone': float(St[St['yr'] <= 2024]['gone'].mean()), 'starters_risk_over_0.5': int((NOW['risk'] >= 0.5).sum()),
                   'candidates_per_list': 15, 'shortlist_rows': len(SH), 'mean_rank_interval_width_top5': float((SH[SH['rank'] <= 5]['rank_hi'] - SH[SH['rank'] <= 5]['rank_lo']).mean()), 'contract_known_share': float(NOW['contract_until'].notna().mean()), 'top_risk': top_risk.round(3).to_dict('records')}
print({k: v for k, v in M['shortlists'].items() if k != 'top_risk'})

# %%
sq_ = pd.read_parquet('lake/live_squads.parquet'); au = {int(k): v for k, v in M['shortlists']['risk_auc_by_season'].items()}
fig, ax = plt.subplots(1, 2, figsize=(12, 3.8))
ax[0].hist(100 * sq_['risk'], bins=np.arange(0, 90, 5), color=BLUE, edgecolor='white'); ax[0].axvline(100 * M['shortlists']['base_rate_gone'], color=ORANGE, ls='--')
ax[0].text(100 * M['shortlists']['base_rate_gone'] + 1, ax[0].get_ylim()[1] * .9, f"past base rate {M['shortlists']['base_rate_gone']:.0%}", color=ORANGE, fontsize=8.5)
ax[0].set_xlabel('estimated chance the starter is gone next season (%)'); ax[0].set_ylabel('starters'); ax[0].set_title(f"Departure risk of the {len(sq_)} starters at {M['shortlists']['elite_clubs']} elite clubs")
ax[1].plot(list(au), list(au.values()), 'o-', color=ORANGE, lw=2); ax[1].axhline(.5, color=GREY, ls='--', lw=1); ax[1].text(min(au), .505, 'chance', color=GREY, fontsize=8)
for y_, v in au.items(): ax[1].text(y_, v + .008, f'{v:.2f}', ha='center', fontsize=8.5)
ax[1].set_ylim(.45, .7); ax[1].set_xticks(list(au), [f"{y_}-{(y_ + 1) % 100:02d}" for y_ in au]); ax[1].set_ylabel('AUC'); ax[1].set_title('Risk model on each unseen season')
savefig('p5b_risk')
print('share of starters by risk band:', pd.cut(sq_['risk'], [0, .1, .2, .35, .5, 1]).value_counts(normalize=True).sort_index().round(3).to_dict())

# %% [markdown]
# **What this shows.** Most starters at the 32 elite clubs sit between 10% and 35% (91% of them); only 9 of 368 are above 50%, mostly players over 33 (Griezmann, Acerbi, Lewandowski, Dybala) or without a contract beyond 2026. The orange line is the past base rate: 22% of elite starters are gone a season later. The risk model ranks leavers above stayers with an AUC between 0.57 and 0.62 in every unseen season (mean 0.60). That is better than chance but far from certain, which is why the board shows risk as a shade on the pitch, not a verdict.

# %%
LABS = {'Random order': ('Random', GREY), 'Highest market value': ('Market value', BLUE), 'Best performer (composite)': ('Best performer', GREEN), "Value fit (closest in value to the club's player)": ('Value fit', AMBER), "Profile similarity to the club's player": ('Profile similarity', PINK), 'Live engine': ('Live engine', ORANGE)}
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.2), gridspec_kw={'width_ratios': [1, 1.25]}); Sx = S26.set_index('method')
for mth, (lb, col) in LABS.items():
    y = [Sx.loc[mth, f'recall@{k}'] for k in KS]; ax[0].plot(KS, y, 'o-', color=col, lw=2.8 if lb == 'Live engine' else 1.3, zorder=3 if lb == 'Live engine' else 2); ax[0].text(KS[-1] + 1.2, y[-1], lb, color=col, fontsize=8, va='center', fontweight='bold' if lb == 'Live engine' else 'normal')
ax[0].set_xticks(KS); ax[0].set_xlim(3, 66); ax[0].yaxis.set_major_formatter(lambda v, _: f'{v:.0%}'); ax[0].set_xlabel('length of the list'); ax[0].set_title(f"Summer 2026: {len(ev26)} signings, data frozen on 31 May"); ax[0].set_ylabel('signings found in the list')
e_ = ev26.sort_values('rank').head(14).iloc[::-1]; yy = np.arange(len(e_)); ax[1].barh(yy, e_['pool'], color='#eceae4', height=.6); ax[1].scatter(e_['mv_rank'], yy, color=BLUE, s=26, zorder=3); ax[1].scatter(e_['rank'], yy, color=ORANGE, s=40, zorder=4)
ax[1].hlines(yy, e_['rank_lo'], e_['rank_hi'], color=ORANGE, lw=2, zorder=3); ax[1].set_yticks(yy, [f"{n} to {t}" for n, t in zip(e_['name'], e_['tn'])], fontsize=7.5); ax[1].set_xscale('log'); ax[1].set_xlabel('rank among the candidates for that club and position (log scale; grey bar = number of candidates)')
ax[1].text(e_['rank'].iloc[-1] * 1.25, yy[-1] + .55, 'engine rank, with its interval', color=ORANGE, fontsize=7.5); ax[1].text(e_['mv_rank'].iloc[0] * 1.2, yy[0] - .62, 'rank by market value', color=BLUE, fontsize=7.5); ax[1].set_title('Where each real signing sat in our list'); ax[1].grid(axis='y', visible=False); savefig('p5b_summer_2026')
ids = set(D['player_id']) | set(pd.read_parquet('lake/features', columns=['player_id'])['player_id']); vh = lv.V[lv.V['player_id'].isin(ids) & (lv.V['date'] >= '2016-01-01')].copy(); vh['q'] = vh['date'].dt.to_period('Q')
vh.sort_values('date').drop_duplicates(['player_id', 'q'], keep='last')[['player_id', 'date', 'value']].to_parquet('lake/value_history.parquet', index=False)      # one valuation per quarter, for the dashboard sparkline
_ = put_metrics('live', M)

# %% [markdown]
# **What this shows.** Left: at every list length the live engine (thick orange) finds more of the summer-2026 signings than any simple rule. Right: for most signings the engine's rank (orange, with the range across its ten models) sits far to the left of the market-value rank (blue). Königsdörffer was 1st of 195 candidates for Mainz and Reitz 2nd of 220 for Leipzig. The misses are star moves across leagues (Gordon to Barcelona, 36th; Jacquet to Liverpool, 86th) and free transfers of veterans (Robertson, Trippier), which the history features do not expect.

# %% [markdown]
# ## 6. The squads on a pitch: ten positions and real formations
# The engine compares players inside seven fine positions (CB, FB, DM, CM, AM, W, ST). They merge left and right and leave out goalkeepers, so a pitch drawn from them has two "full-backs" with no side and no keeper. For the board every player is mapped to one of ten positions, **GK, LB, CB, RB, CDM, CM, CAM, LW, ST, RW**, using Transfermarkt's own position label, which carries the side. The original label is kept as an alternative position where it says more (Right Midfield, Second Striker). The engine itself is unchanged; this is display only (`src/formation.py`).
#
# | Transfermarkt label | Map position |
# |---|---|
# | Goalkeeper | GK |
# | Left-Back / Centre-Back / Right-Back | LB / CB / RB |
# | Defensive / Central / Attacking Midfield | CDM / CM / CAM |
# | Left Winger, Left Midfield | LW |
# | Right Winger, Right Midfield | RW |
# | Centre-Forward, Second Striker | ST |

# %%
import formation as FM
tm = FM.TM(); SQ = pd.read_parquet('lake/live_squads.parquet')
SQ['pos10'] = [tm.pos10(p, f) for p, f in zip(SQ['player_id'], SQ['fine_pos'])]; SQ['tm_label'] = SQ['player_id'].map(tm.detail)
display(pd.crosstab(SQ['fine_pos'], SQ['pos10']).reindex(columns=[p for p in FM.POS10_NAME if p != 'GK'], fill_value=0).rename_axis(index='engine (7)', columns='map (10)'))
alt = SQ['tm_label'].isin(['Left Midfield', 'Right Midfield', 'Second Striker'])
print(f"Transfermarkt label found for {SQ['tm_label'].notna().mean():.1%} of the {len(SQ)} starters; kept as an alternative position for {alt.sum()}:", SQ.loc[alt, 'tm_label'].value_counts().to_dict())

# %% [markdown]
# **What this shows.** The ten positions refine the engine's seven and never contradict them: every FB becomes an LB (33) or an RB (28), every W an LW (26) or an RW (29), and the other five map one to one. Every starter has a Transfermarkt label. Eight carry an alternative position, four second strikers and four right midfielders, which the board shows next to the main one.

# %% [markdown]
# ### Picking a formation
# Each club gets the formation its squad fills best. The candidates are 4-3-3, 4-2-3-1 and 4-4-2. Placing a player in a slot costs his misfit for that slot (0 in his own position, small for a near one such as CM in a CDM slot, high for an attacker in defence) plus a small cost for playing fewer minutes than the club's most-used player. The Hungarian algorithm (`scipy.optimize.linear_sum_assignment`) then finds the cheapest assignment. A slot no regular fits stays open instead of being filled by someone absurd. The goalkeeper is the club's keeper with the most minutes in 2025-26, from the Transfermarkt appearances file.

# %%
rows, ups = [], {}
for club, g in SQ.groupby('club'):
    g = g.sort_values('minutes', ascending=False); form, slot, open_ = FM.line_up(g['pos10'].tolist(), g['minutes'].tolist()); S = FM.FORMATIONS[form]; gk = tm.keeper(g['club_id'].iat[0], 2025)
    ups[club] = (form, gk, [{'name': r.name, 'pos': S[k][0] if k >= 0 else r.pos10, 'xy': (S[k][1], S[k][2]) if k >= 0 else None, 'risk': r.risk} for r, k in zip(g.itertuples(), slot)], [S[k] for k in open_])
    rows.append({'club': club, 'formation': form, 'goalkeeper': gk['name'] if gk else None, 'gk minutes': gk['minutes'] if gk else None, 'starters': len(g), 'bench': int((slot < 0).sum()),
                 'out of position': int(sum(k >= 0 and S[k][0] != p for k, p in zip(slot, g['pos10']))), 'open slots': ', '.join(S[k][0] for k in open_)})
LU = pd.DataFrame(rows); display(LU)
print('formations:', LU['formation'].value_counts().to_dict(), '| keepers found:', int(LU['goalkeeper'].notna().sum()), 'of', len(LU), '| clubs with an open slot:', int((LU['open slots'] != '').sum()),
      '| players out of position:', int(LU['out of position'].sum()), 'of', int((LU['starters'] - LU['bench']).sum()))

# %% [markdown]
# **What this shows.** All 32 clubs get their real first-choice keeper (Raya, Alisson, Courtois, Neuer, Sommer and so on). 25 of 32 clubs line up in a 4-3-3, 4 in a 4-2-3-1 and 3 in a 4-4-2. 53 of the 315 placed starters play a slot other than their own label, and every one is a neighbouring role: 18 inside midfield (mostly an attacking midfielder in a CM slot), 21 across the front three (an attacking midfielder or a striker on a wing) and 14 in defence (mostly a centre-back covering right-back). Five clubs keep an open slot, because none of their regulars (1,350+ league minutes) plays there: Liverpool, for example, had no regular right-back.

# %%
SHOW = ['Arsenal FC', 'Liverpool FC', 'Real Madrid', 'FC Barcelona', 'Bayern Munich', 'Inter Milan']
fig, axs = plt.subplots(2, 3, figsize=(13.5, 11))
for ax, c in zip(axs.flat, SHOW): form, gk, pl_, op = ups[c]; FM.draw(ax, pl_, form, gk, c, open_=op)
fig.suptitle('Live squads on the pitch (fuller circle = more likely to leave; dashed = no regular for that slot)', fontsize=11)
savefig('p5b_formations')

# %% [markdown]
# **What this shows.** Six of the live squads drawn the way the board draws them. Each circle carries only its map position, so the shape reads at a glance; the fuller the circle, the more likely the player is to leave next summer. Players beyond the eleven are listed as the bench. Clicking any of them on the board opens his shadow list.

# %% [markdown]
# ### Goalkeepers: their own small model
# The engine's statistics cover outfield play only, so keepers get a separate model from the Transfermarkt files (`src/keepers.py`). It does not touch the engine or any outfield list.
# * **Replacement list.** Every keeper with 900+ league minutes at another five-league club is a candidate. A logistic regression is trained on every past keeper signing in the five leagues (the club's new first-choice keeper came from another five-league club), walk-forward: a list for window *t* only learns from earlier windows. Its inputs are the market features the live engine found strongest: same league, how often the buyer signs from that league, how often the seller sells, age, minutes share, market value and the price gap to the current keeper.
# * **Departure risk.** A logistic regression on whether a starting keeper played under 450 league minutes for his club the next season, the same definition as the outfield risk model, from age, minutes share and trend, value and value trend, and years at the club. Seasons after which the club was relegated are left out, because the next season is not observed.

# %%
import keepers as KP
K = KP.Keepers(); KE = K.events(); KS = K.risk_table(); KT, KAUC = K.evaluate(KE, KS)
display(KT.round(3)); print('keeper risk AUC by unseen season:', {k: round(v, 3) for k, v in KAUC.items()}, '| mean', round(float(np.mean(list(KAUC.values()))), 3), '| base rate', round(float(KS[KS['season'] < 2025]['gone'].mean()), 3))
fig, ax = plt.subplots(1, 2, figsize=(12, 3.8)); kt = KT.sort_values('recall@10')
ax[0].barh(kt.index, 100 * kt['recall@10'], color=[ORANGE if m == 'Keeper model' else '#a9c8ee' for m in kt.index])
for i, v in enumerate(kt['recall@10']): ax[0].text(100 * v + .6, i, f'{v:.0%}', va='center', fontsize=8.5)
ax[0].set_xlabel('real keeper signings in the top 10 (%)'); ax[0].set_title(f"{int(KT['windows'].iat[0])} unseen keeper signings, 2020-21 to 2024-25")
ax[1].plot(list(KAUC), list(KAUC.values()), 'o-', color=ORANGE, lw=2); ax[1].axhline(.5, color=GREY, ls='--', lw=1); ax[1].set_ylim(.4, .95)
for y_, v in KAUC.items(): ax[1].text(y_, v + .015, f'{v:.2f}', ha='center', fontsize=8.5)
ax[1].set_xticks(list(KAUC), [f"{y_}-{(y_ + 1) % 100:02d}" for y_ in KAUC]); ax[1].set_ylabel('AUC'); ax[1].set_title('Keeper departure risk on each unseen season')
savefig('p5b_keepers')

# %% [markdown]
# **What this shows.** The keeper model puts the real keeper signing in its top 10 in 33% of 58 unseen windows, about the same as the live engine does for outfield players (30%), against 8.5% for a random list and 5-17% for ranking by value or minutes. Its median rank is 18 of about 118 candidates. As in the engine, the largest weights are same league and the buyer's history with that league. Keeper departure risk is weaker and less steady: AUC from 0.48 to 0.86 across seasons, 0.66 on average, with a base rate of 26%. On the board the goalkeeper is now a player like any other: click him for his risk, value history and replacement list.
#
# ## Summary
# - **Market history beats more statistics.** Four transfer-market features lift recall@10 from 13% to 30%; the minutes trend adds nothing.
# - **The live engine is strong on unseen data.** 30% of real signings in its top 10 over 835 windows, against 8% for the best simple rule, and better than the full FBref engine on the same windows.
# - **It held up on a truly new window.** Summer 2026: 8 of 22 signings in the top 10, none for market value.
# - **Two inputs drift, for a known reason.** Transfer-history counts grow every season; the ranking still works.
# - **Departure risk is a weak but real signal.** AUC around 0.60; shown as a shade, not a prediction.
# - **The board shows real formations.** Ten positions with sides, a 4-3-3 / 4-2-3-1 / 4-4-2 chosen per club, and each club's actual goalkeeper.
# - **Keepers have their own model.** 33% of keeper signings in its top 10 (random 8.5%); the goalkeeper is selectable on the board.
