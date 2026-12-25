from __future__ import annotations

from collections import defaultdict


def rule_importance_score(rule: dict) -> float:
    """Return the default human-facing rule weight (WRAcc when available)."""
    if rule.get("wracc") is not None:
        return float(rule["wracc"])
    return float(rule.get("coverage", 0.0)) * float(rule.get("improvement", 0.0))


def selector_key(rule: dict, selector: str) -> tuple:
    """The values by which a selector compares two rules. The larger one is the better one."""
    if selector == "max_improvement":
        return (rule["improvement"], rule["confidence"], rule["lift"])
    if selector == "max_mi":
        return (rule["pmi"], rule["confidence"])
    if selector == "max_wracc":
        return (rule.get("wracc", 0.0), rule["confidence"], rule["lift"])
    if selector == "max_precision":
        return (rule.get("precision", 0.0), rule.get("coverage", 0.0))
    if selector == "max_coverage":
        return (rule.get("coverage", 0.0), rule["confidence"])
    if selector == "max_f1":
        return (rule.get("f1", 0.0), rule.get("precision", 0.0), rule.get("recall", 0.0))
    return (len(rule["lhs_items"]), rule["confidence"], rule["lift"])


def sort_rules_by_selector(rules: list[dict], selector: str) -> list[dict]:
    return sorted(rules, key=lambda rule: selector_key(rule, selector), reverse=True)


def concept_of_item(item: str) -> str | None:
    if item.startswith(("tok=", "ng=", "cluster=")):
        return item
    if item.startswith(
        (
            "len=",
            "entropy=",
            "digit_ratio=",
            "upper_ratio=",
            "symbol_ratio=",
            "has_json=",
            "has_kv=",
            "has_stack=",
            "has_ip=",
            "has_path=",
            "has_url=",
            "hour=",
            "dow=",
        )
    ):
        return item
    return None


def select_by_concept(rules_by_class: dict[int, list[dict]], selector: str) -> list[dict]:
    buckets: dict[tuple[int, str], list[dict]] = defaultdict(list)
    for cls, rules in rules_by_class.items():
        for rule in rules:
            concept = next(
                (value for value in map(concept_of_item, rule["lhs_items"]) if value),
                None,
            )
            if concept is not None:
                buckets[(cls, concept)].append(rule)

    selected: list[dict] = []
    for (_cls, concept), rules in buckets.items():
        best = dict(sort_rules_by_selector(rules, selector)[0])
        best["concept"] = concept
        best["selector"] = selector
        selected.append(best)
    return selected
