# -*- coding: utf-8 -*-
import pathlib
text = pathlib.Path("fix_cert_answers.py").read_text(encoding="utf-8")
checks = ["পদক্ষেপ", "প্রয়োজনীয় কাগজপত্র সম্পর্কে", "পদ্ষেপ", "ও ্রয়োজনীয়"]
for c in checks:
    print(f"{text.count(c):3d}  occurrences of: {c}")
