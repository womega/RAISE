# RAISE supplementary material

> **Corrected in December 2026.** The masking results in the conference paper and in the first version of this directory are wrong. [CORRECTION.md](CORRECTION.md) says what was wrong and gives the corrected results.

This directory holds the results of the comparison between RAISE, Anchors, SHAP and LIME in more detail than the conference paper. The results of the extended version of the paper, with RAISE-T and a stronger set-up of the other explainers, are in [extended/](extended/README.md).

## Scope

The **primary paper benchmark** is the 28-scenario cross-system evaluation formed by four detector families and seven target systems. The paper also contains a **four-scenario matched cross--intra diagnostic**. The full intra-system comparison (4 x 7 scenarios, ten folds each) is only here; it is not part of the conference paper.

The final comparison subset contains **up to 48 lines per scenario** (up to 12 per TP/TN/FP/FN quadrant), while per-explainer configuration selection uses a disjoint validation subset of **up to 100 lines per scenario** (up to 25 per quadrant). Sampling is diagnostic and confidence-extreme rather than random or prevalence-preserving.

RAISE mines a phase-level rule inventory from the same phase corpus it explains. The validation/final split therefore prevents configuration reuse across final samples, but does **not** constitute an independent rule-mining split. The reported masking results are faithfulness diagnostics for detector behaviour, not semantic, causal, root-cause, or expert-ground-truth validation.

## Files

- `CORRECTION.md`: what was wrong in the conference paper, and what replaces it.
- `supplementary_material.md`: the results with a short explanation.
- `data/global_profiles_k2.csv`: cross-system and intra-system profile at k=2, with random fields and the whole line as references.
- `data/per_scenario_k2.csv`: the same for every detector and system.
- `data/tests_k2.csv`: RAISE against LIME, SHAP and random fields, with the system as the unit.
- `data/k_sweep_overall.csv`: the profile for k in {1,2,3,5,10}.
- `data/availability.csv`: proportion of lines with an explanation, as the mean over scenarios and over all lines.
- `data/lines_with_anchor_k2.csv`: all explainers on the lines for which Anchors names a field, for every system.
- `data/native_efficiency.csv`: length and run time of the explanations.
- `data/agreement_k2.csv`: overlap of the first two fields for every pair of explainers.
- `data/controlled_cross_intra_k2.csv`: the same lines explained for a cross-system and for an intra-system detector.
- `data/settings.csv`: every setting that was tried for an explainer, with its result on the validation lines and a mark for the chosen one.
- `data/raise_settings.csv`: what the names of RAISE's settings stand for.
- `data/scenario_manifest.csv`: the 28 cross-system scenarios and the four of the controlled comparison.
- `data/superseded/`: the data files of the first version. **Do not use them for masking results.**
- `extended/`: the results of the extended version of the paper.
