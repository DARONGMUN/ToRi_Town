#!/usr/bin/env python3
"""v27.31 — 헤드리스(390×844) 16조합 '완벽한 손' 시뮬레이션.

각 노트가 판정선에 닿는 시각에, 화면에 그려진 그 칸의 위치를 실제 PointerEvent 로 누른다.
터치 판정 적중률·판정 등급·JS 오류를 조합별로 돌려준다.
"""
import json
import sys

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/ToRi_Town/index.html'
OUT = '/workspace/work/ToRi_Town/manggakseon_rhythm/sim_v2731.json'

SIM = r"""
async ([inst, style, song, jitter, laneErr, where]) => {
  rhInit();
  rhStart(inst, 'show', style, song);
  RH.useAudio = false;
  window.__VT = -3;
  window.rhSongTime = () => window.__VT;
  RH.running = true; RH.ended = false; RH.open = true;
  const cv = document.getElementById('rhCanvas');
  const pad = document.getElementById('rhTapPad');
  const rc = cv.getBoundingClientRect();
  const w = RH.cw, h = RH.ch;
  const board = RH.board;
  const notes = RH.notes.map(n => ({t: n.t, lane: n.lane, dur: n.dur, x: n.x, pad: n.pad ? {c: n.pad.c, r: n.pad.r} : null, big: n.big}));
  const fire = (el, type, cx, cy, pid) => {
    const e = new PointerEvent(type, {clientX: cx, clientY: cy, pointerId: pid, bubbles: true, cancelable: true, pointerType: 'touch', isPrimary: pid === 1});
    el.dispatchEvent(e);
  };
  const zoneEls = pad ? [...pad.querySelectorAll('[data-mic-lane]')] : [];
  const padR = pad ? pad.getBoundingClientRect() : null;
  // 그 칸을 눌러야 하는 화면 좌표
  const target = (n, lane) => {
    if (board === 'mic') {
      if (where === 'canvas') {
        const G = micGeo(w, h);
        return {el: cv, x: rc.left + G.xAt(0.1 + 0.2 * lane, G.lineY), y: rc.top + G.lineY - 6};
      }
      const z = zoneEls.find(z2 => +z2.dataset.micLane === lane);
      const r = z.getBoundingClientRect();
      return {el: z, x: r.left + r.width / 2, y: r.top + r.height / 2};
    }
    if (board === 'drums') {
      // 패드 중심 — 앱이 그리는 자리 그대로
      const p = drumPadXY(n);
      return {el: cv, x: rc.left + p.x, y: rc.top + p.y};
    }
    if (board === 'guitar') {
      const lw = Math.min(84, w / 6), tw = lw * 6, x0 = (w - tw) / 2;
      return {el: cv, x: rc.left + x0 + (lane + 0.5) * lw, y: rc.top + h * 0.78};
    }
    return {el: cv, x: rc.left + (lane + 0.5) * (w / 4), y: rc.top + h * 0.78};
  };
  let rnd = 12345;
  const rand = () => { rnd = (rnd * 1103515245 + 12345) & 0x7fffffff; return rnd / 0x7fffffff; };
  let pid = 11;
  const res = {board, style: RH.style, n: notes.length, taps: 0, judged: 0, miss: 0, good: 0, perfect: 0, superP: 0, hitFirst: 0};
  for (const n of notes) {
    pid = pid >= 60 ? 11 : pid + 1;
    let lane = n.lane;
    if (laneErr && rand() < laneErr) lane = Math.max(0, Math.min((board === 'mic' ? 4 : board === 'guitar' ? 5 : 3), lane + (rand() < 0.5 ? -1 : 1)));
    const j = jitter ? (rand() * 2 - 1) * jitter : 0;
    window.__VT = n.t + j;
    const tg = target(n, lane);
    const before = RH.judged;
    fire(tg.el, 'pointerdown', tg.x, tg.y, pid);
    res.taps++;
    if (n.dur > 0.08) {
      window.__VT = n.t + Math.max(n.dur, 0.2) * 0.95;
      fire(tg.el, 'pointerup', tg.x, tg.y, pid);
      window.__VT = n.t + Math.max(n.dur, 0.2) + 0.02;
      fire(tg.el, 'pointerup', tg.x, tg.y, pid);
    } else {
      fire(tg.el, 'pointerup', tg.x, tg.y, pid);
    }
    if (RH.judged > before) { res.hitFirst++; }
  }
  window.__VT = 200;
  res.judged = RH.judged; res.miss = RH.miss; res.good = RH.good; res.perfect = RH.perfect; res.superP = RH.superP || 0;
  res.combo = RH.maxCombo; res.score = RH.score;
  // 남은 노트(판정 안 된 것) 세기
  res.leftover = RH.notes.filter(n => !n.judged).length;
  return res;
}
"""


def run(where='pad', jitter=0.0, lane_err=0.0, out_path=OUT):
    out = {'where': where, 'jitter': jitter, 'laneErr': lane_err, 'combos': {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        has_touch=True, is_mobile=True)
        pg.on('pageerror', lambda e: out.setdefault('_errs', []).append(str(e)[:200]))
        pg.goto('file://' + ROOT)
        pg.evaluate("() => localStorage.setItem('pixelmusic.profile.v3', JSON.stringify({name: '다롱'}))")
        pg.reload()
        pg.wait_for_timeout(1000)
        for inst in ('bass',
                     'guitar', 'drums', 'mic'):
            for style in ('tile', 'fret', 'mix', 'star'):
                key = '%s/%s' % (inst, style)
                try:
                    r = pg.evaluate(SIM, [inst, style, 'manggak', jitter, lane_err, where])
                    out['combos'][key] = r
                except Exception as e:
                    out['combos'][key] = {'error': str(e)[:300]}
        b.close()
    json.dump(out, open(out_path, 'w'), ensure_ascii=False, indent=1)
    print('== %s (jitter %.3f, laneErr %.2f) ==' % (where, jitter, lane_err))
    tot_j = tot_n = 0
    for k, v in out['combos'].items():
        if 'error' in v:
            print('%-12s ERROR %s' % (k, v['error'])); continue
        tot_j += v['judged']; tot_n += v['n']
        print('%-12s n=%3d 판정 %3d/%3d (%5.1f%%)  SP %3d P %3d G %3d MISS %2d  남은 %2d  maxCombo %3d'
              % (k, v['n'], v['judged'], v['n'], 100.0 * v['judged'] / v['n'], v['superP'], v['perfect'],
                 v['good'], v['miss'], v['leftover'], v['combo']))
    print('합계 %d/%d = %.1f%%' % (tot_j, tot_n, 100.0 * tot_j / max(1, tot_n)))
    print('pageerrors', out.get('_errs'))


if __name__ == '__main__':
    where = sys.argv[1] if len(sys.argv) > 1 else 'pad'
    jit = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    le = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    outp = sys.argv[4] if len(sys.argv) > 4 else OUT
    run(where, jit, le, outp)
