# -*- coding: utf-8 -*-
"""Passport FAQ matcher evaluation (tests/passport_faq_eval_set.py, tests/passport_faq_blind_set.py).

    python -m app.evaluation.run_passport_faq_eval              # matcher only
    python -m app.evaluation.run_passport_faq_eval --pipeline   # through app.pipeline.run
    python -m app.evaluation.run_passport_faq_eval --blind -v   # blind set, list every failure
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from app.retrieval import passport_faq  # noqa: E402


def ask_matcher(q: str) -> dict | None:
    return passport_faq.respond(q) or passport_faq.respond(q, strength="weak")


def make_pipeline_asker():
    from app.pipeline import build_context, run
    ctx = build_context(use_settings=False)

    def ask(q: str) -> dict | None:
        r = run(q, ctx)
        t = r.get("passport_faq")
        if not t or t.get("kind") == "all_questions":
            return None
        return {"kind": t["kind"], "faq_ids": t["faq_ids"], "language": r.get("answer_language")}
    return ask


def verdict(res: dict | None, expected) -> tuple[bool, bool]:
    """(correct, wrong) -- 'wrong' = answered with a DIFFERENT question."""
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
    args = ap.parse_args()
    ask = make_pipeline_asker() if args.pipeline else ask_matcher
    if args.blind:
        import passport_faq_blind_set as ds
    else:
        import passport_faq_eval_set as ds
    total = correct = wrong = 0
    for cat, items in ds.CATEGORIES.items():
        c = w = 0
        fails = []
        for q, exp in items:
            res = ask(q)
            ok, bad = verdict(res, exp)
            want_lang = ds.LANG_OF.get(cat)
            if ok and want_lang and res is not None and res.get("language") != want_lang:
                ok = False
                fails.append((q, exp, (res["kind"], res["faq_ids"], res.get("language")), "LANGUAGE"))
            elif not ok:
                fails.append((q, exp, res and (res["kind"], res["faq_ids"], res.get("language")), "WRONG" if bad else "miss"))
            c += ok
            w += bad
        total += len(items)
        correct += c
        wrong += w
        print(f"{cat:13s} {c:4d}/{len(items):<4d} ({100 * c / len(items):5.1f}%)  wrong answers: {w}")
        if args.verbose:
            for f in fails:
                print("      ", f)
    print(f"{'TOTAL':13s} {correct:4d}/{total:<4d} ({100 * correct / total:5.1f}%)  wrong answers: {wrong}")


if __name__ == "__main__":
    main()
