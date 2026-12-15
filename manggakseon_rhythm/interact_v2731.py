#!/usr/bin/env python3
"""v27.34 — 판정 손맛 확인: 헛탭·롱노트 홀드/놓침·두 손가락·무대 위쪽 탭."""
import json
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/ToRi_Town/index.html'

T = r"""
async ([inst, style, song]) => {
  const out = {};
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
  const fire = (el, type, cx, cy, pid) => el.dispatchEvent(new PointerEvent(type,
    {clientX: cx, clientY: cy, pointerId: pid, bubbles: true, cancelable: true, pointerType: 'touch'}));
  const zones = pad ? [...pad.querySelectorAll('[data-mic-lane]')] : [];
  const zoneXY = (l) => { const z = zones.find(z2 => +z2.dataset.micLane === l); const r = z.getBoundingClientRect(); return {el: z, x: r.left + r.width / 2, y: r.top + r.height / 2}; };

  // (a) 헛탭 — 노트가 전혀 없는 시각(첫 노트 1초 전)에 아무 칸이나
  const first = RH.notes[0];
  window.__VT = first.t - 1.0;
  const g0 = RH.judged, c0 = RH.combo;
  if (RH.board === 'mic') { const t = zoneXY(2); fire(t.el, 'pointerdown', t.x, t.y, 21); fire(t.el, 'pointerup', t.x, t.y, 21); }
  else { fire(cv, 'pointerdown', rc.left + w / 2, rc.top + h * 0.78, 21); fire(cv, 'pointerup', rc.left + w / 2, rc.top + h * 0.78, 21); }
  out.ghost = {judged: RH.judged - g0, combo: RH.combo - c0};

  // (b) 롱노트: 일찍 떼면 MISS, 끝까지 잡으면 HOLD
  const hold = RH.notes.find(n => n.dur > 0.2);
  if (hold) {
    RH.notes.forEach(n => { if (n !== hold) n.judged = true; });
    RH.miss = 0; RH.judged = 0; RH.combo = 0;
    window.__VT = hold.t;
    let tg;
    if (RH.board === 'mic') tg = zoneXY(hold.lane);
    else if (RH.board === 'drums') { const p = drumPadXY(hold); tg = {el: cv, x: rc.left + p.x, y: rc.top + p.y}; }
    else if (RH.board === 'guitar') { const lw = Math.min(84, w / 6), x0 = (w - lw * 6) / 2; tg = {el: cv, x: rc.left + x0 + (hold.lane + 0.5) * lw, y: rc.top + h * 0.78}; }
    else tg = {el: cv, x: rc.left + (hold.lane + 0.5) * (w / 4), y: rc.top + h * 0.78};
    fire(tg.el, 'pointerdown', tg.x, tg.y, 31);
    out.holdStart = {holding: !!RH.hold};
    window.__VT = hold.t + hold.dur * 0.4;
    fire(tg.el, 'pointerup', tg.x, tg.y, 31);
    out.earlyRelease = {miss: RH.miss, judged: RH.judged};
    // 다시 잡아 끝까지
    RH.notes.forEach(n => { n.judged = false; n.hit = false; n.holding = false; });
    RH.miss = 0; RH.judged = 0; RH.combo = 0; RH.hold = null;
    window.__VT = hold.t;
    fire(tg.el, 'pointerdown', tg.x, tg.y, 32);
    window.__VT = hold.t + hold.dur * 0.97;
    fire(tg.el, 'pointerup', tg.x, tg.y, 32);
    out.fullHold = {miss: RH.miss, judged: RH.judged, perfect: RH.perfect};
  }

  // (c) 두 손가락 — 롱노트 잡은 채 다른 칸 탭
  RH.notes.forEach(n => { n.judged = false; n.hit = false; n.holding = false; });
  RH.hold = null; RH.judged = 0; RH.miss = 0; RH.perfect = 0; RH.combo = 0;
  const h2 = RH.notes.find(n => n.dur > 0.2);
  if (h2) {
    window.__VT = h2.t;
    let tg2;
    if (RH.board === 'mic') tg2 = zoneXY(h2.lane);
    else if (RH.board === 'guitar') { const lw = Math.min(84, w / 6), x0 = (w - lw * 6) / 2; tg2 = {el: cv, x: rc.left + x0 + (h2.lane + 0.5) * lw, y: rc.top + h * 0.78}; }
    else tg2 = {el: cv, x: rc.left + (h2.lane + 0.5) * (w / 4), y: rc.top + h * 0.78};
    fire(tg2.el, 'pointerdown', tg2.x, tg2.y, 41);
    const next = RH.notes.find(n => n !== h2 && n.t > h2.t && n.dur < 0.1 && n.lane !== h2.lane);
    let judgedByOther = 0;
    if (next) {
      window.__VT = next.t;
      if (RH.board === 'mic') { const t3 = zoneXY(next.lane); fire(t3.el, 'pointerdown', t3.x, t3.y, 42); judgedByOther = next.judged ? 1 : 0; fire(t3.el, 'pointerup', t3.x, t3.y, 42); }
      else { fire(cv, 'pointerdown', rc.left + (next.lane + 0.5) * (w / 4), rc.top + h * 0.78, 42); judgedByOther = next.judged ? 1 : 0; fire(cv, 'pointerup', rc.left + (next.lane + 0.5) * (w / 4), rc.top + h * 0.78, 42); }
    }
    out.secondFinger = {judgedOtherLane: judgedByOther, holdStillAlive: !!RH.hold};
    window.__VT = h2.t + h2.dur * 0.97;
    fire(tg2.el, 'pointerup', tg2.x, tg2.y, 41);
  }

  // (d) 슈퍼스타: 무대 위쪽(먼 곳) 탭은 받지 않는다
  if (RH.board === 'mic') {
    RH.notes.forEach(n => { n.judged = false; n.hit = false; n.holding = false; });
    RH.hold = null; RH.judged = 0; RH.miss = 0;
    const n0 = RH.notes.find(n => n.dur < 0.1);
    window.__VT = n0.t;
    const G = micGeo(w, h);
    fire(cv, 'pointerdown', rc.left + G.xAt(0.1 + 0.2 * n0.lane, G.lineY * 0.25), rc.top + G.lineY * 0.25, 51);
    out.stageHigh = {judged: RH.judged};
    const before = RH.judged;
    fire(cv, 'pointerdown', rc.left + G.xAt(0.1 + 0.2 * n0.lane, G.lineY), rc.top + G.lineY - 4, 52);
    out.stageLine = {judged: RH.judged - before};
  }
  return out;
}
"""


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + ROOT)
        pg.evaluate("() => localStorage.setItem('pixelmusic.profile.v3', JSON.stringify({name: '다롱'}))")
        pg.reload()
        pg.wait_for_timeout(900)
        for inst, style in (('bass', 'tile'), ('guitar', 'fret'), ('drums', 'mix'), ('mic', 'star'), ('bass', 'star')):
            try:
                r = pg.evaluate(T, [inst, style, 'manggak'])
                print('%s/%s %s' % (inst, style, json.dumps(r, ensure_ascii=False)))
            except Exception as e:
                print('%s/%s ERROR %s' % (inst, style, str(e)[:300]))
        # 320px 폭에서도 칸이 맞는지
        pg.set_viewport_size({'width': 320, 'height': 780})
        pg.wait_for_timeout(400)
        r = pg.evaluate("""() => {
          rhInit(); rhStart('mic','show','star','manggak'); RH.useAudio=false; window.rhSongTime=()=>window.__VT||0;
          RH.running = true; RH.ended = false;
          const pad = document.getElementById('rhTapPad'); const rr = pad.getBoundingClientRect();
          const out = [];
          for (const z of pad.querySelectorAll('[data-mic-lane]')) {
            const r2 = z.getBoundingClientRect();
            const cx = r2.left + r2.width / 2;
            const byX = micLaneOfX(cx - rr.left, rr.width);
            out.push({zone: +z.dataset.micLane, byX: byX, match: byX === +z.dataset.micLane});
          }
          return {cw: RH.cw, padW: rr.width, out};
        }""")
        print('320px 칸 대조:', json.dumps(r, ensure_ascii=False))
        b.close()
        print('pageerrors', errs)


if __name__ == '__main__':
    main()
