#!/usr/bin/env python3
"""망각선 v27.34 — ① 실제 어택에 더 붙인 싱크, ② 16조합(4파트×4방식) 칸 고른 분산.

■ 고치는 두 가지
 (a) 싱크: v27.30은 노트 시각을 '격자점'에 그대로 두었다(finish()가 g_t를 저장).
     그래서 노트가 그 악기의 실제 어택에서 베이스 19ms · 일렉 26ms · 보컬 33ms(중앙값)
     떨어져 있었다.  이제 격자점 ±35ms 안에서 그 파트의 실제 어택 시작점을 찾아
     노트를 그 자리에 붙이고, 파트별로 남는 계통 오차(중앙값)는 한 번에 0으로 맞춘다.
 (b) 분산: 음높이 4칸(tile)·6칸(fret)·5칸(star)으로 자를 때 파트의 음역이 좁으면
     가운데 칸이 비거나 한 칸에 77개가 몰렸다(bass fret 0·77·76·0).  이제 각 칸에
     같은 수가 들어가도록 음높이 '순위'를 칸 수로 등분하고, 같은 칸이 0.19초 안에
     다시 나오면 옆 칸으로 옮긴다(좌우 흐름 유지).  터치믹스 12패드는 줄(킥/스네어/햇,
     음높이 3등분) 안에서 열을 정확히 등분한다.

쓰는 법: python3 build_v2731.py
"""
import json
import numpy as np

import sys
sys.path.insert(0, '/workspace/work/ToRi_Town/manggakseon_rhythm')
from build_v2730 import (load, band, attack_env, pitch_at, T0, U, TBeat, END, NGRID)

BASE = '/workspace/work/ToRi_Town/manggakseon_rhythm/'
PARTS = ('bass', 'guitar', 'drums', 'mic')
STYLES = ('tile', 'fret', 'mix', 'star')
BANDS = {'bass': (35, 300), 'guitar': (200, 3000), 'drums': (None, 140), 'mic': (180, 1400)}
STEM = {'bass': 'stem_bass', 'guitar': 'stem_guitar', 'drums': 'stem_drums', 'mic': 'stem_vocals'}
FREQ = {'bass': (35, 420), 'guitar': (80, 1500), 'mic': (90, 900)}
CELLS = {'tile': 4, 'fret': 6, 'mix': 12, 'star': 5}
MIN_GAP = {'tile': 0.19, 'fret': 0.19, 'star': 0.19, 'mix': 0.56}   # 같은 칸 재사용 최소 간격
SNAP = 0.090          # 어택 탐색 반경 (v27.34: 45→90ms — 늦게 서는 어택도 잡는다)
SNAP_CLAMP = 0.070    # 노트를 격자에서 옮길 수 있는 최대 거리
SNAP_THR = 0.14       # 이보다 센 어택만 '실제 소리'로 인정
MIN_SPACE = 0.15      # 노트끼리 이보다 가까워질 수는 없다(옆 칸이라도 0.15초)


# ------------------------------------------------------------------ 싱크
def snap_to_attack(notes, tt, A, thr=SNAP_THR):
    """노트(격자점)를 그 파트의 실제 어택 시작점으로 붙인다(격자 ±SNAP_CLAMP 안에서만)."""
    out = []
    for n in notes:
        x = n['t']
        m = (tt >= x - SNAP) & (tt <= x + SNAP)
        t = x
        if m.any():
            vals = np.where(m, A, -1.0)
            i = int(np.argmax(vals))
            pk = float(A[i])
            if pk >= thr:
                j = i
                while j > 0 and A[j] > 0.45 * pk and tt[i] - tt[j] < 0.016:
                    j -= 1
                t = float(min(max(float(tt[j]), x - SNAP_CLAMP), x + SNAP_CLAMP))
        o = dict(n)
        o['grid'] = x
        o['t'] = round(float(t), 3)
        out.append(o)
    return out


def keep_spacing(notes, min_space=MIN_SPACE, slack=0.075):
    """어택에 붙이다 두 노트가 너무 가까워지면, 손실이 가장 적은 방법으로 벌린다.
      A 앞 노트를 격자로 / B 뒤 노트를 격자로 / C 뒤 노트를 밀기 / D 둘 다 격자.
    (한쪽만 되돌려도 되는 경우가 많아, 정밀 싱크를 얻은 것을 통째로 버리지 않는다)"""
    for i in range(1, len(notes)):
        a, b = notes[i - 1], notes[i]
        gap = b['t'] - a['t']
        if gap >= min_space:
            continue
        opts = [(abs(a['t'] - a['grid']) + abs(b['t'] - b['grid']), 'd')]
        if b['t'] - a['grid'] >= min_space:
            opts.append((abs(a['t'] - a['grid']), 'a'))
        if b['grid'] - a['t'] >= min_space:
            opts.append((abs(b['t'] - b['grid']), 'b'))
        if abs(b['grid'] - (a['t'] + min_space)) <= slack:
            opts.append((min_space - gap, 'c'))
        kind = sorted(opts)[0][1]
        if kind == 'a':
            a['t'] = round(a['grid'], 3)
        elif kind == 'b':
            b['t'] = round(b['grid'], 3)
        elif kind == 'c':
            b['t'] = round(a['t'] + min_space, 3)
        else:
            a['t'] = round(a['grid'], 3)
            b['t'] = round(max(b['grid'], a['t'] + min_space), 3)
    return notes


def part_env(part):
    lo, hi = BANDS[part]
    y, sr = load(STEM[part])
    return y, sr, attack_env(band(y, lo, hi))


def drum_envs():
    y, sr = load('stem_drums')
    envs = {}
    for cls, lo, hi in (('kick', None, 140), ('snare', 180, 2400), ('hat', 5200, None)):
        envs[cls] = attack_env(band(y, lo, hi))
    return y, sr, envs


# ------------------------------------------------------------------ 칸 나누기
def assign_cells(times, pref, k, min_gap, row=None, seed_pitch=None):
    """시간 순서로 칸을 고른다 — (가까운 칸 + 덜 쓴 칸 + 방금 칸 피하기 + 부드러운 이동)."""
    n = len(times)
    use = [0] * k
    last = [-9.0] * k
    cells = [0] * n
    prev = None
    for i in range(n):
        t = times[i]
        p = pref[i]
        want = p * (k - 1) if row is None else None
        best, best_s = None, 1e9
        for c in range(k):
            if row is not None and row[i] is not None and c // 4 != row[i]:
                continue
            if t - last[c] < min_gap:
                continue
            if row is not None:
                col = c % 4
                s = 1.35 * (use[c] - min(use))
                s += 0.55 * abs(col - p * 3.0)
            else:
                s = 1.0 * abs(c - want)
                s += 1.25 * (use[c] - min(use))
            if prev is not None:
                if c == prev:
                    s += 0.9
                s += 0.28 * abs(c - prev)
            if s < best_s:
                best_s, best = s, c
        if best is None:                     # 자리가 없으면 가장 오래 안 쓴 칸
            cand = [c for c in range(k) if row is None or row[i] is None or c // 4 == row[i]]
            best = min(cand, key=lambda c: (last[c], abs(c - (want if want is not None else c))))
        cells[i] = best
        use[best] += 1
        last[best] = t
        prev = best
    return cells, use


def balance(pref, cells, k, min_gap, times, row=None, rounds=6):
    """많이 쓴 칸 → 적게 쓴 칸으로, 간격이 남는 노트만 옮겨 최대-최소를 줄인다."""
    n = len(cells)
    last_of = {}
    for i, c in enumerate(cells):
        last_of.setdefault(c, []).append(i)
    for _ in range(rounds):
        use = [0] * k
        for c in cells:
            use[c] += 1
        hi = max(range(k), key=lambda c: use[c])
        lo = min(range(k), key=lambda c: use[c])
        if use[hi] - use[lo] <= 1:
            break
        moved = False
        # 옮길 후보: hi 칸의 노트 중 (a) pref 가 lo 칸에 가깝고 (b) lo 칸에 간격이 남는 것
        order = sorted(last_of.get(hi, []), key=lambda i: abs(pref[i] * (k - 1) - lo))
        for i in order:
            if row is not None and row[i] is not None and lo // 4 != row[i]:
                continue
            t = times[i]
            free = all(abs(t - times[j]) >= min_gap for j in last_of.get(lo, []))
            if not free:
                continue
            cells[i] = lo
            last_of[hi].remove(i)
            last_of.setdefault(lo, []).append(i)
            moved = True
            break
        if not moved:
            break
    return cells


def flow_fix(times, cells, k, min_gap, row=None):
    """같은 칸이 min_gap 안에 다시 나오면 옆 칸으로 — 좌우 흐름은 가까운 쪽부터."""
    last = [-9.0] * k
    for i, t in enumerate(times):
        c = cells[i]
        if t - last[c] < min_gap:
            cand = []
            for d in (1, -1, 2, -2, 3, -3):
                c2 = c + d
                if 0 <= c2 < k and t - last[c2] >= min_gap and (row is None or row[i] is None or c2 // 4 == row[i]):
                    cand.append(c2)
            if cand:
                cells[i] = cand[0]
        if abs(cells[i] - c) > 2 and i > 0 and abs(cells[i] - cells[i - 1]) > 2 and t - times[i - 1] < 0.30:
            for d in (-1, 1):
                c2 = cells[i] + d
                if 0 <= c2 < k and abs(c2 - cells[i - 1]) < abs(cells[i] - cells[i - 1]):
                    cells[i] = c2
                    break
        last[cells[i]] = t
    return cells


def onset_peaks(tt, A, thr=0.15):
    """그 파트가 실제로 소리를 내는 순간(어택 국소 최대) — 계통 오차를 재는 기준."""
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


def centre_on_onsets(notes, ons, cap=0.015):
    """남은 계통 오차(중앙값)를 0으로 — 파트 전체를 한 번에 민다(±15ms 안에서만)."""
    if len(ons) < 8:
        return 0.0
    ts = np.array([n['t'] for n in notes])
    j = np.abs(ts[:, None] - ons[None, :]).argmin(axis=1)
    shift = -float(np.median(ts - ons[j]))
    shift = max(-cap, min(cap, shift))
    if abs(shift) >= 0.002:
        for n in notes:
            n['t'] = round(float(n['t'] + shift), 3)
    return shift


# ------------------------------------------------------------------ 파트 채보
def build_part(part, base_notes):
    notes = [{'t': float(n['t']), 'dur': float(n.get('dur') or 0.0),
              'big': int(n.get('big') or 0)} for n in base_notes]

    if part == 'drums':
        y, sr, envs = drum_envs()
        # 패드 줄(킥 r2 · 스네어 r1 · 햇 r0)로 클래스를 되살린다
        for n, b in zip(notes, base_notes):
            pd = b.get('pad') or [1, 1]
            c, r = pd[0], pd[1]
            n['cls'] = 'kick' if r == 2 else 'snare' if r == 1 else 'hat'
            n['col0'] = c
        for n in notes:
            tt, A, e = envs[n['cls']]
            n.update(snap_to_attack([n], tt, A)[0])
        # 같은 클래스 안에서 계통 오차 보정
        for cls in ('kick', 'snare', 'hat'):
            sub = [n for n in notes if n['cls'] == cls]
            if not sub:
                continue
            d = np.array([n['t'] - n['grid'] for n in sub])
            shift = -float(np.median(d))
            if abs(shift) > 0.004:
                for n in sub:
                    n['t'] = round(float(np.clip(n['t'] + shift, n['grid'] - SNAP_CLAMP, n['grid'] + SNAP_CLAMP)), 3)
        for n in notes:
            n['f'] = 0.0
    else:
        y, sr, (tt, A, e) = part_env(part)
        # 보컬 파트의 인트로·아웃트로(노래가 없는 곳)는 기타 멜로디 노트다 — 그 어택에 붙인다
        gtt = gA = None
        if part == 'mic':
            gy, _g_sr, (gtt, gA, _ge) = part_env('guitar')
        for n in notes:
            if part == 'mic' and (n['t'] < 25.6 or n['t'] > 103.4):
                n.update(snap_to_attack([n], gtt, gA)[0])
            else:
                n.update(snap_to_attack([n], tt, A)[0])
        d = np.array([n['t'] - n['grid'] for n in notes])
        shift = -float(np.median(d))
        if abs(shift) > 0.004:
            for n in notes:
                n['t'] = round(float(np.clip(n['t'] + shift, n['grid'] - SNAP_CLAMP, n['grid'] + SNAP_CLAMP)), 3)
        fmin, fmax = FREQ[part]
        yb = band(y, BANDS[part][0], BANDS[part][1])
        for n in notes:
            n['f'] = round(float(pitch_at(yb, sr, n['t'] + 0.005, fmin, fmax)), 1)

    notes.sort(key=lambda n: n['t'])
    keep_spacing(notes)

    # 남은 계통 오차 정리 — 파트(드럼은 클래스)마다 중앙값을 0에
    if part == 'drums':
        for cls in ('kick', 'snare', 'hat'):
            sub = [n for n in notes if n['cls'] == cls]
            tt, A, e = envs[cls]
            centre_on_onsets(sub, onset_peaks(tt, A))
        notes.sort(key=lambda n: n['t'])
    else:
        centre_on_onsets(notes, onset_peaks(tt, A))
    # ---- 음높이 순위(0~1) — 칸 배치의 '원래 자리'
    if part == 'drums':
        base = {'kick': 0.16, 'snare': 0.5, 'hat': 0.86}
        for n in notes:
            n['p'] = base[n['cls']] + 0.05 * (n['col0'] / 3.0)
    else:
        fs = np.array([n['f'] for n in notes])
        good = fs > 0
        ranks = np.zeros(len(fs))
        if good.sum() > 4:
            order = np.argsort(np.log(np.clip(fs, 1, None)))
            rk = np.empty(len(fs))
            rk[order] = np.arange(len(fs))
            ranks = rk / max(1, len(fs) - 1)
        else:
            ranks = np.linspace(0, 1, len(fs))
        for n, r in zip(notes, ranks):
            n['p'] = float(r)

    times = [n['t'] for n in notes]
    out = {}
    for style in STYLES:
        k = CELLS[style]
        if style == 'mix':
            if part == 'drums':
                # v27.34 — 줄(킥·스네어·햇)을 '선호'로만 두고 12패드를 실제로 고르게 쓴다.
                # (줄을 꼭 지키면 곡의 연주 비율 때문에 킥 칸 10·스네어 칸 28 처럼 벌어졌다)
                MIX_ROW = {'kick': 0.83, 'snare': 0.50, 'hat': 0.17}
                pref = [MIX_ROW[n['cls']] + 0.05 * (n['col0'] / 3.0) for n in notes]
                cells, _ = assign_cells(times, pref, 12, MIN_GAP['mix'])
                cells = flow_fix(times, cells, 12, MIN_GAP['mix'])
                cells = balance(pref, cells, 12, MIN_GAP['mix'], times)
                cells = flow_fix(times, cells, 12, MIN_GAP['mix'])
            else:
                row = [2 - min(2, int(n['p'] * 3)) for n in notes]
                pref = [n['p'] for n in notes]
                cells, _ = assign_cells(times, pref, 12, MIN_GAP['mix'], row=row)
                cells = flow_fix(times, cells, 12, MIN_GAP['mix'], row=row)
        else:
            pref = [n['p'] for n in notes]
            cells, _ = assign_cells(times, pref, k, MIN_GAP[style])
            cells = flow_fix(times, cells, k, MIN_GAP[style])
            cells = balance(pref, cells, k, MIN_GAP[style], times)
            cells = flow_fix(times, cells, k, MIN_GAP[style])
        out[style] = cells
    return notes, out


def chart_for(part, notes, cells, style):
    arr = []
    for n, c in zip(notes, cells):
        o = {'t': n['t'], 'lane': int(c), 'dur': round(n['dur'], 3)}
        if n['big']:
            o['big'] = 1
        if style == 'mix':
            o['dur'] = 0.0
            o['pad'] = [int(c % 4), int(c // 4)]
            if part == 'drums':
                o['kind'] = 0 if c // 4 == 2 else 1
        if style == 'star':
            o['x'] = round(0.1 + (c % 5) * 0.2, 3)
        if n.get('f'):
            o['f'] = n['f']
        if o['dur'] <= 0.1:
            o['dur'] = 0.0
        arr.append(o)
    return arr


def main():
    base = json.load(open(BASE + 'style_charts_v2730.json'))
    charts, meta = {}, {}
    for part in PARTS:
        notes, cells = build_part(part, base[part]['tile'])
        charts[part] = {}
        for style in STYLES:
            if style == 'mix':
                cells_s = cells['mix']
            else:
                cells_s = cells[style]
            charts[part][style] = chart_for(part, notes, cells_s, style)
        ts = np.array([n['t'] for n in notes])
        meta[part] = {'count': len(notes), 'first': round(float(ts.min()), 3), 'last': round(float(ts.max()), 3),
                      'long': sum(1 for n in notes if n['dur'] > 0.1)}
        print('%-6s n=%d first %.3f last %.3f long %d' % (part, len(notes), ts.min(), ts.max(), meta[part]['long']))
        for style in STYLES:
            k = CELLS[style]
            hist = [sum(1 for c in cells[style] if c == i) for i in range(k)]
            print('   %-4s hist=%s' % (style, hist))

    meta['grid'] = {'t0': T0, 'unit_sec': round(U, 6), 'beat_sec': round(TBeat, 6),
                    'bpm': round(60 / TBeat, 2), 'subdivision': 'triplet 8th (beat/3)'}
    json.dump({'charts': charts, 'meta': meta}, open(BASE + 'style_charts_v2731.json', 'w'),
              ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
