# -*- coding: utf-8 -*-
"""Income Tax FAQ matcher evaluation (tests/tax_faq_eval_set.py).

    python -m app.evaluation.run_tax_faq_eval              # matcher only
    python -m app.evaluation.run_tax_faq_eval --pipeline   # through app.pipeline.run
    python -m app.evaluation.run_tax_faq_eval -v           # list every failure

A query counts as correct when the reply kind / FAQ id is what the set expects AND
(for the language-tagged categories) the reply language is right.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import tax_faq  # noqa: E402
import tax_faq_blind_set  # noqa: E402
import tax_faq_eval_set  # noqa: E402


def ask_matcher(q: str) -> dict | None:
    return tax_faq.respond(q) or tax_faq.respond(q, strength="weak")


def make_pipeline_asker():
    from app.pipeline import build_context, run
    ctx = build_context(use_settings=False)

    def ask(q: str) -> dict | None:
        r = run(q, ctx)
        t = r.get("tax_faq")
        if not t:
            return None
        return {"kind": t["kind"], "faq_ids": t["faq_ids"], "language": r.get("answer_language")}
    return ask


def verdict(res: dict | None, expected) -> tuple[bool, bool]:
    """(correct, wrong) -- 'wrong' = answered with a DIFFERENT question (the bad kind of miss)."""
    if expected is None:
        ok = res is None or res["kind"] not in ("answer", "multi", "partial", "need_info")
        return ok, not ok
    if res is None:
        return False, False
    if isinstance(expected, int):
        if res["kind"] == "need_info" and res["faq_ids"] == [expected]:
            return True, False         # the reply carries that FAQ's stored answer
        if res["kind"] == "answer":
            return res["faq_ids"] == [expected], res["faq_ids"] != [expected]
        return False, res["kind"] in ("multi", "partial") and expected not in res["faq_ids"]
    if expected == "need_info":
        return res["kind"] == "need_info", res["kind"] == "answer"
    kind, ids = expected
    if res["kind"] == kind:
        return bool(set(res["faq_ids"]) & ids), False
    return False, res["kind"] == "answer" and res["faq_ids"][0] not in ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipeline", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--blind", action="store_true", help="run the blind set (tests/tax_faq_blind_set.py)")
    args = ap.parse_args()
    ask = make_pipeline_asker() if args.pipeline else ask_matcher
    ds = tax_faq_blind_set if args.blind else tax_faq_eval_set
    CATEGORIES, LANG_OF = ds.CATEGORIES, ds.LANG_OF
    total = correct = wrong = 0
    for cat, items in CATEGORIES.items():
        c = w = 0
        fails = []
        for q, exp in items:
            res = ask(q)
            ok, bad = verdict(res, exp)
            want_lang = LANG_OF.get(cat)
            if ok and want_lang and res is not None and res.get("language") != want_lang:
                ok = False
                fails.append((q, exp, res and (res["kind"], res["faq_ids"], res.get("language")), "LANGUAGE"))
            elif not ok:
                fails.append((q, exp, res and (res["kind"], res["faq_ids"], res.get("language")), "WRONG" if bad else "miss"))
            c += ok
            w += bad
        total += len(items)
        correct += c
        wrong += w
        print(f"{cat:11s} {c:4d}/{len(items):<4d} ({100 * c / len(items):5.1f}%)  wrong answers: {w}")
        if args.verbose:
            for f in fails:
                print("      ", f)
    print(f"{'TOTAL':11s} {correct:4d}/{total:<4d} ({100 * correct / total:5.1f}%)  wrong answers: {wrong}")


if __name__ == "__main__":
    main()
