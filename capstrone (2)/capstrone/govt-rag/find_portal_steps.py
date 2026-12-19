# -*- coding: utf-8 -*-
import json
import re

data = json.load(open('rag_datasets/education_certificate_rag.json', encoding='utf-8'))
print('Total records in education_certificate_rag.json:', len(data))

pattern = re.compile(r'পোর্টাল|portal|online application|অনলাইনে আবেদন|ধাপ|step', re.IGNORECASE)

hits = []
for c in data:
    text = (
        (c.get('_orig_question_bn') or '')
        + ' ' + (c.get('_orig_question_en') or '')
        + ' ' + (c.get('content_bn') or '')
        + ' ' + (c.get('content_en') or '')
    )
    if pattern.search(text) and 'name' in (c.get('subtopic') or c.get('_orig_question_en') or '').lower() or 'নাম' in text:
        if pattern.search(text):
            hits.append(c)

print('Candidate portal/step-by-step name-correction records:', len(hits))
for c in hits[:20]:
    print('-' * 70)
    print('chunk_id:', c.get('chunk_id'))
    print('subtopic:', c.get('subtopic'))
    print('question (en):', c.get('_orig_question_en'))
    print('question (bn):', c.get('_orig_question_bn'))
    print('answer (en):', (c.get('content_en') or '')[:500])
    print('answer (bn):', (c.get('content_bn') or '')[:500])
