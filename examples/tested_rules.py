"""Rules that are tested on the model. The "model" here only looks for the word "failed"."""

from raise_xai import RAISEExplainer

lines = [
    ["INFO", "disk", "mounted", "sda"],
    ["INFO", "disk", "mounted", "sdb"],
    ["INFO", "node", "started", "sda"],
    ["ERROR", "disk", "failed", "sda"],
    ["ERROR", "disk", "failed", "sdb"],
    ["ERROR", "disk", "failed", "sdc"],
]


def my_model(texts):
    """The probability of an alert for each text."""
    return [0.98 if "failed" in text else 0.03 for text in texts]


decisions = [int(p > 0.5) for p in my_model([" ".join(words) for words in lines])]
parts = [list(range(len(words))) for words in lines]  # every token is a word of its own


def confidence(requests):
    """The model's confidence in its decision for each line, after some words were hidden."""
    texts = [
        " ".join(w if (i in shown) == keep else "[MASK]" for i, w in enumerate(lines[line]))
        for line, shown, keep in requests
    ]
    asked = [decisions[line] for line, _, _ in requests]
    return [
        p if decision == 1 else 1 - p for p, decision in zip(my_model(texts), asked, strict=True)
    ]


explainer = RAISEExplainer(
    vocab_cfg={"min_df": 0.0, "max_df": 1.0, "max_bigrams": 0},
    mining_cfg={"min_support": 0.3, "max_len": 2},
    stats_cfg={"use_fisher": False},
).fit_from_tokens(lines, decisions)

line = lines[3]
print("best rules by their statistics:")
for rule in explainer.explain_event_tokens(line, top_k=3, classes=[1])[1]:
    print(f"  {rule['lhs_items']} confidence={rule['confidence']:.2f}")

explainer.test_rules(lines, decisions, parts, confidence)
print("best rule after the test on the model:")
for rule in explainer.explain_tested(lines, decisions, parts, confidence)[3]:
    named = [line[part] for part in rule["parts"]]
    print(f"  {named} alone: {rule['only']:.2f}, without: {rule['without']:.2f}")
