from __future__ import annotations

import json
import math
import os
import random
import time
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Sequence
from functools import reduce
from hashlib import blake2b
from itertools import islice
from operator import and_
from pathlib import Path

try:
    from scipy.stats import fisher_exact
except ImportError:  # pragma: no cover - scipy is a declared dependency
    fisher_exact = None

from .components import rule_token_indices
from .mining import (
    ItemsetGroups,
    class_base_rate,
    holm_by_table,
    lines_by_item,
    rule_metrics,
)
from .preprocessing import (
    VocabBuilder,
    canonicalize,
    extract_shape_items,
)
from .scoring import (
    rule_importance_score,
    select_by_concept,
    selector_key,
)


class RAISEExplainer:
    """Tokenizer-aware descriptive rule-mining explainer.

    Notes
    -----
    ``fit`` and ``fit_from_tokens`` construct a shared rule inventory from the supplied
    explanation corpus. If the same samples are then explained, the evaluation is
    transductive with respect to that rule inventory. Use an independently selected corpus
    when you specifically want to study rule-inventory generalization.

    Many rules can have the same score. Shorter rules then come first, and rules of the same
    length come in a random order. ``seed`` fixes this order, and also the resamples that the
    stability filter draws.
    """

    def __init__(
        self,
        vocab_cfg: dict | None = None,
        mining_cfg: dict | None = None,
        stats_cfg: dict | None = None,
        redundancy: str = "max_improvement",
        seed: int = 13,
        profile: bool = False,
        sink_jsonl: str | os.PathLike[str] | None = None,
    ) -> None:
        self.profile = bool(profile)
        self.sink_jsonl = Path(sink_jsonl) if sink_jsonl is not None else None
        self.profile_: list[dict] = []
        self.vocab_cfg = {
            "max_unigrams": 3000,
            "min_df": 0.005,
            "max_df": 0.60,
            "max_bigrams": 500,
            "min_df_bigram": 0.003,
            **(vocab_cfg or {}),
        }
        self.mining_cfg = {
            "min_support": None,
            "max_len": 6,
            "use_stability": False,
            "bootstrap_B": 50,
            "bootstrap_keep": 0.60,
            **(mining_cfg or {}),
        }
        self.stats_cfg = {"use_fisher": True, "alpha": 0.05, **(stats_cfg or {})}
        self.redundancy = redundancy
        self.seed = int(seed)
        self.vocab_: VocabBuilder | None = None
        # The rules of every class, the best one first: the items and the values. Rules that
        # match the same samples share one dictionary of values.
        self._ranked: dict[int, list[tuple[tuple[str, ...], dict]]] = {}
        self.stability_summary_: dict[str, object] = {}
        self.max_parts_: int | None = None  # set by test_rules: the most parts that a rule names
        self.n_calls_ = 0  # how many masked lines test_rules showed to the model

    def _tick(self, phase: str, started: float, **extras: object) -> None:
        if not self.profile:
            return
        record = {"phase": phase, "duration_s": time.perf_counter() - started, **extras}
        self.profile_.append(record)
        if self.sink_jsonl is not None:
            self.sink_jsonl.parent.mkdir(parents=True, exist_ok=True)
            with self.sink_jsonl.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record) + "\n")

    def event_items(self, raw_line: str, *, include_shape: bool = True) -> set[str]:
        canonical = canonicalize(raw_line)
        items = extract_shape_items(canonical) if include_shape else set()
        if self.vocab_ is not None:
            items |= self.vocab_.items_from(canonical)
        return items

    def event_items_from_tokens(
        self,
        tokens: list[str],
        *,
        include_shape: bool = False,
    ) -> set[str]:
        items = extract_shape_items(" ".join(tokens)) if include_shape else set()
        if self.vocab_ is not None:
            items |= self.vocab_.items_from_tokens(tokens)
        return items

    @staticmethod
    def _validate_fit_input(items: list, labels: list[int]) -> None:
        if len(items) != len(labels):
            raise ValueError("items and labels must have the same length")
        if not items:
            raise ValueError("at least one explanation sample is required")

    def _tables(
        self,
        found: ItemsetGroups,
        labels: list[int],
        classes: list[int],
        min_support: float,
    ) -> tuple[dict[int, int], dict[int, dict[tuple[int, int], tuple[float | None, float | None]]]]:
        """Count the rules of every class and test them.

        A rule is counted by its table: the samples that match it, and those of them that belong
        to the class. Returns the samples of each class, and the tables of the rules that stay,
        with their p-value and adjusted p-value.
        """
        n = len(labels)
        use_fisher = bool(self.stats_cfg.get("use_fisher", True)) and fisher_exact is not None
        alpha = float(self.stats_cfg.get("alpha", 0.05))
        sizes: Counter[int] = Counter()
        for picks, lines in found.groups:
            sizes[lines] += found.size(picks)
        of_class: dict[int, int] = {}
        kept: dict[int, dict[tuple[int, int], tuple[float | None, float | None]]] = {}
        for cls in classes:
            of_class[cls] = sum(1 << index for index, value in enumerate(labels) if value == cls)
            n_rhs = of_class[cls].bit_count()
            counts: Counter[tuple[int, int]] = Counter()
            for lines, size in sizes.items():
                n_both = (lines & of_class[cls]).bit_count()
                if n_both and n_both / n >= min_support:
                    counts[lines.bit_count(), n_both] += size
            if not use_fisher:
                kept[cls] = dict.fromkeys(counts, (None, None))
                continue
            pvalues = {}
            for n_lhs, n_both in counts:
                table = [
                    [n_both, n_lhs - n_both],
                    [n_rhs - n_both, n - n_lhs - n_rhs + n_both],
                ]
                pvalues[n_lhs, n_both] = float(fisher_exact(table, alternative="greater")[1])
            adjusted = holm_by_table(pvalues, counts)
            kept[cls] = {
                table: (pvalues[table], p_adj) for table, p_adj in adjusted.items() if p_adj < alpha
            }
        return of_class, kept

    @staticmethod
    def _rule_values(
        cls: int, n: int, base_rate: float, n_rhs: int, table: tuple[int, int], tested: tuple
    ) -> dict:
        n_lhs, n_both = table
        support, confidence, lift, leverage, conviction = rule_metrics(n, n_lhs, n_rhs, n_both)
        improvement = confidence - base_rate
        p_ab = n_both / n
        p_a = n_lhs / n
        p_b = n_rhs / n
        recall = n_both / n_rhs if n_rhs else 0.0
        values = {
            "rhs_class": cls,
            "support": support,
            "confidence": confidence,
            "lift": lift,
            "leverage": leverage,
            "conviction": conviction,
            "improvement": improvement,
            "pmi": math.log2((p_ab + 1e-12) / (p_a * p_b + 1e-12)),
            "count_lhs": n_lhs,
            "count_rhs": n_rhs,
            "count_both": n_both,
            "p_value": tested[0],
            "p_adj": tested[1],
            "coverage": n_lhs / n,
            "precision": confidence,
            "wracc": (n_lhs / n) * improvement,
            "recall": recall,
            "f1": 2 * confidence * recall / (confidence + recall) if confidence + recall else 0.0,
        }
        values["score"] = rule_importance_score(values)
        return values

    def _resolved_min_support(self, n: int) -> float:
        configured = self.mining_cfg.get("min_support")
        if configured is not None:
            return float(configured)
        return max(0.001, math.ceil(10 / n) / n)

    def _apply_stability_gate(
        self,
        transactions: list[set[str]],
        labels: list[int],
        classes: list[int],
        min_support: float,
        found: ItemsetGroups,
        rules: dict[int, dict[int, dict]],
    ) -> dict[int, dict[int, dict]]:
        """Keep the rules that are also found in enough resamples of the samples."""
        if not bool(self.mining_cfg.get("use_stability", False)):
            self.stability_summary_ = {"enabled": False}
            return rules

        n = len(transactions)
        bootstraps = max(1, int(self.mining_cfg.get("bootstrap_B", 50)))
        keep_threshold = float(self.mining_cfg.get("bootstrap_keep", 0.60))
        sizes: Counter[int] = Counter()
        example: dict[int, list[str]] = {}  # one itemset for all that match the same samples
        for picks, lines in found.groups:
            sizes[lines] += found.size(picks)
            example.setdefault(lines, found.example(picks))
        times: Counter[tuple[int, int]] = Counter()
        rng = random.Random(self.seed)
        for _ in range(bootstraps):
            ids = [rng.randrange(n) for _ in range(n)]
            item_lines = lines_by_item([transactions[index] for index in ids])
            again = ItemsetGroups(item_lines, n, min_support, int(self.mining_cfg["max_len"]))
            y_sample = [labels[index] for index in ids]
            of_class, kept = self._tables(again, y_sample, classes, min_support)
            for lines in {lines for by_lines in rules.values() for lines in by_lines}:
                now = reduce(and_, (item_lines.get(item, 0) for item in example[lines]))
                for cls in classes:
                    table = (now.bit_count(), (now & of_class[cls]).bit_count())
                    times[lines, cls] += table in kept[cls]

        stable: dict[int, dict[int, dict]] = {cls: {} for cls in classes}
        for cls, by_lines in rules.items():
            for lines, values in by_lines.items():
                frequency = times[lines, cls] / bootstraps
                if frequency >= keep_threshold:
                    stable[cls][lines] = {**values, "stability": frequency, "stability_kept": True}
        self.stability_summary_ = {
            "enabled": True,
            "bootstrap_B": bootstraps,
            "bootstrap_keep": keep_threshold,
            "n_rules_before": sum(sizes[lines] for by in rules.values() for lines in by),
            "n_rules_after": sum(sizes[lines] for by in stable.values() for lines in by),
        }
        return stable

    def _tie_order(self, rule: tuple[tuple[str, ...], dict]) -> bytes:
        """A random order that depends only on the seed, not on the process or the platform."""
        return blake2b("\n".join(rule[0]).encode(), digest_size=8, key=b"%d" % self.seed).digest()

    def _rank(
        self, found: ItemsetGroups, rules: dict[int, dict[int, dict]]
    ) -> dict[int, list[tuple[tuple[str, ...], dict]]]:
        """Write the rules out: the best score first, then shorter rules, then the tie order."""
        ranked = {}
        for cls, by_lines in rules.items():
            equal: dict[tuple, list] = defaultdict(list)
            for picks, lines in found.groups:
                if lines in by_lines:
                    values, items = by_lines[lines], found.example(picks)
                    score = selector_key({**values, "lhs_items": items}, self.redundancy)
                    equal[score, -len(items)].append((picks, values))
            ranked[cls] = [
                rule
                for key in sorted(equal, reverse=True)
                for rule in sorted(
                    (
                        (lhs, values)
                        for picks, values in equal[key]
                        for lhs in found.itemsets(picks)
                    ),
                    key=self._tie_order,
                )
            ]
        return ranked

    def _finalize_fit(
        self,
        transactions: list[set[str]],
        labels: list[int],
        classes: list[int],
    ) -> None:
        n = len(transactions)
        min_support = self._resolved_min_support(n)
        max_len = int(self.mining_cfg["max_len"])
        found = ItemsetGroups(lines_by_item(transactions), n, min_support, max_len)
        of_class, kept = self._tables(found, labels, classes, min_support)
        rules: dict[int, dict[int, dict]] = {}
        for cls in classes:
            base_rate, n_rhs = class_base_rate(labels, cls), of_class[cls].bit_count()
            by_table = {
                table: self._rule_values(cls, n, base_rate, n_rhs, table, tested)
                for table, tested in kept[cls].items()
            }
            rules[cls] = {}
            for lines in {lines for _, lines in found.groups}:
                table = (lines.bit_count(), (lines & of_class[cls]).bit_count())
                if table in by_table:
                    rules[cls][lines] = by_table[table]
        rules = self._apply_stability_gate(transactions, labels, classes, min_support, found, rules)
        self._ranked = self._rank(found, rules)

    def fit_transactions(
        self,
        transactions: list[set[str]],
        labels: list[int],
        classes: list[int] | None = None,
    ) -> RAISEExplainer:
        self._validate_fit_input(transactions, labels)
        resolved_classes = classes or sorted(set(labels))
        self._finalize_fit(transactions, labels, resolved_classes)
        return self

    def fit_from_tokens(
        self,
        token_seqs: list[list[str]],
        labels: list[int],
        classes: list[int] | None = None,
        *,
        include_shape: bool = False,
    ) -> RAISEExplainer:
        self._validate_fit_input(token_seqs, labels)
        resolved_classes = classes or sorted(set(labels))
        started = time.perf_counter()
        self.vocab_ = VocabBuilder(**self.vocab_cfg).fit_tokens(token_seqs)
        self._tick("raise.fit.vocab_tokens", started, n_events=len(token_seqs))
        started = time.perf_counter()
        transactions = [
            self.event_items_from_tokens(seq, include_shape=include_shape) for seq in token_seqs
        ]
        self._tick(
            "raise.fit.transactions_tokens",
            started,
            avg_items=sum(map(len, transactions)) / len(transactions),
        )
        started = time.perf_counter()
        self._finalize_fit(transactions, labels, resolved_classes)
        self._tick(
            "raise.fit.rules_stats_tokens",
            started,
            n_rules_sum=sum(map(len, self._ranked.values())),
        )
        return self

    def test_rules(
        self,
        token_seqs: list[list[str]],
        labels: list[int],
        parts: list[list[int | None]],
        confidence: Callable[[list[tuple[int, tuple[int, ...], bool]]], Sequence[float]],
        *,
        max_parts: int = 2,
        max_lines: int = 3,
        step: float = 0.05,
    ) -> RAISEExplainer:
        """Test the rules on the model, and rank them by what they do to its decision.

        The statistics of a rule describe the samples. They cannot tell whether the model uses
        the tokens of the rule, or other tokens that occur together with them. Here the model
        sees some of the samples behind a rule twice: with nothing but the parts that hold the
        tokens of the rule, and with everything else. The ``effect`` of the rule is the mean
        difference between the model's confidence in its decision in the two cases. It is close
        to 1 if the parts are enough for the decision and nothing else can replace them.

        ``token_seqs`` and ``labels`` are the samples of ``fit_from_tokens``. ``parts`` holds the
        number of the part that each token belongs to, for example the word of the line, or None.
        ``confidence`` gets a list of ``(sample, parts, keep)`` and returns the confidence of the
        model in the decision that it takes for the whole sample, after these parts were hidden,
        or all others if ``keep`` is true.

        A rule is tested on up to ``max_lines`` samples of its class, and only where it touches
        at most ``max_parts`` parts. Rules without enough such samples are dropped. Rules that
        touch the same parts of the same samples count once. The best effect comes first. Effects
        are compared in steps of ``step``: within a step, the statistics decide, as in ``fit``.
        """
        n = len(token_seqs)
        enough = self._resolved_min_support(n)
        turn = list(
            range(n)
        )  # the same samples come first for all rules, so that rules share tests
        random.Random(self.seed).shuffle(turn)
        places: dict[str, dict[int, frozenset]] = defaultdict(dict)  # item -> sample -> its parts
        for sample in turn:
            tokens, own = token_seqs[sample], parts[sample]
            for item in self.event_items_from_tokens(tokens):
                where = frozenset(own[i] for i in rule_token_indices([item], tokens)) - {None}
                places[item][sample] = where
        # Items that touch the same parts of the same samples are interchangeable. One of them is enough.
        first: dict[tuple, str] = {}
        kept = {
            first.setdefault(tuple(places[item].items()), item)
            for item in sorted(places, key=lambda x: (-len(x), x))
        }

        requests: dict[tuple[int, tuple[int, ...], bool], int] = {}
        found: dict[int, list[tuple]] = {}
        for cls, rules in self._ranked.items():
            of_class = {
                item: {
                    sample: places[item][sample] for sample in places[item] if labels[sample] == cls
                }
                for item in kept
            }
            found[cls] = []
            for items, values in rules:
                if not kept.issuperset(items):
                    continue
                fewest, *others = sorted((of_class[item] for item in items), key=len)
                cases = []
                for sample, where in fewest.items():
                    if all(sample in other for other in others):
                        union = where.union(*(other[sample] for other in others))
                        if 0 < len(union) <= max_parts:
                            cases.append((sample, tuple(sorted(union))))
                if len(cases) / n >= enough:
                    cases = cases[:max_lines]
                    for case in cases:
                        requests.setdefault((*case, True), len(requests))
                        requests.setdefault((*case, False), len(requests))
                    found[cls].append((items, values, cases))

        answers = list(map(float, confidence(list(requests))))
        if len(answers) != len(requests):
            raise ValueError("confidence must return one number for every request")
        self.max_parts_, self.n_calls_ = max_parts, len(requests)

        for cls, rules in found.items():
            tested = []
            for items, values, cases in rules:
                only = [answers[requests[(*case, True)]] for case in cases]
                without = [answers[requests[(*case, False)]] for case in cases]
                test = {
                    "effect": (sum(only) - sum(without)) / len(cases),
                    "confidence_only": sum(only) / len(cases),
                    "confidence_without": sum(without) / len(cases),
                    "changed": sum(value < 0.5 for value in without),
                    "tested": len(cases),
                }
                tested.append((items, {**values, **test}))
            alone = {items[0]: values["effect"] for items, values in tested if len(items) == 1}
            tested.sort(key=self._tie_order)
            tested.sort(
                key=lambda rule: (
                    round(rule[1]["effect"] / step),
                    selector_key({**rule[1], "lhs_items": rule[0]}, self.redundancy),
                    -len(rule[0]),
                ),
                reverse=True,
            )
            # in a rule, the item with the larger effect of its own comes first
            self._ranked[cls] = [
                (tuple(sorted(items, key=lambda item: -alone.get(item, -2.0))), values)
                for items, values in tested
            ]
        return self

    def fit(
        self,
        logs: list[str],
        labels: list[int],
        classes: list[int] | None = None,
        *,
        shape_mode: str = "log",
    ) -> RAISEExplainer:
        self._validate_fit_input(logs, labels)
        resolved_classes = classes or sorted(set(labels))
        canonical = [canonicalize(line) for line in logs]
        started = time.perf_counter()
        self.vocab_ = VocabBuilder(**self.vocab_cfg).fit(canonical)
        self._tick(
            "raise.fit.vocab",
            started,
            n_unigrams=len(self.vocab_.unigrams_),
            n_bigrams=len(self.vocab_.bigrams_),
        )
        include_shape = shape_mode != "none"
        transactions = [
            (extract_shape_items(line) if include_shape else set()) | self.vocab_.items_from(line)
            for line in canonical
        ]
        self._finalize_fit(transactions, labels, resolved_classes)
        return self

    def _explain(
        self, items: set[str], top_k: int, classes: Iterable[int] | None
    ) -> dict[int, list[dict]]:
        found = {}
        for cls in self._ranked if classes is None else classes:
            matches = (rule for rule in self._ranked[cls] if items.issuperset(rule[0]))
            found[cls] = [{"lhs_items": lhs, **values} for lhs, values in islice(matches, top_k)]
        return found

    def explain_event_tokens(
        self,
        tokens: list[str],
        *,
        top_k: int = 5,
        classes: Iterable[int] | None = None,
    ) -> dict[int, list[dict]]:
        """The best rules that match a tokenized line, for every class or for ``classes`` only."""
        return self._explain(self.event_items_from_tokens(tokens), top_k, classes)

    def explain_tested(
        self,
        token_seqs: list[list[str]],
        labels: list[int],
        parts: list[list[int | None]],
        confidence: Callable[[list[tuple[int, tuple[int, ...], bool]]], Sequence[float]]
        | None = None,
        *,
        max_parts: int = 2,
        checks: int = 10,
        search_below: float | None = None,
    ) -> list[list[dict]]:
        """Explain samples with tested rules, and check the explanation on the sample itself.

        Call ``test_rules`` first. ``token_seqs``, ``labels``, ``parts`` and ``confidence`` are
        the same as there, for the samples to explain. They can be new samples.

        For every sample, the best ``checks`` rules that match it are tested on it, and the one with
        the largest effect is shown. Further rules follow in the same way, as long as they name new
        parts, fit into ``max_parts``, and raise the effect. With ``checks=0`` the model is not
        asked, and the best rules that fit are shown.

        Every rule has the parts that it adds to the rules before it (``parts``). After a check,
        ``only`` and ``without`` hold the confidence of the model with nothing but the parts named
        so far, and without them.

        Rules from other samples may not know a new message. With ``search_below``, a sample is
        also searched without rules if its rules have at most this effect, or if none matches: the
        part with the largest effect comes first, and others follow as long as the effect rises. If
        the search finds a larger effect than the rules, its parts are shown instead, as one entry
        without ``lhs_items``.
        """
        if search_below is not None and not checks:
            raise ValueError("search_below needs rules that are checked on the sample (checks > 0)")
        answer: dict[tuple, float] = {}

        def test(sets: dict[int, Iterable[frozenset]]) -> dict[int, dict[frozenset, dict]]:
            """What the model says with nothing but these parts, and without them."""
            asked = [
                (sample, tuple(sorted(union)), keep)
                for sample, unions in sets.items()
                for union in unions
                for keep in (True, False)
            ]
            new = [request for request in dict.fromkeys(asked) if request not in answer]
            if new:
                answer.update(zip(new, map(float, confidence(new)), strict=True))
            return {
                sample: {
                    union: {
                        "only": answer[sample, tuple(sorted(union)), True],
                        "without": answer[sample, tuple(sorted(union)), False],
                    }
                    for union in unions
                }
                for sample, unions in sets.items()
            }

        def effect_of(said: dict) -> float:
            return said["only"] - said["without"]

        shown: list[list[dict]] = [[] for _ in token_seqs]
        named = [frozenset() for _ in token_seqs]
        matching = []
        for tokens, label, own in zip(token_seqs, labels, parts, strict=True):
            items = self.event_items_from_tokens(tokens)
            places = {
                item: [own[i] for i in rule_token_indices([item], tokens) if own[i] is not None]
                for item in items
            }
            rules: dict[frozenset, tuple] = {}  # the best rule for every set of parts
            for lhs, values in self._ranked.get(label, []):
                if items.issuperset(lhs):
                    order = list(dict.fromkeys(part for item in lhs for part in places[item]))
                    if 0 < len(order) <= (self.max_parts_ or max_parts):
                        rules.setdefault(frozenset(order), (order, lhs, values))
            matching.append(rules)

        going = [sample for sample, rules in enumerate(matching) if rules]
        while going:
            tried: dict[int, dict[frozenset, tuple]] = {}
            for sample in going:
                unions: dict[frozenset, tuple] = {}
                for here, rule in matching[sample].items():
                    union = named[sample] | here
                    if len(named[sample]) < len(union) <= max_parts:
                        unions.setdefault(union, rule)
                        if len(unions) >= max(checks, 1):
                            break
                if unions:
                    tried[sample] = unions
            said = test(tried) if checks else {}
            going = []
            for sample, unions in tried.items():
                if checks:
                    best = max(unions, key=lambda union: effect_of(said[sample][union]))  # noqa: B023
                    if shown[sample] and effect_of(said[sample][best]) <= effect_of(
                        shown[sample][-1]
                    ):
                        continue
                else:
                    best = next(iter(unions))
                order, lhs, values = unions[best]
                new = [part for part in order if part not in named[sample]]
                shown[sample].append(
                    {
                        "lhs_items": lhs,
                        **values,
                        "parts": new,
                        **(said[sample][best] if checks else {}),
                    }
                )
                named[sample] = best
                going.append(sample)

        if search_below is not None:
            found: dict[int, tuple] = {}  # the parts in the order of the search, and the last test
            going = [
                sample
                for sample, rules in enumerate(shown)
                if not rules or effect_of(rules[-1]) <= search_below
            ]
            while going:
                sets: dict[int, list[frozenset]] = {}
                for sample in going:
                    before = found[sample][0] if sample in found else []
                    more = sorted({p for p in parts[sample] if p is not None}.difference(before))
                    if more and len(before) < max_parts:
                        sets[sample] = [frozenset([*before, part]) for part in more]
                said, going = test(sets), []
                for sample, unions in sets.items():
                    best = max(unions, key=lambda union: effect_of(said[sample][union]))  # noqa: B023
                    before, last = found.get(sample, ([], None))
                    if last is None or effect_of(said[sample][best]) > effect_of(last):
                        found[sample] = [*before, *best.difference(before)], said[sample][best]
                        going.append(sample)
            for sample, (order, last) in found.items():
                if not shown[sample] or effect_of(last) > effect_of(shown[sample][-1]):
                    shown[sample] = [{"lhs_items": (), "parts": order, **last}]
        return shown

    def explain_event(
        self,
        raw_line: str,
        *,
        top_k: int = 5,
        classes: Iterable[int] | None = None,
    ) -> dict[int, list[dict]]:
        """The best rules that match a line, for every class or for ``classes`` only."""
        return self._explain(self.event_items(raw_line), top_k, classes)

    @property
    def rules_(self) -> dict[int, list[dict]]:
        """All rules of every class, the best one first. There can be millions of them."""
        return {
            cls: [{"lhs_items": lhs, **values} for lhs, values in rules]
            for cls, rules in self._ranked.items()
        }

    def rules(self, selector: str | None = None) -> list[dict]:
        """Return the global rule inventory or one representative selector view."""
        if selector is None:
            return [rule for rules in self.rules_.values() for rule in rules]
        return select_by_concept(self.rules_, selector)

    def rule_counts(self) -> Counter[tuple[int, int, int]]:
        """How many rules have the same evidence.

        The keys are the class, the number of samples that match the rule, and the number of
        those that belong to the class.
        """
        return Counter(
            (cls, values["count_lhs"], values["count_both"])
            for cls, rules in self._ranked.items()
            for _, values in rules
        )
