# -*- coding: utf-8 -*-
import json
import re

data = json.load(open('data/processed/kb_chunks_all.json', encoding='utf-8'))
edu = [c for c in data if 'Education Certificate' in (c.get('service_name_en') or '')]

# Tighter: must combine an "on behalf of / representative applies" phrase
# with "student", not just mention "institution" anywhere.
pattern = re.compile(
    r'(শিক্ষকের পক্ষ|শিক্ষক.*আবেদন|প্রতিষ্ঠান.*পক্ষ|পক্ষে আবেদন|'
    r'প্রতিনিধি.*আবেদন|on behalf of|institution.*apply|teacher.*apply|'
    r'principal.*apply|representative.*apply)',
    re.IGNORECASE,
)
hits = []
for c in edu:
    text = (
        (c.get('_orig_question_bn') or '')
        + ' ' + (c.get('_orig_question_en') or '')
        + ' ' + (c.get('content_bn') or '')
        + ' ' + (c.get('content_en') or '')
    )
    if pattern.search(text):
        hits.append(c)

print('Tight matches (teacher/institution APPLYING on behalf of student):', len(hits))
for c in hits:
    print(' -', c.get('chunk_id'), '|', c.get('_orig_question_en') or c.get('_orig_question_bn'))
