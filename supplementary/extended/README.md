# Results of the extended paper

> P. K. Mvula, P. Branco, G.-V. Jourdan, I.-V. Onut and H. L. Viktor. *Which Explanation for Which Alert? Comparing Rule-Based and Attribution Explanations of Log Anomaly Detectors.* Extended version of the conference paper.

The extended paper presents RAISE-T, a version of RAISE that tests its rules on the detector, and compares it with SHAP, LIME, Anchors and RAISE. RAISE-T + search is RAISE-T with a search: if its rules have little effect on a line, it also searches this line field by field. This folder holds the results behind the tables and figures of the paper. The results in the folder above belong to the conference paper. There, SHAP, LIME and Anchors have the set-up of the conference paper, which the extended paper calls the usual set-up. Here, they have the stronger one, which is more faithful.

RAISE-T is part of the package (`test_rules` and `explain_tested`, with `search_below=0.25` for the search); `examples/tested_rules.py` shows how to use it.

## Files

| File in `data/` | One row for |
|---|---|
| `comparison.csv` | explainer, detector, target system, budget k and way to hide a field: all measures of the masking test. It holds the cross-system comparison, the full intra-system comparison, the 168 lines of the controlled comparison and the random lines |
| `versions_k2.csv` | a version of RAISE-T or another value for one of its settings, the same test without rules, or a set-up of SHAP, LIME and Anchors, for every detector and target: measures and calls of the detector per line |
| `rules_from_other_lines_k2.csv` | RAISE-T with rules from 50 to 1,000 other lines of the target. With `then_a_search`, a line is also searched field by field if its rules have an effect of at most 0.25 (`search_below` in the package) |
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
| RAISE-T | <ins>0.39</ins> | **0.02** | 0.19 | 0.21 | <ins>0.01</ins> | 0.01 | 99.9 |
| RAISE-T + search | **0.40** | **0.02** | **0.20** | 0.21 | **0.00** | 0.01 | 100.0 |
| SHAP | 0.37 | 0.05 | 0.19 | 0.19 | <ins>0.01</ins> | 0.03 | 91.7 |
| LIME | 0.38 | 0.06 | **0.20** | 0.20 | 0.02 | 0.04 | 93.2 |
| Anchors | 0.27 | 0.11 | 0.14 | 0.15 | 0.04 | 0.05 | 67.8 |
| RAISE | 0.13 | 0.26 | 0.06 | 0.09 | 0.13 | 0.12 | 95.5 |
| Random fields | 0.08 | 0.34 | 0.04 | 0.05 | 0.17 | 0.18 | – |

Comprehensiveness by target system:

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>0.274</ins> | 0.256 | <ins>0.459</ins> | <ins>0.397</ins> | 0.552 | <ins>0.355</ins> | <ins>0.406</ins> | <ins>0.386</ins> |
| RAISE-T + search | **0.278** | **0.284** | **0.462** | **0.399** | <ins>0.568</ins> | **0.358** | **0.429** | **0.397** |
| SHAP | 0.233 | 0.276 | 0.411 | 0.396 | 0.567 | 0.310 | 0.389 | 0.369 |
| LIME | 0.262 | <ins>0.280</ins> | 0.408 | <ins>0.397</ins> | **0.570** | 0.324 | <ins>0.406</ins> | 0.378 |
| Anchors | 0.199 | 0.148 | 0.377 | 0.348 | 0.172 | 0.311 | 0.315 | 0.267 |
| RAISE | 0.141 | 0.021 | 0.243 | 0.252 | 0.136 | 0.058 | 0.093 | 0.135 |
| Random fields | 0.074 | 0.020 | 0.130 | 0.167 | 0.057 | 0.076 | 0.065 | 0.084 |
| Best pair | 0.281 | 0.291 | 0.465 | 0.399 | 0.576 | 0.362 | 0.429 | 0.400 |

Sufficiency by target system:

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | **0.033** | <ins>0.021</ins> | <ins>0.034</ins> | <ins>0.003</ins> | **0.023** | <ins>0.018</ins> | <ins>0.041</ins> | <ins>0.025</ins> |
| RAISE-T + search | **0.033** | **0.020** | **0.002** | **0.002** | **0.023** | **0.017** | **0.040** | **0.020** |
| SHAP | 0.069 | 0.031 | 0.069 | 0.013 | 0.029 | 0.053 | 0.095 | 0.051 |
| LIME | 0.082 | 0.048 | 0.073 | 0.018 | 0.033 | 0.059 | 0.095 | 0.058 |
| Anchors | 0.224 | 0.179 | 0.041 | 0.034 | 0.059 | 0.095 | 0.136 | 0.110 |
| RAISE | 0.267 | 0.411 | 0.249 | 0.211 | 0.152 | 0.247 | 0.268 | 0.258 |
| Random fields | 0.321 | 0.404 | 0.336 | 0.183 | 0.373 | 0.352 | 0.398 | 0.338 |
| Best pair | 0.033 | 0.020 | −0.001 | 0.002 | 0.023 | 0.017 | 0.032 | 0.018 |

Comprehensiveness for decisions that need the text and for default answers, which stay the same when the whole line is hidden:

| Fields named by | Alerts, need the text ↑ | Alerts, default answers ↑ | Normal, need the text ↑ | Normal, default answers ↑ |
|---|---:|---:|---:|---:|
| RAISE-T | **0.85** | <ins>0.40</ins> | <ins>0.33</ins> | 0.22 |
| RAISE-T + search | **0.85** | **0.44** | **0.34** | **0.25** |
| SHAP | 0.82 | 0.35 | 0.31 | 0.24 |
| LIME | 0.81 | 0.38 | <ins>0.33</ins> | **0.25** |
| Anchors | 0.81 | 0.29 | 0.16 | 0.11 |
| RAISE | 0.41 | 0.13 | 0.11 | 0.02 |
| Random fields | 0.30 | 0.06 | 0.07 | 0.03 |
| All fields | 0.81 | 0.00 | 0.96 | 0.14 |

Tests: exact two-sided Wilcoxon signed-rank test over the seven systems, with Holm's correction for the three comparisons of a measure. We chose these nine comparisons before RAISE-T explained any of these lines.

| Measure | RAISE-T against | Mean difference | RAISE-T higher | RAISE-T lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | SHAP | +0.02 | 5 | 2 | 0.219 | 0.438 |
| Comprehensiveness | LIME | +0.01 | 4 | 3 | 0.578 | 0.578 |
| Comprehensiveness | RAISE | +0.25 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | SHAP | −0.03 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | LIME | −0.03 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | RAISE | −0.23 | 0 | 7 | 0.016 | 0.047 |
| Remove Fix | SHAP | +0.01 | 3 | 4 | 0.578 | 1.000 |
| Remove Fix | LIME | +0.01 | 3 | 4 | 0.578 | 1.000 |
| Remove Fix | RAISE | +0.12 | 7 | 0 | 0.016 | 0.047 |

Overlap of the first two fields (Jaccard index):

| Pair | All lines | Lines that both explain |
|---|---:|---:|
| RAISE-T and RAISE-T + search | 0.83 | 0.83 |
| RAISE-T and SHAP | 0.55 | 0.61 |
| RAISE-T and LIME | 0.57 | 0.60 |
| RAISE-T and Anchors | 0.32 | 0.45 |
| RAISE-T and RAISE | 0.25 | 0.25 |
| RAISE-T + search and SHAP | 0.60 | 0.66 |
| RAISE-T + search and LIME | 0.60 | 0.63 |
| RAISE-T + search and Anchors | 0.32 | 0.46 |
| RAISE-T + search and RAISE | 0.24 | 0.25 |
| SHAP and LIME | 0.76 | 0.83 |
| SHAP and Anchors | 0.38 | 0.55 |
| SHAP and RAISE | 0.21 | 0.24 |
| LIME and Anchors | 0.38 | 0.55 |
| LIME and RAISE | 0.22 | 0.25 |
| Anchors and RAISE | 0.17 | 0.28 |
| Two random choices | 0.18 | 0.18 |

Kinds of fields among the first two:

| Fields named by | Dates and times (%) | Numbers and identifiers (%) | Words (%) |
|---|---:|---:|---:|
| RAISE-T | 34 | 33 | 33 |
| RAISE-T + search | 33 | 33 | 34 |
| SHAP | 32 | 37 | 31 |
| LIME | 32 | 38 | 30 |
| Anchors | 26 | 42 | 32 |
| RAISE | 19 | 32 | 48 |
| Fields of the lines | 19 | 27 | 54 |

## Set-up of SHAP, LIME and Anchors

Cross-system detectors, k = 2. The usual units are subwords for SHAP, and words for LIME and Anchors. A signed ranking leaves out what speaks against the decision. Anchors gives a clause and no ranking; in the stronger set-up, it masks whole fields instead of replacing words, and its clauses must keep the decision in 99% of the copies.

| Set-up | SHAP, comprehensiveness ↑ | SHAP, sufficiency ↓ | LIME, comprehensiveness ↑ | LIME, sufficiency ↓ | Anchors, comprehensiveness ↑ | Anchors, sufficiency ↓ |
|---|---:|---:|---:|---:|---:|---:|
| Usual set-up: subwords or words, by absolute value | 0.24 | 0.11 | 0.26 | 0.11 | 0.18 | 0.40 |
| Subwords or words, signed ranking | 0.30 | 0.08 | 0.29 | 0.10 | – | – |
| Fields, by absolute value | 0.25 | 0.09 | 0.27 | 0.08 | – | – |
| Stronger set-up: fields, signed ranking | 0.37 | 0.05 | 0.38 | 0.06 | 0.27 | 0.11 |
| Stronger set-up with 100 samples | 0.36 | 0.05 | 0.36 | 0.06 | – | – |

## Random lines

Cross-system detectors, k = 2, 1,344 random lines, half of them alerts where the detector gives enough.

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>0.249</ins> | 0.422 | 0.514 | 0.291 | 0.617 | <ins>0.306</ins> | 0.501 | 0.414 |
| RAISE-T + search | **0.259** | **0.458** | **0.526** | **0.322** | 0.646 | **0.312** | **0.569** | **0.442** |
| SHAP | 0.236 | 0.437 | 0.516 | 0.291 | <ins>0.656</ins> | 0.285 | 0.540 | 0.423 |
| LIME | 0.242 | <ins>0.450</ins> | <ins>0.523</ins> | <ins>0.294</ins> | **0.671** | 0.289 | <ins>0.559</ins> | <ins>0.432</ins> |
| Anchors | 0.214 | 0.298 | 0.367 | 0.235 | 0.302 | 0.249 | 0.446 | 0.302 |
| RAISE | 0.165 | 0.154 | 0.187 | 0.081 | 0.097 | 0.032 | 0.053 | 0.110 |
| Random fields | 0.074 | 0.103 | 0.146 | 0.059 | 0.066 | 0.039 | 0.054 | 0.077 |

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>−0.018</ins> | <ins>−0.009</ins> | <ins>0.109</ins> | 0.003 | <ins>0.107</ins> | **−0.036** | <ins>−0.022</ins> | <ins>0.019</ins> |
| RAISE-T + search | **−0.022** | **−0.015** | **0.074** | **−0.017** | **0.105** | <ins>−0.035</ins> | **−0.050** | **0.006** |
| SHAP | −0.012 | −0.002 | 0.112 | <ins>−0.007</ins> | 0.112 | −0.004 | −0.002 | 0.028 |
| LIME | −0.006 | 0.022 | 0.115 | −0.005 | 0.117 | −0.002 | 0.005 | 0.035 |
| Anchors | 0.202 | 0.039 | 0.114 | 0.013 | 0.120 | 0.033 | 0.057 | 0.083 |
| RAISE | 0.135 | 0.288 | 0.296 | 0.183 | 0.273 | 0.223 | 0.291 | 0.241 |
| Random fields | 0.251 | 0.365 | 0.348 | 0.174 | 0.340 | 0.333 | 0.290 | 0.300 |

## RAISE-T with a search on the line

If the rules have an effect of at most 0.25 on a line, RAISE-T + search also searches this line field by field and shows the two fields with the larger effect. The idea came from the results of the main comparison. We therefore fixed the method and its tests before we ran it on the random lines and for the intra-system detectors, and there is no test for the main lines. The threshold was not tuned; thresholds from 0.05 to 0.50 give similar results.

Tests: exact two-sided Wilcoxon signed-rank test over the seven systems, with Holm's correction for the two comparisons of a measure.

| Lines | Measure | RAISE-T + search against | Mean difference | RAISE-T + search higher | RAISE-T + search lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Random lines | Comprehensiveness | SHAP | +0.019 | 6 | 1 | 0.031 | 0.062 |
| Random lines | Comprehensiveness | LIME | +0.010 | 6 | 1 | 0.219 | 0.219 |
| Random lines | Sufficiency | SHAP | −0.023 | 0 | 7 | 0.016 | 0.031 |
| Random lines | Sufficiency | LIME | −0.030 | 0 | 7 | 0.016 | 0.031 |
| Intra-system detectors | Comprehensiveness | SHAP | +0.027 | 7 | 0 | 0.016 | 0.031 |
| Intra-system detectors | Comprehensiveness | LIME | +0.016 | 5 | 2 | 0.109 | 0.109 |
| Intra-system detectors | Sufficiency | SHAP | −0.012 | 0 | 7 | 0.016 | 0.031 |
| Intra-system detectors | Sufficiency | LIME | −0.014 | 1 | 6 | 0.031 | 0.031 |

The search without rules is a control: it searches every line and has no rules.

Comprehensiveness at k = 2 by system:

| Lines | Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Main lines | RAISE-T + search | 0.278 | 0.284 | 0.462 | 0.399 | 0.568 | 0.358 | 0.429 | 0.397 |
| Main lines | Search without rules | 0.252 | 0.279 | 0.462 | 0.399 | 0.532 | 0.350 | 0.429 | 0.386 |
| Random lines | RAISE-T + search | 0.259 | 0.458 | 0.526 | 0.322 | 0.646 | 0.312 | 0.569 | 0.442 |
| Random lines | Search without rules | 0.247 | 0.454 | 0.522 | 0.304 | 0.578 | 0.318 | 0.587 | 0.430 |
| Intra-system detectors | RAISE-T + search | 0.434 | 0.497 | 0.271 | 0.539 | 0.350 | 0.544 | 0.414 | 0.436 |
| Intra-system detectors | Search without rules | 0.427 | 0.481 | 0.262 | 0.533 | 0.335 | 0.528 | 0.414 | 0.426 |

Sufficiency at k = 2 by system:

| Lines | Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Main lines | RAISE-T + search | 0.033 | 0.020 | 0.002 | 0.002 | 0.023 | 0.017 | 0.040 | 0.020 |
| Main lines | Search without rules | 0.070 | 0.021 | 0.034 | 0.002 | 0.024 | 0.025 | 0.041 | 0.031 |
| Random lines | RAISE-T + search | −0.022 | −0.015 | 0.074 | −0.017 | 0.105 | −0.035 | −0.050 | 0.006 |
| Random lines | Search without rules | −0.006 | −0.023 | 0.080 | −0.017 | 0.104 | −0.001 | −0.059 | 0.011 |
| Intra-system detectors | RAISE-T + search | 0.000 | 0.018 | 0.004 | 0.042 | 0.037 | 0.000 | 0.036 | 0.020 |
| Intra-system detectors | Search without rules | 0.009 | 0.024 | 0.007 | 0.044 | 0.050 | 0.000 | 0.036 | 0.024 |

## Intra-system comparison at k = 2

280 detectors from a ten-fold cross-validation (four detectors, seven systems, ten folds), and 9,290 lines that they did not see in training. Measures and tests are those of the cross-system comparison.

| Fields named by | Comprehensiveness ↑ | Sufficiency ↓ | Remove Damage ↑ | Remove Fix | Keep Damage ↓ | Keep Fix | Lines explained (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>0.42</ins> | **0.02** | **0.34** | 0.09 | **0.01** | 0.01 | 100.0 |
| RAISE-T + search | **0.44** | **0.02** | **0.34** | 0.10 | **0.01** | 0.01 | 100.0 |
| SHAP | 0.41 | 0.03 | 0.33 | 0.09 | 0.02 | 0.02 | 99.1 |
| LIME | <ins>0.42</ins> | 0.03 | **0.34** | 0.09 | 0.02 | 0.02 | 99.7 |
| Anchors | 0.28 | 0.10 | 0.22 | 0.07 | 0.05 | 0.02 | 61.8 |
| RAISE | 0.11 | 0.30 | 0.09 | 0.03 | 0.23 | 0.08 | 89.0 |
| Random fields | 0.06 | 0.37 | 0.04 | 0.02 | 0.30 | 0.08 | – |

Comprehensiveness by system:

| Fields named by | AIT ↑ | BGL ↑ | Hades ↑ | Hadoop ↑ | HDFS ↑ | OpenStack ↑ | Thunderbird ↑ | Mean ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>0.423</ins> | 0.471 | 0.267 | <ins>0.532</ins> | 0.297 | **0.544** | 0.412 | <ins>0.421</ins> |
| RAISE-T + search | **0.434** | <ins>0.497</ins> | **0.271** | **0.539** | **0.350** | **0.544** | **0.414** | **0.436** |
| SHAP | 0.373 | 0.493 | 0.261 | 0.509 | 0.291 | 0.523 | 0.413 | 0.409 |
| LIME | 0.383 | **0.499** | **0.271** | 0.516 | <ins>0.316</ins> | 0.539 | **0.414** | 0.420 |
| Anchors | 0.265 | 0.399 | 0.096 | 0.385 | 0.160 | 0.291 | 0.357 | 0.279 |
| RAISE | 0.170 | 0.103 | 0.034 | 0.186 | 0.052 | 0.197 | 0.059 | 0.114 |
| Random fields | 0.153 | 0.045 | 0.029 | 0.129 | 0.043 | 0.024 | 0.030 | 0.065 |

Sufficiency by system:

| Fields named by | AIT ↓ | BGL ↓ | Hades ↓ | Hadoop ↓ | HDFS ↓ | OpenStack ↓ | Thunderbird ↓ | Mean ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE-T | <ins>0.002</ins> | <ins>0.025</ins> | <ins>0.010</ins> | <ins>0.044</ins> | <ins>0.049</ins> | **0.000** | **0.036** | <ins>0.024</ins> |
| RAISE-T + search | **0.000** | **0.018** | **0.004** | **0.042** | **0.037** | **0.000** | **0.036** | **0.020** |
| SHAP | 0.015 | <ins>0.025</ins> | 0.015 | 0.058 | 0.071 | 0.001 | 0.037 | 0.032 |
| LIME | 0.026 | 0.026 | 0.016 | 0.057 | 0.073 | **0.000** | 0.037 | 0.034 |
| Anchors | 0.144 | 0.060 | 0.086 | 0.124 | 0.128 | 0.062 | 0.108 | 0.102 |
| RAISE | 0.204 | 0.416 | 0.268 | 0.308 | 0.352 | 0.238 | 0.296 | 0.298 |
| Random fields | 0.312 | 0.413 | 0.285 | 0.408 | 0.372 | 0.446 | 0.351 | 0.370 |

Comprehensiveness for decisions that need the text and for default answers:

| Fields named by | Alerts, need the text ↑ | Alerts, default answers ↑ | Normal, need the text ↑ | Normal, default answers ↑ |
|---|---:|---:|---:|---:|
| RAISE-T | <ins>0.72</ins> | <ins>0.52</ins> | <ins>0.35</ins> | <ins>0.22</ins> |
| RAISE-T + search | **0.73** | **0.54** | **0.38** | **0.23** |
| SHAP | 0.71 | 0.48 | 0.34 | <ins>0.22</ins> |
| LIME | 0.71 | 0.51 | <ins>0.35</ins> | <ins>0.22</ins> |
| Anchors | 0.51 | 0.35 | 0.17 | 0.14 |
| RAISE | 0.22 | 0.09 | 0.08 | 0.06 |
| Random fields | 0.14 | 0.10 | 0.05 | 0.02 |
| All fields | 0.83 | 0.13 | 0.82 | 0.16 |

Tests:

| Measure | RAISE-T against | Mean difference | RAISE-T higher | RAISE-T lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | SHAP | +0.01 | 5 | 2 | 0.219 | 0.438 |
| Comprehensiveness | LIME | 0.00 | 3 | 4 | 1.000 | 1.000 |
| Comprehensiveness | RAISE | +0.31 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | SHAP | −0.01 | 0 | 7 | 0.016 | 0.047 |
| Sufficiency | LIME | −0.01 | 1 | 6 | 0.031 | 0.047 |
| Sufficiency | RAISE | −0.27 | 0 | 7 | 0.016 | 0.047 |
| Remove Fix | SHAP | 0.00 | 2 | 4 | 1.000 | 1.000 |
| Remove Fix | LIME | 0.00 | 2 | 3 | 1.000 | 1.000 |
| Remove Fix | RAISE | +0.06 | 6 | 0 | 0.031 | 0.094 |

Overlap of the first two fields (Jaccard index):

| Pair | All lines | Lines that both explain |
|---|---:|---:|
| RAISE-T and RAISE-T + search | 0.80 | 0.80 |
| RAISE-T and SHAP | 0.58 | 0.59 |
| RAISE-T and LIME | 0.57 | 0.57 |
| RAISE-T and Anchors | 0.29 | 0.48 |
| RAISE-T and RAISE | 0.23 | 0.27 |
| RAISE-T + search and SHAP | 0.65 | 0.65 |
| RAISE-T + search and LIME | 0.64 | 0.64 |
| RAISE-T + search and Anchors | 0.29 | 0.49 |
| RAISE-T + search and RAISE | 0.23 | 0.27 |
| SHAP and LIME | 0.72 | 0.73 |
| SHAP and Anchors | 0.33 | 0.54 |
| SHAP and RAISE | 0.22 | 0.26 |
| LIME and Anchors | 0.33 | 0.54 |
| LIME and RAISE | 0.21 | 0.25 |
| Anchors and RAISE | 0.11 | 0.21 |
| Two random choices | 0.11 | 0.11 |

Kinds of fields among the first two:

| Fields named by | Dates and times (%) | Numbers and identifiers (%) | Words (%) |
|---|---:|---:|---:|
| RAISE-T | 33 | 28 | 39 |
| RAISE-T + search | 35 | 27 | 38 |
| SHAP | 33 | 26 | 41 |
| LIME | 31 | 29 | 40 |
| Anchors | 27 | 23 | 50 |
| RAISE | 21 | 31 | 49 |
| Fields of the lines | 18 | 26 | 56 |
