# -*- coding: utf-8 -*-
"""Land Services FAQ matcher evaluation (tests/land_faq_eval_set.py, tests/land_faq_blind_set.py).

    python -m app.evaluation.run_land_faq_eval              # matcher only
    python -m app.evaluation.run_land_faq_eval --pipeline   # through app.pipeline.run
    python -m app.evaluation.run_land_faq_eval --blind -v   # blind set, list every failure
    python -m app.evaluation.run_land_faq_eval --report     # every query: expected, matched, score, verdict

A query counts as correct when the reply kind / FAQ id is what the set expects AND (for the
language-tagged categories) the reply language is right. "wrong" = answered with a DIFFERENT
question (the bad kind of miss); "unmatched" = no answer, but nothing wrong was said.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import land_faq  # noqa: E402


def ask_matcher(q: str) -> dict | None:
    return land_faq.respond(q)


def make_pipeline_asker():
    from app.pipeline import build_context, run
    ctx = build_context(use_settings=False)

    def ask(q: str) -> dict | None:
        r = run(q, ctx)
        t = r.get("land_faq")
        if not t or t.get("kind") == "all_questions":
            return None
        return {"kind": t["kind"], "faq_ids": t["faq_ids"], "language": r.get("answer_language"), "confidence": r.get("confidence")}
    return ask


def verdict(res: dict | None, expected) -> tuple[bool, bool]:
    """(correct, wrong)."""
    if expected is None:
        ok = res is None or res["kind"] not in ("answer", "multi", "partial")
        return ok, not ok
    if res is None:
        return False, False
    if isinstance(expected, int):
        if res["kind"] == "answer":
            return res["faq_ids"] == [expected], res["faq_ids"] != [expected]
        return False, res["kind"] in ("multi", "partial") and expected not in res["faq_ids"]
    kind, ids = expected
    if res["kind"] == kind:
        return bool(set(res["faq_ids"]) & ids), False
    return False, res["kind"] == "answer" and res["faq_ids"][0] not in ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--blind", action="store_true")
    ap.add_argument("--report", action="store_true", help="print every query with expected / matched / confidence / verdict")
    args = ap.parse_args()
    ask = make_pipeline_asker() if args.pipeline else ask_matcher
    if args.blind:
        import land_faq_blind_set as ds
    else:
        import land_faq_eval_set as ds
    total = correct = wrong = unmatched = 0
    intent_failures = Counter()
    for cat, items in ds.CATEGORIES.items():
        c = w = u = 0
        fails = []
        for q, exp in items:
            res = ask(q)
            ok, bad = verdict(res, exp)
            want_lang = ds.LANG_OF.get(cat)
            note = ""
            if ok and want_lang and res is not None and res.get("language") != want_lang:
                ok, note = False, "LANGUAGE"
            elif not ok:
                note = "WRONG" if bad else "unmatched"
            got = res and (res["kind"], res["faq_ids"], res.get("language"), round(res.get("confidence") or 0, 2))
            if args.report:
                print(f"  [{'OK ' if ok else note[:5]:5s}] {cat:12s} expected={exp!s:28s} got={got!s:40s} {q}")
            if not ok:
                fails.append((q, exp, got, note))
                if isinstance(exp, int):
                    intent_failures[exp] += 1
            c += ok
            w += bad
            u += (not ok and not bad)
        total += len(items)
        correct += c
        wrong += w
        unmatched += u
        print(f"{cat:13s} {c:4d}/{len(items):<4d} ({100 * c / len(items):5.1f}%)  wrong: {w}  unmatched/other: {u}")
        if args.verbose:
            for f in fails:
                print("      ", f)
    print(f"{'TOTAL':13s} {correct:4d}/{total:<4d} ({100 * correct / total:5.1f}%)  wrong: {wrong}  unmatched/other: {unmatched}")
    if intent_failures:
        print("intent-specific failures (FAQ id: count):", dict(sorted(intent_failures.items())))


if __name__ == "__main__":
    main()
