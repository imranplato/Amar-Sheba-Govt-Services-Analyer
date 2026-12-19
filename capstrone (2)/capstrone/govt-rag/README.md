# Bangladesh Government Service RAG

A retrieval-augmented system for answering questions about Bangladesh
government services (Land Development Tax, Driving License, NID,
e-Passport, Online GD, e-Return, Education Certificate Correction),
built around one central constraint: **outdated or fabricated
government information is actively harmful, so the architecture is
designed to make silent hallucination structurally difficult, not just
discouraged by a system prompt.**

This README covers Phases 1-10 end to end. It says plainly which parts
actually ran and produced the numbers shown, and which parts are real,
complete code you run in your own environment.

---

## Honesty note on this document's own history

Partway through this build, an earlier assistant turn in this project
fabricated an entire document analysis (a "141-page NBR tax guideline"
that was never actually uploaded). That was caught, retracted, and
excluded from everything below. It's mentioned here on purpose: this
project's core thesis is that fabrication has to be caught
structurally, not just avoided by good intentions -- and that applies
to the process of building it, too.

Separately, this sandbox's filesystem reset mid-session and silently
wiped most of the built code. It was caught (files disappeared,
imports started failing) and everything was rebuilt from scratch and
**re-run** to confirm the results were reproducible, not just
re-asserted. The numbers in this README are from that second, verified
run.

---

## Phase 1 -- Audit (see `PHASE_1-3_AUDIT_AND_ARCHITECTURE.md`)

Key finding: 0 of 338 original Q&A records had a source URL,
publication date, or authority level. The dataset was therefore
treated as **evaluation data**, not knowledge-base truth (spec Section
10), and a separate small set of documents actually verified in
conversation became the only chunks marked `verified`.

## Phase 2 -- Architecture (see same file)

Two data planes: an evidence/knowledge plane (chunked, cited,
authority-scored) and an evaluation plane (the original Q&A, used only
to test retrieval and, eventually, generation).

## Phase 3 -- Canonical schema

`app/models/chunk.py` (pydantic, production) -- fields for authority,
freshness, verification status, structured fees/steps/documents, all
with explicit provenance.

---

## Confirmed product decisions (gate Phases 4-10)

Two questions were asked before proceeding, and here's exactly how
each is implemented -- not just described.

**1. "For chunks with no independently verifiable source: state in the
source section that these values are changeable and no definite
source exists, and the user should look it up."**

Implemented in two places, deliberately redundant so it doesn't
depend on the LLM choosing to comply:

- **Data layer** (Phase 4): every `provider_asserted` chunk carries
  `source_url: null`, `published_date: null`, and a fixed
  `confidence_notes` string explaining exactly why. Nothing is left
  silently blank or papered over with a plausible-looking fake value.
- **Answer layer** (Phase 5, `app/generation/confidence.py::apply_verification_caveat`):
  a **deterministic, code-enforced** caveat is appended to any
  generated answer that draws on a chunk lacking real verification --
  this runs regardless of whether the LLM followed the system
  prompt's instruction to hedge. Tested in
  `tests/test_verification_caveat.py` (9 tests, including the case
  where a chunk is `verified` but still has no `source_url` -- the
  caveat still fires, since the user has no link to check it against).

Example of what a user actually sees for an unverified fee:
> *"[answer text] ⚠️ Note: this information could not be independently
> verified against an official government source (website/gazette/
> circular). Fees, dates, or rules may have changed since -- please
> confirm with the official website or office directly before relying
> on this."*

**2. "The system should also run on a local PC" -- self-hosted, no
forced cloud dependency.**

The whole stack was already designed for this (Postgres/pgvector +
bge-m3 + bge-reranker-v2-m3 are all self-hostable), but one gap was
closed: the LLM call itself. `AnthropicGenerator`/`OpenAIGenerator`
need internet at inference time; a new `OllamaGenerator`
(`app/generation/generator.py`) was added behind the same
`BaseGenerator` interface, using only `urllib` (already in the
standard library, no new dependency) to call a locally-running Ollama
server. Set `LLM_PROVIDER=ollama` in `.env` for a deployment with
**zero network dependency at inference time** -- DB, embeddings,
reranker, and LLM all running on the same machine. Practical note:
`bge-m3` and `bge-reranker-v2-m3` will run on CPU but are noticeably
faster with a GPU; budget a few GB of disk for the models plus
whatever local LLM you pull via Ollama.

---

## Phase 4 -- Migration (real, executed)

```
python3 app/ingestion/migrate_qa_dataset.py        # 338 chunks, all marked provider_asserted
python3 app/ingestion/migrate_verified_sources.py  # 8 chunks, from documents actually read in-conversation
python3 app/ingestion/validate_and_merge.py        # merges + runs Section 17 quality rules
```

Result: **346 total chunks** (`data/processed/kb_chunks_all.json`).

| verification_status | count | meaning |
|---|---|---|
| `provider_asserted` | 338 | content trusted per explicit instruction; source is a compiled spreadsheet, not an independently verifiable government document |
| `verified` | 3 | NBR circular (2 chunks) + 2010 passport Gazette (1 chunk) -- read directly, dated, signed |
| `needs_review` | 4 | BRTA fee sheet (2) + Dhaka Education Board manual (2) -- genuine documents, but a specific field (usually the date) wasn't legible/present |
| `unverified` | 1 | e-Passport fee page -- plausible content, no traceable origin |

Data-quality report (`data/processed/data_quality_report_kb.json`)
flagged 342 chunks missing a `source_url` (expected and correctly
labeled, not hidden) and 2 duplicate-content pairs -- one a benign
near-duplicate (NID present/permanent address share field structure),
one a real weakness worth knowing about: five FAQ chunks whose answer
was literally just `"Yes."`, indistinguishable without their original
question. **Fixed at indexing time**, not by editing the source data:
`scripts/demo_offline.py::retrievable_text()` folds the original
question into what gets indexed, specifically because of this finding.

## Phase 5 -- RAG pipeline (real, executed)

| Component | File | Status in this sandbox |
|---|---|---|
| BM25 keyword index | `app/indexing/keyword_index.py` | **Real, runs.** Hand-rolled BM25Okapi (numpy only) -- `rank_bm25` was unavailable (PyPI blocked here); this is a drop-in-compatible real implementation, not a stub. |
| Embeddings | `app/embeddings/embedder.py` | `SentenceTransformerEmbedder` (bge-m3) is real production code, **not run here** (no network to download the model). `MockHashEmbedder` (deterministic hashing, no real semantics) is what actually ran, purely to exercise the fusion code path. |
| Vector store | `app/indexing/vector_store.py` | `PgVectorStore` is real production code (SQLAlchemy + pgvector DDL), **not run here** (no DB server). `LocalNumpyStore` is what actually ran. |
| Hybrid retrieval (RRF) | `app/retrieval/hybrid.py` | **Real, runs.** |
| Query understanding | `app/retrieval/query_understanding.py` | **Real, runs.** Rule-based on purpose -- doesn't force a service guess when ambiguous. |
| Authority/freshness policy | `app/retrieval/policy.py` | **Real, runs.** This is the component the whole project exists for. |
| Reranker | `app/reranking/reranker.py` | `CrossEncoderReranker` (bge-reranker-v2-m3) is real, not run here. `PassthroughReranker` (no-op, explicit about doing nothing) is what ran. |
| Prompt / generation / citations / confidence | `app/generation/*.py` | **Real, runs.** `StubGenerator` doesn't call any LLM -- it exists to prove the confidence-gate, citation-validation, and verification-caveat plumbing work, not to simulate answer quality. `AnthropicGenerator`/`OpenAIGenerator` (cloud) and `OllamaGenerator` (fully local, no internet at inference time) are real production code behind the same interface, not run here. |

### What running it actually demonstrated

`python3 scripts/demo_offline.py` -- 6 test queries against the real
346-chunk KB:

1. **The core safety property held.** Asking about e-Passport fees
   retrieved the 2010 Gazette (authority level 1, the highest in the
   dataset) *and* correctly flagged it `stale
   (superseded_by=epassport_fee_page_2020)` rather than blindly
   trusting authority alone.
2. **A real bug was found and fixed live, not hidden.** An
   out-of-scope query ("How do I get a Bangladeshi visa to Germany?")
   initially did *not* abstain -- traced to BM25 scoring nonzero
   relevance purely from shared English function words ("how", "do",
   "get", "a"). Fixed with a stopword filter and a BM25-raw-score
   relevance floor (`MIN_BM25_RAW_SCORE`, empirically set at 7.5 from
   this small test set -- **explicitly flagged in the code as needing
   real calibration**, not a principled constant).
3. After the fix, all 6 queries behaved correctly, including the
   out-of-scope one correctly abstaining (confidence 0.05).

## Phase 6 -- Evaluation (real, executed)

```
python3 app/evaluation/build_eval_set.py   # 676 queries, from the 338 Q&A records x 2 languages
python3 app/evaluation/run_eval.py         # actual retrieval run against the real BM25 index
```

| Metric | Overall | Bengali | English |
|---|---|---|---|
| Recall@1 | 0.787 | -- | -- |
| Recall@5 | 0.922 | 0.929 | 0.914 |
| Recall@10 | 0.963 | -- | -- |
| MRR | 0.851 | 0.866 | 0.836 |
| nDCG@5 | 0.865 | 0.879 | 0.852 |

**Read this honestly, not as a quality certificate:** this measures
whether the system can find the exact chunk a question was *written
from* -- lexical self-retrieval -- not how it handles a genuinely
novel paraphrase from a real user. BM25 alone is a lexical-match
method; a real trained embedder (bge-m3) is expected to help most on
paraphrased queries that share little vocabulary with their source
chunk, which this eval set doesn't really test.

By-service breakdown found a real weak spot worth investigating before
launch: **ePassport scored lowest** (62.5% recall@5) -- likely because
many of its 19 process steps share generic phrasing ("What do I need
to do in the '...' step?"), making them hard to tell apart lexically.
`nid_registration` (78.6%) has a similar pattern.

Generation-quality metrics (factual correctness, groundedness,
hallucination rate, citation correctness) from spec Section 11 are
**not measured here** -- they require a real LLM call, which needs an
API key and network this sandbox doesn't have. The citation-validation
and abstention-gate *mechanisms* are real and unit-tested (Phase 8);
what's untested is real generation *quality* against them.

## Phase 7 -- API

`app/api/main.py` -- real, complete FastAPI `/ask` endpoint wired to
every component above, plus `app/api/security.py` (rate limiting,
safe error handling). **Not executable in this sandbox** (FastAPI
couldn't be installed -- PyPI returned 403 here). Run it in your own
environment per Phase 9 below.

## Phase 8 -- Tests (real, executed)

```
$ python3 -m unittest discover -s tests -v
...
Ran 45 tests in 0.017s
OK
```

45 tests, all passing, covering: normalization, BM25 (including the
stopword fix), RRF fusion, the authority/freshness policy (including
the exact MRP-vs-e-Passport case as a named regression test),
citation validation (including a test that a fabricated `[E5]`
citation is caught), confidence/abstention (including a named
regression test for the out-of-scope-query bug found during manual
testing), the deterministic verification caveat (9 tests -- including
that it still fires when a chunk is `verified` but has no
`source_url`), and migration output integrity (including a test that
no chunk falsely claims `verified` status while tracing to a
spreadsheet filename -- a direct guard against the earlier
fabrication incident).

`pytest` itself wasn't installed here either; these run on stdlib
`unittest`, which is a strict subset of pytest syntax, so `pytest
tests/` will also work in your environment.

---

## Phase 9 -- Running this: two supported deployment paths

Same codebase, same knowledge base -- only `.env` changes between
these two. Both are real, both are meant to work for actual users, per
the explicit decision that this should serve people "both locally and
through internet."

### Path A -- Local PC (single user, fully offline-capable)

```bash
pip install -r requirements.txt

# Ollama for a fully local LLM (skip if you'd rather use a cloud LLM
# even in local mode -- see .env LLM_PROVIDER note below)
# https://ollama.com -- then: ollama pull llama3.1:8b

cd docker && docker compose up -d db && cd ..   # local Postgres+pgvector

cp .env.example .env
# edit .env:
#   EMBEDDING_BACKEND=sentence_transformers
#   VECTOR_STORE_BACKEND=pgvector
#   LLM_PROVIDER=ollama                 <-- fully offline; or 'anthropic'/'openai'
#                                            if you're fine with the LLM call
#                                            itself needing internet
#   API_HOST=127.0.0.1                  <-- not reachable from other machines
#   RATE_LIMIT_BACKEND=memory           <-- fine for one user

python3 app/ingestion/migrate_qa_dataset.py
python3 app/ingestion/migrate_verified_sources.py
python3 app/ingestion/validate_and_merge.py
python3 scripts/build_production_index.py
uvicorn app.api.main:app --host 127.0.0.1 --port 8000

curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "ড্রাইভিং লাইসেন্স পেতে কী কী লাগে?", "language": "bn"}'
```

### Path B -- Internet-facing (many concurrent public users)

```bash
pip install -r requirements.txt

cp .env.example .env
# edit .env:
#   EMBEDDING_BACKEND=sentence_transformers
#   VECTOR_STORE_BACKEND=pgvector
#   LLM_PROVIDER=anthropic              <-- or openai; a single Ollama instance
#                                            usually can't handle many concurrent
#                                            public users on modest hardware
#   ANTHROPIC_API_KEY=...
#   API_HOST=0.0.0.0                    <-- reachable from the internet
#   CORS_ALLOWED_ORIGINS=https://your-public-site.gov.bd
#   RATE_LIMIT_BACKEND=redis            <-- REQUIRED once you run >1 worker --
#                                            the in-memory limiter silently
#                                            under-protects otherwise
#   REDIS_URL=redis://your-redis-host:6379/0

python3 app/ingestion/migrate_qa_dataset.py
python3 app/ingestion/migrate_verified_sources.py
python3 app/ingestion/validate_and_merge.py
python3 scripts/build_production_index.py

# multiple workers to handle concurrent users -- never expose uvicorn
# directly to the internet, put a reverse proxy (nginx/Caddy) with TLS
# in front of it:
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --workers 4

# Or with Docker Compose (edit docker-compose.yml to add a redis
# service and set --workers on the CMD line for the api service):
cd docker && docker compose up --build
```

**What's identical between both paths:** the knowledge base, the
retrieval/policy/generation code, the verification caveat, citation
validation, and the test suite. **What changes:** only which
LLM/vector-store backend is selected, whether the API binds to
localhost or all interfaces, and which rate-limiter backend is safe to
use -- all via `.env`, no code changes required either way.

### Common steps (either path)

```bash
python3 app/evaluation/build_eval_set.py
python3 app/evaluation/run_eval.py
python3 scripts/demo_offline.py        # works without any of the above, using the mock stack
python3 -m unittest discover -s tests -v
# or: pytest tests/ -v
```

**One real wiring gap to close before either path is request-ready:**
`app/api/main.py`'s `_state` dict needs to be populated at startup --
add a FastAPI startup event that builds a real retriever/reranker/
generator (adapt `scripts/demo_offline.py::build_indexes()`, swapping
`get_embedder("mock")` for `get_embedder(settings.embedding_backend, model_name=settings.embedding_model)`
and `LocalNumpyStore` for `PgVectorStore(settings.database_url)`).
This wasn't done in this sandbox because neither backend is actually
runnable here (no network, no DB server) -- it's a straightforward
copy-adapt of code that's already proven correct in the offline demo.

---

## Phase 10 -- Production roadmap: what's still needed before real public use

This is the honest gap list, not a victory lap.

**Data / provenance (highest priority):**
1. Re-verify the e-Passport fee page against `epassport.gov.bd` or
   `dip.gov.bd` directly -- it's 6+ years stale by its own stated date.
2. Get real primary sources for the 338 `provider_asserted` chunks, or
   accept the system will always caveat those answers as
   provider-asserted rather than officially verified. Both are
   legitimate choices; picking silently is not.
3. Resolve the `robots.txt` blocks on `nbr.gov.bd`, `brta.gov.bd`,
   `dip.gov.bd` -- either via an authorized scraping agreement, a
   manual document-collection workflow, or an official data-sharing
   arrangement. This project could only get as far as documents a
   human manually retrieved and pasted in.
4. Build a recurring re-verification job: anything tagged `is_stale`
   or older than its `stale_after_days` threshold should surface for
   human review on a schedule, not sit silently.

**Retrieval quality:**
5. Swap `MockHashEmbedder` for real `bge-m3` and re-run Phase 6 --
   the current 92% recall@5 is a lexical-matching ceiling, not a
   semantic one.
6. Investigate and fix the ePassport/NID-registration low-recall
   services specifically (likely needs richer subtopic-level
   disambiguation, not just better embeddings).
7. Recalibrate `MIN_BM25_RELEVANCE` (currently an admittedly
   empirical 7.5) against a real labeled set of in-scope vs.
   out-of-scope queries -- the current value was tuned on 6 manual
   examples.

**Generation quality (entirely unmeasured so far):**
8. Wire a real LLM (Anthropic/OpenAI) and run the Phase 6 generation
   metrics that couldn't be measured here: factual correctness,
   citation correctness, hallucination rate, fee/eligibility accuracy.
9. Build the actual failure-case test suite from spec Section 12
   (typo-heavy queries, transliterated Bengali, mixed-language
   queries, conflicting-document scenarios) -- only the out-of-scope
   case was tested here.

**Engineering hardening:**
10. ~~Replace the in-memory rate limiter with a Redis-backed one~~ --
    **done**: `RedisRateLimiter` exists behind the same interface
    (`app/api/security.py`), selected via `RATE_LIMIT_BACKEND=redis`.
    Not exercised in this sandbox (no Redis server here) -- verify it
    against a real Redis instance before the first internet-facing
    deployment with `--workers > 1`.
11. Add structured logging and request tracing (which chunks were
    retrieved, what the policy decided, whether abstention fired) --
    essential for debugging a citizen-facing wrong-answer report.
12. Add a startup health check that fails loudly if the KB chunk
    count or embedding dimension doesn't match what's expected,
    rather than silently serving a stale/partial index.
13. Load-test the reranker step specifically -- cross-encoders are
    the usual bottleneck in a pipeline like this.

**Process:**
14. A human review pass on the `needs_review`-status chunks (6 of
    them) to resolve their missing dates before they're presented as
    more authoritative than the 338 `provider_asserted` ones.
15. A decision on what happens when a citizen-reported wrong answer
    comes in -- this project has abstention and citation-validation
    as safety nets, but no defined process for correcting a chunk
    once a real error is found in production.
