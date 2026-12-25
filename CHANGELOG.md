# Changelog

## Unreleased

- New: `test_rules` tests the mined rules on the model and ranks them by the result, and `explain_tested` explains a line with these rules and checks the explanation on the line itself. The statistics of a rule cannot tell which of several tokens the model uses. The masking test can. With `search_below`, a line for which the rules have little effect is searched without rules. See "Rules that are tested on the model" in `docs/methodology.md`.
- Replace the masking results in the supplementary material with corrected ones (`supplementary/CORRECTION.md`). The first versions of the data files are in `supplementary/data/superseded/`.
- Add the results of the extended version of the paper (`supplementary/extended/`), which compares the tested rules with SHAP, LIME, Anchors and RAISE.
- `seed` now fixes the order of rules with the same score: shorter rules come first, and rules of the same length come in a random order that is the same in every process.
- `max_df` now also holds for pairs of tokens. Pairs that occur in most lines used to come first when rules were ranked by coverage, although they say nothing about the class.
- Map a rule to the right parts of a line when a token contains an underscore, or when a subword has the same letters as another token.
- Mine tokens that occur in the same lines together. The rules and their values stay the same, but settings that give millions of rules now take seconds.
- `explain_event` and `explain_event_tokens` accept `classes`, and `rule_counts()` tells how many rules rest on how many lines.
- `rules(selector)` replaces the attribute `rules_selected_`.

## 0.1.1

- Prepare the first PyPI upload using a new tag after the existing GitHub-only 0.1.0 release.
- Fix clean-checkout CI dependency installation and test parallel bootstrap ordering.
- Validate Python 3.10–3.14 and smoke-test the installed wheel outside the checkout.
- Validate release builds on pull requests and document Trusted Publishing and installation.

## 0.1.0

- Initial standalone RAISE package.
- Tokenizer-first and raw-log symbolic transaction paths.
- Apriori rule mining and rule-interestingness scoring.
- Optional Fisher/Holm and bootstrap stability filtering.
- Human-readable component projection.
- Paper and extended supplementary materials.
- CI, Dependabot, and Trusted Publishing workflow scaffolding.
