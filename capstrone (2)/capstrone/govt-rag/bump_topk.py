# -*- coding: utf-8 -*-
"""
Raises the final rerank top_k in app/pipeline.py's run() from 5 to 10,
giving direct.py's existing "prefer overview" fallback logic enough
surviving candidates to find the right chunk for broad/generic
certificate-correction queries, without changing the final shown
answer shape (direct.py's MAX_RECORDS=1 still shows exactly one
record).

Backs up the original file once (idempotent), then does an exact
string replacement on the function signature line only.
"""
import pathlib
import shutil

PATH = pathlib.Path("app/pipeline.py")
BACKUP_PATH = pathlib.Path("app/pipeline.pre_topk_bump_backup.py")

OLD = "def run(question: str, ctx: PipelineContext, answer_language: str | None = None,\n        top_k: int = 5, candidate_k: int = 20) -> dict:"
NEW = "def run(question: str, ctx: PipelineContext, answer_language: str | None = None,\n        top_k: int = 10, candidate_k: int = 20) -> dict:"


def main():
    if not PATH.exists():
        print(f"ERROR: {PATH} not found. Run this from the govt-rag project root.")
        return

    text = PATH.read_text(encoding="utf-8")

    if not BACKUP_PATH.exists():
        shutil.copy(PATH, BACKUP_PATH)
        print(f"Backup saved to {BACKUP_PATH}")
    else:
        print(f"Backup already exists at {BACKUP_PATH} (not overwritten) -- reusing it as the true original.")

    if NEW in text:
        print("top_k is already 10. Nothing to change.")
        return

    if OLD not in text:
        print("ERROR: expected signature line not found verbatim -- aborting without changes.")
        print("Please paste the exact current def run(...) signature so I can adjust.")
        return

    text = text.replace(OLD, NEW, 1)
    PATH.write_text(text, encoding="utf-8")
    print("Updated: top_k default changed from 5 to 10 in app/pipeline.py's run().")


if __name__ == "__main__":
    main()
