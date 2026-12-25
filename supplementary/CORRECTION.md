# Correction to the conference paper

> P. K. Mvula, P. Branco, G.-V. Jourdan, I.-V. Onut and H. L. Viktor. *RAISE: Tokenizer-Aware Rule-Based Explanations for Transformer Log Anomaly Detection.* KDIR 2026.

**The comparison of the four explainers in this paper is replaced by the results below.** Its masking test did not always hide the parts of a log line that an explainer had named. The values for comprehensiveness, sufficiency, Keep and Remove Flip, Damage and Fix are therefore wrong, and so are those in the first version of this supplement. We repaired the test and the points in the first table, chose the setting of every explainer again, and ran all four explainers again.

This document corrects the paper as it is, with the explainers as they were set up there. Its extended version adds RAISE-T, a version of RAISE that tests its rules on the detector, and stronger versions of SHAP, LIME and Anchors. Those results are in [extended/](extended/README.md).

## What was wrong

| Part | Before | Now |
|---|---|---|
| Masking of SHAP and LIME | The fields that SHAP named were not found, so that the detector received the unchanged line. LIME was tested on a list of its own words instead of the line. | The output of every explainer is mapped to the fields of the log line (the parts between two spaces), and these are masked in the line. |
| Detectors | BERT and RoBERTa read the masked lines through the original tokenizer, not the extended one that they were trained with. | Each detector has its own tokenizer. It reproduces the probability that was saved with every explanation. |
| Missing explanations | Lines without an anchor counted as zero. Scenarios without any anchor were left out of the availability, and the run time was divided by the explained lines only. | No explanation is an empty selection: nothing is hidden in the Remove test, and everything in the Keep test. Lengths count explained lines, run times all lines. |
| Settings | Chosen with the faulty test. | Chosen again with the repaired test, on the validation lines only. |
| Intra-system detectors | The lines were divided into folds in another random order than in training. In the controlled study, 148 of the 168 lines were explained for a detector that had seen them. In the full comparison, lines were paired with the predictions for other lines. | Every line is explained for the detector that held it out. |
| Sign of the measures | The table of the controlled study shows changes in the probability of an anomaly. | Changes in the confidence of the predicted class, as the paper defines them. |
| RAISE | In the experiments, the limits for the frequency of token pairs were not applied, and Fisher's exact test and the filter by resampling did not run. Rules with the same score came out in random order. | Repaired; the [changelog](../CHANGELOG.md) lists the changes in the package. RAISE runs with five seeds, and the results are averaged. |
| Anchors | Two scenarios had no run (BERT on BGL and OpenStack), and one had only 33 of 48 lines (BERT on Thunderbird). | Complete. |

## Which parts of the paper are affected

| Part | Status |
|---|---|
| RAISE algorithm | correct |
| Tables 1 to 3 (datasets, quality of the detectors, Anchors before and after the change) | correct |
| Table 4 (cross-system profile at k = 2), Fig. 1 (budgets), Table 6 (controlled study) | wrong; replaced below |
| Table 5 (length and run time) | The values of Anchors are wrong. All values belong to the old settings; the new ones are below. |
| Fig. 2 (agreement) | The explainers were compared in different units, and with the old settings; replaced below. |
| Table 7 (examples) | Outputs of the explainers with the old settings. In both examples, the intra-system detector had seen the line in training. |

## Corrected values

Every cell shows the printed value, then the corrected one. Arrows in the head of a table say which direction is better.

**Table 4, cross-system detectors, k = 2.** Mean over 28 scenarios. *Random fields* is a new reference: five random choices of two fields per line.

| Fields named by | Lines explained (%) | Comprehensiveness ↑ | Sufficiency ↓ | Keep Damage ↓ | Remove Damage ↑ | Remove Fix |
|---|---:|---:|---:|---:|---:|---:|
| RAISE | 99.4 → 95.5 | 0.076 → 0.135 | 0.346 → 0.258 | 0.151 → 0.132 | 0.036 → 0.057 | 0.047 → 0.085 |
| Anchors | 47.5 → 46.1 | 0.154 → 0.182 | 0.155 → 0.398 | 0.148 → 0.201 | 0.153 → 0.092 | 0.213 → 0.102 |
| SHAP | 100.0 → 100.0 | 0.124 → 0.236 | 0.508 → 0.106 | 0.268 → 0.051 | 0.054 → 0.109 | 0.082 → 0.134 |
| LIME | 100.0 → 100.0 | 0.264 → 0.260 | 0.265 → 0.112 | 0.148 → 0.045 | 0.119 → 0.129 | 0.159 → 0.139 |
| Random fields | – | – → 0.087 | – → 0.335 | – → 0.172 | – → 0.039 | – → 0.053 |

**Table 5, length and run time.** Mean over 28 scenarios. The run times were measured again, one explainer at a time, on another computer (NVIDIA RTX PRO 6000 Max-Q). They cannot be compared one to one with the printed ones.

| Explainer | Units (rules, words, subwords, words) | Seconds per line |
|---|---:|---:|
| RAISE | 3.4 → 3.5 | 0.33 → 0.01 |
| Anchors | 2.6 → 6.7 | 381.91 → 5.77 |
| SHAP | 86.8 → 86.8 | 0.81 → 0.61 |
| LIME | 16.6 → 15.6 | 1.96 → 0.91 |

**Table 6, controlled study: the same 168 lines for both kinds of detectors, k = 2.** Mean over four scenarios. The printed values are changes in the probability of an anomaly, so the two cannot be compared directly.

| Fields named by | Comprehensiveness, cross ↑ | Comprehensiveness, intra ↑ | Sufficiency, cross ↓ | Sufficiency, intra ↓ |
|---|---:|---:|---:|---:|
| RAISE | -0.039 → 0.049 | 0.064 → 0.133 | -0.388 → 0.413 | 0.093 → 0.264 |
| Anchors | – → 0.045 | – → 0.028 | – → 0.520 | – → 0.291 |
| SHAP | -0.190 → 0.419 | 0.097 → 0.239 | -0.009 → 0.152 | 0.101 → 0.056 |
| LIME | -0.036 → 0.498 | 0.141 → 0.232 | -0.172 → 0.171 | -0.007 → 0.077 |
| Random fields | – → 0.056 | – → 0.068 | – → 0.381 | – → 0.268 |

**Fig. 2, agreement: Jaccard index of the first two fields.** Mean over 28 scenarios.

| Pair | All lines | Lines that both explain |
|---|---:|---:|
| SHAP–LIME | 0.39 → 0.48 | 0.39 → 0.48 |
| Anchors–LIME | 0.10 → 0.19 | 0.35 → 0.39 |
| Anchors–SHAP | 0.08 → 0.16 | 0.29 → 0.33 |
| RAISE–LIME | 0.11 → 0.23 | 0.17 → 0.24 |
| RAISE–SHAP | 0.10 → 0.23 | 0.16 → 0.24 |
| RAISE–Anchors | 0.05 → 0.11 | 0.20 → 0.25 |
| two random choices | – → 0.19 | – → 0.19 |

Fig. 1 can be drawn from `data/k_sweep_overall.csv`. `supplementary_material.md` holds the full tables with standard deviations, the statistical tests and the complete intra-system comparison.
