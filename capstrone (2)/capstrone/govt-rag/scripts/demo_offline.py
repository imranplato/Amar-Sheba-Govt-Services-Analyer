# -*- coding: utf-8 -*-
"""End-to-end offline demo. Runs the real pipeline (BM25 + mock-vector
hybrid retrieval, policy, passthrough rerank, confidence/abstention,
citation validation) against the real 346-chunk KB. No FastAPI/
pydantic/sentence-transformers required.

v2: delegates to app/pipeline.py, the single shared implementation
(also used by app/api/main.py and app/evaluation/run_heldout_eval.py)
instead of keeping its own copy that had drifted from the API's (the
API version re-sorted by trust_score; this one didn't -- see
app/pipeline.py's docstring for why that mattered)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.pipeline import build_context, run as run_pipeline, retrievable_text  # noqa: F401 (re-exported)
from app.config import DATA_DIR

DEMO_QUERIES = [
    "How do I apply for a driving license?",
    "What is the fee for a smart card driving license?",
    "What is the current e-Passport fee for a 48-page 5-year passport?",
    "What documents do I need for a duplicate education certificate?",
    "কীভাবে ভূমি উন্নয়ন কর পরিশোধ করব?",
    "driving license er fee koto?",
    "How do I get a Bangladeshi visa to Germany?",
]

if __name__ == "__main__":
    ctx = build_context(use_settings=False)

    all_results = []
    for q in DEMO_QUERIES:
        print("=" * 100)
        print("QUERY:", q)
        r = run_pipeline(q, ctx)
        all_results.append(r)
        print(f"  language={r['detected_language']}  likely_services={r['likely_services']}  intent={r['intent']}")
        print(f"  candidates_retrieved={r['num_candidates_retrieved']}  usable_after_policy={r['num_usable_after_policy']}")
        print(f"  confidence={r['confidence']}  grounded={r['grounded']}  abstained={r['abstained']}")
        for e in r["top_evidence"][:3]:
            print(f"    [{e['authority_level']}|{e['verification_status']:18}|trust={e['trust_score']:>5}] {e['source_title'][:70]}")
            for reason in e["policy_reasons"]:
                print(f"        - {reason}")
        print(f"  answer_preview: {(r['answer'] or '')[:300]}")

    out_dir = DATA_DIR / "evaluation"
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "demo_run_results.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    print(f"\nSaved full results to {out_dir / 'demo_run_results.json'}")
