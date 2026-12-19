# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, ".")
from app.pipeline import build_context

ctx = build_context(use_settings=True)
reranker = ctx.reranker

# Inspect the underlying CrossEncoder's config
model = reranker.model
print("max_length configured:", getattr(model, "max_length", "NOT SET (uses model default)"))
print("tokenizer model_max_length:", model.tokenizer.model_max_length)

TARGET = "qa_74570f2b4b9f"
chunk = ctx.chunk_lookup[TARGET]
text = chunk.get("content_en") or chunk.get("content_bn") or ""
tokens = model.tokenizer.encode(text)
print(f"\nTarget content_en: {len(text)} chars, {len(tokens)} tokens")
print("\n--- FULL target content_en ---")
print(text)
