# -*- coding: utf-8 -*-
import pathlib
text = pathlib.Path("fix_cert_answers.py").read_text(encoding="utf-8")
checks = [
    "সংশ্লিষ্ট শিক্ষা বোর্ডে প্রস্তুত করে",
    "সংশ্লিষ্ট শি্ষা বোর্ডে",
    "সংগ্রহ সম্পর্কে বোর্ডের নির্দেশনা",
    "সংগ্রহ সম্প্কে বোর্ডের",
    "রেজিস্ট্রেশন কার্ড, পরীক্ষার অ্যাডমিট কার্ড",
    "রেজি্ট্রেশন কার্ড",
    "কাগজপত্র সং্রহ সম্পর্কে",
]
for c in checks:
    print(f"{text.count(c):3d}  occurrences of: {c}")
print("ROLL_BN present:", "ROLL_BN = {" in text)
print("ROLL_EN present:", "ROLL_EN = {" in text)
