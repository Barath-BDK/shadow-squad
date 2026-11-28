"""Walk-forward evaluation from the shipped lake tables only: every in-pool replacement event of 2020-2024, scored by the model trained on earlier seasons."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, pandas as pd
import engine as E

def build():
    lake = E.Lake(); models = E.load_models(); ev = pd.read_parquet(E.L('replacement_events'))
    ev = ev[ev['N_in_pool'] & ev['t'].between(2020, 2024)].copy()
    Q = ev[['C', 't', 'S', 'P']].drop_duplicates().reset_index(drop=True); Q['qid'] = Q['C'].astype(str) + '_' + Q['t'].astype(str) + '_' + Q['S'].astype(str)
    P = lake.pair_features(Q)
    P['model'] = np.nan
    for t, idx in P.groupby('t').indices.items(): P.loc[P.index[idx], 'model'] = models[int(t)].predict(P.iloc[idx][E.FEATS])
    sig = ev.assign(qid=ev['C'].astype(str) + '_' + ev['t'].astype(str) + '_' + ev['S'].astype(str))[['qid', 'N']].rename(columns={'N': 'player_id'}).assign(y=1).drop_duplicates()
    P = P.merge(sig, on=['qid', 'player_id'], how='left'); P['y'] = P['y'].fillna(0).astype(int)
    P = P[P.groupby('qid')['y'].transform('max') == 1].reset_index(drop=True)
    return lake, models, P

def true_rank(P, score):
    s = pd.Series(score, index=P.index).fillna(-np.inf); r = s.groupby(P['qid']).rank(ascending=False, method='average')
    return r[P['y'] == 1].groupby(P['qid'][P['y'] == 1]).min()

def summary(r, name, B=2000, seed=42):
    rng = np.random.default_rng(seed); r = r.to_numpy(); out = {'method': name, 'n': len(r), 'median_rank': np.median(r)}
    for k in (5, 10, 25): 
        hit = r <= k; bs = hit[rng.integers(0, len(r), (B, len(r)))].mean(1); out[f'R@{k}'] = hit.mean(); out[f'R@{k}_ci'] = (np.quantile(bs, .025).round(3), np.quantile(bs, .975).round(3))
    out['MRR'] = (1 / r).mean(); return out

if __name__ == '__main__':
    lake, models, P = build(); P.to_parquet(os.path.join(os.path.dirname(__file__), 'eval_pairs.parquet'))
    print('queries', P['qid'].nunique(), 'rows', len(P), 'by season', P.groupby('t')['qid'].nunique().to_dict())
    rows = [summary(true_rank(P, P['model']), 'Shadow Squad (shipped models)'), summary(true_rank(P, P['log_value']), 'Highest market value'), summary(true_rank(P, P['hazard']), 'Hazard'),
            summary(true_rank(P, -P['value_gap']), 'Value fit'), summary(true_rank(P, P['composite_perf_index']), 'Best young performer'), summary(true_rank(P, P['sim_raw']), 'Raw cosine')]
    print(pd.DataFrame(rows).round(3).to_string())
