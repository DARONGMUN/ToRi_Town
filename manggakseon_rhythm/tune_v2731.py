#!/usr/bin/env python3
"""일렉·드럼 싱크 파라미터 탐색 — 스냅 반경/문턱값별 노트↔어택 오차."""
import json
import sys
import numpy as np

sys.path.insert(0, '/workspace/work/ToRi_Town/manggakseon_rhythm')
from build_v2730 import load, band, attack_env
from analyze_v2731 import onsets

BASE = '/workspace/work/ToRi_Town/manggakseon_rhythm/'


def snap(notes, tt, A, thr, span, clamp):
    out = []
    for n in notes:
        x = n['t']
        m = (tt >= x - span) & (tt <= x + span)
        t = x
        if m.any():
            i = int(np.argmax(np.where(m, A, -1.0)))
            if A[i] >= thr:
                j = i
                while j > 0 and A[j] > 0.45 * A[i] and tt[i] - tt[j] < 0.016:
                    j -= 1
                t = float(min(max(float(tt[j]), x - clamp), x + clamp))
        out.append(t)
    return np.array(out)


def err(ts, ons):
    ts = np.asarray(ts, float)
    j = np.abs(ts[:, None] - ons[None, :]).argmin(axis=1)
    d = 1000 * (ts - ons[j])
    ad = np.abs(d)
    return '중앙 %5.1f 평균 %5.1f p90 %5.1f  ±20ms %3.0f%%  ±35ms %3.0f%%  부호 %+5.1f' % (
        np.median(ad), ad.mean(), np.percentile(ad, 90), 100 * (ad <= 20).mean(), 100 * (ad <= 35).mean(), np.median(d))


def main():
    base = json.load(open(BASE + 'style_charts_v2730.json'))
    for part, name, lo, hi, thr_on in (('guitar', 'stem_guitar', 200, 3000, 0.15),
                                       ('bass', 'stem_bass', 35, 300, 0.15),
                                       ('mic', 'stem_vocals', 180, 1400, 0.15)):
        y, sr = load(name)
        tt, A, e = attack_env(band(y, lo, hi))
        ons, _, _ = onsets(part, thr_on)
        notes = base[part]['tile']
        print('%-6s 격자 그대로 : %s' % (part, err([n['t'] for n in notes], ons)))
        for span, clamp, thr in ((0.045, 0.035, 0.20), (0.055, 0.045, 0.14), (0.07, 0.055, 0.10), (0.07, 0.055, 0.14)):
            ts = snap(notes, tt, A, thr, span, clamp)
            print('   span %.3f clamp %.3f thr %.2f : %s' % (span, clamp, thr, err(ts, ons)))


if __name__ == '__main__':
    main()
