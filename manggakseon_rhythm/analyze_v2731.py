#!/usr/bin/env python3
"""v27.31 진단 — (1) 16조합 레인/패드 분산 통계, (2) 4파트 노트 시각 ↔ 실제 스템 어택 오차.

쓰는 법: python3 analyze_v2731.py [charts.json]
"""
import json
import sys
import numpy as np

sys.path.insert(0, '/workspace/work/ToRi_Town/manggakseon_rhythm')
from build_v2730 import load, band, attack_env, T0, U

PARTS = ('bass', 'guitar', 'drums', 'mic')
STYLES = ('tile', 'fret', 'mix', 'star')
LANES = {'tile': 4, 'fret': 6, 'mix': 12, 'star': 5}
BANDS = {'bass': (35, 300), 'guitar': (200, 3000), 'drums': (None, 140), 'mic': (180, 1400)}
STEM = {'bass': 'stem_bass', 'guitar': 'stem_guitar', 'drums': 'stem_drums', 'mic': 'stem_vocals'}


def cell_of(style, n):
    pd = n.get('pad')
    if style == 'mix' and pd is not None:
        c, r = (pd['c'], pd['r']) if isinstance(pd, dict) else (pd[0], pd[1])
        return int(r) * 4 + int(c)
    return int(n['lane'])


def lanes_of(style):
    return 12 if style == 'mix' else LANES[style]


def lane_stats(notes, style):
    k = lanes_of(style)
    cells = [cell_of(style, n) for n in notes]
    hist = [cells.count(c) for c in range(k)]
    same = sum(1 for i in range(1, len(cells)) if cells[i] == cells[i - 1])
    # 같은 칸 최소 간격
    last, min_gap = {}, 9e9
    for n, c in zip(notes, cells):
        if c in last:
            min_gap = min(min_gap, n['t'] - last[c])
        last[c] = n['t']
    return dict(hist=hist, n=len(cells), same_pct=100.0 * same / max(1, len(cells) - 1),
                min_gap=min_gap, empty=sum(1 for h in hist if h == 0),
                spread=(max(hist) - min(hist)), ratio=max(hist) / max(1, min(hist)))


def onsets(part, thr=0.15):
    lo, hi = BANDS[part]
    y, sr = load(STEM[part])
    tt, A, e = attack_env(band(y, lo, hi))
    idx = []
    for i in range(1, len(A) - 1):
        if A[i] >= A[i - 1] and A[i] > A[i + 1] and A[i] > thr:
            idx.append(i)
    out = []
    for i in idx:
        if out and tt[i] - tt[out[-1]] < 0.06:
            if A[i] > A[out[-1]]:
                out[-1] = i
            continue
        out.append(i)
    return np.array([tt[i] for i in out]), tt, A


def onset_err(notes, ons, tt, A):
    ts = np.array([n['t'] for n in notes])
    j = np.abs(ts[:, None] - ons[None, :]).argmin(axis=1)
    signed = 1000.0 * (ts - ons[j])
    ad = np.abs(signed)
    # 상관 지연 (엔벨로프와 가장 잘 맞는 이동량)
    lags = np.arange(-0.08, 0.0805, 0.002)
    s = np.array([float(np.mean(np.interp(ts + L, tt, A))) for L in lags])
    k = int(np.argmax(s))
    return dict(med_abs=float(np.median(ad)), mean_abs=float(ad.mean()), p90=float(np.percentile(ad, 90)),
                max=float(ad.max()), med_signed=float(np.median(signed)), within20=100.0 * float((ad <= 20).mean()),
                within35=100.0 * float((ad <= 35).mean()), lag_ms=1000.0 * float(lags[k]))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else '/workspace/work/ToRi_Town/manggakseon_rhythm/style_charts_v2730.json'
    d = json.load(open(path))
    if 'charts' in d:
        d = d['charts']
    print('== 16조합 레인/패드 분산 ==')
    for p in PARTS:
        for s in STYLES:
            st = lane_stats(d[p][s], s)
            print('  %-6s %-4s n=%d hist=%s  빈칸 %d  최대-최소 %d  비율 %.2f  연속같은칸 %.1f%%  같은칸최소간격 %.3fs'
                  % (p, s, st['n'], st['hist'], st['empty'], st['spread'], st['ratio'], st['same_pct'], st['min_gap']))
    print('\n== 4파트 노트 시각 ↔ 스템 어택 (star 기준, ms) ==')
    for p in PARTS:
        ons, tt, A = onsets(p)
        for s in ('tile', 'star'):
            ee = onset_err(d[p][s], ons, tt, A)
            print('  %-6s %-4s |오차| 중앙 %5.1f 평균 %5.1f p90 %5.1f 최대 %6.1f | 부호중앙 %+5.1f | ±20ms %.0f%% ±35ms %.0f%% | 상관지연 %+.0fms'
                  % (p, s, ee['med_abs'], ee['mean_abs'], ee['p90'], ee['max'], ee['med_signed'],
                     ee['within20'], ee['within35'], ee['lag_ms']))


if __name__ == '__main__':
    main()
