# -*- coding: utf-8 -*-
"""Grounded answer generation. Provider configurable via LLM_PROVIDER
env var. StubGenerator runs in this sandbox (no API key/network) --
its purpose is to prove the confidence/abstention gate and citation
validation work correctly, not to simulate answer quality."""
import os
from app.generation.prompt import build_prompt
from app.generation.citations import build_citations, validate_citations
from app.generation.cleanup import clean_answer
from app.generation.confidence import assess, build_abstention_message, apply_verification_caveat


class BaseGenerator:
    def generate(self, system: str, user: str) -> str:
        raise NotImplementedError


class AnthropicGenerator(BaseGenerator):
    """Production, cloud. pip install anthropic; set ANTHROPIC_API_KEY.
    Not called in this sandbox. Requires internet at inference time."""

    def __init__(self, model: str = None):
        import anthropic
        self.client = anthropic.Anthropic()
        self.model = model or os.environ.get("LLM_MODEL", "claude-sonnet-5")

    def generate(self, system: str, user: str) -> str:
        resp = self.client.messages.create(model=self.model, max_tokens=1024, system=system,
                                            messages=[{"role": "user", "content": user}])
        return "".join(b.text for b in resp.content if hasattr(b, "text"))


class OllamaGenerator(BaseGenerator):
    """Fully local generation through Ollama (no internet at inference time).

    v3: streams the response (the socket timeout now applies per read, not to
    the whole answer), uses a larger context window so Bangla prompts fit,
    lowers temperature for more consistent formatting/citations, and prints
    timing so slow requests can be diagnosed from the server terminal.
    """

    def __init__(self, model: str = None, host: str = None):
        self.model = model or os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
        self.host = host or os.environ.get("OLLAMA_HOST", "http://localhost:11434")
        self.num_ctx = int(os.environ.get("OLLAMA_NUM_CTX", "6144"))

    def generate(self, system: str, user: str) -> str:
        import urllib.request, json as _json, time
        # Bangla needs far more tokens per word, so it gets a larger output cap.
        is_bn = "Answer in language: bn" in user
        payload = _json.dumps({
            "model": self.model,
            "stream": True,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "keep_alive": "30m",
            "options": {
                "num_ctx": self.num_ctx,
                "num_predict": 1000 if is_bn else 450,
                "temperature": 0.2,
            },
        }).encode("utf-8")
        req = urllib.request.Request(f"{self.host}/api/chat", data=payload,
                                      headers={"Content-Type": "application/json"})
        parts, final = [], {}
        t0 = time.time()
        # timeout applies to each read: it only fires if Ollama goes silent for 15 minutes
        with urllib.request.urlopen(req, timeout=900) as resp:
            for raw in resp:
                raw = raw.strip()
                if not raw:
                    continue
                obj = _json.loads(raw.decode("utf-8"))
                parts.append(obj.get("message", {}).get("content", ""))
                if obj.get("done"):
                    final = obj
                    break

        # Timing breakdown: shows WHERE the wait goes (loading the model,
        # reading the prompt = prefill, or writing the answer = generation).
        def _s(ns):
            return (ns or 0) / 1e9
        n_in, n_out = final.get("prompt_eval_count") or 0, final.get("eval_count") or 0
        t_gen = _s(final.get("eval_duration"))
        print(f"[ollama] lang={'bn' if is_bn else 'en'} "
              f"load={_s(final.get('load_duration')):.0f}s "
              f"prompt_tokens={n_in} prefill={_s(final.get('prompt_eval_duration')):.0f}s "
              f"output_tokens={n_out} generation={t_gen:.0f}s ({n_out / max(t_gen, 0.001):.1f} tok/s) "
              f"stop={final.get('done_reason')} total={time.time() - t0:.0f}s", flush=True)
        return "".join(parts)


class StubGenerator(BaseGenerator):
    """Deterministic template 'generator' for offline testing. Does
    not call any LLM -- proves citation plumbing works without
    pretending to be a real answer-quality generator."""

    def generate(self, system: str, user: str) -> str:
        lines = user.split("\n")
        evidence_lines = [l for l in lines if l.strip().startswith("[E")]
        if not evidence_lines:
            return "No evidence was provided."
        out = []
        for line in evidence_lines[:3]:
            marker = line.split("]")[0] + "]"
            marker = marker.split(" ")[0] if " " in marker else marker
            out.append(f"{line.strip()[:200]} {marker}")
        return " ".join(out)


def get_generator(provider: str = "stub") -> BaseGenerator:
    if provider == "anthropic":
        return AnthropicGenerator()
    if provider == "ollama":
        return OllamaGenerator()
    if provider == "stub":
        return StubGenerator()
    raise ValueError(f"Unknown LLM provider: {provider}")


def answer_query(query: str, evidence_chunks, query_analysis, generator: BaseGenerator,
                  language: str = "en", retrieval_scores: dict | None = None,
                  fused_scores: dict | None = None) -> dict:
    assessment = assess(evidence_chunks, query_analysis, retrieval_scores=retrieval_scores,
                         fused_scores=fused_scores)

    if assessment.should_abstain:
        return {"answer": build_abstention_message(assessment, language), "grounded": False,
                "confidence": assessment.confidence, "citations": [], "citation_validation": None,
                "abstained": True}

    prompt = build_prompt(query, evidence_chunks, language=language)
    raw_answer = generator.generate(prompt["system"], prompt["user"])
    raw_answer = clean_answer(raw_answer)  # drop empty labels / repeated step lists

    citations = build_citations(evidence_chunks)
    validation = validate_citations(raw_answer, citations)

    if not validation["ok"]:
        return {"answer": None, "grounded": False, "confidence": 0.0, "citations": [],
                "citation_validation": validation, "abstained": True,
                "error": f"Rejected: answer cited non-existent evidence markers {validation['fabricated_markers']}"}

    # Deterministic caveat: applied here in code, unconditionally, not
    # left to the LLM's discretion via the system prompt alone -- see
    # app/generation/confidence.py::apply_verification_caveat for why.
    final_answer = apply_verification_caveat(raw_answer, evidence_chunks, language)

    return {"answer": final_answer, "grounded": assessment.grounded, "confidence": assessment.confidence,
            "citations": [c.__dict__ for c in citations], "citation_validation": validation, "abstained": False}