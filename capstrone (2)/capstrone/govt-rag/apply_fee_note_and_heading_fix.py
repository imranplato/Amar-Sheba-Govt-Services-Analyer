# -*- coding: utf-8 -*-
import io
import shutil

DIRECT_PATH = "app/generation/direct.py"
KB_PATH = "data/processed/kb_chunks_all.json"


def load(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return f.read()


def save(path, text):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def apply_edit(text, old, new, label, expected_count=1):
    count = text.count(old)
    if count != expected_count:
        raise SystemExit(
            "FAILED edit '%s': expected %d match(es), found %d. "
            "Stopping here so nothing is half-patched -- no file was "
            "written by this run." % (label, expected_count, count)
        )
    return text.replace(old, new, 1)


def main():
    shutil.copyfile(DIRECT_PATH, DIRECT_PATH + ".backup_before_fee_note_fix.py")
    shutil.copyfile(KB_PATH, KB_PATH + ".backup_before_heading_fix.json")

    # =================================================================
    # Fix 1: app/generation/direct.py -- suppress the misleading
    # "looks like about {topic}, but nothing found" note for
    # compound-intent queries (it was firing even when a different
    # matched intent's chunk already covered related ground).
    # =================================================================
    direct = load(DIRECT_PATH)

    direct = apply_edit(
        direct,
        '    intent = query_analysis.intent\n'
        '\n'
        '    if (\n'
        '        intent in topic_names\n'
        '        and not any(\n'
        '            c.get("topic")\n'
        '            in _INTENT_TOPICS[intent]\n'
        '            for c, *_ in chosen\n'
        '        )\n'
        '    ):',
        '    intent = query_analysis.intent\n'
        '\n'
        '    # v9 fix: for compound-intent queries (see compound_intents /\n'
        '    # Step 4 above), the single top-level `intent` may have no\n'
        '    # matching topic among the chosen records even though a\n'
        '    # *different* matched intent'"'"'s record already covers related\n'
        '    # ground (e.g. a "collection" record that also describes paying\n'
        '    # a fee). Showing "looks like about {topic}, but nothing found"\n'
        '    # right under an answer that already touches on it is actively\n'
        '    # misleading, so skip this note whenever the query was treated\n'
        '    # as compound.\n'
        '    if (\n'
        '        not _compound_intents\n'
        '        and intent in topic_names\n'
        '        and not any(\n'
        '            c.get("topic")\n'
        '            in _INTENT_TOPICS[intent]\n'
        '            for c, *_ in chosen\n'
        '        )\n'
        '    ):',
        "L: suppress fee-note for compound queries",
    )

    save(DIRECT_PATH, direct)
    print("Patched", DIRECT_PATH, "-- 1 edit applied.")

    # =================================================================
    # Fix 2: data/processed/kb_chunks_all.json -- 3 chunks (father_name,
    # mother_name, date_of_birth correction-process answers) were all
    # mislabeled with the same wrong original question ("How do I
    # collect the corrected certificate?"), which is actually about a
    # totally different topic (collection, not correction). Relabel
    # each with a question that matches its real content.
    # =================================================================
    kb = load(KB_PATH)

    old_pair = (
        '    "_orig_question_bn": "সংশোধিত সনদ কীভাবে সংগ্রহ করব?",\n'
        '    "_orig_question_en": "How do I collect the corrected certificate?",'
    )

    # Occurrence 1 (father_name, line ~51172) -- first match in file order.
    kb = apply_edit(
        kb,
        old_pair,
        '    "_orig_question_bn": "বাবার নাম ভুল থাকলে কীভাবে সংশোধন করব?",\n'
        '    "_orig_question_en": "How do I correct an incorrect father\'s name on my certificate?",',
        "M: fix father_name heading (occurrence 1)",
        expected_count=3,
    )

    # Occurrence 2 (mother_name, line ~52498) -- now the first remaining match.
    kb = apply_edit(
        kb,
        old_pair,
        '    "_orig_question_bn": "মায়ের নাম ভুল থাকলে কীভাবে সংশোধন করব?",\n'
        '    "_orig_question_en": "How do I correct an incorrect mother\'s name on my certificate?",',
        "N: fix mother_name heading (occurrence 2)",
        expected_count=2,
    )

    # Occurrence 3 (date_of_birth, line ~54058) -- the last remaining match.
    kb = apply_edit(
        kb,
        old_pair,
        '    "_orig_question_bn": "জন্ম তারিখ ভুল থাকলে কীভাবে সংশোধন করব?",\n'
        '    "_orig_question_en": "How do I correct an incorrect date of birth on my certificate?",',
        "O: fix date_of_birth heading (occurrence 3)",
        expected_count=1,
    )

    save(KB_PATH, kb)
    print("Patched", KB_PATH, "-- 3 mislabeled headings fixed.")

    print("\nAll edits applied successfully. Backups saved as:")
    print(" ", DIRECT_PATH + ".backup_before_fee_note_fix.py")
    print(" ", KB_PATH + ".backup_before_heading_fix.json")


if __name__ == "__main__":
    main()