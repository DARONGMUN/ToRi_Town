#!/usr/bin/env python3
"""v27.34 검수 — v27.30 대비 ① 파트별 노트↔어택 오차(전/후) ② 16조합 칸 분산 ③ 리듬 규칙성."""
import json
import sys
import numpy as np

sys.path.insert(0, '/workspace/work/ToRi_Town/manggakseon_rhythm')
from build_v2730 import load, band, attack_env, T0, U
from analyze_v2731 import onsets, lane_stats

BASE = '/workspace/work/ToRi_Town/manggakseon_rhythm/'
PARTS = ('bass', 'guitar', 'drums', 'mic')
STYLES = ('tile', 'fret', 'mix', 'star')
CELLS = {'tile': 4, 'fret': 6, 'mix': 12, 'star': 5}
STEM = {'bass': 'stem_bass', 'guitar': 'stem_guitar', 'drums': 'stem_drums', 'mic': 'stem_vocals'}
BANDS = {'bass': (35, 300), 'guitar': (200, 3000), 'mic': (180, 1400)}
DRUM_BANDS = {'kick': (None, 140), 'snare': (180, 2400), 'hat': (5200, None)}


def err_stats(ts, ons):
    ts = np.asarray(ts, float)
    j = np.abs(ts[:, None] - ons[None, :]).argmin(axis=1)
    d = 1000 * (ts - ons[j])
    ad = np.abs(d)
    return dict(n=len(ts), med=float(np.median(ad)), mean=float(ad.mean()), p90=float(np.percentile(ad, 90)),
                w20=100 * float((ad <= 20).mean()), w35=100 * float((ad <= 35).mean()),
                signed=float(np.median(d)), max=float(ad.max()))


def distinct_onsets(name, lo, hi, thr=0.15):
    y, sr = load(name)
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
    return np.array([tt[i] for i in out])


def main():
    old = json.load(open(BASE + 'style_charts_v2730.json'))
    new = json.load(open(BASE + 'style_charts_v2731.json'))['charts']
    print('=== ① 파트별 노트 시각 ↔ 실제 스템 어택 (ms) ===')
    rows = []
    for p in ('bass', 'guitar', 'mic'):
        lo, hi = BANDS[p]
        ons = distinct_onsets(STEM[p], lo, hi)
        rows.append((p, '전체', err_stats([n['t'] for n in old[p]['tile']], ons),
                     err_stats([n['t'] for n in new[p]['tile']], ons)))
        if p == 'mic':
            # 노래 구간(26~103초)만 — 인트로·아웃트로는 기타 멜로디 노트
            o = [n['t'] for n in old[p]['tile'] if 25.6 <= n['t'] <= 103.4]
            nw = [n['t'] for n in new[p]['tile'] if 25.6 <= n['t'] <= 103.4]
            rows.append(('mic', '노래 구간', err_stats(o, ons), err_stats(nw, ons)))
            gons = distinct_onsets('stem_guitar', 200, 3000)
            o = [n['t'] for n in old[p]['tile'] if n['t'] < 25.6 or n['t'] > 103.4]
            nw = [n['t'] for n in new[p]['tile'] if n['t'] < 25.6 or n['t'] > 103.4]
            rows.append(('mic', '인트로·아웃트로(기타)', err_stats(o, gons), err_stats(nw, gons)))
    # 드럼은 클래스별로 (킥/스네어/햇)
    for cls, (lo, hi) in DRUM_BANDS.items():
        ons = distinct_onsets('stem_drums', lo, hi)
        o = [n['t'] for n in old['drums']['mix'] if {'kick': 2, 'snare': 1, 'hat': 0}[cls] == n['pad'][1]]
        nw = [n['t'] for n in new['drums']['mix'] if {'kick': 2, 'snare': 1, 'hat': 0}[cls] == n['pad'][1]]
        rows.append(('drums', '%s(%d)' % (cls, len(nw)), err_stats(o, ons), err_stats(nw, ons)))

    print('  %-6s %-20s %-58s %s' % ('파트', '구간', 'v27.30 (전)', 'v27.34 (후)'))
    for p, seg, a, b in rows:
        print('  %-6s %-20s 중앙 %5.1f 평균 %5.1f p90 %5.1f ±20ms %3.0f%% | 중앙 %5.1f 평균 %5.1f p90 %5.1f ±20ms %3.0f%% (부호 %+.1f→%+.1f)'
              % (p, seg, a['med'], a['mean'], a['p90'], a['w20'], b['med'], b['mean'], b['p90'], b['w20'], a['signed'], b['signed']))

    print('\n=== ② 16조합 칸 분산 (전 → 후) ===')
    for p in PARTS:
        for s in STYLES:
            a = lane_stats(old[p][s], s)
            b = lane_stats(new[p][s], s)
            k = CELLS[s]
            print('  %-6s %-4s 빈칸 %d→%d  최대-최소 %2d→%2d  비율 %5.2f→%4.2f  연속같은칸 %4.1f%%→%4.1f%%  같은칸최소 %.3f→%.3fs'
                  % (p, s, a['empty'], b['empty'], a['spread'], b['spread'], a['ratio'], b['ratio'],
                     a['same_pct'], b['same_pct'], a['min_gap'], b['min_gap']))

    print('\n=== ③ 리듬 규칙성 (v27.30 → v27.34) ===')
    grid = np.array([T0 + n * U for n in range(-2, 600)])
    for p in PARTS:
        for lbl, src in (('전', old), ('후', new)):
            ts = np.array([n['t'] for n in src[p]['tile']])
            d = np.abs(ts[:, None] - grid[None, :]).min(axis=1) * 1000
            gaps = np.diff(ts)
            h = np.histogram(ts, bins=np.arange(0, 112, 5))[0]
            print('  %-6s %s |격자오차| 중앙 %4.1f p90 %4.1f 최대 %5.1f | 간격 최소 %.3f 중앙 %.3f 최대 %.3f | 5초 %d~%d'
                  % (p, lbl, np.median(d), np.percentile(d, 90), d.max(), gaps.min(), np.median(gaps), gaps.max(), h.min(), h.max()))

    print('\n=== ④ 노트 수 / 롱노트 ===')
    for p in PARTS:
        print('  %-6s %s' % (p, {s: (len(new[p][s]), sum(1 for n in new[p][s] if n['dur'] > 0.1)) for s in STYLES}))


if __name__ == '__main__':
    main()
