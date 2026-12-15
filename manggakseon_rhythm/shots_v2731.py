#!/usr/bin/env python3
"""v27.34 — 4방식 화면 캡처(판정선 근처에 노트가 여러 칸에 퍼진 순간)."""
import os
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/ToRi_Town/index.html'
OUT = '/workspace/downloads/'

SETUP = r"""
async ([inst, style, song, t]) => {
  rhInit();
  rhStart(inst, 'show', style, song);
  RH.useAudio = false;
  window.__VT = t;
  window.rhSongTime = () => window.__VT;
  RH.running = true; RH.ended = false; RH.open = true;
  RH.notes.forEach(n => { n.judged = false; n.hit = false; n.holding = false; });
  return {board: RH.board, near: RH.notes.filter(n => Math.abs(n.t - t) < 3).length};
}
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        pg.goto('file://' + ROOT)
        pg.evaluate("() => localStorage.setItem('pixelmusic.profile.v3', JSON.stringify({name: '다롱'}))")
        pg.reload()
        pg.wait_for_timeout(1000)
        pg.add_style_tag(content='#entry{display:none!important}.modal,.modal-bg,.overlay,#hud,#topbar{display:none!important}')
        for inst, style, t, name in (('bass', 'tile', 33.6, 'v27_34_shot_tile.png'),
                                     ('guitar', 'fret', 33.6, 'v27_34_shot_fret.png'),
                                     ('drums', 'mix', 33.6, 'v27_34_shot_mix.png'),
                                     ('mic', 'star', 33.6, 'v27_34_shot_star.png'),
                                     ('bass', 'star', 62.0, 'v27_34_shot_star_bass.png')):
            info = pg.evaluate(SETUP, [inst, style, 'manggak', t])
            pg.wait_for_timeout(450)
            disp = pg.evaluate("() => getComputedStyle(document.getElementById('entry')).display")
            box = pg.query_selector('#rhCanvas').bounding_box()
            pg.screenshot(path=OUT + name, clip=box)
            print('saved', name, info, 'entry=%s' % disp, {k: round(v) for k, v in box.items()})
        b.close()


if __name__ == '__main__':
    main()
