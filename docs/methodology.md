# RAISE methodology

RAISE is a supervised descriptive rule-mining explainer operating on event-level symbolic transactions and a discrete target. A target can represent a ground-truth class, detector prediction, or a derived behaviour category such as a confusion quadrant.

## Transaction construction

The reference implementation supports three direct fitting interfaces:

- `fit_from_tokens`: tokenizer-aligned sequences;
- `fit`: raw log strings with canonicalization and optional coarse shape items;
- `fit_transactions`: already constructed symbolic transactions.

Tokenizer-first mode is the reference path for the paper because it aligns symbolic items with the detector's own representation.

## Mining

RAISE mines all antecedents that reach a minimum support, as Apriori does. Items that occur in exactly the same lines are counted together. For each target class it constructs class-conditional rules and computes:

- support;
- confidence / precision;
- lift;
- leverage;
- conviction;
- improvement over the class base rate;
- PMI;
- WRAcc;
- coverage;
- recall; and
- F1.

The default human-facing `score` is WRAcc.

## Statistical filtering

When enabled, RAISE performs one-sided Fisher exact tests on rule contingency tables and applies a Holm adjustment within each target class.

## Stability filtering

When enabled, RAISE re-estimates rule occurrence over bootstrap resamples and retains rules whose bootstrap frequency reaches the configured threshold.

## Per-event explanations

Once a rule inventory is fitted, a log line is explained by retrieving rules whose antecedents are satisfied by that line and ranking them with a configured selector. If several rules have the same score, shorter rules come first, and rules of the same length come in a random order that the seed fixes. Token-derived rule units can be projected back to whitespace-delimited log components.

## Rules that are tested on the model

The statistics of a rule describe the lines. If two tokens occur in the same lines, their rules have the same values, although the model may use only one of them. `test_rules` asks the model. For every rule, it takes up to `max_lines` lines of the class that match it. The model sees each of these lines twice: once with nothing but the parts of the line that hold the tokens of the rule, and once without these parts. The `effect` of the rule is the mean difference between the model's confidence in its decision in the two cases. Rules are then ranked by their effect; effects are compared in steps of 0.05, and within a step, the configured selector decides.

`explain_tested` explains a line with the tested rules. The best rules that match the line (`checks`, ten by default) are tested on the line itself, and the one with the largest effect is shown. Another rule follows in the same way as long as it names new parts, fits into `max_parts` and raises the effect. Each rule comes with the result of the test: the model's confidence with the named parts alone (`only`) and without them (`without`). With `checks=0`, the model is not asked again, and the ranking of the rules decides.

Rules that were mined on other lines may not know the message of a line. With `search_below`, a line is searched without rules if the effect of its rules is at most this value, or if no rule matches: the part with the largest effect comes first, and another one follows as long as it raises the effect and fits into `max_parts`. The parts of the search are shown if their effect is larger than that of the rules. They come without a rule.

The model is any function that takes a list of requests `(sample, parts, keep)` and returns one confidence for each of them. The caller decides what a part is (a token, or a word of the line) and how a part is hidden. No true labels are needed if the classes are the decisions of the model.

## Interpretation boundary

RAISE is descriptive and post hoc. A rule can be faithful to detector behaviour without being semantically correct, causally complete, or an expert-valid root-cause explanation. The paper's masking diagnostics measure sensitivity/faithfulness to the detector only.
