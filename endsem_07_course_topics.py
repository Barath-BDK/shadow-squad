# %% [markdown]
# # End-sem 07. Course topics the project had not used yet, and engine v2
# The labs covered classifier selection with MCC, k-nearest neighbours and RBF SVMs, similarity measures for binary, nominal and mixed data (Gower, HEOM), clustering beyond k-means (k-medoids, fuzzy c-means, k-prototypes, OPTICS, HDBSCAN) and genetic-algorithm operators (rank and tournament selection, two-point and uniform crossover, elitism, mutation rate, random-search baseline).
# Each one is applied here to a question the scouting engine actually has. Everything reads the tables in `lake/` that ship with the repository, so this notebook runs without the Kaggle download.
# 1. Engine v2: the learned ranker alone lost to two one-line baselines; a fixed equal blend fixes that.
# 2. Classifier selection for "will this feeder be at an elite club next season?", ranked by MCC.
# 3. Similarity measures for finding a replacement, including Gower and HEOM for mixed data.
# 4. Clustering player profiles with eight algorithms.
# 5. Genetic-algorithm operators on the budget rebuild, against the exact optimum.

# %%
import sys, os, time, json, itertools; sys.path.insert(0, 'src'); sys.path.insert(0, 'tools')
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from common import *
import engine as E, ga as GA
from eval_local import build, true_rank, summary
def savefig(name): plt.tight_layout(); plt.savefig(f'outputs/figs/{name}.png'); plt.close()
M = {}; RT = {}; rng0 = np.random.default_rng(SEED)
with timed('load lake and score the 82 out-of-time queries', RT): lake, models, PAIRS = build()
FT = lake.F; MET = E.MET; ZC = E.ZC; HI = ['hi_' + m for m in MET]; POS = ['CB', 'FB', 'DM', 'CM', 'AM', 'W', 'ST']
print(f"{PAIRS['qid'].nunique()} replacement queries (2020-2024, real signing inside the pool), {len(PAIRS):,} candidate rows")

# %% [markdown]
# ## 1. Engine v2: a fixed blend instead of the learned score alone
# The master table of notebook 05 shows the LambdaMART ranker (median rank 20, recall@10 0.31) behind "highest market value" (15.3, 0.37) and behind the move-up hazard used on its own (15.0, 0.39). SHAP showed why: the ranker leans almost entirely on `value_gap`.
# Engine v2 ranks by the mean of three within-query percentiles: the ranker's score, market value and hazard. The weights are fixed at one third each **before** looking at the test seasons. Weights tuned walk-forward (on test seasons before Y only) are reported as well, to show what tuning does on this little data.

# %%
PAIRS['blend'] = E.blend(PAIRS, PAIRS['model'])
for c in ('model', 'log_value', 'hazard'): PAIRS['pct_' + c] = PAIRS.groupby('qid')[c].rank(pct=True).fillna(0.0)
grid = [w for w in itertools.product(np.arange(0, 1.01, 0.1), repeat=3) if abs(sum(w) - 1) < 1e-9]
wsc = lambda w, D: w[0] * D['pct_model'] + w[1] * D['pct_log_value'] + w[2] * D['pct_hazard']
obj = lambda w, D: (1 / true_rank(D, wsc(w, D))).mean() + (true_rank(D, wsc(w, D)) <= 10).mean()
wf, chosen = [], {}
for Y in sorted(PAIRS['t'].unique()):
    past = PAIRS[PAIRS['t'] < Y]; w = (1 / 3,) * 3 if past.empty else max(grid, key=lambda w: obj(w, past)); chosen[int(Y)] = [round(float(x), 1) for x in w]; te = PAIRS[PAIRS['t'] == Y]; wf.append(true_rank(te, wsc(w, te)))
R = {'Engine v2 (equal blend)': true_rank(PAIRS, PAIRS['blend']), 'Engine v1 (LambdaMART alone)': true_rank(PAIRS, PAIRS['model']), 'Highest market value': true_rank(PAIRS, PAIRS['log_value']),
     'Move-up hazard alone': true_rank(PAIRS, PAIRS['hazard']), 'Blend, weights tuned walk-forward': pd.concat(wf), 'Best young performer': true_rank(PAIRS, PAIRS['composite_perf_index']), 'Raw cosine to the starter': true_rank(PAIRS, PAIRS['sim_raw'])}
V2 = pd.DataFrame([summary(r, k) for k, r in R.items()]); display(V2.round(3))
def signflip(a, b, f, B=10000):
    d = (f(a.sort_index()) - f(b.sort_index())).to_numpy(); null = np.abs((d * np.random.default_rng(SEED).choice([-1, 1], (B, len(d)))).mean(1)); return float(d.mean()), float((null >= abs(d.mean()) - 1e-12).mean())
tests = {f'v2 vs {k}': {m: signflip(R['Engine v2 (equal blend)'], R[k], f) for m, f in (('MRR', lambda x: 1 / x), ('R@10', lambda x: (x <= 10).astype(float)), ('R@25', lambda x: (x <= 25).astype(float)))}
         for k in ('Engine v1 (LambdaMART alone)', 'Highest market value', 'Move-up hazard alone')}
for k, v in tests.items(): print(k, {m: f'{d:+.3f} (p {fmt_p(p)})' for m, (d, p) in v.items()})
by_season = pd.DataFrame({k: (r <= 10).groupby(PAIRS.drop_duplicates('qid').set_index('qid').loc[r.index, 't']).mean() for k, r in R.items() if k in ('Engine v2 (equal blend)', 'Engine v1 (LambdaMART alone)', 'Highest market value', 'Move-up hazard alone')}); display(by_season.round(2))
M['engine_v2'] = {'queries': int(PAIRS['qid'].nunique()), 'weights_walk_forward': chosen, 'table': V2.drop(columns=[c for c in V2.columns if c.endswith('_ci')]).round(4).to_dict('records'),
                  'ci': {r['method']: {k: list(map(float, r[k])) for k in ('R@5_ci', 'R@10_ci', 'R@25_ci')} for r in V2.to_dict('records')}, 'tests': tests, 'recall10_by_season': by_season.round(4).reset_index().to_dict('records')}
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.2)); show_ = ['Engine v2 (equal blend)', 'Move-up hazard alone', 'Highest market value', 'Engine v1 (LambdaMART alone)', 'Raw cosine to the starter']
cols = [ORANGE, VIOLET, BLUE, GREY, PINK]
for m, c in zip(show_, cols):
    r = R[m].to_numpy(); ks = np.arange(1, 51); ax[0].plot(ks, [(r <= k).mean() for k in ks], color=c, lw=2.2 if m.startswith('Engine v2') else 1.4, label=m)
ax[0].set_xlabel('list length K'); ax[0].set_ylabel('share of real signings in the top K'); ax[0].set_title('Recall@K, 82 out-of-time queries'); ax[0].legend(fontsize=6.5)
by_season[show_[:4]].plot.bar(ax=ax[1], color=cols[:4], width=0.8, legend=False); ax[1].set_xlabel('season of the query'); ax[1].set_ylabel('recall@10'); ax[1].set_title('Recall@10 by test season'); ax[1].tick_params(axis='x', rotation=0)
savefig('p7_engine_v2')

# %% [markdown]
# **Observation.** The fixed blend has the best recall@10 (0.40), recall@25 (0.72) and median rank (14.25) of every method, and is at least level with v1 in each of the five test seasons. Against v1 the gain is +0.15 in recall@25 (sign-flip p = 0.007) and +0.10 in recall@10 (p = 0.08). Against market value or the hazard alone it is ahead on every summary, but not by a significant margin on 82 queries; the honest claim is that v2 is no longer worse than a one-line baseline, and probably better. Tuning the three weights walk-forward gave 0.34, worse than equal weights: with 6 to 24 queries per season there is not enough data to tune on, so the blend stays fixed.

# %% [markdown]
# ## 2. Classifier selection: who will be at an elite club next season?
# **Label (a proxy built from the shipped tables).** A feeder (a non-elite top-five player-season, >= 900 minutes) is positive when the same player appears for an elite club the next season. Players who leave the five leagues count as negative. This is close to, but not the same as, the transfer label of notebook 02, which needs the raw Transfermarkt files.
# **Setup.** Walk-forward: train on seasons <= Y-1, test on Y, for Y = 2020 to 2023. Seventeen configurations of the course classifiers (decision tree with Gini and entropy, Gaussian naive Bayes, k-NN, linear and RBF SVM, random forest) plus logistic regression and an MLP as references. Features: the 16 style-neutral per-90 z-scores, age, minutes, composite index, position and league.
# **Threshold.** Each model flags the same number of players: the training base rate times the test size. That is how a scout uses a list, and it puts every model on the same footing for accuracy, balanced accuracy, macro F1 and MCC. ROC-AUC and average precision use the raw scores. MCC is the main ranking metric, because accuracy is high for any model on a 7% base rate.

# %%
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC, LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, matthews_corrcoef, roc_auc_score, average_precision_score
nxt = FT[['player_id', 'yr', 'elite_club', 'club_id']].assign(yr=lambda d: d['yr'] - 1).rename(columns={'elite_club': 'elite_next', 'club_id': 'club_next'})
CL = FT[FT['feeder'] & (FT['yr'] <= 2023)].merge(nxt, on=['player_id', 'yr'], how='left')
CL['y'] = (CL['elite_next'].fillna(False).astype(bool) & (CL['club_next'] != CL['club_id'])).astype(int)
XC = ZC + ['age_num', 'min_num', 'composite_perf_index']
for p in POS: CL['P_' + p] = (CL['fine_pos'] == p).astype(float)
for lg in LEAGUES[1:]: CL['L_' + lg] = (CL['comp'] == lg).astype(float)
XC += ['P_' + p for p in POS] + ['L_' + lg for lg in LEAGUES[1:]]; CL[XC] = CL[XC].fillna(0.0)
print(f"{len(CL):,} feeder-seasons 2017-2023, positives {CL['y'].sum()} ({CL['y'].mean():.1%}); by season {CL.groupby('yr')['y'].mean().round(3).to_dict()}")
CFG = {'Decision tree, Gini, depth 4': DecisionTreeClassifier(max_depth=4, class_weight='balanced', random_state=SEED),
       'Decision tree, entropy, depth 4': DecisionTreeClassifier(max_depth=4, criterion='entropy', class_weight='balanced', random_state=SEED),
       'Decision tree, Gini, depth 8': DecisionTreeClassifier(max_depth=8, min_samples_leaf=10, class_weight='balanced', random_state=SEED),
       'Decision tree, unpruned': DecisionTreeClassifier(random_state=SEED),
       'Gaussian naive Bayes': GaussianNB(),
       'k-NN, k = 5': KNeighborsClassifier(5), 'k-NN, k = 25, distance-weighted': KNeighborsClassifier(25, weights='distance'), 'k-NN, k = 75': KNeighborsClassifier(75),
       'Linear SVM, balanced': LinearSVC(C=0.1, class_weight='balanced', random_state=SEED),
       'RBF SVM, C = 1, balanced': SVC(C=1, class_weight='balanced', random_state=SEED), 'RBF SVM, C = 10, balanced': SVC(C=10, class_weight='balanced', random_state=SEED),
       'Random forest, 300 trees': RandomForestClassifier(300, min_samples_leaf=3, n_jobs=-1, random_state=SEED),
       'Random forest, 300, balanced': RandomForestClassifier(300, min_samples_leaf=5, class_weight='balanced_subsample', n_jobs=-1, random_state=SEED),
       'Random forest, depth 6, balanced': RandomForestClassifier(300, max_depth=6, class_weight='balanced_subsample', n_jobs=-1, random_state=SEED),
       'Logistic regression, balanced': LogisticRegression(C=0.3, class_weight='balanced', max_iter=2000),
       'MLP (32, 16)': MLPClassifier((32, 16), alpha=1e-3, max_iter=600, early_stopping=True, random_state=SEED),
       'Logistic regression, unweighted': LogisticRegression(C=0.3, max_iter=2000)}
FAMILY = lambda n: n.split(',')[0].split(' (')[0].replace('Linear SVM', 'SVM').replace('RBF SVM', 'SVM')
def scores(m, X):
    return m.predict_proba(X)[:, 1] if hasattr(m, 'predict_proba') else m.decision_function(X)
rows = []
with timed('17 classifiers x 4 walk-forward seasons', RT):
    for Y in (2020, 2021, 2022, 2023):
        tr, te = CL[CL['yr'] <= Y - 1], CL[CL['yr'] == Y]; k = int(round(tr['y'].mean() * len(te)))
        for name, est in CFG.items():
            t0 = time.time(); pm = make_pipeline(StandardScaler(), est).fit(tr[XC], tr['y']); s = scores(pm, te[XC]); fit_s = time.time() - t0
            yhat = np.zeros(len(te), int); yhat[np.argsort(-s, kind='mergesort')[:k]] = 1; y = te['y'].to_numpy()
            rows.append({'model': name, 'family': FAMILY(name), 'season': Y, 'accuracy': accuracy_score(y, yhat), 'balanced_acc': balanced_accuracy_score(y, yhat), 'macro_F1': f1_score(y, yhat, average='macro'),
                         'MCC': matthews_corrcoef(y, yhat), 'ROC_AUC': roc_auc_score(y, s), 'avg_precision': average_precision_score(y, s), 'fit_s': fit_s})
CR = pd.DataFrame(rows); MS = ['accuracy', 'balanced_acc', 'macro_F1', 'MCC', 'ROC_AUC', 'avg_precision']
CS = CR.groupby(['model', 'family'])[MS + ['fit_s']].mean().reset_index().sort_values('MCC', ascending=False).reset_index(drop=True); display(CS.round(3))

# %% [markdown]
# **Grouping the classifiers.** As in the classifier-selection lab: Ward clustering of the 17 configurations in the z-scored space of the six metrics, number of tiers k = 2 to 5 chosen by silhouette, k-means as a check (adjusted Rand index), and the top tier is the cluster with the highest mean MCC.

# %%
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.cluster import KMeans
Zm = StandardScaler().fit_transform(CS[MS]); LK = linkage(Zm, 'ward'); sil = {k: silhouette_score(Zm, fcluster(LK, k, 'maxclust')) for k in range(2, 6)}; kbest = max(sil, key=sil.get)
CS['tier_raw'] = fcluster(LK, kbest, 'maxclust'); order = CS.groupby('tier_raw')['MCC'].mean().sort_values(ascending=False).index; CS['tier'] = CS['tier_raw'].map({t: i + 1 for i, t in enumerate(order)})
ari = adjusted_rand_score(CS['tier'], KMeans(kbest, n_init=20, random_state=SEED).fit_predict(Zm)); print(f'silhouette by k: { {k: round(v, 3) for k, v in sil.items()} }; k = {kbest}; k-means agreement ARI = {ari:.2f}')
display(CS[['model', 'tier', 'MCC', 'balanced_acc', 'ROC_AUC', 'avg_precision', 'accuracy']].round(3))
fam_best = CS.sort_values('MCC', ascending=False).drop_duplicates('family')[['family', 'model', 'MCC', 'ROC_AUC']]; display(fam_best.round(3))
TCOL = {1: '#332C54', 2: ORANGE, 3: '#1B9C85', 4: '#D63447', 5: '#4C8BF5'}
fig, ax = plt.subplots(1, 2, figsize=(7.6, 4.2), gridspec_kw={'width_ratios': [1.15, 1]})
c2 = CS.sort_values('MCC'); ax[0].barh(c2['model'], c2['MCC'], color=[TCOL[t] for t in c2['tier']]); ax[0].set_xlabel('MCC (mean of 4 test seasons)'); ax[0].tick_params(axis='y', labelsize=6.5); ax[0].set_title(f'Classifiers by MCC, coloured by tier (k = {kbest})')
ax[1].scatter(CS['ROC_AUC'], CS['MCC'], c=[TCOL[t] for t in CS['tier']], s=26)
for r in CS.itertuples():
    if r.Index < 4 or r.MCC < CS['MCC'].min() + 0.02: ax[1].annotate(r.model.replace(', balanced', ''), (r.ROC_AUC, r.MCC), fontsize=5.5, xytext=(3, 2), textcoords='offset points')
ax[1].set_xlabel('ROC-AUC'); ax[1].set_ylabel('MCC'); ax[1].set_title('Ranking quality vs flagged-list quality'); savefig('p7_classifiers')
# course topic: depth sweep for both split criteria, and the root-to-leaf rules of the best shallow tree
tr, te = CL[CL['yr'] <= 2022], CL[CL['yr'] == 2023]; sweep = []
for crit in ('gini', 'entropy'):
    for d in (1, 2, 3, 4, 5, 6, 8, 10, 14, None):
        m = DecisionTreeClassifier(max_depth=d, criterion=crit, class_weight='balanced', random_state=SEED).fit(tr[XC], tr['y']); s = m.predict_proba(te[XC])[:, 1]; k = int(round(tr['y'].mean() * len(te))); yh = np.zeros(len(te), int); yh[np.argsort(-s, kind='mergesort')[:k]] = 1
        sweep.append({'criterion': crit, 'depth': d or 'none', 'leaves': m.get_n_leaves(), 'MCC': matthews_corrcoef(te['y'], yh), 'ROC_AUC': roc_auc_score(te['y'], s)})
SW = pd.DataFrame(sweep); display(SW.round(3))
best_tree = DecisionTreeClassifier(max_depth=3, criterion='entropy', class_weight='balanced', random_state=SEED).fit(CL[XC], CL['y']); RULES = export_text(best_tree, feature_names=XC, decimals=2); print(RULES)
M['classifiers'] = {'label': 'feeder at t appears for an elite club at t+1 (proxy from the features table)', 'rows': len(CL), 'base_rate': float(CL['y'].mean()), 'test_seasons': [2020, 2021, 2022, 2023],
                    'summary': CS.drop(columns='tier_raw').round(4).to_dict('records'), 'k_tiers': int(kbest), 'silhouette': {int(k): float(v) for k, v in sil.items()}, 'kmeans_ari': float(ari), 'best_by_family': fam_best.round(4).to_dict('records'),
                    'depth_sweep': SW.round(4).to_dict('records'), 'rules_depth3_entropy': RULES}

# %% [markdown]
# **Observation.** Accuracy is between 0.875 and 0.897 for all 17 models, because 93% of feeders do not move, so it says nothing. MCC separates them: three tiers (silhouette 0.62 at k = 3, k-means gives the same tiers, ARI 1.0). The top tier is linear (balanced linear SVM, MCC 0.18; logistic regression, 0.17). Naive Bayes is the best non-linear model (0.13), ahead of both random forests (0.08 to 0.11) and the RBF SVMs (0.09 to 0.11). The bottom tier is every model that memorises: the unpruned tree (0.06), k-NN with k = 5 or 25 (0.02, 0.03) and the MLP (0.00). With 2,738 rows and 184 positives a flat linear boundary is all the data supports. The depth sweep agrees: depth 3 to 5 is as good as any deeper tree, entropy and Gini behave the same, and the first split of the rule tree is minutes played (above about 2,570 league minutes).

# %% [markdown]
# ## 3. Similarity measures for finding the replacement
# The same 82 queries, now ranked by one similarity between the departing starter and each candidate, with no model at all. Numeric measures use the 16 style-neutral z-scores. Binary measures use the 16 "top quartile for the position" traits (the `hi_` flags of the itemset notebook). **Gower** and **HEOM** handle the mixed record the way the lab did: the 16 z-scores, age and log market value as numeric attributes (range-normalised), the 16 traits as asymmetric binary attributes (Gower ignores 0-0 matches) and the league as a nominal attribute.

# %%
Fi = FT.set_index(['player_id', 'yr']); Sx = PAIRS[['qid', 'S', 't']].drop_duplicates('qid')
SR = Fi.loc[list(zip(Sx['S'], Sx['t']))].reset_index(drop=True); SR['qid'] = Sx['qid'].to_numpy(); SR['log_value'] = np.log10(SR['value'])
A = PAIRS.merge(SR[['qid'] + ZC + HI + ['age_num', 'log_value', 'comp']].rename(columns=lambda c: c if c == 'qid' else 's_' + c), on='qid')
zx, zs = A[ZC].to_numpy(float), A[['s_' + c for c in ZC]].to_numpy(float); hx, hs = A[HI].to_numpy(bool), A[['s_' + c for c in HI]].to_numpy(bool)
nx = np.column_stack([zx, A['age_num'], A['log_value']]); ns = np.column_stack([zs, A['s_age_num'], A['s_log_value']])
rngN = pd.DataFrame(np.vstack([nx, ns])).groupby(np.concatenate([A['qid'], A['qid']])).agg(lambda s: s.max() - s.min()).reindex(A['qid']).to_numpy() + 1e-9
dn = np.abs(nx - ns) / rngN; dn = np.where(np.isnan(dn), np.nan, dn); lg_diff = (A['comp'] != A['s_comp']).to_numpy(float)
both0 = ~hx & ~hs; dbin = (hx != hs).astype(float)
gower = 1 - (np.nansum(dn, 1) + (dbin * ~both0).sum(1) + lg_diff) / ((~np.isnan(dn)).sum(1) + (~both0).sum(1) + 1)
heom = -np.sqrt(np.nansum(dn ** 2, 1) + dbin.sum(1) + lg_diff)
jac = (hx & hs).sum(1) / np.maximum((hx | hs).sum(1), 1); smc = (hx == hs).mean(1)
pear = np.array([np.corrcoef(a, b)[0, 1] if a.std() > 0 and b.std() > 0 else 0 for a, b in zip(zx, zs)])
SIMS = {'Cosine (z-scores)': E.rowcos(zx, zs), 'Euclidean (z-scores)': -np.linalg.norm(zx - zs, axis=1), 'Manhattan (z-scores)': -np.abs(zx - zs).sum(1), 'Pearson (z-scores)': pear,
        'Jaccard (traits)': jac, 'Simple matching (traits)': smc, 'Gower (mixed)': gower, 'HEOM (mixed)': heom, 'Translated cosine (engine feature)': A['sim_translated'].to_numpy(), 'Engine v2': A['blend'].to_numpy()}
SM = pd.DataFrame([summary(true_rank(A, pd.Series(v, index=A.index)), k) for k, v in SIMS.items()])
SM = SM[[c for c in SM.columns if not c.endswith('_ci')]].sort_values('MRR', ascending=False); display(SM.round(3))
M['similarity'] = SM.round(4).to_dict('records')
fig, ax = plt.subplots(figsize=(7.4, 3.2)); s2 = SM.sort_values('R@25'); ax.barh(s2['method'], s2['R@25'], color=[ORANGE if 'Engine' in m else (GREEN if 'mixed' in m else (AMBER if 'traits' in m else BLUE)) for m in s2['method']])
ax.axvline(0.30, color=GREY, ls=':'); ax.text(0.305, -0.4, 'random order', fontsize=6.5, color=GREY); ax.set_xlabel('recall@25 on the 82 replacement queries'); ax.tick_params(axis='y', labelsize=7); ax.set_title('Similarity alone vs the engine: numeric (blue), binary (amber), mixed (green)'); savefig('p7_similarity')

# %% [markdown]
# **Observation.** No similarity on its own comes near the engine (MRR 0.12 at best against 0.18; recall@25 0.48 at best against 0.72). Gower, which adds age, market value and league to the profile, has the best median rank (29.5) and recall@25 (0.48) of the similarity measures; HEOM, built from the same attributes, does not help, because its squared differences let a single large gap dominate. Binary trait measures are the weakest (simple matching 0.24 recall@25, below random order at 0.30). Clubs did not buy the most similar player; they bought one of the right price, age and stage. Similarity is a filter, not a ranking.

# %% [markdown]
# ## 4. Clustering player profiles: nine algorithms on one position
# The z-scores are standardised **within** each fine position, so clustering a whole season cannot find positions (a first attempt gave silhouettes near 0 and fuzzy memberships of 1/7 for everyone). The right question is roles inside a position: 2023-24 centre-backs (>= 900 minutes), the 16 z-scores reduced to their first five principal components.
# Algorithms from class and the lab: k-means, Ward, Gaussian mixture, DBSCAN, OPTICS, HDBSCAN, **k-medoids** (alternating PAM-style updates, written here), **fuzzy c-means** (written here, m = 1.5, because m = 2 collapses to uniform memberships in this many dimensions) and **k-prototypes** (the components plus league as a categorical attribute). k = 4 for the partitioning methods, the number of centre-back archetypes the bisecting k-means of notebook 03 found. Silhouette and Davies-Bouldin are computed in the same space with noise excluded; ARI compares each result with those archetypes.

# %%
from sklearn.cluster import AgglomerativeClustering, DBSCAN, OPTICS, HDBSCAN
from sklearn.mixture import GaussianMixture
from sklearn.metrics import davies_bouldin_score
from sklearn.neighbors import NearestNeighbors
from sklearn.decomposition import PCA
from kmodes.kprototypes import KPrototypes
ARC = pd.read_parquet(E.L('archetypes.parquet'))[['player_id', 'yr', 'archetype']]
C23 = FT[(FT['yr'] == 2023) & (FT['fine_pos'] == 'CB')].drop(columns='archetype', errors='ignore').merge(ARC, on=['player_id', 'yr']).dropna(subset=ZC).reset_index(drop=True)
pca5 = PCA(5, random_state=SEED).fit(C23[ZC].to_numpy(float)); Xz = pca5.transform(C23[ZC].to_numpy(float)); K4 = 4
print(f"{len(C23)} centre-backs; five components keep {pca5.explained_variance_ratio_.sum():.0%} of the variance; archetypes {C23['archetype'].value_counts().to_dict()}")

def kmedoids(X, k, seed=SEED, iters=50):
    """Alternating k-medoids: assign to nearest medoid, then move each medoid to the member with the smallest summed distance. k-medoids++ start."""
    r = np.random.default_rng(seed); D = np.linalg.norm(X[:, None] - X[None], axis=2); med = [int(r.integers(len(X)))]
    for _ in range(k - 1): d = D[:, med].min(1) ** 2; med.append(int(r.choice(len(X), p=d / d.sum())))
    med = np.array(med)
    for _ in range(iters):
        lab = D[:, med].argmin(1); new = np.array([np.flatnonzero(lab == j)[D[np.ix_(lab == j, lab == j)].sum(1).argmin()] for j in range(k)])
        if set(new) == set(med): break
        med = new
    return D[:, med].argmin(1), med

def fuzzy_cmeans(X, k, m=1.5, seed=SEED, iters=300, tol=1e-6):
    """Fuzzy c-means: memberships u_ij = 1 / sum_l (d_ij / d_il)^(2/(m-1)); centres are u^m-weighted means."""
    r = np.random.default_rng(seed); U = r.random((len(X), k)); U /= U.sum(1, keepdims=True)
    for _ in range(iters):
        W = U ** m; Cn = W.T @ X / W.sum(0)[:, None]; d = np.linalg.norm(X[:, None] - Cn[None], axis=2) + 1e-12
        Un = 1 / ((d[:, :, None] / d[:, None, :]) ** (2 / (m - 1))).sum(2)
        if np.abs(Un - U).max() < tol: U = Un; break
        U = Un
    return U.argmax(1), U

eps = float(np.quantile(NearestNeighbors(n_neighbors=10).fit(Xz).kneighbors(Xz)[0][:, -1], 0.90))      # knee of the 10-distance curve, read as its 90th percentile
CLU, RTc = {}, {}
for name, fn in {'k-means': lambda: KMeans(K4, n_init=20, random_state=SEED).fit_predict(Xz), 'Ward (hierarchical)': lambda: AgglomerativeClustering(K4, linkage='ward').fit_predict(Xz),
                 'Gaussian mixture': lambda: GaussianMixture(K4, covariance_type='full', random_state=SEED, n_init=3).fit(Xz).predict(Xz), 'k-medoids': lambda: kmedoids(Xz, K4)[0],
                 'Fuzzy c-means': lambda: fuzzy_cmeans(Xz, K4)[0], 'k-prototypes': lambda: KPrototypes(K4, init='Cao', n_init=3, random_state=SEED).fit_predict(np.column_stack([Xz, C23['comp']]).astype(object), categorical=[5]).astype(int),
                 'DBSCAN': lambda: DBSCAN(eps=eps, min_samples=10).fit_predict(Xz), 'OPTICS': lambda: OPTICS(min_samples=10, xi=0.05).fit_predict(Xz), 'HDBSCAN': lambda: HDBSCAN(min_cluster_size=15).fit_predict(Xz)}.items():
    t0 = time.time(); CLU[name] = np.asarray(fn()); RTc[name] = time.time() - t0
crow = []
for name, lab in CLU.items():
    ok = lab >= 0; ncl = len(set(lab[ok])); good = ncl > 1
    crow.append({'algorithm': name, 'clusters': ncl, 'noise_share': float((~ok).mean()), 'silhouette': silhouette_score(Xz[ok], lab[ok]) if good else np.nan, 'davies_bouldin': davies_bouldin_score(Xz[ok], lab[ok]) if good else np.nan,
                 'ARI_vs_archetypes': adjusted_rand_score(C23['archetype'][ok], lab[ok]) if good else np.nan, 'seconds': RTc[name]})
CT = pd.DataFrame(crow); display(CT.round(3))
_, U = fuzzy_cmeans(Xz, K4); C23['fcm_top'] = U.max(1); hyb = C23['fcm_top'] < 0.6
print(f'fuzzy c-means: {hyb.mean():.1%} of centre-backs have no role with membership >= 0.6 (hybrid profiles)')
print('most hybrid:', C23.nsmallest(6, 'fcm_top')[['player', 'squad', 'fcm_top']].round(2).to_dict('records'))
M['clustering'] = {'season': 2023, 'position': 'CB', 'players': len(C23), 'k': K4, 'pca_variance': float(pca5.explained_variance_ratio_.sum()), 'dbscan_eps': eps, 'table': CT.round(4).to_dict('records'), 'fcm_hybrid_share_0.6': float(hyb.mean())}
P2 = Xz[:, :2]; fig, axs = plt.subplots(3, 3, figsize=(7.6, 7.2)); CP = ['#332C54', ORANGE, '#1B9C85', '#D63447', '#4C8BF5', '#8E6CBF', AMBER, PINK] * 6
for ax, (name, lab) in zip(axs.ravel(), CLU.items()):
    ax.scatter(P2[:, 0], P2[:, 1], s=5, c=[GRID if l < 0 else CP[l % len(CP)] for l in lab]); r = CT.set_index('algorithm').loc[name]
    ax.set_title(name + f"\n{int(r['clusters'])} clusters" + (f", sil {r['silhouette']:.2f}, ARI {r['ARI_vs_archetypes']:.2f}" if r['clusters'] > 1 else f", {r['noise_share']:.0%} noise"), fontsize=7.5); ax.set_xticks([]); ax.set_yticks([])
savefig('p7_clustering')

# %% [markdown]
# **Observation.** The six partitioning methods find the same weak structure: silhouettes 0.10 to 0.19 and agreement with the bisecting-k-means archetypes between ARI 0.17 (Gaussian mixture) and 0.35 (k-medoids). k-means, k-prototypes and fuzzy c-means are the most compact (silhouette 0.18 to 0.19). The density methods find no clusters at all: DBSCAN puts 98% of centre-backs in one group, OPTICS and HDBSCAN call almost everyone noise. Centre-back profiles are one dense cloud, not separated groups, so roles are a continuum. Fuzzy c-means measures that directly: 36% of centre-backs have no role with membership of 0.6 or more (the most mixed include Kim Min-jae and Ibrahima Konate). A hard archetype label hides that for a third of the players.

# %% [markdown]
# ## 5. Genetic-algorithm operators on the budget rebuild
# Instances: 24 real backtest summers (2020-2024) where an elite club lost three starters. Each slot offers the engine's top 16 candidates; quality and price exactly as in the dashboard; budget = what the three starters were worth. The integer program gives the optimum. Each GA configuration (population 60, 40 generations) runs with 10 seeds per instance; **success** = it reaches the optimum. Random search with the same number of evaluations (2,460) is the baseline.

# %%
EVo = pd.read_parquet(E.L('replacement_events')); cand = EVo[EVo['t'].between(2020, 2024)].drop_duplicates(['C', 't', 'S']).groupby(['C', 't']).filter(lambda g: len(g) >= 3)
inst_keys = cand[['C', 't']].drop_duplicates().sample(frac=1, random_state=SEED).head(24).itertuples(index=False); INST = []
for C, t in inst_keys:
    S3 = cand[(cand['C'] == C) & (cand['t'] == t)].head(3); lists = []
    for s in S3.itertuples():
        X = E.rank(lake, models, int(C), int(t), int(s.S), s.P, top=40).dropna(subset=['value']).head(16); lists.append(X)
    Kq = min(len(l) for l in lists)
    if Kq < 16: continue
    q = np.stack([(Kq - np.arange(Kq)) / Kq for _ in lists]); pr = np.stack([l['value'].to_numpy() / 1e6 for l in lists]); pid = np.stack([l['player_id'].to_numpy() for l in lists])
    worth = float(np.nansum([FT.loc[lake.idx[(int(s.S), int(t))], 'value'] for s in S3.itertuples()]) / 1e6); lo, hi = np.sort(pr, 1)[:, 0].sum(), pr.max(1).sum(); bud = float(np.clip(worth, lo + 1, hi))
    pick, opt, feas = GA.squad_ilp(q, pr, pid, bud)
    if feas: INST.append((q, pr, pid, bud, opt, f"{FT.loc[lake.idx[(int(S3['S'].iat[0]), int(t))], 'squad']} {t}"))
print(f'{len(INST)} instances; budgets EUR {min(i[3] for i in INST):.0f}m to {max(i[3] for i in INST):.0f}m')
BITS, SEEDS = 4, range(10)
def runs(**kw):
    out = []
    for q, pr, pid, bud, opt, _ in INST:
        fit = GA.squad_fitness(q, pr, pid, bud, BITS)
        for s in SEEDS: _, bf, hist = GA.run(fit, BITS * 3, pop=60, gens=40, seed=s, **kw); out.append((bf >= opt - 1e-9, bf / opt, next((g for g, h in enumerate(hist) if h[0] >= opt - 1e-9), np.nan)))
    a = np.array(out, float); return {'success': a[:, 0].mean(), 'mean_quality_vs_opt': a[:, 1].mean(), 'median_gen_to_opt': float(np.nanmedian(a[:, 2])) if (a[:, 0] > 0).any() else np.nan}
with timed('GA operator grid', RT):
    G = pd.DataFrame([{'selection': s, 'crossover': c, 'elitism': e, **runs(selection=s, crossover=c, elite=e)} for s in ('roulette', 'rank', 'tournament') for c in ('one-point', 'two-point', 'uniform') for e in (0, 2)])
    MU = pd.DataFrame([{'mutation_rate': pm, **runs(selection='tournament', crossover='uniform', pm=pm)} for pm in (1e-9, 1 / 24, 1 / 12, 0.15, 0.3)])
rs = []
for q, pr, pid, bud, opt, _ in INST:
    fit = GA.squad_fitness(q, pr, pid, bud, BITS)
    for s in SEEDS: f = fit(np.random.default_rng(s).integers(0, 2, (60 * 41, BITS * 3))); rs.append((f.max() >= opt - 1e-9, f.max() / opt))
RS = {'success': float(np.mean([r[0] for r in rs])), 'mean_quality_vs_opt': float(np.mean([r[1] for r in rs]))}
display(G.round(3)); display(MU.round(3)); print('random search, same 2,460 evaluations:', {k: round(v, 3) for k, v in RS.items()})
M['ga_operators'] = {'instances': len(INST), 'seeds': len(SEEDS), 'pop': 60, 'gens': 40, 'grid': G.round(4).to_dict('records'), 'mutation': MU.round(4).to_dict('records'), 'random_search': RS,
                     'search_space': 16 ** 3, 'evaluations': 60 * 41}
fig, ax = plt.subplots(1, 3, figsize=(7.6, 2.9), gridspec_kw={'width_ratios': [1.1, 1, 1]}); H = G[G['elitism'] == 2].pivot(index='selection', columns='crossover', values='success').loc[['roulette', 'rank', 'tournament'], ['one-point', 'two-point', 'uniform']]
im = ax[0].imshow(H, cmap=SEQ, vmin=0, vmax=1); ax[0].set_xticks(range(3), H.columns, fontsize=7); ax[0].set_yticks(range(3), H.index, fontsize=7); ax[0].grid(False); ax[0].set_title('Success rate, elitism 2')
for i in range(3):
    for j in range(3): ax[0].text(j, i, f'{H.iat[i, j]:.0%}', ha='center', va='center', fontsize=8, color='white' if H.iat[i, j] > 0.6 else INK)
E2 = G.groupby('elitism')['success'].mean(); ax[1].bar(['no elitism', 'elitism 2', 'random search'], [E2.loc[0], E2.loc[2], RS['success']], color=[GREY, ORANGE, BLUE]); ax[1].set_ylim(0, 1); ax[1].set_title('Mean success'); ax[1].tick_params(axis='x', labelsize=6.5)
ax[2].plot(['0', '1/24', '1/12', '0.15', '0.3'], MU['success'], marker='o', color=ORANGE); ax[2].set_ylim(0, 1); ax[2].set_xlabel('bit-flip mutation rate'); ax[2].set_title('Mutation rate (tournament, uniform)'); savefig('p7_ga_operators')

# %% [markdown]
# **Observation.** Random search with the same 2,460 evaluations reaches the optimum in 55% of runs; every GA configuration does better (71% to 98%). Roulette selection without elitism is the weakest (71% to 77%), because on near-equal fitness values it gives almost no selection pressure and the best squad is lost again; elitism lifts roulette to 92% to 95%. Rank selection is the most reliable (up to 97.5%), tournament selection the fastest (median 5 to 6 generations to the optimum against 9 to 13 for roulette). Crossover type matters least. With no mutation the population converges and stalls (66%); a bit-flip rate of 0.15 is best (97.5%) and 0.3 is too disruptive (89%). On three slots (4,096 squads) the exact integer program is instant, so the GA earns its place only with more slots, where the space grows as 16 to the power of the slot count.

# %%
M['runtime_s'] = RT; put_metrics('phase7', M)
print({k: v for k, v in RT.items()})

# %% [markdown]
# ## Summary
# - **Engine v2.** A fixed equal blend of the learned score, market value and move-up hazard lifts recall@10 on the 82 out-of-time queries from 0.31 to 0.40, recall@25 from 0.57 to 0.72 (p = 0.007) and the median rank of the real signing from 20 to 14.25. Its edge over market value or hazard alone is not significant on this sample.
# - **Classifier selection.** MCC, not accuracy, separates the 17 classifiers; linear models form the top tier (MCC 0.17 to 0.18), memorising models the bottom (unpruned tree, small-k k-NN, MLP).
# - **Similarity.** Gower beats every pure profile measure on median rank and recall@25, but similarity alone stays far behind the engine.
# - **Clustering.** Centre-back roles are a continuum: partitioning methods agree only weakly (ARI up to 0.35), density methods find no groups, and fuzzy c-means calls 36% of centre-backs hybrids.
# - **GA operators.** Elitism and a bit-flip rate around 0.15 matter most; rank selection is the most reliable and tournament the fastest; random search reaches the optimum in 55% of runs against up to 98% for the GA.
