#!/usr/bin/env python3
"""style_charts_v2731.json → work/ToRi_Town/index.html 의 MANGGAK_META · MANGGAK_STYLE_CHARTS 두 줄을 바꾼다."""
import json
import re

BASE = '/workspace/work/ToRi_Town/manggakseon_rhythm/'
PAGE = '/workspace/work/ToRi_Town/index.html'

d = json.load(open(BASE + 'style_charts_v2731.json'))
charts, meta = d['charts'], d['meta']
META = {
    'song': '인마이포켓 - 망각선 (The Line of Oblivion)',
    'range': '0:00.000 - 1:51.000 (111.0초)',
    'bpm': 105.33,
    'counts': {p: len(charts[p]['tile']) for p in ('bass', 'guitar', 'drums', 'mic')},
    'long': {p: sum(1 for n in charts[p]['tile'] if n.get('dur', 0) > 0.1) for p in ('bass', 'guitar', 'drums', 'mic')},
    'first': {p: round(min(n['t'] for n in charts[p]['tile']), 3) for p in ('bass', 'guitar', 'drums', 'mic')},
    'last': {p: round(max(n['t'] for n in charts[p]['tile']), 3) for p in ('bass', 'guitar', 'drums', 'mic')},
    'note': 'v27.34 — 4파트 노트를 실제 스템 어택에 붙이고(중앙 5~6ms), 16조합 모두 칸을 고르게(60·40·48·20) 나눔',
}

meta_js = json.dumps(META, ensure_ascii=False, separators=(',', ':'))
charts_js = json.dumps(charts, ensure_ascii=False, separators=(',', ':'))

src = open(PAGE, encoding='utf-8').read()
lines = src.split('\n')
hit = 0
for i, ln in enumerate(lines):
    if ln.startswith('const MANGGAK_META = '):
        lines[i] = 'const MANGGAK_META = ' + meta_js + ';'
        hit += 1
    elif ln.startswith('const MANGGAK_STYLE_CHARTS = '):
        lines[i] = 'const MANGGAK_STYLE_CHARTS = ' + charts_js + ';'
        hit += 1
if hit != 2:
    raise SystemExit('교체 실패: %d줄' % hit)
open(PAGE, 'w', encoding='utf-8').write('\n'.join(lines))
print('교체 완료 — META %d자, CHARTS %d자' % (len(meta_js), len(charts_js)))
