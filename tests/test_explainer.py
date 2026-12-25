import json
import os
import random
import subprocess
import sys
from itertools import combinations

import pytest

from raise_xai import RAISEExplainer


def _explainer():
    return RAISEExplainer(
        vocab_cfg={
            "min_df": 0.0,
            "max_df": 1.0,
            "max_unigrams": 50,
            "max_bigrams": 50,
            "min_df_bigram": 0.0,
        },
        mining_cfg={"min_support": 0.25, "max_len": 2},
        stats_cfg={"use_fisher": False},
    )


def test_fit_and_explain_token_sequences():
    tokens = [
        ["INFO", "worker", "ok"],
        ["INFO", "worker", "ok"],
        ["ERROR", "worker", "failed"],
        ["ERROR", "worker", "failed"],
    ]
    labels = [0, 0, 1, 1]
    explainer = _explainer().fit_from_tokens(tokens, labels)
    hits = explainer.explain_event_tokens(tokens[-1], top_k=5)
    assert 1 in hits
    assert hits[1]
    assert any("tok=ERROR" in rule["lhs_items"] for rule in hits[1])


def test_fit_transactions():
    transactions = [
        {"tok=normal", "tok=worker"},
        {"tok=normal", "tok=worker"},
        {"tok=error", "tok=worker"},
        {"tok=error", "tok=worker"},
    ]
    labels = [0, 0, 1, 1]
    explainer = _explainer().fit_transactions(transactions, labels)
    assert explainer.rules()


# Ten tokens occur in the same lines, so that all rules about them have the same scores.
TIES = """
import json, sys
from raise_xai import RAISEExplainer
letters = list("abcdefghij")
tokens = [letters + ["x"]] * 3 + [["x", "y"]] * 3
found = RAISEExplainer(
    vocab_cfg={"min_df": 0.0, "max_df": 1.0, "max_bigrams": 0},
    mining_cfg={"min_support": 0.25, "max_len": 2},
    stats_cfg={"use_fisher": False},
    seed=int(sys.argv[1]),
).fit_from_tokens(tokens, [1, 1, 1, 0, 0, 0])
print(json.dumps([rule["lhs_items"] for rule in found.explain_event_tokens(tokens[0], top_k=12)[1]]))
"""


def _tied_rules(seed, hash_seed):
    env = dict(os.environ, PYTHONHASHSEED=str(hash_seed))
    run = subprocess.run(
        [sys.executable, "-c", TIES, str(seed)], env=env, capture_output=True, text=True, check=True
    )
    return json.loads(run.stdout)


def test_order_of_tied_rules_depends_only_on_the_seed():
    first = _tied_rules(seed=1, hash_seed=1)
    assert _tied_rules(seed=1, hash_seed=2) == first
    assert _tied_rules(seed=2, hash_seed=1) != first
    assert [len(rule) for rule in first] == [1] * 10 + [2] * 2  # shorter rules come first


def _all_rules(transactions, labels, cls, min_support, max_len):
    """The definition, without any shortcut: count every combination of items."""
    n, n_rhs = len(labels), labels.count(cls)
    rules = {}
    for size in range(1, max_len + 1):
        for lhs in combinations(sorted(set().union(*transactions)), size):
            match = [labels[i] for i, items in enumerate(transactions) if items.issuperset(lhs)]
            if match.count(cls) and match.count(cls) / n >= min_support:
                rules[lhs] = (len(match), match.count(cls), n_rhs)
    return rules


def test_mining_finds_every_rule_with_the_right_counts():
    rng = random.Random(5)
    transactions = [{item for item in "abcdef" if rng.random() < 0.5} for _ in range(24)]
    for items in transactions:  # two items that always occur together
        items.update({"g", "h"} if "a" in items else ())
    labels = [int("a" in items and "b" in items) for items in transactions]
    model = RAISEExplainer(
        mining_cfg={"min_support": 0.1, "max_len": 3}, stats_cfg={"use_fisher": False}
    ).fit_transactions(transactions, labels)
    for cls in (0, 1):
        found = {
            rule["lhs_items"]: (rule["count_lhs"], rule["count_both"], rule["count_rhs"])
            for rule in model.rules()
            if rule["rhs_class"] == cls
        }
        assert found == _all_rules(transactions, labels, cls, 0.1, 3)
    assert sum(model.rule_counts().values()) == len(model.rules())


def test_holm_counts_every_rule_as_a_test():
    transactions = [{"a", "x", "y"}] * 6 + [{"b"}] * 6
    labels = [1] * 6 + [0] * 6
    model = RAISEExplainer(
        mining_cfg={"min_support": 0.1, "max_len": 2}, stats_cfg={"use_fisher": True}
    ).fit_transactions(transactions, labels)
    rule = next(rule for rule in model.rules() if rule["lhs_items"] == ("a",))
    # one of the 924 ways to draw 6 of 12 lines; 3 single items and 3 pairs are tested
    assert abs(rule["p_value"] - 1 / 924) < 1e-12
    assert abs(rule["p_adj"] - 6 / 924) < 1e-12


def test_resampling_drops_a_rule_that_rests_on_few_lines():
    transactions = [{"often"}] * 10 + [{"rare"}] * 2 + [{"other"}] * 12
    labels = [1] * 12 + [0] * 12
    options = {"min_support": 0.08, "max_len": 1}
    settings = {"stats_cfg": {"use_fisher": False}, "seed": 1}
    plain = RAISEExplainer(mining_cfg=options, **settings).fit_transactions(transactions, labels)
    assert {rule["lhs_items"] for rule in plain.rules()} == {("often",), ("rare",), ("other",)}
    stable = RAISEExplainer(
        mining_cfg={**options, "use_stability": True, "bootstrap_keep": 0.8}, **settings
    ).fit_transactions(transactions, labels)
    assert {rule["lhs_items"] for rule in stable.rules()} == {("often",), ("other",)}
    assert stable.stability_summary_["n_rules_before"] == 3


def test_explanation_for_one_class_is_part_of_the_full_one():
    tokens = [["disk", "failed", str(i % 3)] for i in range(12)] + [["disk", "ok"]] * 12
    model = RAISEExplainer(
        vocab_cfg={"min_df": 0.05, "max_df": 1.0, "max_bigrams": 0},
        mining_cfg={"min_support": 0.05, "max_len": 2},
    ).fit_from_tokens(tokens, [1] * 12 + [0] * 12)
    full = model.explain_event_tokens(tokens[0], top_k=4)
    assert set(full) == {0, 1}
    assert model.explain_event_tokens(tokens[0], top_k=4, classes=[1]) == {1: full[1]}
    # the best rules of the class, shorter ones first
    assert [len(rule["lhs_items"]) for rule in full[1]] == sorted(
        len(rule["lhs_items"]) for rule in full[1]
    )


FIELDS = [
    ["disk", "failed", "monday"],
    ["disk", "failed", "tuesday"],
    ["disk", "failed", "monday"],
    ["disk", "failed", "friday"],
    ["disk", "ready", "monday"],
    ["disk", "ready", "tuesday"],
    ["node", "ready", "monday"],
    ["node", "ready", "friday"],
]
ALERT = [1, 1, 1, 1, 0, 0, 0, 0]


def _tested_model(decide, *, lines=FIELDS, labels=ALERT, **settings):
    """RAISE with rules that were tested on ``decide``, the model's probability of an alert."""
    asked = []

    def confidence_for(seqs, classes):
        def confidence(requests):
            out = []
            for sample, parts, keep in requests:
                seen = {t for i, t in enumerate(seqs[sample]) if (i in parts) == keep}
                asked.append((sample, parts, keep))
                p = decide(seen)
                out.append(p if classes[sample] == 1 else 1 - p)
            return out

        return confidence

    model = RAISEExplainer(
        vocab_cfg={"min_df": 0.0, "max_df": 1.0, "max_bigrams": 0},
        mining_cfg={"min_support": 0.2, "max_len": 2},
        stats_cfg={"use_fisher": False},
        seed=1,
    ).fit_from_tokens(lines, labels)
    parts = [list(range(len(seq))) for seq in lines]
    model.test_rules(lines, labels, parts, confidence_for(lines, labels), **settings)
    return model, confidence_for, asked


def _explain(model, confidence_for, seqs, classes, **settings):
    parts = [list(range(len(seq))) for seq in seqs]
    return model.explain_tested(seqs, classes, parts, confidence_for(seqs, classes), **settings)


def test_tested_rules_name_the_token_that_the_model_uses():
    # "disk" and "failed" occur in all four alerts, and statistics alone favour neither of the pairs
    lines = [["disk", "failed", day] for day in "abab"] + [["node", "ready", day] for day in "abab"]
    model, confidence_for, _ = _tested_model(lambda seen: float("disk" in seen), lines=lines)
    shown = _explain(model, confidence_for, lines[:1], [1])[0]
    assert shown[0]["lhs_items"] == ("tok=disk",)
    assert (shown[0]["parts"], shown[0]["only"], shown[0]["without"]) == ([0], 1.0, 0.0)
    model, confidence_for, _ = _tested_model(lambda seen: float("failed" in seen), lines=lines)
    assert _explain(model, confidence_for, lines[:1], [1])[0][0]["parts"] == [1]


def test_an_explanation_grows_only_as_long_as_it_helps():
    # two fields can replace each other: hiding one of them changes nothing
    model, confidence_for, _ = _tested_model(lambda seen: float(bool(seen & {"disk", "failed"})))
    both = _explain(model, confidence_for, FIELDS[:1], [1])[0]
    assert sorted(part for rule in both for part in rule["parts"]) == [0, 1]
    assert (both[-1]["only"], both[-1]["without"]) == (1.0, 0.0)
    # a budget of one field, and a model that needs one field only
    assert (
        sum(
            len(r["parts"])
            for r in _explain(model, confidence_for, FIELDS[:1], [1], max_parts=1)[0]
        )
        == 1
    )
    model, confidence_for, _ = _tested_model(lambda seen: float("failed" in seen))
    shown = _explain(model, confidence_for, FIELDS[:1], [1], max_parts=3)[0]
    assert [rule["parts"] for rule in shown] == [[1]]


def test_rules_explain_samples_that_were_not_mined():
    model, confidence_for, asked = _tested_model(lambda seen: float("failed" in seen))
    assert model.n_calls_ == len(asked) == len(set(asked))
    new = [["failed", "node", "sunday"], ["ready", "disk"], ["unknown"]]
    before = len(asked)
    shown = _explain(model, confidence_for, new, [1, 0, 1], checks=3)
    assert [rules[0]["parts"] if rules else None for rules in shown] == [[0], [0], None]
    assert (
        0 < len(asked) - before <= 2 * 2 * 3 * 2
    )  # two lines, two rounds, three rules, two questions
    # without a check, the model is not asked at all
    before = len(asked)
    shown = model.explain_tested(new, [1, 0, 1], [[0, 1, 2], [0, 1], [0]], checks=0)
    assert shown[0][0]["parts"] == [0] and "only" not in shown[0][0]
    assert len(asked) == before


def test_a_search_helps_where_the_rules_do_not():
    # two words that no mined line has can replace each other; hiding one of them changes nothing
    words = {"failed", "strange", "odd"}
    model, confidence_for, asked = _tested_model(lambda seen: float(bool(seen & words)))
    new = [["disk", "strange", "odd"], ["disk", "failed", "monday"]]
    alone = _explain(model, confidence_for, new, [1, 1])
    assert not {1, 2} & {part for rule in alone[0] for part in rule["parts"]}  # not the reason
    before = len(asked)
    shown = _explain(model, confidence_for, new, [1, 1], search_below=0.25)
    assert [rule["lhs_items"] for rule in shown[0]] == [()]  # found without a rule
    assert sorted(shown[0][0]["parts"]) == [1, 2]
    assert (shown[0][0]["only"], shown[0][0]["without"]) == (1.0, 0.0)
    assert shown[1] == alone[1]  # its rule has a large effect, so that nothing is searched
    questions = asked[before:]
    assert len(questions) == len(set(questions))  # no question is asked twice
    # one part may be enough, and a line can have no rule at all
    model, confidence_for, _ = _tested_model(lambda seen: float("strange" in seen))
    shown = _explain(model, confidence_for, [["strange", "odd"]], [1], search_below=0.25)[0]
    assert [rule["parts"] for rule in shown] == [[0]]
    with pytest.raises(ValueError, match="checks"):
        _explain(model, confidence_for, new, [1, 1], checks=0, search_below=0.25)


def test_the_check_on_the_line_overrules_the_test_on_other_lines():
    # the model looks for "failed", but on a line that says "test" it looks for "monday"
    def decide(seen):
        if "test" in seen:
            return float("monday" in seen)
        return 1.0 if "failed" in seen else 0.4 * ("monday" in seen)

    model, confidence_for, _ = _tested_model(decide)
    line = [["disk", "failed", "monday", "test"]]
    assert _explain(model, confidence_for, line, [1], checks=0, max_parts=1)[0][0]["parts"] == [1]
    assert _explain(model, confidence_for, line, [1], max_parts=1)[0][0]["parts"] == [2]
