# Supplementary Material: RAISE

> **Corrected in December 2026.** The masking results in the conference paper and in the first version of this document are wrong. [CORRECTION.md](CORRECTION.md) says what was wrong. Sections S2 to S6 now hold the results of the corrected runs. The first versions of the data files are in `data/superseded/`.

This document belongs to the conference paper and compares the explainers as they were there. The extended paper compares RAISE-T with stronger versions of SHAP, LIME and Anchors; its results are in [extended/](extended/README.md).

## S1. Evaluation scope and fairness controls

The comparison gives every explainer the same small budget and lets each keep its own way of choosing a setting. An explanation that is missing stays in the averages as an empty selection. Overall agreement therefore counts it as zero overlap, while shared-output agreement uses only the lines that both explainers answer.

The main benchmark consists of 28 cross-system scenarios (four detectors, seven target systems). Each scenario uses up to 100 validation lines to choose the settings and up to 48 other lines for the comparison, 12 per outcome (TP, TN, FP, FN). The lines are those on which the detector is most confident. They do not estimate how often these outcomes occur in practice.

A *field* is a part of a log line between two spaces. The output of every explainer is mapped to fields, and the test hides or keeps whole fields. Two references help to read the values: *random fields* (five random choices per line, averaged) and *all fields* (the whole line is hidden).

`data/settings.csv` lists every setting that was tried, with its result on the validation lines and a mark for the chosen one. `data/raise_settings.csv` says what the names of RAISE's settings stand for.

RAISE mines its rules from the lines that it explains. Many rules have the same score. A seed decides their order, so RAISE ran with five seeds, and its values are averages over these runs.

All tables give the mean ± standard deviation over the 28 scenarios. `data/per_scenario_k2.csv` holds the value of every scenario.

An arrow in the head of a column says which direction is better. *Damage* counts right decisions that become wrong, and *Fix* counts wrong ones that become right. Fix has no arrow: the hidden fields mattered, but they also misled the detector.

## S2. Cross-system profile at k = 2

| Explainer | Comprehensiveness ↑ | Sufficiency ↓ | Keep Damage ↓ | Remove Damage ↑ | Remove Fix | Lines explained |
|---|---:|---:|---:|---:|---:|---:|
| RAISE | 0.135 ± 0.145 | 0.258 ± 0.208 | 0.132 ± 0.123 | 0.057 ± 0.098 | 0.085 ± 0.099 | 95.5% |
| Anchors | 0.182 ± 0.205 | 0.398 ± 0.275 | 0.201 ± 0.153 | 0.092 ± 0.123 | 0.102 ± 0.118 | 46.1% |
| SHAP | <ins>0.236 ± 0.208</ins> | **0.106 ± 0.140** | <ins>0.051 ± 0.084</ins> | <ins>0.109 ± 0.108</ins> | 0.134 ± 0.127 | 100.0% |
| LIME | **0.260 ± 0.237** | <ins>0.112 ± 0.143</ins> | **0.045 ± 0.080** | **0.129 ± 0.140** | 0.139 ± 0.143 | 100.0% |
| Random fields | 0.087 ± 0.099 | 0.335 ± 0.141 | 0.172 ± 0.087 | 0.039 ± 0.055 | 0.053 ± 0.063 | - |
| All fields | 0.503 ± 0.214 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.260 ± 0.120 | 0.260 ± 0.120 | - |

The detector's confidence falls most without the fields that LIME (0.26) and SHAP (0.24) name. Anchors (0.18) and RAISE (0.13) follow, then random fields (0.09). If only the named fields are kept, SHAP and LIME lose the least confidence (0.11 and 0.11). RAISE loses 0.26, against 0.33 for random fields. The value of Anchors (0.40) includes the lines for which it names no field.

RAISE explains 95.5% of the lines and Anchors 46.1%. An empty clause of Anchors means that the detector keeps its decision even if any word may be replaced. On the 599 lines for which Anchors names a field, it keeps up with SHAP and LIME: its comprehensiveness is 0.36 (SHAP 0.28, LIME 0.34, RAISE 0.26), and its sufficiency 0.12 (SHAP 0.16, LIME 0.17, RAISE 0.22). `data/lines_with_anchor_k2.csv` has these values for every system.

## S3. Full intra-system profile

The detectors come from a ten-fold cross-validation within each system (280 detectors). Each explains lines that it did not see in training, up to 12 per outcome, 9,290 lines in all. RAISE mines its rules for every detector anew. The conference paper does not contain this comparison. Anchors is not in it, because its search takes too long for so many lines with the original set-up; [extended/](extended/README.md) has the results of a stronger version of Anchors for the same lines.

| Explainer | Comprehensiveness ↑ | Sufficiency ↓ | Keep Damage ↓ | Remove Damage ↑ | Remove Fix | Lines explained |
|---|---:|---:|---:|---:|---:|---:|
| RAISE | 0.114 ± 0.090 | 0.298 ± 0.098 | 0.231 ± 0.121 | 0.086 ± 0.088 | 0.028 ± 0.043 | 89.0% |
| SHAP | <ins>0.315 ± 0.125</ins> | <ins>0.088 ± 0.073</ins> | <ins>0.058 ± 0.065</ins> | <ins>0.251 ± 0.132</ins> | 0.068 ± 0.091 | 100.0% |
| LIME | **0.348 ± 0.135** | **0.077 ± 0.074** | **0.051 ± 0.065** | **0.283 ± 0.147** | 0.070 ± 0.093 | 100.0% |
| Random fields | 0.070 ± 0.056 | 0.369 ± 0.055 | 0.302 ± 0.088 | 0.049 ± 0.054 | 0.023 ± 0.035 | - |
| All fields | 0.471 ± 0.044 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.390 ± 0.110 | 0.094 ± 0.106 | - |

The order of the explainers is the same as in S2. RAISE has a lower comprehensiveness (0.11) than SHAP (0.32) and LIME (0.35) in all seven systems, and a higher one than random fields (0.07) in all seven. Its sufficiency (0.30) is worse than that of SHAP (0.09) and LIME (0.08) in all seven systems, too. These differences are significant (S7).

RAISE explains 89.0% of the lines. An intra-system detector makes few errors: for 82 of the 280 detectors, the lines that it did not see in training contain none. RAISE then mines from only 24 lines, 12 of each right decision.

In the public logs of BGL and Thunderbird, every anomalous line begins with the category of the alert, which is the label itself. Hiding this field alone undoes 668 of the 948 alerts in the two systems. LIME names it among its first two fields in 668 of these cases and SHAP in 632. RAISE names it in 14% of its explanations, and two random fields contain it in 13% of the draws.

## S4. Length and run time

| Explainer | Native units | Seconds per line ↓ |
|---|---:|---:|
| RAISE | 3.5 ± 0.9 | **0.0095 ± 0.0261** |
| Anchors | 6.7 ± 6.3 | 5.77 ± 11.19 |
| SHAP | 86.8 ± 45.8 | <ins>0.61 ± 0.34</ins> |
| LIME | 15.6 ± 7.3 | 0.91 ± 1.02 |

The length is the mean over the explained lines, and the run time the mean over all lines. We measured the time on a shared workstation with an NVIDIA RTX PRO 6000 Max-Q, one explainer at a time and with the chosen setting of every scenario. SHAP, LIME and Anchors explained 12 lines per scenario, spread over the outcomes. RAISE explained all lines of a scenario, because it mines its rules from them; its time is the mean of the five seeds and includes the split into tokens. It falls with the number of lines, since the rules are mined only once.

The time of Anchors depends most on the detector: 3.2 to 47 seconds for BERT, where it usually finds a clause, and at most 5.0 seconds for the other three, where the search often ends early. Anchors draws its random replacement words on the graphics processor here, with the same probabilities as in the package; the original code of the package is slower.

## S5. Controlled cross-intra comparison

The same 168 lines of four scenarios (RoBERTa on BGL, HDFS and Thunderbird, and LogBERTa on Hadoop), explained for the cross-system detector and for the intra-system detector that held the line out. RAISE mines its rules from all lines of a scenario.

| Explainer | Cross C. ↑ | Intra C. ↑ | Δ C. | Cross S. ↓ | Intra S. ↓ | Δ S. | Δ Keep Flip | Δ Remove Flip | Explained, cross | Explained, intra |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RAISE | 0.049 | 0.133 | +0.083 | 0.413 | 0.264 | -0.149 | -0.130 | +0.102 | 100.0% | 74.5% |
| Anchors | 0.045 | 0.028 | -0.017 | 0.520 | 0.291 | -0.229 | -0.276 | +0.005 | 33.9% | 16.1% |
| SHAP | <ins>0.419</ins> | **0.239** | -0.180 | **0.152** | **0.056** | -0.095 | -0.104 | -0.161 | 100.0% | 100.0% |
| LIME | **0.498** | <ins>0.232</ins> | -0.266 | <ins>0.171</ins> | <ins>0.077</ins> | -0.094 | -0.089 | -0.255 | 100.0% | 100.0% |
| Random fields | 0.056 | 0.068 | +0.012 | 0.381 | 0.268 | -0.113 | -0.109 | +0.031 | 100.0% | 100.0% |

Hiding the two fields that SHAP or LIME names costs an intra-system detector less confidence than a cross-system one (0.24 against 0.42 for SHAP, 0.23 against 0.50 for LIME). At the same time, these two fields alone preserve more of its decision. For the same line, the first two fields for one detector overlap with those for the other by 0.26 (SHAP), 0.37 (LIME) and 0.42 (RAISE). Anchors explains only 6 lines both times.

## S6. Budgets

`data/k_sweep_overall.csv` holds the profile for k = 1, 2, 3, 5 and 10. An explanation with fewer than k fields stays in the average with the fields that it has. The row for k = 2 is therefore the same as in S2 and S3. (In the first version, the sweep used only lines with at least k units, so that the two differed.)

## S7. Tests

RAISE against LIME, SHAP and random fields at k = 2. Exact two-sided Wilcoxon signed-rank test over the seven systems, after averaging over the lines and the detectors; Holm's correction over the three comparisons of a measure. The comparisons were fixed before the corrected results were known. With seven systems, p cannot fall below 0.016 (0.047 after the correction).

| Measure | RAISE against | Mean difference | RAISE higher | RAISE lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | LIME | -0.125 | 1 | 6 | 0.031 | 0.094 |
| Comprehensiveness | SHAP | -0.101 | 2 | 5 | 0.109 | 0.156 |
| Comprehensiveness | Random fields | +0.048 | 5 | 2 | 0.078 | 0.156 |
| Sufficiency | LIME | +0.146 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | SHAP | +0.152 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | Random fields | -0.077 | 1 | 6 | 0.047 | 0.047 |
| Remove Fix | LIME | -0.053 | 0 | 7 | 0.016 | 0.047 |
| Remove Fix | SHAP | -0.049 | 1 | 6 | 0.047 | 0.062 |
| Remove Fix | Random fields | +0.033 | 6 | 1 | 0.031 | 0.062 |

| Measure | RAISE against | Mean difference | RAISE higher | RAISE lower | p | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| Comprehensiveness | LIME | -0.234 | 0 | 7 | 0.016 | 0.047 |
| Comprehensiveness | SHAP | -0.201 | 0 | 7 | 0.016 | 0.047 |
| Comprehensiveness | Random fields | +0.044 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | LIME | +0.221 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | SHAP | +0.210 | 7 | 0 | 0.016 | 0.047 |
| Sufficiency | Random fields | -0.071 | 1 | 6 | 0.031 | 0.047 |
| Remove Fix | LIME | -0.041 | 0 | 6 | 0.031 | 0.094 |
| Remove Fix | SHAP | -0.040 | 1 | 5 | 0.062 | 0.125 |
| Remove Fix | Random fields | +0.006 | 4 | 2 | 0.312 | 0.312 |

## S8. Interpretation limits

No expert has judged the explanations. The examples illustrate how the outputs differ, and nothing more. The masking test describes how a detector reacts when a part of the line is hidden, including when it is wrong. It does not show that a decision is right.

## S9. Reproducibility map

The package `raise_xai` in this repository contains the RAISE algorithm. The comparison also needs the trained detectors and the implementations of SHAP, LIME and Anchors. The repository keeps the two apart, so that RAISE can be installed without the experiments.
