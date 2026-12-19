# -*- coding: utf-8 -*-
"""BM25 keyword index. rank_bm25 unavailable (PyPI blocked in this
sandbox) -- this is a from-scratch, standard BM25Okapi implementation
(numpy only), the real algorithm actually run in the demo/eval below.
Swapping to rank_bm25/Elasticsearch BM25 in production is a drop-in
change behind the same interface."""
import re
import math
import numpy as np
from collections import Counter

BN_DIGIT_MAP = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
TOKEN_RE = re.compile(r"[\w\u0980-\u09FF]+", re.UNICODE)

# Minimal function-word stoplists. Without these, short natural-language
# queries ("How do I get a...") score nonzero BM25 relevance against
# almost every document purely on shared function words -- this was
# discovered live during pipeline testing (an out-of-scope "visa to
# Germany" query wasn't abstaining because of exactly this).
EN_STOPWORDS = {
    "a", "an", "the", "i", "you", "he", "she", "it", "we", "they",
    "is", "am", "are", "was", "were", "be", "been", "being",
    "do", "does", "did", "will", "would", "shall", "should", "can", "could", "may", "might", "must",
    "to", "of", "in", "on", "at", "for", "with", "about", "as", "by", "from",
    "how", "what", "when", "where", "who", "why", "which",
    "get", "got", "and", "or", "but", "if", "my", "your", "this", "that",
}
BN_STOPWORDS = {
    "এবং", "বা", "এই", "সে", "তার", "আমি", "আমার", "তুমি", "আপনি", "হয়", "হবে", "করে",
    "করতে", "একটি", "একজন", "থেকে", "জন্য", "সাথে", "কি", "কী",
}
STOPWORDS = EN_STOPWORDS | BN_STOPWORDS


def normalize_bn_digits(text: str) -> str:
    return text.translate(BN_DIGIT_MAP)


def tokenize(text: str, remove_stopwords: bool = True) -> list[str]:
    if not text:
        return []
    text = normalize_bn_digits(text.lower())
    tokens = TOKEN_RE.findall(text)
    if remove_stopwords:
        tokens = [t for t in tokens if t not in STOPWORDS]
    return tokens


class BM25Index:
    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.doc_ids: list[str] = []
        self.doc_freqs: list[Counter] = []
        self.doc_lens: list[int] = []
        self.avgdl: float = 0.0
        self.idf: dict[str, float] = {}
        self.N = 0

    def fit(self, doc_ids: list[str], texts: list[str]):
        self.doc_ids = doc_ids
        self.N = len(texts)
        df = Counter()
        for text in texts:
            tokens = tokenize(text)
            self.doc_lens.append(len(tokens))
            tf = Counter(tokens)
            self.doc_freqs.append(tf)
            for term in tf:
                df[term] += 1
        self.avgdl = sum(self.doc_lens) / max(1, self.N)
        for term, freq in df.items():
            self.idf[term] = math.log(1 + (self.N - freq + 0.5) / (freq + 0.5))
        return self

    def score(self, query: str, top_k: int = 10) -> list[tuple[str, float]]:
        q_tokens = tokenize(query)
        scores = np.zeros(self.N)
        for term in q_tokens:
            if term not in self.idf:
                continue
            idf = self.idf[term]
            for i, tf in enumerate(self.doc_freqs):
                f = tf.get(term, 0)
                if f == 0:
                    continue
                dl = self.doc_lens[i]
                denom = f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                scores[i] += idf * (f * (self.k1 + 1)) / denom
        order = np.argsort(-scores)[:top_k]
        return [(self.doc_ids[i], float(scores[i])) for i in order if scores[i] > 0]
