# -*- coding: utf-8 -*-
import pathlib
import sys

PATH = pathlib.Path("app/retrieval/query_understanding.py")

OLD_BLOCK = '''def expand_query_for_retrieval(query: str, qa: "QueryAnalysis") -> str:
    """Only used to build the text passed to BM25/embedding retrieval.
    The original `query` (unexpanded) is still what's shown to the
    user, sent to the LLM, and used for intent/service detection."""
    if qa.language != "banglish":
        return query
    tokens = re.findall(r"[a-zA-Z]+", query.lower())
    extra = [BANGLISH_DOMAIN_MAP[t] for t in tokens if t in BANGLISH_DOMAIN_MAP]
    return query if not extra else query + " " + " ".join(extra)'''

NEW_BLOCK = '''def expand_query_for_retrieval(query: str, qa: "QueryAnalysis") -> str:
    """Only used to build the text passed to BM25/embedding retrieval.
    The original `query` (unexpanded) is still what's shown to the
    user, sent to the LLM, and used for intent/service detection."""
    extra = []

    if qa.language == "banglish":
        tokens = re.findall(r"[a-zA-Z]+", query.lower())
        extra.extend(
            BANGLISH_DOMAIN_MAP[t]
            for t in tokens
            if t in BANGLISH_DOMAIN_MAP
        )

    # সনদ (native Bangla) and সার্টিফিকেট (English loanword) both mean
    # "certificate", but share no lexical overlap, so a query using one
    # word gets zero BM25 credit against a record that only uses the
    # other -- confirmed bug: an SSC date-of-birth question using
    # সার্টিফিকেট never retrieved the one correct SSC-only DOB record,
    # because that record only ever says সনদ, losing to unrelated
    # cross-level records that happened to say সার্টিফিকেট instead.
    # Adding the other spelling makes records using either word
    # reachable regardless of which one the query happens to use.
    if "সার্টিফিকেট" in query and "সনদ" not in query:
        extra.append("সনদ")
    elif "সনদ" in query and "সার্টিফিকেট" not in query:
        extra.append("সার্টিফিকেট")

    return query if not extra else query + " " + " ".join(extra)'''


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag "
              f"project root (the folder containing 'app/').")
        sys.exit(1)

    text = PATH.read_text(encoding="utf-8")

    if "সনদ (native Bangla) and সার্টিফিকেট" in text:
        print("Already applied: the certificate-synonym fix is already "
              "present in app/retrieval/query_understanding.py. No "
              "changes made.")
        sys.exit(0)

    count = text.count(OLD_BLOCK)
    if count != 1:
        print(f"ERROR: expected the exact expand_query_for_retrieval "
              f"block once, found it {count} time(s).")
        print("Nothing was changed. Paste this output back so the fix "
              "can be adjusted to match your actual file.")
        sys.exit(1)

    updated = text.replace(OLD_BLOCK, NEW_BLOCK, 1)
    PATH.write_text(updated, encoding="utf-8")

    print("Success: applied the certificate/সনদ synonym-expansion fix "
          f"to {PATH}.")


if __name__ == "__main__":
    main()
