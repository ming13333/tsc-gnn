| Edge set / contrast | Normalisation | E | At floor | Real excess | Matched random priors (n) | Mean ± SD | 2.5–97.5 % | Random above real | p | Real / random | Same sign |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 d sham vs 2 d stroke | Raw counts | 3697 | 965 | 9.14× | 400 | 9.23 ± 0.22 | 8.79–9.68 | 264 | 0.6608 | 0.99 | 97% |
| 2 d sham vs 2 d stroke | Depth-residualised | 3697 | 447 | 4.23× | 400 | 3.44 ± 0.17 | 3.10–3.78 | 1 | 0.0050 | 1.23 | 82% |
| 2 d sham vs 2 d stroke | log1p-CPM | 3697 | 454 | 4.30× | 1000 | 3.70 ± 0.16 | 3.38–4.01 | 0 | 0.000999 | 1.16 | 80% |
| 2 d sham vs 2 d stroke, TF pairing shuffled | log1p-CPM | 3697 | 454 | 4.30× | 200 | 3.91 ± 0.17 | 3.56–4.24 | 3 | 0.0199 | 1.10 | 80% |
| 2 d stroke vs 14 d stroke | log1p-CPM | 4289 | 189 | 1.54× | 200 | 1.37 ± 0.09 | 1.19–1.53 | 5 | 0.0299 | 1.13 | 42% |
| 2 d sham vs 2 d stroke, microglia | log1p-CPM | 3585 | 236 | 2.30× | 1000 | 2.12 ± 0.14 | 1.85–2.38 | 91 | 0.0919 | 1.09 | 85% |
| 2 d sham vs 2 d stroke, endothelium | log1p-CPM | 1699 | 57 | 1.17× | 1000 | 1.26 ± 0.15 | 0.99–1.57 | 682 | 0.6823 | 0.93 | 84% |
| 2 d sham vs 2 d stroke, depth matched to 300 counts/cell | Raw counts (thinned) | 2164 | 142 | 2.30× | 200 | 1.91 ± 0.16 | 1.63–2.19 | 2 | 0.0149 | 1.20 | 58% |
| Depth-only contrast, arms balanced for injury (2 sham + 2 stroke each) | Raw counts (thinned) | 3009 | 987 | 11.48× | 200 | 11.40 ± 0.27 | 10.92–11.96 | 76 | 0.3831 | 1.01 | 94% |

Fold = k / (2E/70), where k is the number of edges reaching the permutation floor and 2E/70 the expectation under label exchangeability; p = (1 + #{random fold > real fold}) / (1 + n), the strict convention (the ≥ convention gives 0.101 for microglia and 0.730 for endothelium and changes no conclusion). In the two depth-matched rows E is the number of locked edges still estimable after thinning (3,697 locked), so these folds are comparable to the other rows only through the real/random ratio.
