# -*- coding: utf-8 -*-
import json

TARGETS = {
    "qa_875621a2de42", "qa_74570f2b4b9f", "qa_475878b91691", "qa_2ebc906bbc0b",
    "qa_2852091c3b60", "qa_649ba6052f76", "qa_ab52dd451056", "qa_83d29a252122",
    "qa_e38779aabd8a", "qa_8f6f81447552", "qa_28443c544048", "qa_aab1cfece5f9",
    "qa_7957c850d4f9",
}

with open("long_chunks_for_summary.json", "r", encoding="utf-8") as f:
    data = json.load(f)

filtered = [c for c in data if c["chunk_id"] in TARGETS]
with open("qa_chunks_for_summary.json", "w", encoding="utf-8") as f:
    json.dump(filtered, f, ensure_ascii=False, indent=2)

print(f"Filtered to {len(filtered)} qa_* chunks -> qa_chunks_for_summary.json")
