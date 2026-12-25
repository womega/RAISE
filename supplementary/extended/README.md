# Results of the extended paper

> P. K. Mvula, P. Branco, G.-V. Jourdan, I.-V. Onut and H. L. Viktor. *Which Explanation for Which Alert? Comparing Rule-Based and Attribution Explanations of Log Anomaly Detectors.* Extended version of the conference paper.

The extended paper presents RAISE-T, a version of RAISE that tests its rules on the detector, and compares it with SHAP, LIME, Anchors and RAISE. RAISE-T + search also searches a line without rules if its rules have little effect on it. This folder holds the results behind its tables and figures. The results in the folder above belong to the conference paper: there, SHAP, LIME and Anchors have the set-up of the conference paper, which is weaker.

RAISE-T is part of the package (`test_rules` and `explain_tested`, with `search_below=0.25` for the search); `examples/tested_rules.py` shows how to use it.

## Files

| File in `data/` | One row for |
|---|---|
| `comparison.csv` | explainer, detector, target system, budget k and way to hide a field: all measures of the masking test. It holds the cross-system comparison, the full intra-system comparison, the 168 lines of the controlled comparison and the random lines |
| `versions_k2.csv` | a version of RAISE-T or another value for one of its settings, a search without rules, or a set-up of SHAP, LIME and Anchors, for every detector and target: measures and calls of the detector per line |
| `rules_from_other_lines_k2.csv` | RAISE-T with rules from 50 to 1,000 other lines of the target. With `then_a_search`, a line is also searched without rules if its rules have an effect of at most 0.25 (`search_below` in the package) |
| `explanations_k2.csv.gz` | an explanation: the fields that RAISE-T, RAISE-T + search, SHAP, LIME or Anchors names for a line, and the probability of an anomaly without them and with only them. `line_index` is the number of the line in the public data |
| `rules_of_raise_t_k2.csv.gz` | a rule that RAISE-T shows, with its counts and its test |

## Settings

The settings were chosen on validation lines of the 28 cross-system scenarios, none of which is in a result here, and they are the same for all detectors. Only RAISE has its own setting for every scenario, and the threshold of the search was not tuned.

| Explainer | Setting |
|---|---|
| RAISE-T | rules with one or two tokens for the two decisions of the detector; at least 5% of the lines (three of 48); every rule tested on up to three lines; ten rules tested on the line; five runs with the seeds 1 to 5 |
| RAISE-T + search | RAISE-T; if the effect of its fields on the line is at most 0.25, the best single field and then its best partner; the two fields with the larger effect are shown |
| SHAP | Kernel SHAP, whole fields, 2,000 samples, no selection of features, only fields that support the decision |
| LIME | whole fields, 2,000 samples, kernel width 25, no selection of features, only fields that support the decision |
| Anchors | Alibi, whole fields, threshold 0.99, delta 0.1, tau 0.15, batches of 100, beam size 1 |
| RAISE | version of the conference paper, best of 11 settings per scenario (`../data/settings.csv`), five runs |

A field that is left out is replaced by the mask token of the detector, by the explainers as in the test. RAISE does not hide fields.

## Cross-system comparison at k = 2

Means over the seven target systems (1,168 lines).

| Fields named by | Comprehensiveness ↑ | Sufficiency ↓ | Remove Damage ↑ | Remove Fix | Keep Damage ↓ | Keep Fix | Lines explained (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.39** | **0.02** | <ins>0.19</ins> | 0.21 | **0.01** | 0.01 | 99.9 |
| SHAP | 0.37 | <ins>0.05</ins> | <ins>0.19</ins> | 0.19 | **0.01** | 0.03 | 91.7 |
| LIME | <ins>0.38</ins> | 0.06 | **0.20** | 0.20 | 0.02 | 0.04 | 93.2 |
| Anchors | 0.27 | 0.11 | 0.14 | 0.15 | 0.04 | 0.05 | 67.8 |
| RAISE | 0.13 | 0.26 | 0.06 | 0.09 | 0.13 | 0.12 | 95.5 |
| Random fields | 0.08 | 0.34 | 0.04 | 0.05 | 0.17 | 0.18 | – |

Comprehensiveness by target system:

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.274** | 0.256 | **0.459** | **0.397** | 0.552 | **0.355** | **0.406** | **0.386** |
| SHAP | 0.233 | <ins>0.276</ins> | <ins>0.411</ins> | 0.396 | <ins>0.567</ins> | 0.310 | 0.389 | 0.369 |
| LIME | <ins>0.262</ins> | **0.280** | 0.408 | **0.397** | **0.570** | <ins>0.324</ins> | **0.406** | <ins>0.378</ins> |
| Anchors | 0.199 | 0.148 | 0.377 | 0.348 | 0.172 | 0.311 | 0.315 | 0.267 |
| RAISE | 0.141 | 0.021 | 0.243 | 0.252 | 0.136 | 0.058 | 0.093 | 0.135 |
| Random fields | 0.074 | 0.020 | 0.130 | 0.167 | 0.057 | 0.076 | 0.065 | 0.084 |
| Best pair | 0.281 | 0.291 | 0.465 | 0.399 | 0.576 | 0.362 | 0.429 | 0.400 |

Sufficiency by target system:

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.033** | **0.021** | **0.034** | **0.003** | **0.023** | **0.018** | **0.041** | **0.025** |
| SHAP | <ins>0.069</ins> | <ins>0.031</ins> | 0.069 | <ins>0.013</ins> | <ins>0.029</ins> | <ins>0.053</ins> | <ins>0.095</ins> | <ins>0.051</ins> |
| LIME | 0.082 | 0.048 | 0.073 | 0.018 | 0.033 | 0.059 | <ins>0.095</ins> | 0.058 |
| Anchors | 0.224 | 0.179 | <ins>0.041</ins> | 0.034 | 0.059 | 0.095 | 0.136 | 0.110 |
| RAISE | 0.267 | 0.411 | 0.249 | 0.211 | 0.152 | 0.247 | 0.268 | 0.258 |
| Random fields | 0.321 | 0.404 | 0.336 | 0.183 | 0.373 | 0.352 | 0.398 | 0.338 |
| Best pair | 0.033 | 0.020 | −0.001 | 0.002 | 0.023 | 0.017 | 0.032 | 0.018 |

Comprehensiveness for decisions that depend on the text and for default answers, which stay the same when the whole line is hidden:

| Fields named by | Alerts, depend on the text ↑ | Alerts, default answers ↑ | Normal, depend on the text ↑ | Normal, default answers ↑ |
|---|---:|---:|---:|---:|
| RAISE-T | **0.85** | **0.40** | **0.33** | 0.22 |
| SHAP | <ins>0.82</ins> | 0.35 | 0.31 | <ins>0.24</ins> |
| LIME | 0.81 | <ins>0.38</ins> | **0.33** | **0.25** |
| Anchors | 0.81 | 0.29 | 0.16 | 0.11 |
| RAISE | 0.41 | 0.13 | 0.11 | 0.02 |
| Random fields | 0.30 | 0.06 | 0.07 | 0.03 |
| All fields | 0.81 | 0.00 | 0.96 | 0.14 |

Tests: exact two-sided Wilcoxon signed-rank test over the seven systems, Holm's correction over the three comparisons of a measure.

| Measure | RAISE-T against | Mean difference | RAISE-T higher | RAISE-T lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | LIME | +0.01 | 4 | 3 | 0.578 | 0.578 |
| Comprehensiveness | SHAP | +0.02 | 5 | 2 | 0.219 | 0.438 |
| Comprehensiveness | RAISE | +0.25 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | LIME | −0.03 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | SHAP | −0.03 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | RAISE | −0.23 | 0 | 7 | 0.016 | 0.047 |
| Remove Fix | LIME | +0.01 | 3 | 4 | 0.578 | 1.000 |
| Remove Fix | SHAP | +0.01 | 3 | 4 | 0.578 | 1.000 |
| Remove Fix | RAISE | +0.12 | 7 | 0 | 0.016 | 0.047 |

Overlap of the first two fields (Jaccard index):

| Pair | All lines | Lines that both explain |
|---|---:|---:|
| RAISE-T–SHAP | 0.55 | 0.61 |
| RAISE-T–LIME | 0.57 | 0.60 |
| RAISE-T–Anchors | 0.32 | 0.45 |
| RAISE-T–RAISE | 0.25 | 0.25 |
| SHAP–LIME | 0.76 | 0.83 |
| SHAP–Anchors | 0.38 | 0.55 |
| SHAP–RAISE | 0.21 | 0.24 |
| LIME–Anchors | 0.38 | 0.55 |
| LIME–RAISE | 0.22 | 0.25 |
| Anchors–RAISE | 0.17 | 0.28 |
| Two random choices | 0.18 | 0.18 |

Kinds of fields among the first two:

| Fields named by | Dates and times (%) | Numbers and identifiers (%) | Words (%) |
|---|---:|---:|---:|
| RAISE-T | 34 | 33 | 33 |
| SHAP | 32 | 37 | 31 |
| LIME | 32 | 38 | 30 |
| Anchors | 26 | 42 | 32 |
| RAISE | 19 | 32 | 48 |
| Fields of the lines | 19 | 27 | 54 |

## Set-up of SHAP and LIME

Cross-system detectors, k = 2. The usual units are subwords for SHAP and words for LIME.

| Set-up | SHAP, comprehensiveness ↑ | SHAP, sufficiency ↓ | LIME, comprehensiveness ↑ | LIME, sufficiency ↓ |
|---|---:|---:|---:|---:|
| Usual units, by absolute value | 0.24 | 0.11 | 0.26 | 0.11 |
| Usual units, by support | 0.30 | 0.08 | 0.29 | 0.10 |
| Fields, by absolute value | 0.25 | 0.09 | 0.27 | 0.08 |
| Fields, by support | 0.37 | 0.05 | 0.38 | 0.06 |
| Fields, by support, 100 samples | 0.36 | 0.05 | 0.36 | 0.06 |

## Random lines

Cross-system detectors, k = 2, 1,344 random lines, half of them alerts where the detector gives enough.

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.249** | 0.422 | 0.514 | <ins>0.291</ins> | 0.617 | **0.306** | 0.501 | 0.414 |
| SHAP | 0.236 | <ins>0.437</ins> | <ins>0.516</ins> | <ins>0.291</ins> | <ins>0.656</ins> | 0.285 | <ins>0.540</ins> | <ins>0.423</ins> |
| LIME | <ins>0.242</ins> | **0.450** | **0.523** | **0.294** | **0.671** | <ins>0.289</ins> | **0.559** | **0.432** |
| Anchors | 0.214 | 0.298 | 0.367 | 0.235 | 0.302 | 0.249 | 0.446 | 0.302 |
| RAISE | 0.165 | 0.154 | 0.187 | 0.081 | 0.097 | 0.032 | 0.053 | 0.110 |
| Random fields | 0.074 | 0.103 | 0.146 | 0.059 | 0.066 | 0.039 | 0.054 | 0.077 |

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **−0.018** | **−0.009** | **0.109** | 0.003 | **0.107** | **−0.036** | **−0.022** | **0.019** |
| SHAP | <ins>−0.012</ins> | <ins>−0.002</ins> | <ins>0.112</ins> | **−0.007** | <ins>0.112</ins> | <ins>−0.004</ins> | <ins>−0.002</ins> | <ins>0.028</ins> |
| LIME | −0.006 | 0.022 | 0.115 | <ins>−0.005</ins> | 0.117 | −0.002 | 0.005 | 0.035 |
| Anchors | 0.202 | 0.039 | 0.114 | 0.013 | 0.120 | 0.033 | 0.057 | 0.083 |
| RAISE | 0.135 | 0.288 | 0.296 | 0.183 | 0.273 | 0.223 | 0.291 | 0.241 |
| Random fields | 0.251 | 0.365 | 0.348 | 0.174 | 0.340 | 0.333 | 0.290 | 0.300 |

## RAISE-T with a search on the line

If the rules have an effect of at most 0.25 on a line, RAISE-T + search also searches this line without rules and shows the two fields with the larger effect. The idea came from the results of the main comparison. We therefore fixed the method and its tests before we ran it on the random lines and in the intra-system comparison, and there is no test for the main comparison. The threshold was not tuned; thresholds from 0.05 to 0.50 give similar results. The search without rules is a control: the same search on every line.

Comprehensiveness at k = 2 by system:

| Lines | Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Main comparison | RAISE-T | <ins>0.274</ins> | 0.256 | <ins>0.459</ins> | <ins>0.397</ins> | 0.552 | <ins>0.355</ins> | <ins>0.406</ins> | <ins>0.386</ins> |
| Main comparison | RAISE-T + search | **0.278** | **0.284** | **0.462** | **0.399** | <ins>0.568</ins> | **0.358** | **0.429** | **0.397** |
| Main comparison | SHAP | 0.233 | 0.276 | 0.411 | 0.396 | 0.567 | 0.310 | 0.389 | 0.369 |
| Main comparison | LIME | 0.262 | <ins>0.280</ins> | 0.408 | <ins>0.397</ins> | **0.570** | 0.324 | <ins>0.406</ins> | 0.378 |
| Main comparison | Anchors | 0.199 | 0.148 | 0.377 | 0.348 | 0.172 | 0.311 | 0.315 | 0.267 |
| Main comparison | RAISE | 0.141 | 0.021 | 0.243 | 0.252 | 0.136 | 0.058 | 0.093 | 0.135 |
| Main comparison | Search without rules | 0.252 | 0.279 | 0.462 | 0.399 | 0.532 | 0.350 | 0.429 | 0.386 |
| Random lines | RAISE-T | <ins>0.249</ins> | 0.422 | 0.514 | 0.291 | 0.617 | <ins>0.306</ins> | 0.501 | 0.414 |
| Random lines | RAISE-T + search | **0.259** | **0.458** | **0.526** | **0.322** | 0.646 | **0.312** | **0.569** | **0.442** |
| Random lines | SHAP | 0.236 | 0.437 | 0.516 | 0.291 | <ins>0.656</ins> | 0.285 | 0.540 | 0.423 |
| Random lines | LIME | 0.242 | <ins>0.450</ins> | <ins>0.523</ins> | <ins>0.294</ins> | **0.671** | 0.289 | <ins>0.559</ins> | <ins>0.432</ins> |
| Random lines | Anchors | 0.214 | 0.298 | 0.367 | 0.235 | 0.302 | 0.249 | 0.446 | 0.302 |
| Random lines | RAISE | 0.165 | 0.154 | 0.187 | 0.081 | 0.097 | 0.032 | 0.053 | 0.110 |
| Random lines | Search without rules | 0.247 | 0.454 | 0.522 | 0.304 | 0.578 | 0.318 | 0.587 | 0.430 |
| Intra-system comparison | RAISE-T | <ins>0.423</ins> | 0.471 | 0.267 | <ins>0.532</ins> | 0.297 | **0.544** | 0.412 | <ins>0.421</ins> |
| Intra-system comparison | RAISE-T + search | **0.434** | <ins>0.497</ins> | **0.271** | **0.539** | **0.350** | **0.544** | **0.414** | **0.436** |
| Intra-system comparison | SHAP | 0.373 | 0.493 | 0.261 | 0.509 | 0.291 | 0.523 | 0.413 | 0.409 |
| Intra-system comparison | LIME | 0.383 | **0.499** | **0.271** | 0.516 | <ins>0.316</ins> | 0.539 | **0.414** | 0.420 |
| Intra-system comparison | Anchors | 0.265 | 0.399 | 0.096 | 0.385 | 0.160 | 0.291 | 0.357 | 0.279 |
| Intra-system comparison | RAISE | 0.170 | 0.103 | 0.034 | 0.186 | 0.052 | 0.197 | 0.059 | 0.114 |
| Intra-system comparison | Search without rules | 0.427 | 0.481 | 0.262 | 0.533 | 0.335 | 0.528 | 0.414 | 0.426 |

Sufficiency at k = 2 by system:

| Lines | Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Main comparison | RAISE-T | **0.033** | <ins>0.021</ins> | <ins>0.034</ins> | <ins>0.003</ins> | **0.023** | <ins>0.018</ins> | <ins>0.041</ins> | <ins>0.025</ins> |
| Main comparison | RAISE-T + search | **0.033** | **0.020** | **0.002** | **0.002** | **0.023** | **0.017** | **0.040** | **0.020** |
| Main comparison | SHAP | 0.069 | 0.031 | 0.069 | 0.013 | 0.029 | 0.053 | 0.095 | 0.051 |
| Main comparison | LIME | 0.082 | 0.048 | 0.073 | 0.018 | 0.033 | 0.059 | 0.095 | 0.058 |
| Main comparison | Anchors | 0.224 | 0.179 | 0.041 | 0.034 | 0.059 | 0.095 | 0.136 | 0.110 |
| Main comparison | RAISE | 0.267 | 0.411 | 0.249 | 0.211 | 0.152 | 0.247 | 0.268 | 0.258 |
| Main comparison | Search without rules | 0.070 | 0.021 | 0.034 | 0.002 | 0.024 | 0.025 | 0.041 | 0.031 |
| Random lines | RAISE-T | <ins>−0.018</ins> | <ins>−0.009</ins> | <ins>0.109</ins> | 0.003 | <ins>0.107</ins> | **−0.036** | <ins>−0.022</ins> | <ins>0.019</ins> |
| Random lines | RAISE-T + search | **−0.022** | **−0.015** | **0.074** | **−0.017** | **0.105** | <ins>−0.035</ins> | **−0.050** | **0.006** |
| Random lines | SHAP | −0.012 | −0.002 | 0.112 | <ins>−0.007</ins> | 0.112 | −0.004 | −0.002 | 0.028 |
| Random lines | LIME | −0.006 | 0.022 | 0.115 | −0.005 | 0.117 | −0.002 | 0.005 | 0.035 |
| Random lines | Anchors | 0.202 | 0.039 | 0.114 | 0.013 | 0.120 | 0.033 | 0.057 | 0.083 |
| Random lines | RAISE | 0.135 | 0.288 | 0.296 | 0.183 | 0.273 | 0.223 | 0.291 | 0.241 |
| Random lines | Search without rules | −0.006 | −0.023 | 0.080 | −0.017 | 0.104 | −0.001 | −0.059 | 0.011 |
| Intra-system comparison | RAISE-T | <ins>0.002</ins> | <ins>0.025</ins> | <ins>0.010</ins> | <ins>0.044</ins> | <ins>0.049</ins> | **0.000** | **0.036** | <ins>0.024</ins> |
| Intra-system comparison | RAISE-T + search | **0.000** | **0.018** | **0.004** | **0.042** | **0.037** | **0.000** | **0.036** | **0.020** |
| Intra-system comparison | SHAP | 0.015 | <ins>0.025</ins> | 0.015 | 0.058 | 0.071 | 0.001 | 0.037 | 0.032 |
| Intra-system comparison | LIME | 0.026 | 0.026 | 0.016 | 0.057 | 0.073 | **0.000** | 0.037 | 0.034 |
| Intra-system comparison | Anchors | 0.144 | 0.060 | 0.086 | 0.124 | 0.128 | 0.062 | 0.108 | 0.102 |
| Intra-system comparison | RAISE | 0.204 | 0.416 | 0.268 | 0.308 | 0.352 | 0.238 | 0.296 | 0.298 |
| Intra-system comparison | Search without rules | 0.009 | 0.024 | 0.007 | 0.044 | 0.050 | 0.000 | 0.036 | 0.024 |

Tests: exact two-sided Wilcoxon signed-rank test over the seven systems, Holm's correction over the two comparisons of a measure.

| Lines | Measure | RAISE-T + search against | Mean difference | Higher | Lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main comparison | Comprehensiveness | SHAP | +0.028 | 7 | 0 | – | – |
| Main comparison | Comprehensiveness | LIME | +0.019 | 6 | 1 | – | – |
| Main comparison | Sufficiency | SHAP | −0.032 | 0 | 7 | – | – |
| Main comparison | Sufficiency | LIME | −0.038 | 0 | 7 | – | – |
| Random lines | Comprehensiveness | SHAP | +0.019 | 6 | 1 | 0.031 | 0.062 |
| Random lines | Comprehensiveness | LIME | +0.010 | 6 | 1 | 0.219 | 0.219 |
| Random lines | Sufficiency | SHAP | −0.023 | 0 | 7 | 0.016 | 0.031 |
| Random lines | Sufficiency | LIME | −0.030 | 0 | 7 | 0.016 | 0.031 |
| Intra-system comparison | Comprehensiveness | SHAP | +0.027 | 7 | 0 | 0.016 | 0.031 |
| Intra-system comparison | Comprehensiveness | LIME | +0.016 | 5 | 2 | 0.109 | 0.109 |
| Intra-system comparison | Sufficiency | SHAP | −0.012 | 0 | 7 | 0.016 | 0.031 |
| Intra-system comparison | Sufficiency | LIME | −0.014 | 1 | 6 | 0.031 | 0.031 |

## Intra-system comparison at k = 2

280 detectors from a ten-fold cross-validation, 9,290 lines that they did not see in training.

| Fields named by | Comprehensiveness ↑ | Sufficiency ↓ | Remove Damage ↑ | Remove Fix | Keep Damage ↓ | Keep Fix | Lines explained (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.42** | **0.02** | **0.34** | 0.09 | **0.01** | 0.01 | 100.0 |
| SHAP | 0.41 | <ins>0.03</ins> | 0.33 | 0.09 | <ins>0.02</ins> | 0.02 | 99.1 |
| LIME | **0.42** | <ins>0.03</ins> | **0.34** | 0.09 | <ins>0.02</ins> | 0.02 | 99.7 |
| Anchors | 0.28 | 0.10 | 0.22 | 0.07 | 0.05 | 0.02 | 61.8 |
| RAISE | 0.11 | 0.30 | 0.09 | 0.03 | 0.23 | 0.08 | 89.0 |
| Random fields | 0.06 | 0.37 | 0.04 | 0.02 | 0.30 | 0.08 | – |

Comprehensiveness by system:

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.423** | 0.471 | <ins>0.267</ins> | **0.532** | <ins>0.297</ins> | **0.544** | 0.412 | **0.421** |
| SHAP | 0.373 | <ins>0.493</ins> | 0.261 | 0.509 | 0.291 | 0.523 | <ins>0.413</ins> | 0.409 |
| LIME | <ins>0.383</ins> | **0.499** | **0.271** | <ins>0.516</ins> | **0.316** | <ins>0.539</ins> | **0.414** | <ins>0.420</ins> |
| Anchors | 0.265 | 0.399 | 0.096 | 0.385 | 0.160 | 0.291 | 0.357 | 0.279 |
| RAISE | 0.170 | 0.103 | 0.034 | 0.186 | 0.052 | 0.197 | 0.059 | 0.114 |
| Random fields | 0.153 | 0.045 | 0.029 | 0.129 | 0.043 | 0.024 | 0.030 | 0.065 |

Sufficiency by system:

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.002** | **0.025** | **0.010** | **0.044** | **0.049** | **0.000** | **0.036** | **0.024** |
| SHAP | <ins>0.015</ins> | **0.025** | <ins>0.015</ins> | 0.058 | <ins>0.071</ins> | 0.001 | <ins>0.037</ins> | <ins>0.032</ins> |
| LIME | 0.026 | 0.026 | 0.016 | <ins>0.057</ins> | 0.073 | **0.000** | <ins>0.037</ins> | 0.034 |
| Anchors | 0.144 | 0.060 | 0.086 | 0.124 | 0.128 | 0.062 | 0.108 | 0.102 |
| RAISE | 0.204 | 0.416 | 0.268 | 0.308 | 0.352 | 0.238 | 0.296 | 0.298 |
| Random fields | 0.312 | 0.413 | 0.285 | 0.408 | 0.372 | 0.446 | 0.351 | 0.370 |

| Fields named by | Alerts, depend on the text ↑ | Alerts, default answers ↑ | Normal, depend on the text ↑ | Normal, default answers ↑ |
|---|---:|---:|---:|---:|
| RAISE-T | **0.72** | **0.52** | **0.35** | **0.22** |
| SHAP | <ins>0.71</ins> | 0.48 | 0.34 | **0.22** |
| LIME | <ins>0.71</ins> | <ins>0.51</ins> | **0.35** | **0.22** |
| Anchors | 0.51 | 0.35 | 0.17 | 0.14 |
| RAISE | 0.22 | 0.09 | 0.08 | 0.06 |
| Random fields | 0.14 | 0.10 | 0.05 | 0.02 |
| All fields | 0.83 | 0.13 | 0.82 | 0.16 |

| Measure | RAISE-T against | Mean difference | RAISE-T higher | RAISE-T lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | LIME | 0.00 | 3 | 4 | 1.000 | 1.000 |
| Comprehensiveness | SHAP | +0.01 | 5 | 2 | 0.219 | 0.438 |
| Comprehensiveness | RAISE | +0.31 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | LIME | −0.01 | 1 | 6 | 0.031 | 0.047 |
| Sufficiency | SHAP | −0.01 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | RAISE | −0.27 | 0 | 7 | 0.016 | 0.047 |
| Remove Fix | LIME | 0.00 | 2 | 3 | 1.000 | 1.000 |
| Remove Fix | SHAP | 0.00 | 2 | 4 | 1.000 | 1.000 |
| Remove Fix | RAISE | +0.06 | 6 | 0 | 0.031 | 0.094 |

| Pair | All lines | Lines that both explain |
|---|---:|---:|
| RAISE-T–SHAP | 0.58 | 0.59 |
| RAISE-T–LIME | 0.57 | 0.57 |
| RAISE-T–Anchors | 0.29 | 0.48 |
| RAISE-T–RAISE | 0.23 | 0.27 |
| SHAP–LIME | 0.72 | 0.73 |
| SHAP–Anchors | 0.33 | 0.54 |
| SHAP–RAISE | 0.22 | 0.26 |
| LIME–Anchors | 0.33 | 0.54 |
| LIME–RAISE | 0.21 | 0.25 |
| Anchors–RAISE | 0.11 | 0.21 |
| Two random choices | 0.11 | 0.11 |

| Fields named by | Dates and times (%) | Numbers and identifiers (%) | Words (%) |
|---|---:|---:|---:|
| RAISE-T | 33 | 28 | 39 |
| SHAP | 33 | 26 | 41 |
| LIME | 31 | 29 | 40 |
| Anchors | 27 | 23 | 50 |
| RAISE | 21 | 31 | 49 |
| Fields of the lines | 18 | 26 | 56 |
