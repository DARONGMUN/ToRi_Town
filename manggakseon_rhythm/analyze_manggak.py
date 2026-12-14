#!/usr/bin/env python3
"""「망각선」 4스템 → 리듬게임 노트 (기존 「괴인」 v25.8 파이프라인 이식)

analyze_stems258.py + analyze_vocal259.py 를 망각선(0:00~1:51, 111.0초)에 맞춰 옮긴 것.

  · bass   4레인      — 베이스 음의 어택 + 피치(낮음→왼쪽)
  · guitar 6레인      — 일렉 리프/솔로 어택 + 피치 (인트로 0~26 · 아웃트로 103~111 포함)
  · drums  4×3 패드   — 저역(킥)·중역(스네어/탐)·고역(햇/심벌) 대역별 온셋
  · mic    5레인      — 보컬 구절은 보컬 노트, 보컬이 비는 인트로/아웃트로는 기타 멜로디

결과: charts.json  {bass:[...], guitar:[...], drums:[...], mic:[...]} + meta
"""
import json
import math

import librosa
import numpy as np
import scipy.signal as sig
from librosa.util import peak_pick

SR = 22050
HOP = 128
END = 111.0
TARGET = 240          # 16조합(4파트 × 4스타일) 전부 같은 노트 수로 통일
ROOT = '/workspace/work/ToRi_Town/assets/audio/manggakseon/'


def load(name):
    y, sr = librosa.load(ROOT + f'stem_{name}.mp3', sr=SR, mono=True)
    if len(y) < int(END * sr):
        y = np.pad(y, (0, int(END * sr) - len(y)))
    return y[: int(END * sr)], sr


def env(y, sr, win=0.004, hop=0.002):
    n = max(1, int(win * sr))
    h = max(1, int(hop * sr))
    pad = np.pad(y * y, (0, n))
    c = np.cumsum(pad)
    idx = np.arange(0, len(y), h)
    e = np.sqrt(np.maximum(0, (c[idx + n] - c[idx]) / n))
    return e, h / sr


def band(y, sr, lo, hi):
    if lo and hi:
        sos = sig.butter(4, [lo, hi], btype='band', fs=sr, output='sos')
    elif hi:
        sos = sig.butter(4, hi, btype='low', fs=sr, output='sos')
    else:
        sos = sig.butter(4, lo, btype='high', fs=sr, output='sos')
    return sig.sosfilt(sos, y)


def onset_env(y, sr, agg=np.median):
    return librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP, aggregate=agg)


def detect(y, sr, o, delta_frac, wait_frames, min_level=0.0, lo=0.0, hi=999.0):
    p = np.percentile(o, 98) or 1e-9
    on = np.clip(o / p, 0, 4)
    frames = peak_pick(on, pre_max=3, post_max=3, pre_avg=8, post_avg=8,
                       delta=delta_frac, wait=wait_frames)
    times = librosa.frames_to_time(frames, sr=sr, hop_length=HOP)
    strg = on[np.clip(frames, 0, len(on) - 1)]
    out = []
    for t, s in zip(times, strg):
        if t < lo or t > hi:
            continue
        a = max(0, int(t * sr))
        b = min(len(y), a + int(0.06 * sr))
        if b > a and float(np.sqrt(np.mean(y[a:b] ** 2))) < min_level:
            continue
        out.append((float(t), float(s)))
    return out


def refine(y, sr, t, back=0.028, fwd=0.045, rise=0.28):
    a = max(0, int((t - back) * sr))
    b = min(len(y), int((t + fwd) * sr))
    if b - a < 8:
        return t
    seg = np.abs(y[a:b])
    pk_i = int(np.argmax(seg))
    pk = seg[pk_i]
    if pk < 1e-4:
        return t
    j = pk_i
    while j > 0 and seg[j] > pk * rise:
        j -= 1
    return a / sr + j / sr


def pitch_after(y, sr, t, span=0.09, fmin=40, fmax=1200, frame=1024):
    a = max(0, int(t * sr))
    b = min(len(y), int((t + span) * sr))
    if b - a < frame:
        b = min(len(y), a + frame)
    if b - a < frame:
        return 0.0
    seg = y[a:b]
    try:
        f0 = librosa.yin(seg, fmin=fmin, fmax=fmax, sr=sr, frame_length=frame)
        f0 = f0[np.isfinite(f0)]
        return float(np.median(f0)) if len(f0) else 0.0
    except Exception:
        return 0.0


def sustain(y, sr, t, until, e, es, frac=0.22):
    i0 = int(t / es)
    i1 = min(len(e), int(until / es))
    if i1 <= i0:
        return 0.0
    seg = e[i0:i1]
    if not len(seg):
        return 0.0
    peak = max(1e-6, seg[: max(1, int(0.06 / es))].max())
    above = seg > peak * frac
    gap = int(0.08 / es)
    k = 0
    last = 0
    while k < len(above):
        if above[k]:
            last = k
            k += 1
        else:
            j = k
            while j < len(above) and not above[j]:
                j += 1
            if j - k < gap and j < len(above):
                k = j
            else:
                break
    return last * es


def dedupe(notes, min_gap, key='t'):
    out = []
    for n in sorted(notes, key=lambda x: x[key]):
        if out and n[key] - out[-1][key] < min_gap:
            if n.get('v', 0) > out[-1].get('v', 0):
                out[-1] = n
            continue
        out.append(n)
    return out


def norm_strength(notes):
    if not notes:
        return notes
    vals = sorted(n['v'] for n in notes)
    hi = vals[int(len(vals) * 0.97)] or 1.0
    for n in notes:
        n['v'] = round(float(min(1.0, n['v'] / hi)), 3)
    return notes


def q(v, lo, hi, n):
    if hi <= lo:
        return n // 2
    x = (v - lo) / (hi - lo)
    return int(max(0, min(n - 1, math.floor(x * n))))


def shake(t):
    return round(float(t), 3)


# ---------------------------------------------------------------- tonal stem
def tonal(name, fmin, fmax, lanes, delta, wait, gap, sustain_frac=0.42,
          long_gap=0.55, long_ring=0.55, phrases=None, agg=np.median):
    y, sr = load(name)
    e, es = env(y, sr)
    o = onset_env(y, sr, agg)
    hits = detect(y, sr, o, delta, wait, lo=0.02, hi=END - 0.35)
    notes = []
    for t, s in hits:
        tt = refine(y, sr, t)
        f = pitch_after(y, sr, tt + 0.004, fmin=fmin, fmax=fmax)
        notes.append({'t': tt, 'v': s, 'f': f})
    notes = dedupe(notes, gap)
    if phrases is not None:
        notes = [n for n in notes if any(a - 0.12 <= n['t'] <= b - 0.02 for a, b in phrases)]
    fs = np.array([n['f'] for n in notes if n['f'] > fmin * 0.9])
    lo, hi = (np.percentile(fs, 5), np.percentile(fs, 95)) if len(fs) > 4 else (fmin * 2, fmax / 2)
    edges = np.percentile(np.log(np.maximum(fmin, fs)), np.linspace(0, 100, lanes + 1)) if len(fs) > 4 else None

    def lane_of(f):
        if edges is None:
            return q(math.log(max(fmin, f)), math.log(lo), math.log(hi), lanes)
        i = int(np.searchsorted(edges, math.log(max(fmin, f)), side='right')) - 1
        return int(max(0, min(lanes - 1, i)))

    out = []
    for i, n in enumerate(notes):
        nxt = notes[i + 1]['t'] if i + 1 < len(notes) else END
        lane = lane_of(n['f'])
        ring = sustain(y, sr, n['t'], min(nxt - 0.02, n['t'] + 2.8), e, es, frac=sustain_frac)
        dur = 0
        if nxt - n['t'] > long_gap and ring > long_ring:
            dur = round(min(1.9, max(0.45, (nxt - n['t']) * 0.85)), 3)
        out.append({'t': shake(n['t']), 'lane': lane, 'dur': dur,
                    'v': n['v'], 'f': round(float(n['f']), 1)})
    if phrases:
        for n in out:
            for a, b in phrases:
                if a - 0.12 <= n['t'] <= b and b - n['t'] > 0.45 and b - n['t'] < 2.4:
                    near_end = all((m['t'] <= n['t']) or (m['t'] > b) for m in out)
                    if near_end:
                        n['dur'] = round(min(2.2, b - n['t'] + 0.12), 3)
    out = norm_strength(out)
    return out, {'pitch': [round(float(lo), 1), round(float(hi), 1)],
                 'phrases': (len(phrases) if phrases else 0)}


def vocal_phrases(y, sr):
    e, es = env(y, sr, win=0.02, hop=0.01)
    thr = max(0.008, float(np.percentile(e, 55)) * 0.55)
    on = e > thr
    spans = []
    i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            a, b = i * es, j * es
            if b - a > 0.30:
                if spans and a - spans[-1][1] < 0.45:
                    spans[-1][1] = b
                else:
                    spans.append([a, b])
            i = j
        else:
            i += 1
    return [[round(a, 3), round(b, 3)] for a, b in spans]


# ---------------------------------------------------------------- drums
def band_hits(y, sr, lo, hi, frac, wait):
    yy = band(y, sr, lo, hi)
    e, es = env(yy, sr, win=0.0116, hop=0.0029)
    d = np.maximum(0, np.diff(e, prepend=e[0]))
    d = np.convolve(d, np.ones(3) / 3, mode='same')
    p98 = np.percentile(d, 98) or 1e-9
    idx = peak_pick(d, pre_max=5, post_max=5, pre_avg=12, post_avg=12,
                    delta=frac * p98, wait=wait)
    return [(float(i * es), float(d[i] / p98)) for i in idx]


def _centroid(seg, sr):
    if len(seg) < 512:
        return 0.0
    S = np.abs(librosa.stft(seg, n_fft=512, hop_length=128)) + 1e-8
    freqs = librosa.fft_frequencies(sr=sr, n_fft=512)
    S = S.mean(axis=1)
    return float((freqs * S).sum() / max(1e-9, S.sum()))


def _flat(seg, sr):
    if len(seg) < 512:
        return 0.0
    S = np.abs(librosa.stft(seg, n_fft=512, hop_length=128)) + 1e-8
    S = S.mean(axis=1)
    g = np.exp(np.mean(np.log(S)))
    a = np.mean(S)
    return float(g / a) if a > 0 else 0.0


def make_drums(frac_scale=1.0, col_gap=0.125):
    y, sr = load('drums')
    hits = []
    for cls, lo, hi, frac, wait in (('kick', None, 140, 0.72, 14),
                                    ('mid', 200, 2000, 0.82, 16),
                                    ('high', 5500, None, 0.84, 16)):
        for t, s in band_hits(y, sr, lo, hi, frac * frac_scale, wait):
            if t < 0.02 or t > END - 0.3:
                continue
            hits.append({'t': t, 'v': s, 'cls': cls})
    kept = []
    for cls in ('kick', 'mid', 'high'):
        kept += dedupe([h for h in hits if h['cls'] == cls], 0.075)
    kept.sort(key=lambda h: h['t'])
    out = []
    i = 0
    while i < len(kept):
        j = i
        while j + 1 < len(kept) and kept[j + 1]['t'] - kept[i]['t'] < 0.032:
            j += 1
        block = sorted(kept[i:j + 1], key=lambda h: -h['v'])
        out.extend(block[:2])
        i = j + 1
    out.sort(key=lambda h: h['t'])
    feat = {}
    for h in out:
        a = max(0, int(h['t'] * sr))
        seg = y[max(0, a - 64):a + int(0.05 * sr)]
        if h['cls'] == 'kick':
            feat[id(h)] = _centroid(band(seg, sr, None, 140), sr)
        elif h['cls'] == 'mid':
            feat[id(h)] = (_flat(band(seg, sr, 200, 2000), sr), _centroid(seg, sr),
                           pitch_after(band(seg, sr, 80, 500), sr, 0.0, span=0.05, fmin=60, fmax=420))
        else:
            feat[id(h)] = _centroid(seg, sr)
    cols = {}
    for cls in ('kick', 'mid', 'high'):
        group = [h for h in out if h['cls'] == cls]
        if not group:
            continue
        if cls == 'kick':
            vals = [feat[id(h)] for h in group]
        elif cls == 'mid':
            vals = [feat[id(h)][1] for h in group]
        else:
            vals = [feat[id(h)] for h in group]
        vals = np.array(vals, dtype=float)
        order = vals.argsort().argsort()
        for k, h in enumerate(group):
            rank = (order[k] + 0.5) / len(group)
            cols[id(h)] = min(3, int(rank * 4)) if len(group) > 3 else (k % 4)
    notes = []
    for h in out:
        if h['cls'] == 'kick':
            notes.append({'t': shake(h['t']), 'lane': 0, 'pad': {'c': cols[id(h)], 'r': 2},
                          'v': h['v'], 'cls': 'kick'})
        elif h['cls'] == 'mid':
            fl = feat[id(h)][0]
            if fl > 0.10:
                notes.append({'t': shake(h['t']), 'lane': 1, 'pad': {'c': cols[id(h)], 'r': 1},
                              'v': h['v'], 'cls': 'snare'})
            else:
                notes.append({'t': shake(h['t']), 'lane': 0, 'pad': {'c': cols[id(h)], 'r': 1},
                              'v': h['v'], 'cls': 'tom'})
        else:
            notes.append({'t': shake(h['t']), 'lane': 0, 'pad': {'c': cols[id(h)], 'r': 0},
                          'v': h['v'], 'cls': 'hat'})
    notes.sort(key=lambda n: n['t'])
    clean = []
    for n in notes:
        if clean and n['pad'] == clean[-1]['pad'] and n['t'] - clean[-1]['t'] < 0.07:
            if n['v'] > clean[-1]['v']:
                clean[-1] = n
            continue
        clean.append(n)
    clean = norm_strength(clean)
    return clean, {'pads': len(set((n['pad']['c'], n['pad']['r']) for n in clean))}


def place_drum_columns(notes, gap=0.125, cols=4):
    """패드 열 배치 — 12패드 보드가 아닌 4·6·5레인 보드에서는 패드의 '열'이
    곧 칸이 되므로, 같은 열을 gap 초 안에 두 번 치지 않게 자리를 고른다.
    (자리가 없으면 그 타는 버린다 — 페이지가 어차피 버릴 타라서 숫자를 미리 맞춘다)
    열은 네 개를 고르게 쓴다."""
    last = [-9.0] * cols
    use = [0] * cols
    out, dropped = [], 0
    for src in sorted(notes, key=lambda n: n['t']):
        n = dict(src)
        n['pad'] = dict(n['pad'])
        pref = int(n['pad'].get('c', 0))
        free = [c for c in range(cols) if n['t'] - last[c] >= gap]
        if not free:
            dropped += 1
            continue
        c = min(free, key=lambda c2: abs(c2 - pref) + 0.15 * use[c2])
        n['pad']['c'] = c
        last[c] = n['t']
        use[c] += 1
        out.append(n)
    return out, dropped


def cap_density(notes, per_sec=4):
    """1초 창 안의 타격(같은 순간의 두 패드는 한 타)을 최대 per_sec 로 제한.
    세고 긴 소리를 남기고 약한 잔타를 덜어낸다."""
    out = []
    for n in notes:
        # 창 안의 기존 노트 (같은 순간 코드는 한 타)
        win = [o for o in out if n['t'] - o['t'] < 1.0]
        attacks = []
        for o in win:
            if attacks and abs(o['t'] - attacks[-1]['t']) < 0.03:
                continue
            attacks.append(o)
        if len(attacks) < per_sec:
            out.append(n)
            continue
        # 자리가 없다 — 창 안에서 가장 약한 타를 덜어낼 수 있으면 교체
        weakest = min(attacks, key=lambda o: o.get('v', 0))
        if n.get('v', 0) > weakest.get('v', 0) + 0.15:
            out = [o for o in out if o is not weakest]
            out.append(n)
            out.sort(key=lambda o: o['t'])
    return out


def thin_to_comfort(src, inst, base=None):
    """게임 쪽 thinToComfort 와 같은 규칙 (드럼·일렉·보컬)"""
    BASE = base if base else (inst == 'drums' and 0.22 or inst == 'guitar' and 0.19 or 0.15)
    CHORD, CHORD_GAP = 0.05, 1.2
    out = []
    last_chord = -9
    strong = lambda n: (n.get('v', 0) >= 0.85) or (n.get('dur', 0) > 0.1)
    for n in src:
        if not out:
            out.append(n)
            continue
        prev = out[-1]
        dt = n['t'] - prev['t']
        if dt >= BASE:
            out.append(n)
            continue
        if dt < CHORD and inst == 'drums':
            if prev.get('v', 0) >= 0.5 and n.get('v', 0) >= 0.5 and prev['t'] - last_chord >= CHORD_GAP:
                out.append(n)
                last_chord = n['t']
            elif n.get('v', 0) > prev.get('v', 0):
                out.pop()
                out.append(n)
            continue
        better = (strong(n) and not strong(prev)) or (n.get('v', 0) > prev.get('v', 0) + 0.12)
        if better:
            before = out[-2] if len(out) > 1 else None
            if before is None or prev['t'] - before['t'] >= BASE:
                out.pop()
                out.append(n)
    return out


def lanes_of(notes, n, out_lanes):
    res = []
    for s in notes:
        lane = int(np.floor((s['lane'] + 0.5) / n * out_lanes))
        lane = max(0, min(out_lanes - 1, lane))
        res.append(dict(s, lane=lane, x=round(0.1 + lane * 0.2, 3)))
    return res


def fill_gaps(vocal, guitar, phr):
    """보컬이 비는 구간을 기타 멜로디로 (기존 「괴인」 방식)"""
    gaps = []
    prev = 0.0
    for a, b in phr:
        if a - prev > 0.9:
            gaps.append((prev, a))
        prev = b
    if END - prev > 0.9:
        gaps.append((prev, END))
    notes = list(vocal)
    added = 0
    for a, b in gaps:
        lo, hi = a + 0.20, b - 0.25
        if hi - lo < 0.45:
            continue
        cand = [n for n in lanes_of(guitar, 6, 5) if lo <= n['t'] <= hi]
        cand.sort(key=lambda n: n['t'])
        kept = []
        for n in cand:
            if any(abs(n['t'] - o['t']) < 0.105 and n['lane'] == o['lane'] for o in kept):
                continue
            if kept and abs(kept[-1]['t'] - n['t']) < 0.075:
                continue
            n = dict(n)
            n['dur'] = min(2.2, float(n.get('dur') or 0))
            kept.append(n)
        kept = [n for n in kept if n['t'] - lo > 0.05]
        notes.extend(kept)
        added += len(kept)
    notes.sort(key=lambda n: n['t'])
    return notes, gaps, added


def trim_to(notes, target=TARGET, protect=0.15):
    """노트를 target 개로 솎는다 — 긴 소리·센 소리·외로운(주변에 붙은 노트가 없는)
    소리를 남기고, 약하고 붙어 있는 잔타부터 덜어낸다. 시간 순서·음높이는 그대로.
    (세트를 줄이기만 하므로 스타일별 최소 간격·동시 타격 조건은 깨지지 않는다)"""
    notes = [dict(n) for n in sorted(notes, key=lambda n: n['t'])]
    while len(notes) > target:
        best_i, best_s = None, 1e9
        for i, n in enumerate(notes):
            if (n.get('dur') or 0) > protect:
                continue
            pg = n['t'] - notes[i - 1]['t'] if i > 0 else 9.0
            ng = (notes[i + 1]['t'] - n['t']) if i + 1 < len(notes) else 9.0
            near = min(pg, ng)
            s = (n.get('v', 0) or 0) \
                + 0.55 * (1 if (n.get('dur') or 0) > 0.05 else 0) \
                + 0.40 * min(1.0, near / 0.55)
            if s < best_s:
                best_s, best_i = s, i
        if best_i is None:
            break
        notes.pop(best_i)
    return notes


def spread_lanes(notes, lanes, window=1.15, min_gap=0.11):
    """같은 음높이가 이어질 때 한 칸만 계속 두드리지 않게, 바로 옆 칸으로 번갈아 옮긴다.
    (피치 순서는 지키고, 손가락 위치만 자연스럽게 움직이게 — 라이브 게임의 laneWalk)"""
    out = []
    prev_lane = None
    prev_t = -9
    dirn = 1
    lane_time = {}
    for src in notes:
        n = dict(src)
        lane = n['lane']
        t = n['t']
        if prev_lane is not None and lane == prev_lane and (t - prev_t) < window:
            for step in (dirn, -dirn, 2 * dirn, -2 * dirn):
                cand = lane + step
                if 0 <= cand < lanes and (t - lane_time.get(cand, -9)) >= min_gap:
                    lane = cand
                    dirn = -dirn
                    break
        n['lane'] = lane
        lane_time[lane] = t
        prev_lane, prev_t = lane, t
        out.append(n)
    return out


def main():
    charts, meta = {}, {}
    yv, srv = load('vocals')
    vph = vocal_phrases(yv, srv)
    print('vocal phrases', len(vph), vph[:6])

    # bass — 베이스는 이어지는 소리가 많아 스펙트럼 평균 플럭스(mean)로 잡는다.
    #        8분음표 그루브가 남게 임계값을 살짝 낮춰({"0.30 → 0.20"}) 넉넉히 잡고 240으로 솎는다.
    bass, mb = tonal('bass', 35, 420, 4, 0.20, 4, 0.080, agg=np.mean,
                     sustain_frac=0.42, long_gap=0.80, long_ring=0.55)
    guitar, mg = tonal('guitar', 70, 1600, 6, 0.15, 3, 0.090,
                       sustain_frac=0.46, long_gap=0.60, long_ring=0.45)
    mic, mm = tonal('vocals', 80, 900, 5, 0.10, 4, 0.105,
                    sustain_frac=0.25, long_gap=0.45, long_ring=0.30, phrases=vph)

    # 같은 음이 이어지면 옆 칸으로 (한 칸 연타 방지)
    bass = spread_lanes(bass, 4)
    guitar = spread_lanes(guitar, 6)
    mic = spread_lanes(mic, 5)

    # 파트별 솎기 (게임과 같은 규칙) → 16조합 공통 TARGET(240)타로 맞춘다
    bass = trim_to(bass)
    guitar_t = trim_to(thin_to_comfort(guitar, 'guitar'))
    mic_t = trim_to(thin_to_comfort(mic, 'mic'))

    # 보컬 파트: 빈 구간(인트로·아웃트로)은 기타 멜로디로
    mic_full, gaps, added = fill_gaps(mic_t, guitar_t, vph)
    mic_full = trim_to(mic_full)

    # 드럼: 1초 4타 상한을 지키면서 240타 — 4·6·5레인 보드에서 같은 열이 겹치지 않게
    #       열까지 배치한 뒤 240으로 솎는다 (임계값을 조금씩 낮춰 후보를 늘린다)
    drums_t, md, tries = [], {}, []
    for base in (0.22, 0.20, 0.18, 0.16):
        drums, md = make_drums()
        cand = cap_density(thin_to_comfort(drums, 'drums', base=base), 4)
        placed, dropped = place_drum_columns(cand)
        tries.append((base, len(drums), len(cand), len(placed), dropped))
        print('drums try base=%.2f raw=%d thin/cap=%d placed=%d dropped=%d'
              % (base, len(drums), len(cand), len(placed), dropped))
        if len(placed) >= TARGET:
            drums_t = trim_to(placed)
            break
    md['tries'] = tries
    assert len(drums_t) == TARGET, 'drums %d' % len(drums_t)
    assert len(bass) == TARGET and len(guitar_t) == TARGET and len(mic_full) == TARGET, \
        (len(bass), len(guitar_t), len(mic_full))

    charts['bass'] = bass
    charts['guitar'] = guitar_t
    charts['drums'] = drums_t
    charts['mic'] = mic_full
    meta['bass'] = dict(mb, count=len(bass), first=bass[0]['t'], last=bass[-1]['t'],
                        long=sum(1 for n in bass if n.get('dur', 0) > 0.1))
    meta['guitar'] = dict(mg, count=len(guitar_t), first=guitar_t[0]['t'], last=guitar_t[-1]['t'],
                          long=sum(1 for n in guitar_t if n.get('dur', 0) > 0.1), raw=len(guitar))
    meta['drums'] = dict(md, count=len(drums_t), first=drums_t[0]['t'], last=drums_t[-1]['t'],
                         long=0, raw=len(drums))
    meta['mic'] = dict(mm, count=len(mic_full), first=mic_full[0]['t'], last=mic_full[-1]['t'],
                       long=sum(1 for n in mic_full if n.get('dur', 0) > 0.1), guitarFill=added,
                       phrases=len(vph))
    meta['phrases'] = vph
    meta['gaps'] = [[round(a, 3), round(b, 3)] for a, b in gaps]

    for k in ('bass', 'guitar', 'drums', 'mic'):
        ts = np.array([n['t'] for n in charts[k]])
        sec = np.zeros(int(END) + 2)
        for t in ts:
            sec[int(t)] += 1
        # 최대 슬라이딩 1초 타격 수
        worst = 0
        for i in range(len(ts)):
            worst = max(worst, int(np.sum((ts >= ts[i]) & (ts < ts[i] + 1.0))))
        print(k, meta[k], 'max/sec(count)', int(sec.max()), 'sliding1s', worst)
        # 인트로/아웃트로 커버리지
        pre = np.sum(ts < 26)
        post = np.sum(ts > 103)
        print('   intro<26s', int(pre), ' outro>103s', int(post), ' of', len(ts))

    with open('/workspace/work/manggakseon_rhythm/charts.json', 'w') as f:
        json.dump({'charts': charts, 'meta': meta}, f, separators=(',', ':'))
    print('wrote charts.json')


if __name__ == '__main__':
    main()
