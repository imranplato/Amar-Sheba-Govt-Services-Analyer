# -*- coding: utf-8 -*-
import json
import re

data = json.load(open('data/processed/kb_chunks_all.json', encoding='utf-8'))
edu = [c for c in data if 'Education Certificate' in (c.get('service_name_en') or '')]
print('Total education certificate records:', len(edu))

pattern = re.compile(
    r'শিক্ষক|প্রধান শিক্ষক|অধ্যক্ষ|প্রতিষ্ঠান|institution|teacher|principal|head teacher|on behalf',
    re.IGNORECASE,
)
hits = []
for c in edu:
    text = (
        (c.get('_orig_question_bn') or '')
        + (c.get('_orig_question_en') or '')
        + (c.get('content_bn') or '')
        + (c.get('content_en') or '')
    )
    if pattern.search(text):
        hits.append(c)

print('Records mentioning teacher/institution/on-behalf-of:', len(hits))
for c in hits[:10]:
    print(' -', c.get('chunk_id'), '|', c.get('_orig_question_en') or c.get('_orig_question_bn'))
