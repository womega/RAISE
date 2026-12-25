from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Iterator
from itertools import chain, combinations, product
from math import comb, prod

# How many items an itemset takes from each block: ((block, number), ...)
Picks = tuple[tuple[int, int], ...]


def lines_by_item(transactions: list[set[str]]) -> dict[str, int]:
    """The transactions that contain each item, as the bits of an integer."""
    lines: dict[str, int] = defaultdict(int)
    for index, transaction in enumerate(transactions):
        for item in transaction:
            lines[item] |= 1 << index
    return lines


class ItemsetGroups:
    """All frequent itemsets, in groups that can be counted without writing them out.

    Items that occur in exactly the same transactions are interchangeable. They form a block. A
    group takes a fixed number of items from each of its blocks, so all of its itemsets occur
    in the same transactions. Log lines repeat many tokens together: a few thousand groups can
    stand for millions of itemsets.
    """

    def __init__(self, item_lines: dict[str, int], n: int, min_support: float, max_len: int):
        blocks: dict[int, list[str]] = defaultdict(list)
        for item in sorted(item_lines):
            if item_lines[item].bit_count() / n >= min_support:
                blocks[item_lines[item]].append(item)
        self.blocks = list(blocks.values())
        self.groups: list[tuple[Picks, int]] = []

        def extend(picks: Picks, members: list[tuple[int, int]], left: int) -> None:
            for index, (block, lines) in enumerate(members):
                rest = []
                if left > 1:
                    for other, other_lines in members[index + 1 :]:
                        common = lines & other_lines
                        if common.bit_count() / n >= min_support:
                            rest.append((other, common))
                for number in range(1, min(left, len(self.blocks[block])) + 1):
                    longer = (*picks, (block, number))
                    self.groups.append((longer, lines))
                    if rest and left > number:
                        extend(longer, rest, left - number)

        extend((), list(enumerate(blocks)), max_len)

    def size(self, picks: Picks) -> int:
        return prod(comb(len(self.blocks[block]), number) for block, number in picks)

    def example(self, picks: Picks) -> list[str]:
        return [item for block, number in picks for item in self.blocks[block][:number]]

    def itemsets(self, picks: Picks) -> Iterator[tuple[str, ...]]:
        parts = (combinations(self.blocks[block], number) for block, number in picks)
        for chosen in product(*parts):
            yield tuple(sorted(chain.from_iterable(chosen)))


def class_base_rate(labels: Iterable[int], cls: int) -> float:
    values = list(labels)
    return sum(value == cls for value in values) / len(values) if values else 0.0


def rule_metrics(n: int, n_lhs: int, n_rhs: int, n_both: int) -> tuple[float, ...]:
    support = n_both / n
    confidence = n_both / n_lhs if n_lhs else 0.0
    lift = confidence / (n_rhs / n) if n_rhs else 0.0
    leverage = support - (n_lhs / n) * (n_rhs / n)
    denominator = (n_lhs - n_both) / n
    p_not_rhs = 1 - (n_rhs / n)
    conviction = ((n_lhs / n) * p_not_rhs / denominator) if denominator > 0 else float("inf")
    return support, confidence, lift, leverage, conviction


def holm_by_table(
    pvalues: dict[tuple[int, int], float],
    counts: dict[tuple[int, int], int],
) -> dict[tuple[int, int], float]:
    """Holm step-down family-wise-error adjustment.

    Rules with the same contingency table have the same p-value, and also the same adjusted
    p-value. ``counts`` holds the number of rules per table.
    """
    left = sum(counts.values())
    previous = 0.0
    adjusted: dict[tuple[int, int], float] = {}
    for table in sorted(pvalues, key=pvalues.__getitem__):
        previous = min(max(left * pvalues[table], previous), 1.0)
        adjusted[table] = previous
        left -= counts[table]
    return adjusted
