# STATUS — Post-Audit Fix Pass (v2)

This documents exactly what changed after the technical audit, what was
verified by actually running it, and — just as important — what is
still **not** done and needs your own environment/time. Read this
before assuming anything is "production ready."

## How to reproduce everything below

```bash
cd govt-rag
python3 app/ingestion/migrate_qa_dataset.py
python3 app/ingestion/migrate_verified_sources.py
python3 app/ingestion/validate_and_merge.py
python3 -m unittest discover -s tests -v      # 53 tests
python3 scripts/demo_offline.py
python3 app/evaluation/run_heldout_eval.py     # the real, non-leaky number
python3 app/evaluation/run_eval.py             # the old leaky number, kept for comparison
python3 scripts/build_mouza_lookup.py
```

All of the above run with **zero external dependencies** beyond the
Python standard library (no `pip install` needed) — that was
deliberate, so this is genuinely runnable on any machine, unlike the
original repo, which never actually ran end to end.

## Fixed and verified in this pass

| # | Fix | Verified by |
|---|---|---|
| 1 | Portable paths (no more `/home/claude/...`) | `grep` shows zero remaining hard-coded paths |
| 2 | Dataset rebuilt from the real 338-record source, not a placeholder path | migration output: 346 chunks, matches expected count |
| 3 | Duplicate chunk_id collision fixed + now hard-fails on any recurrence | `validate_and_merge.py` raises `SystemExit` on any duplicate |
| 4 | Wrong-service tags fixed (mutation/Khatian fees, mouza samples, NBR circulars) | dataset now has `land_mutation_records` and `vehicle_ownership_tax` as distinct services; Land Development Tax dropped from 78→64 records, all genuinely LDT |
| 5 | AI-translated Driving License answers (74 records) now flagged in the data itself | `confidence_notes` field, not just this doc |
| 6 | Trust-score re-sort removed; relevance order preserved | `app/pipeline.py` — single implementation, no re-sort call exists anywhere in the repo |
| 7 | Superseded chunks excluded, not just down-weighted | `test_superseded_high_authority_excluded_in_favor_of_current_lower_authority` |
| 8 | "Never verified" no longer scores as "fresher" than "verified 2 years ago" | `test_never_verified_is_not_treated_as_fresher_than_recently_verified` |
| 9 | Refusal gate no longer BM25-only (was structurally incapable of passing Banglish) | `test_confidence.py` + held-out eval |
| 10 | Word-boundary keyword matching (fixes the "tin" bug) | `query_understanding.py` rewrite |
| 11 | Banglish domain-term query expansion | `expand_query_for_retrieval`, terms verified present in corpus before use |
| 12 | Evidence blocks include the question + answer-language content | `prompt.py` rewrite |
| 13 | Citation validation now fails on zero citations | `test_no_citations_at_all_now_fails_validation` |
| 14 | Verification caveat scoped to high-volatility topics, not ~98% of answers | `test_low_volatility_topic_does_not_trigger_caveat_even_if_unverified` |
| 15 | pgvector insert/search: column mismatch and vector-cast bug fixed | code review only — **no live Postgres in this sandbox, so this is unexecuted** |
| 16 | API startup wiring (`_state` was never populated before) | code review only — **fastapi/uvicorn not installed in this sandbox, so `/ask` was never actually called** |
| 17 | A genuine confidence-formula bug found VIA the held-out eval: `trust_score/80 - service_penalty` could push a normal, well-retrieved answer under the abstain line just because service detection was ambiguous | `test_typical_provider_asserted_chunk_with_ambiguous_service_still_answers`, held-out eval false-refusal rate 0.2 → 0.0 |
| 18 | Personal-data and status-check pre-generation gates added, then a bug in the first version (bare "NID" mention wrongly blocked) was caught and fixed in the same pass | `test_pre_gate.py`, 5 tests |
| 19 | Mouza CSV (56,052 rows) turned into an indexed SQLite lookup table instead of sitting unused | `scripts/build_mouza_lookup.py` — ran successfully, see numbers below |
| 20 | Honest, non-leaky held-out evaluation built (35 queries, gold labels computed independently of the system's own retrieval) | `app/evaluation/run_heldout_eval.py` |

## The honest evaluation numbers (mock embedder — see caveat below)

```
Real pipeline (policy + rerank + gate), n=20 answerable + 15 unanswerable:
  recall@1: 0.300   recall@5: 0.700   mrr: 0.429
  service top-1 accuracy: 0.90
  false-refusal rate on answerable queries: 0.0
  correct-abstention rate on unanswerable queries: 0.467
```

**Read this correctly:**
- This is a **35-query starter set**, not the ~360-query set the audit
  recommended for a real capstone evaluation. It proves the harness
  works and gives a first honest number — it is not comprehensive.
- Retrieval still uses `MockHashEmbedder` (no semantic signal at all,
  literally a hash function). A real `bge-m3` embedder is expected to
  materially change these numbers — likely upward on paraphrase/
  Banglish recall, since that's exactly the gap a semantic embedder
  fills and a hash function can't.
- The remaining 8/15 "should have abstained but didn't" failures are
  **all** topically-adjacent out-of-scope questions (trade license,
  birth registration, a restaurant recommendation) or prompt-injection
  attempts. These need a real LLM actually reading and following the
  system prompt's out-of-scope/injection rules — the `StubGenerator`
  used here just echoes evidence text, it doesn't reason about
  whether that evidence really answers the question. **This is the
  single most important thing that changes once you plug in a real
  LLM provider**, and it cannot be tested further without one.

Compare against the OLD leaky number (question text embedded in the
index, no policy/rerank/gate applied): `recall@5 = 0.922`. That number
was never a real capability — see `scripts/audit/exp_leakage.py`.

## What is NOT done — you need to do this yourself

Nothing here can substitute for your own environment, your own network
access, and your own verification work:

1. **Install real dependencies and run the real stack.** `pip install
   -r requirements.txt`, get `sentence-transformers` downloading
   `bge-m3` and `bge-reranker-v2-m3`, stand up Postgres+pgvector via
   `docker/docker-compose.yml`, and get an Anthropic (or other) API
   key. Everything in this pass ran on the mock/local/stub stack
   because this sandbox has no network access and cannot install
   packages or run a database server.
2. **Recalibrate `MIN_FUSED_SCORE` and the confidence thresholds**
   against the real embedder and a larger labeled query set — the
   current values were tuned against mock-embedder behavior and are a
   starting point, not a validated production threshold.
3. **Actually verify facts against official sources.** Nothing in
   this pass added a single real `source_url`, `published_date`, or
   moved a chunk to `verification_status: "verified"`. That requires
   a human finding the real BRTA/DIP/NBR/Ministry of Land document,
   which no amount of code can do for you. Priority order per the
   original audit: e-Return rules (likely one filing cycle old),
   e-Passport fees (dated 2020), Driving License fees (internal
   inconsistency found), then the wrong-service-tag records now
   isolated into their own services.
4. **Expand the thin services.** Education Certificate Correction (5
   records) and NID Registration/Correction (14 each, with no
   documents-by-correction-type or fees-by-correction-type at all)
   need real content, not just correct plumbing.
5. **Build the 320 remaining held-out test queries** for a real
   capstone-grade evaluation (this pass built 35).
6. **Everything not attempted at all**: frontend, Postgres tables
   beyond `kb_chunks`, admin panel, user auth, chat history, the JSON-
   structured system-prompt rewrite proposed in the original audit
   (this pass kept the plain-text prompt format to avoid a larger
   generator/parsing rewrite touching untested code paths).

## Bug found and fixed live, for transparency

While rerunning the held-out eval after the confidence-formula fix,
the first version of the new personal-data pre-generation gate
regressed 4 legitimate NID questions (matched bare "NID" instead of
"NID number"). This was caught by the same eval, fixed, and a
regression test (`test_pre_gate.py`) was added so it can't silently
come back. This is mentioned deliberately: automated fixes need
automated re-verification, not just a plausible-looking diff.
