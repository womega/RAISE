from raise_xai import (
    aggregate_component_raise_values,
    merge_subword_tokens,
    project_raise_rule_to_component_indices,
    project_raise_rule_to_components,
    readable_lhs_items,
)


def test_wordpiece_merge():
    merged, mapping = merge_subword_tokens(["Data", "##Node", "failed"], "wordpiece")
    assert merged == ["DataNode", "failed"]
    assert mapping == [0, 0, 1]


def test_rule_projection_and_aggregation():
    sentence = "ERROR DataNode failed"
    tokens = ["ERROR", "DataNode", "failed"]
    rule = {"lhs_items": ("tok=ERROR", "tok=failed"), "score": 0.4}
    assert project_raise_rule_to_components(sentence, tokens, rule) == ["ERROR", "failed"]
    values = aggregate_component_raise_values(sentence, tokens, [rule])
    assert values["ERROR"] == 0.2
    assert values["failed"] == 0.2


def test_pair_whose_first_token_contains_the_separator():
    sentence = "type=user_acct msg"
    tokens = ["type", "=", "user", "_", "ac", "##ct", "msg"]
    rule = {"lhs_items": ("ng=__ac",)}
    assert project_raise_rule_to_components(sentence, tokens, rule) == ["type=user_acct"]
    assert readable_lhs_items(("ng=_id_x",), ["a", "_id", "x"]) == ["_id x"]
    assert project_raise_rule_to_components(
        "a _id x", ["a", "_id", "x"], {"lhs_items": ("ng=_id_x",)}
    ) == ["_id", "x"]


def test_subword_is_not_the_token_with_the_same_letters():
    sentence = "s logs"
    tokens = ["s", "log", "##s"]
    assert project_raise_rule_to_component_indices(sentence, tokens, {"lhs_items": ("tok=s",)}) == [
        0
    ]
    assert project_raise_rule_to_component_indices(
        sentence, tokens, {"lhs_items": ("tok=##s",)}
    ) == [1]


def test_items_in_another_form_are_still_found():
    sentence = "ERROR DataNode failed"
    tokens = ["ERROR", "DataNode", "failed"]
    rule = {"lhs_items": ("tok=\u0120error", "ng=\u0120datanode_\u0120failed")}
    assert project_raise_rule_to_components(sentence, tokens, rule) == [
        "ERROR",
        "DataNode",
        "failed",
    ]
