# -*- coding: utf-8 -*-
import json

data = json.load(open('data/processed/kb_chunks_all.json', encoding='utf-8'))
by_id = {c.get('chunk_id'): c for c in data}

IDS = ['qa_74570f2b4b9f', 'qa_aab1cfece5f9', 'qa_35f553bb170c']

for cid in IDS:
    c = by_id.get(cid)
    if c is None:
        print(f'[{cid}] NOT FOUND')
        continue
    print('=' * 70)
    print('chunk_id:', cid)
    print('subtopic:', c.get('subtopic'))
    print('-- question (en) --')
    print(c.get('_orig_question_en'))
    print('-- question (bn) --')
    print(c.get('_orig_question_bn'))
    print('-- FULL answer (en) --')
    print(c.get('content_en'))
    print('-- FULL answer (bn) --')
    print(c.get('content_bn'))
    print()
