#!/usr/bin/env python3
"""charts.json + page_template.html → work/ToRi_Town/manggakseon_test.html"""
import json

BASE = '/workspace/work/manggakseon_rhythm/'
OUT = '/workspace/work/ToRi_Town/manggakseon_test.html'

data = json.load(open(BASE + 'charts.json'))
charts, meta = data['charts'], data['meta']

# 페이지에 넣을 메타는 요약만 (곡 구간·구절·노트 수)
brief = {
    'source': 'demucs htdemucs 4스템 (일렉/보컬/드럼/베이스) 실제 파형 분석',
    'song': '인마이포켓 - 망각선 (The Line of Oblivion)',
    'range': '0:00.000 - 1:51.000 (111.0초)',
    'bpm': 105.3,
    'counts': {k: len(charts[k]) for k in ('bass', 'guitar', 'drums', 'mic')},
    'long': {k: sum(1 for n in charts[k] if (n.get('dur') or 0) > 0.1) for k in ('bass', 'guitar', 'drums', 'mic')},
    'vocalPhrases': meta['phrases'],
    'instrumentalGaps': meta['gaps'],
    'guitarFill': meta['mic'].get('guitarFill'),
}

html = open(BASE + 'page_template.html', encoding='utf-8').read()
html = html.replace('/*__CHARTS__*/', json.dumps(charts, separators=(',', ':'), ensure_ascii=False))
html = html.replace('/*__META__*/', json.dumps(brief, separators=(',', ':'), ensure_ascii=False))
open(OUT, 'w', encoding='utf-8').write(html)
print('wrote', OUT, len(html), 'bytes')
print('counts', brief['counts'], 'long', brief['long'], 'guitarFill', brief['guitarFill'])
