# -*- coding: utf-8 -*-
"""Citation formatting + validation. Enforces that every citation in a
generated answer corresponds to a chunk actually retrieved -- catches
an LLM hallucinating a plausible-looking but nonexistent citation."""
import re
from dataclasses import dataclass


@dataclass
class Citation:
    marker: str
    chunk_id: str
    source_title: str
    source_url: str | None
    published_date: str | None
    authority_level: int


def build_citations(evidence_chunks) -> list[Citation]:
    return [
        Citation(marker=f"[E{i+1}]", chunk_id=chunk["chunk_id"],
                 source_title=chunk.get("source_title", "Unknown source"),
                 source_url=chunk.get("source_url"), published_date=chunk.get("published_date"),
                 authority_level=chunk.get("authority_level", 8))
        for i, (chunk, _decision) in enumerate(evidence_chunks)
    ]


def extract_cited_markers(answer_text: str) -> set[str]:
    return set(re.findall(r"\[E\d+\]", answer_text))


def validate_citations(answer_text: str, citations: list[Citation]) -> dict:
    cited = extract_cited_markers(answer_text)
    valid_markers = {c.marker for c in citations}
    fabricated = cited - valid_markers
    unused = valid_markers - cited
    has_any = len(cited) > 0
    return {
        # v2 fix: an answer with ZERO citations used to pass validation
        # (only fabricated markers failed it), so an answer that quietly
        # dropped all its [E#] markers would still reach the user
        # un-flagged. A substantive answer must cite at least one piece
        # of evidence it was actually given.
        "ok": len(fabricated) == 0 and has_any,
        "cited_markers": sorted(cited),
        "fabricated_markers": sorted(fabricated),
        "unused_evidence": sorted(unused),
        "has_any_citation": has_any,
    }
