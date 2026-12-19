# -*- coding: utf-8 -*-
import io

PATH = "app/generation/direct.py"

with io.open(PATH, "r", encoding="utf-8") as f:
    text = f.read()

OLD = '''        "সংশোধনের ফি কত তা জানতে চাই",
    ],
    "en": [
        "Your own name is misspelled or wrong",
        "Your father's name is incorrect",
        "Your mother's name is incorrect",
        "Your date of birth is incorrect",
        "Your roll number, registration number, or exam year is incorrect",
        "I want the complete correction process",
        "I want to know the documents needed for correction",
        "I want to know the fee for correction",
    ],'''

NEW = '''        "সংশোধনের ফি কত তা জানতে চাই",
        "সার্টিফিকেট উত্তোলনের ফি কত এবং কীভাবে সংগ্রহ করব তা জানতে চাই",
    ],
    "en": [
        "Your own name is misspelled or wrong",
        "Your father's name is incorrect",
        "Your mother's name is incorrect",
        "Your date of birth is incorrect",
        "Your roll number, registration number, or exam year is incorrect",
        "I want the complete correction process",
        "I want to know the documents needed for correction",
        "I want to know the fee for correction",
        "I want to know the certificate collection fee and how to collect it",
    ],'''

if OLD not in text:
    print("ERROR: old block not found exactly -- no changes made.")
else:
    text = text.replace(OLD, NEW, 1)
    with io.open(PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print("Patched successfully.")
