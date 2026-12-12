"""Regression checks for graph-assisted banking spelling corrections."""
from spellchecker import SpellEngine

engine = SpellEngine()

CASES = [
    ("मुझे debit crad चाहिए।", "crad", "card", "debit"),
    ("I need a tranfer through NEFT.", "tranfer", "transfer", "NEFT"),
]

for sentence, wrong, expected, related_context in CASES:
    baseline = engine.correct_text(sentence, "baseline")
    kg = engine.correct_text(sentence, "kg")
    b_item = next(x for x in baseline["tokens"] if x["token"].lower() == wrong)
    k_item = next(x for x in kg["tokens"] if x["token"].lower() == wrong)
    b_candidate = next(x for x in b_item["candidates"] if x["candidate"].lower() == expected)
    k_candidate = next(x for x in k_item["candidates"] if x["candidate"].lower() == expected)
    assert k_candidate["kg"] > 0, (sentence, k_candidate)
    assert k_candidate["score"] > b_candidate["score"], (sentence, b_candidate, k_candidate)
    assert any(related_context.lower() in str(e).lower() for e in k_candidate["kg_evidence"]), k_candidate
    print(f"PASS: {sentence}")
    print(f"  baseline={b_candidate['score']:.3f}; KG={k_candidate['score']:.3f}; evidence={k_candidate['kg_evidence']}")

print("All KG regression checks passed.")
