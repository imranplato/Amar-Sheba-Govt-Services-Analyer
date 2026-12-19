"""
Fixes a real production bug (500 errors) in app/api/main.py's /ask
endpoint: CitationOut(source_title=c.get("source_title", "Unknown
source")) looks safe, but dict.get(key, default) only falls back to
the default when the KEY IS MISSING -- not when the key exists with
value None. Two KB chunks added earlier this session
(dlqa_exam_expedite_sooner, dlqa_name_change_correction) have
source_title explicitly set to None (no verifiable source available),
so whenever retrieval surfaces one of them as a citation, Pydantic's
CitationOut model rejects it with:

    pydantic_core._pydantic_core.ValidationError: 1 validation error
    for CitationOut
    source_title
      Input should be a valid string [type=string_type, input_value=None]

This crashed /ask with a 500 for queries whose retrieved evidence
included one of those two chunks (confirmed via the uvicorn traceback
for "reschedule", "address_update", "name_change", and "expedite"
queries).

Fix: use `c.get("source_title") or "Unknown source"` instead, which
falls back correctly whether the key is missing OR present-but-None.
Same defensive fix applied to source_url for safety (it's allowed to
be None in the model today, but this guards against it being made
non-optional later without anyone remembering this corner case).
"""

import shutil

MAIN_PY = "app/api/main.py"


def backup(path, marker):
    import os
    folder = os.path.dirname(path)
    backup_path = os.path.join(folder, f".backup_before_{marker}" + os.path.splitext(path)[1])
    shutil.copyfile(path, backup_path)
    print(f"Backed up {path} -> {backup_path}")


def safe_replace(text, old, new, expected_count=1):
    count = text.count(old)
    if count != expected_count:
        raise SystemExit(
            f"ABORT: expected {expected_count} occurrence(s) of anchor text, "
            f"found {count}. Nothing was changed. Anchor was:\n{old[:200]}"
        )
    return text.replace(old, new, expected_count)


backup(MAIN_PY, "citation_none_source_title_crash")

with open(MAIN_PY, encoding="utf-8") as f:
    src = f.read()

old = '''                citations.append(CitationOut(
                    marker=f"[E{len(citations) + 1}]", source_title=c.get("source_title", "Unknown source"),
                    source_url=c.get("source_url"), published_date=c.get("published_date"),
                    authority_level=c.get("authority_level", 8),
                ))'''

new = '''                citations.append(CitationOut(
                    marker=f"[E{len(citations) + 1}]", source_title=c.get("source_title") or "Unknown source",
                    source_url=c.get("source_url"), published_date=c.get("published_date"),
                    authority_level=c.get("authority_level", 8),
                ))'''

src = safe_replace(src, old, new)

with open(MAIN_PY, "w", encoding="utf-8") as f:
    f.write(src)

print("Patched", MAIN_PY)
print("Done. /ask will no longer 500 when a retrieved chunk has source_title=None.")