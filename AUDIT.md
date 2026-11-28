# Audit of the end-sem build (November 2026)

Every number below was recomputed from the tables in `lake/` with `tools/eval_local.py` and `endsem_07_course_topics.ipynb`; the published master table was reproduced exactly (82 queries, v1 recall@10 0.305) before anything was changed.

## Flaws found

| # | Flaw | Evidence | Status |
|---|---|---|---|
| 1 | The learned ranker (engine v1) loses to two one-line baselines on every metric | Recall@10: v1 0.31, highest market value 0.37, move-up hazard alone 0.39. Median rank 20 vs 15.3 and 15.0. SHAP: `value_gap` carries 0.36 of mean absolute SHAP, the next feature 0.05 | **Fixed.** Engine v2 = equal blend of within-query percentiles of the ranker, market value and hazard. Recall@10 0.40, recall@25 0.72 (v1 0.57, sign-flip p = 0.007), median rank 14.25. Weights fixed a priori; walk-forward tuning was worse (0.34). Not significantly better than market value alone (p = 0.71) |
| 2 | Dashboard backtests of 2017-2019 were scored by a model that had seen those summers, but were labelled "what the list would have said" | `rank()` falls back to the 2020 model, trained on t <= 2019 | **Fixed.** Only 2020-2024 are offered; `out_of_time` is now correct |
| 3 | Style translation, the headline idea, does not predict next-season numbers better than raw numbers | Scaled MAE 0.4944 vs 0.4951, 95% CI of the difference [-0.0043, 0.0026]; the no-translation ablation is not worse | **Disclosed** on the site; kept as a feature and display |
| 4 | Two engine features add noise | Removing PageRank or the pattern-match score improves median rank (17.5 vs 20) | **Open.** Needs a refit on the full lake (raw Kaggle data); v2 sidesteps it |
| 5 | The live (2025-26) inputs drift from training | PSI `seller_sales` 1.06, `hist_league` 0.49 (above 0.25 is a large shift) | **Disclosed** on the site. A fix needs the raw transfer dump |
| 6 | Course topics missing | No MCC or balanced accuracy, no k-NN or RBF SVM, no classifier selection, no Gower or HEOM, no k-medoids, fuzzy c-means, k-prototypes or OPTICS; GA had only roulette selection and one-point crossover, no mutation study or random-search baseline | **Fixed** in `endsem_07_course_topics.ipynb` (and `src/ga.py`) |
| 7 | The "why" text explained only the learned ranker | | **Fixed.** It now says which blend part carried the rank, then the SHAP reasons |
| 8 | Budget rebuild table text garbled in Streamlit | `st.dataframe` canvas does not draw the custom font | **Fixed** (`st.table`) |
| 9 | Reproduction instructions are Linux-only and need Python 3.12 | `.venv/bin`, `run_nb.sh`; numpy 2.5.4 needs Python >= 3.12 | Noted in README |
| 10 | Case studies and report screenshots were picked with v1 ranks | `endsem_06_explain` | **Open.** Rerun notebooks 04-06 with the data download |

## What notebook 07 found

- Classifier selection (17 configurations, MCC): linear models form the top tier (balanced linear SVM 0.18, logistic regression 0.17); unpruned tree, small-k k-NN and the MLP form the bottom tier. Accuracy is 0.875 to 0.897 for all of them.
- Similarity alone: Gower has the best median rank (29.5) and recall@25 (0.48) of the pure measures; HEOM does not help; all are far behind the engine (0.72).
- Clustering centre-backs: partitioning methods agree with the Spark archetypes at ARI 0.17 to 0.35; DBSCAN, OPTICS and HDBSCAN find no groups; fuzzy c-means calls 36% of centre-backs hybrids.
- GA operators on 24 real rebuilds: random search reaches the optimum in 55% of runs, the GA in 71% to 98%; elitism and a bit-flip rate near 0.15 matter most.
