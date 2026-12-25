# Reproducibility notes

## Paper scope

The primary paper benchmark contains 28 cross-system model--target scenarios:

- 4 detector families: BERT, RoBERTa, LogAnBERT, LogBERTa;
- 7 target systems: AIT, BGL, Hades, Hadoop, HDFS, OpenStack, Thunderbird.

The paper additionally reports a controlled cross--intra diagnostic for:

- BGL--RoBERTa;
- HDFS--RoBERTa;
- Hadoop--LogBERTa;
- Thunderbird--RoBERTa.

The same cross-selected final indices are routed to the appropriate held-out intra-system fold for the controlled comparison.

## Extended material

The supplementary directory holds results that are not in the conference paper, including the complete intra-system comparison. The masking results of the conference paper are wrong; `supplementary/CORRECTION.md` explains the errors and gives the corrected results.

`supplementary/extended/` holds the results of the extended version of the paper. It adds RAISE-T, a version of RAISE that tests its rules on the detector (`test_rules` and `explain_tested` in the package), and compares it with stronger versions of SHAP, LIME and Anchors.

## Detector dependency

The `raise-xai` package is model-agnostic and does not bundle trained detectors. Reproducing the exact paper numbers requires the fixed detector checkpoints, representative manifests, and comparison pipeline used in the study. Those artifacts are available upon reasonable request to the corresponding author.

## Randomness

`RAISEExplainer(seed=...)` fixes the two steps of RAISE that depend on chance: the resamples of the stability filter, and the order of rules with the same score. Shorter rules come first. Rules of the same length come in a random order that depends only on the seed, so the same seed gives the same explanations in every process and on every platform.

Many rules have the same score when only a few lines are available, and another seed can then show other rules for the same line. The corrected comparison averages five runs with the seeds 1 to 5. `test_rules` also draws the lines on which it tests a rule with this seed.
