# -*- coding: utf-8 -*-
"""Evaluate the NID FAQ intent matcher.

    python -m app.evaluation.run_nid_faq_eval              # char n-gram semantic layer (offline)
    python -m app.evaluation.run_nid_faq_eval --embedding  # real bge-m3 semantic layer (loads the model)
    python -m app.evaluation.run_nid_faq_eval --show-errors

Outcome per positive query:
  correct     answered (alone, or first part of a partial/multi answer) with the expected FAQ
  wrong       answered with a DIFFERENT FAQ                   <- the dangerous case
  clarified   asked a clarification question that lists the expected FAQ (safe, costs a turn)
  unmatched   anything else (menu, clarification without it, not handled)
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.retrieval.nid_faq import NidFaqMatcher  # noqa: E402
from app.retrieval.query_understanding import analyze_query  # noqa: E402
from tests.nid_faq_eval_set import (  # noqa: E402
    CONFUSABLE, MULTI, NEGATIVE_NID_OUT_OF_SCOPE, NEGATIVE_NON_NID, PARAPHRASES,
)

ANSWER_KINDS = ("answer", "partial", "multi")


def run_query(m, q):
    qa = analyze_query(q)
    return m.match(q, qa.likely_services, qa.language)


def outcome(res, expected):
    if res.kind in ANSWER_KINDS:
        return "correct" if res.faq_ids and res.faq_ids[0] == expected else "wrong"
    if res.kind == "clarify" and expected in res.faq_ids:
        return "clarified"
    return "unmatched"


def evaluate(m, show_errors=False):
    by_tag = defaultdict(Counter)
    errors = []
    for fid, f in m.faqs.items():
        cases = [("orig_en", f["question_en"]), ("orig_bn", f["question_bn"])] + PARAPHRASES.get(fid, [])
        for tag, q in cases:
            res = run_query(m, q)
            o = outcome(res, fid)
            by_tag[tag][o] += 1
            if o != "correct":
                errors.append((tag, fid, o, res.kind, res.faq_ids, q, res.reason))
    conf = Counter()
    for q, exp in CONFUSABLE:
        res = run_query(m, q)
        o = outcome(res, exp)
        conf[o] += 1
        if o != "correct":
            errors.append(("confusable", exp, o, res.kind, res.faq_ids, q, res.reason))
    multi = Counter()
    for q, exp in MULTI:
        res = run_query(m, q)
        ok = res.kind == "multi" and res.faq_ids == exp
        multi["correct" if ok else "wrong"] += 1
        if not ok:
            errors.append(("multi", exp, "wrong", res.kind, res.faq_ids, q, res.reason))
    neg = Counter()
    for group, qs in (("non_nid", NEGATIVE_NON_NID), ("nid_out_of_scope", NEGATIVE_NID_OUT_OF_SCOPE)):
        for q in qs:
            res = run_query(m, q)
            fp = res.kind in ANSWER_KINDS
            neg[f"{group}_false_positive" if fp else f"{group}_ok"] += 1
            if fp:
                errors.append((f"negative:{group}", None, "false_positive", res.kind, res.faq_ids, q, res.reason))
    return by_tag, conf, multi, neg, errors


def evaluate_blind(m):
    from tests.nid_faq_blind_set import BLIND
    by_tag, errors = defaultdict(Counter), []
    for fid, cases in BLIND.items():
        for tag, q in cases:
            res = run_query(m, q)
            o = outcome(res, fid)
            by_tag[tag][o] += 1
            if o != "correct":
                errors.append((tag, fid, o, res.kind, res.faq_ids, q, res.reason))
    print(f"\n=== BLIND set (semantic layer: {m.semantic_mode}) ===")
    total = Counter()
    for tag, name in (("en", "English"), ("bn", "Bangla"), ("bl", "Banglish")):
        c = by_tag[tag]; n = sum(c.values()); total += c
        print(f"{name:10s} {n:4d}  correct {pct(c['correct'], n)}  wrong {pct(c['wrong'], n)}  "
              f"clarify {pct(c['clarified'], n)}  unmatched {pct(c['unmatched'], n)}")
    n = sum(total.values())
    print(f"{'ALL':10s} {n:4d}  correct {pct(total['correct'], n)}  wrong {pct(total['wrong'], n)}  "
          f"clarify {pct(total['clarified'], n)}  unmatched {pct(total['unmatched'], n)}")
    return by_tag, errors


def pct(a, b):
    return f"{100.0 * a / b:5.1f}%" if b else "  n/a"


def report(mode, by_tag, conf, multi, neg, errors, show_errors):
    print(f"\n=== NID FAQ matcher evaluation (semantic layer: {mode}) ===")
    groups = {"original questions (en+bn)": ["orig_en", "orig_bn"], "English paraphrase": ["en"],
              "Bangla paraphrase": ["bn"], "Banglish": ["bl"], "informal / short": ["inf"]}
    total = Counter()
    print(f"{'group':30s} {'n':>4s} {'correct':>8s} {'wrong':>8s} {'clarify':>8s} {'unmatch':>8s}")
    for name, tags in groups.items():
        c = sum((by_tag[t] for t in tags), Counter())
        n = sum(c.values())
        total += c
        print(f"{name:30s} {n:4d} {pct(c['correct'], n):>8s} {pct(c['wrong'], n):>8s} "
              f"{pct(c['clarified'], n):>8s} {pct(c['unmatched'], n):>8s}")
    n = sum(total.values())
    print(f"{'ALL positive queries':30s} {n:4d} {pct(total['correct'], n):>8s} {pct(total['wrong'], n):>8s} "
          f"{pct(total['clarified'], n):>8s} {pct(total['unmatched'], n):>8s}")
    nc = sum(conf.values())
    print(f"\nconfusable pairs: {conf['correct']}/{nc} correct, {conf['wrong']} wrong, "
          f"{conf['clarified']} clarified, {conf['unmatched']} unmatched")
    print(f"multi-intent:     {multi['correct']}/{sum(multi.values())} exactly right")
    nn = neg["non_nid_ok"] + neg["non_nid_false_positive"]
    no = neg["nid_out_of_scope_ok"] + neg["nid_out_of_scope_false_positive"]
    print(f"negatives:        non-NID false positives {neg['non_nid_false_positive']}/{nn}; "
          f"out-of-scope NID false positives {neg['nid_out_of_scope_false_positive']}/{no}")
    if show_errors:
        print("\n--- non-correct cases ---")
        for e in errors:
            print(e)
    return {"mode": mode, "by_tag": {k: dict(v) for k, v in by_tag.items()}, "confusable": dict(conf),
            "multi": dict(multi), "negatives": dict(neg), "n_errors": len(errors)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--embedding", action="store_true", help="use the real bge-m3 embedder for the semantic layer")
    ap.add_argument("--show-errors", action="store_true")
    ap.add_argument("--json", help="write the summary to this path")
    args = ap.parse_args()
    m = NidFaqMatcher()
    if args.embedding:
        from app.config import settings
        from app.embeddings.embedder import get_embedder
        m.attach_embedder(get_embedder("sentence_transformers", model_name=settings.embedding_model))
    summary = report(m.semantic_mode, *evaluate(m), show_errors=args.show_errors)
    blind_tags, blind_errors = evaluate_blind(m)
    summary["blind"] = {k: dict(v) for k, v in blind_tags.items()}
    if args.show_errors:
        print("\n--- blind non-correct cases ---")
        for e in blind_errors:
            print(e)
    if args.json:
        Path(args.json).write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
