#!/usr/bin/env python3
"""v27.31 진단 — 브라우저(390×844)에서 16조합의 RH.notes 분포와 터치 판정 경로를 잰다."""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/ToRi_Town/index.html'
OUT = '/workspace/work/ToRi_Town/manggakseon_rhythm/probe_v2731.json'

INIT = """
() => {
  localStorage.setItem('pixelmusic.profile.v3', JSON.stringify({name: '다롱'}));
}
"""

PROBE = """
async ([inst, style, song]) => {
  const errs = window.__errs || (window.__errs = []);
  rhInit();
  rhStart(inst, 'show', style, song);
  // 차트 시계를 내가 잡는다
  RH.useAudio = false;
  window.__VT = 0;
  window.rhSongTime = () => window.__VT;
  RH.running = true; RH.ended = false; RH.open = true;
  const notes = RH.notes.map(n => ({t: n.t, lane: n.lane, dur: n.dur, x: n.x, pad: n.pad ? [n.pad.c, n.pad.r] : null}));
  const cv = document.getElementById('rhCanvas');
  const pad = document.getElementById('rhTapPad');
  const rc = cv.getBoundingClientRect();
  const rp = pad ? pad.getBoundingClientRect() : null;
  const zones = pad ? [...pad.querySelectorAll('[data-mic-lane]')].map(z => {
    const r = z.getBoundingClientRect();
    return {lane: +z.dataset.micLane, x0: r.left, x1: r.right, w: r.width};
  }) : [];
  // 화면에 그려지는 노트 x (판정선에서) — mic 보드 기하
  let gem = null;
  if (RH.board === 'mic' && typeof micGeo === 'function') {
    const G = micGeo(RH.cw, RH.ch);
    gem = [0,1,2,3,4].map(l => {
      const nx = 0.1 + 0.2 * l;
      return {lane: l, x: G.xAt(nx, G.lineY), lineY: G.lineY};
    });
  }
  return {board: RH.board, cw: RH.cw, ch: RH.ch, style: RH.style, song: RH.song,
          n: notes.length, notes: notes.slice(0, 5),
          hist: (() => { const k = RH.board === 'mic' ? 5 : RH.board === 'guitar' ? 6 : RH.board === 'drums' ? 12 : 4;
            const h = new Array(k).fill(0);
            for (const n of RH.notes) { const c = n.pad ? (n.pad.r * 4 + n.pad.c) : n.lane; if (c >= 0 && c < k) h[c]++; }
            return h; })(),
          canvas: {l: rc.left, t: rc.top, w: rc.width, h: rc.height},
          pad: rp ? {l: rp.left, t: rp.top, w: rp.width, h: rp.height} : null,
          zones, gem, errs: errs.slice(0, 5)};
}
"""


def main():
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2,
                        has_touch=True, is_mobile=True)
        pg.on('pageerror', lambda e: out.setdefault('_pageerrors', []).append(str(e)[:300]))
        pg.goto('file://' + ROOT)
        pg.evaluate(INIT)
        pg.reload()
        pg.wait_for_timeout(1200)
        for inst in ('bass', 'guitar', 'drums', 'mic'):
            for style in ('tile', 'fret', 'mix', 'star'):
                key = '%s/%s' % (inst, style)
                try:
                    r = pg.evaluate(PROBE, [inst, style, 'manggak'])
                    r.pop('notes', None)
                    out[key] = r
                except Exception as e:
                    out[key] = {'error': str(e)[:400]}
        b.close()
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
    for k, v in out.items():
        if k.startswith('_'):
            print(k, v); continue
        if 'error' in v:
            print(k, 'ERROR', v['error']); continue
        print('%-12s board=%-6s n=%3d hist=%s' % (k, v['board'], v['n'], v['hist']))
        if v['gem']:
            print('     canvas %s pad %s' % (v['canvas'], v['pad']))
            print('     gem x', [round(g['x'], 1) for g in v['gem']], 'lineY %.1f' % v['gem'][0]['lineY'])
            print('     zones', [(z['lane'], round(z['x0'], 1), round(z['x1'], 1)) for z in v['zones']])
    print('pageerrors', out.get('_pageerrors'))


if __name__ == '__main__':
    main()
