# -*- coding: utf-8 -*-
import pathlib
text = pathlib.Path("fix_cert_answers.py").read_text(encoding="utf-8")
checks = [
    "বোর্ডের প্রক্রিয়া অনুযায়ী",
    "বোর্ডের ্রক্রিয়া",
    "মায়ের জাতীয় পরিচয়পত্র",
    "সংশোধন প্রক্রিয়া ও প্রয়োজনীয়",
]
for c in checks:
    print(f"{text.count(c):3d}  occurrences of: {c}")
print("MOTHER_NAME_BN present:", "MOTHER_NAME_BN = {" in text)
print("MOTHER_NAME_EN present:", "MOTHER_NAME_EN = {" in text)
