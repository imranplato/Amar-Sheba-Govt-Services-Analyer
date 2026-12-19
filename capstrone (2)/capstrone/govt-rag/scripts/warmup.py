# -*- coding: utf-8 -*-
"""Loads the Ollama model into RAM with the SAME settings the app uses, so the
first real question does not have to reload it. Run from the govt-rag folder:
    python3 scripts/warmup.py
"""
import json, os, sys, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import settings  # noqa: F401  (importing this loads .env)

host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
model = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
ctx = int(os.environ.get("OLLAMA_NUM_CTX", "6144"))

payload = json.dumps({
    "model": model, "prompt": "hi", "stream": False, "keep_alive": "30m",
    "options": {"num_ctx": ctx, "num_predict": 1},
}).encode()
req = urllib.request.Request(f"{host}/api/generate", data=payload,
                             headers={"Content-Type": "application/json"})
print(f"Loading {model} (context {ctx}) ... this can take a minute or two.")
urllib.request.urlopen(req, timeout=900).read()
print(f"Warm: {model} with context {ctx}")