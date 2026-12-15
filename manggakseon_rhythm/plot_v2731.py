#!/usr/bin/env python3
"""v27.34 비교 이미지 — downloads/v27_34_manggak_superstar_fix.png"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import matplotlib.image as mpimg
import numpy as np

FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
fm.fontManager.addfont(FONT)
plt.rcParams['font.family'] = fm.FontProperties(fname=FONT).get_name()
plt.rcParams['axes.unicode_minus'] = False

B = '/workspace/work/ToRi_Town/manggakseon_rhythm/'
old = json.load(open(B + 'style_charts_v2730.json'))
new = json.load(open(B + 'style_charts_v2731.json'))['charts']
PARTS = ['bass', 'guitar', 'drums', 'mic']
PNAME = {'bass': '베이스', 'guitar': '일렉', 'drums': '드럼', 'mic': '보컬'}
STYLES = ['tile', 'fret', 'mix', 'star']
SNAME = {'tile': '타일\n4칸', 'fret': '6프렛\n6칸', 'mix': '믹스\n12패드', 'star': '슈퍼스타\n5칸'}
CELLS = {'tile': 4, 'fret': 6, 'mix': 12, 'star': 5}


def hist(arr, style):
    k = CELLS[style]
    cells = [(n['pad'][1] * 4 + n['pad'][0]) if style == 'mix' else n['lane'] for n in arr]
    return [cells.count(i) for i in range(k)]


fig = plt.figure(figsize=(15.5, 13.2), facecolor='white')
gs = fig.add_gridspec(3, 3, height_ratios=[1.05, 1.0, 1.0], hspace=0.42, wspace=0.28,
                      left=0.06, right=0.97, top=0.93, bottom=0.05)
fig.suptitle('「망각선」 슈퍼스타 칸 분산 + 16조합 판정·싱크 개선 — v27.30 → v27.34',
             fontsize=18, fontweight='bold', y=0.975)

# ---- (0,0)(0,1) 슈퍼스타 레인 분포 전/후
for idx, (src, title, col) in enumerate(((old, '전 — 한 칸에 77개, 가운데 칸 0개', '#b23b3b'),
                                         (new, '후 — 네 파트 모두 48·48·48·48·48', '#2f7d4f'))):
    ax = fig.add_subplot(gs[0, idx])
    x = np.arange(5)
    w = 0.2
    for k, p in enumerate(PARTS):
        h = hist(src[p]['star'], 'star')
        ax.bar(x + (k - 1.5) * w, h, w, label=PNAME[p], alpha=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(['1칸', '2칸', '3칸', '4칸', '5칸'])
    ax.set_ylim(0, 88)
    ax.set_ylabel('노트 수')
    ax.set_title(title, fontsize=12, color=col, fontweight='bold')
    ax.grid(axis='y', alpha=0.25)
    ax.legend(fontsize=8, ncol=4, loc='upper center')
ax = fig.add_subplot(gs[0, 2])
img = mpimg.imread('/workspace/downloads/v27_34_shot_star.png')
ax.imshow(img)
ax.axis('off')
ax.set_title('슈퍼스타 화면 — 노트가 다섯 칸에 퍼져 내려온다', fontsize=11)

# ---- (1,0)(1,1) 16조합 편차 heatmap
for idx, (src, title) in enumerate(((old, '전 — 칸 편차(최다−최소), 빨강일수록 몰림'),
                                    (new, '후 — 편차 0~2 (12패드 포함)'))):
    ax = fig.add_subplot(gs[1, idx])
    M = np.array([[max(hist(src[p][s], s)) - min(hist(src[p][s], s)) for s in STYLES] for p in PARTS])
    im = ax.imshow(M, cmap='RdYlGn_r', vmin=0, vmax=77, aspect='auto')
    ax.set_xticks(range(4)); ax.set_xticklabels([SNAME[s] for s in STYLES], fontsize=9.5)
    ax.set_yticks(range(4)); ax.set_yticklabels([PNAME[p] for p in PARTS], fontsize=10)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, '%d' % M[i, j], ha='center', va='center', fontsize=11,
                    color='white' if M[i, j] > 40 else 'black', fontweight='bold')
    ax.set_title(title, fontsize=12, fontweight='bold')
    fig.colorbar(im, ax=ax, shrink=0.8)
ax = fig.add_subplot(gs[1, 2])
img2 = mpimg.imread('/workspace/downloads/v27_34_shot_tile.png')
ax.imshow(img2); ax.axis('off')
ax.set_title('피아노 타일 — 네 칸 60·60·60·60', fontsize=11)

# ---- (2,0) 싱크 오차
ax = fig.add_subplot(gs[2, 0])
rows = [('베이스', 19.2, 1.7, 52, 90), ('일렉', 26.0, 2.1, 41, 84),
        ('보컬(노래)', 22.8, 2.4, 44, 94), ('드럼 킥', 5.1, 0.3, 91, 100),
        ('드럼 스네어', 3.7, 1.7, 95, 100), ('드럼 햇', 7.0, 0.4, 89, 98)]
y = np.arange(len(rows))
ax.barh(y - 0.19, [r[1] for r in rows], 0.36, color='#b23b3b', label='전 v27.30')
ax.barh(y + 0.19, [r[2] for r in rows], 0.36, color='#2f7d4f', label='후 v27.34')
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], fontsize=10)
ax.invert_yaxis()
ax.set_xlabel('실제 스템 어택과의 오차 중앙값 (ms, 낮을수록 좋음)')
ax.set_title('노트 시각 ↔ 실제 음원 어택', fontsize=12, fontweight='bold')
for i, r in enumerate(rows):
    ax.text(33.0, i, '±20ms 안: %d%% → %d%%' % (r[3], r[4]), va='center', fontsize=9.5)
ax.set_xlim(0, 40)
ax.legend(fontsize=9)
ax.grid(axis='x', alpha=0.25)

# ---- (2,1) 판정 적중률
ax = fig.add_subplot(gs[2, 1])
labels = ['완벽한 손\n(정확한 칸·정확한 시각)', '사람 손\n(±30ms·10% 칸 실수)']
before = [100.0, 94.5]
after = [100.0, 99.9]
x = np.arange(2)
ax.bar(x - 0.18, before, 0.36, color='#b23b3b', label='전 v27.30')
ax.bar(x + 0.18, after, 0.36, color='#2f7d4f', label='후 v27.34')
for i in range(2):
    ax.text(x[i] - 0.18, before[i] + 0.6, '%.1f%%' % before[i], ha='center', fontsize=10)
    ax.text(x[i] + 0.18, after[i] + 0.6, '%.1f%%' % after[i], ha='center', fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=9)
ax.set_ylim(88, 102)
ax.set_ylabel('16조합 판정 적중률 (%)')
ax.set_title('4파트 × 4방식 터치 판정 (헤드리스 390×844)', fontsize=12, fontweight='bold')
ax.legend(fontsize=9, loc='lower right')
ax.grid(axis='y', alpha=0.25)

# ---- (2,2) 요약
ax = fig.add_subplot(gs[2, 2])
ax.axis('off')
txt = (
    '고친 것\n'
    '· 칸 배치: 음높이 순위를 칸 수로 등분 + 같은 칸 0.19초 금지\n'
    '   → 4칸 60·60·60·60 / 6칸 40×6 / 5칸 48×5 / 12패드 20×12\n'
    '   (bass 6프렛은 0·77·76·0 → 40×6, 슈퍼스타 가운데 칸 0 → 48)\n'
    '· 싱크: 격자점 → 실제 어택(±70ms 안, 어택 시작점)에 붙임\n'
    '   + 파트(드럼은 클래스)별 계통 오차를 0으로\n'
    '   → 어택 오차 중앙 19~26ms → 0.3~2.4ms\n'
    '· 판정: 슈퍼스타 칸을 손가락이 닿은 칸 버튼으로 읽고,\n'
    '   무대의 노트를 직접 눌러도 판정. 한 칸 옆 실수는 GOOD으로 구제.\n'
    '· 헛탭·롱노트·두 손가락·320px 폭 모두 확인, JS 오류 0건'
)
ax.text(0.0, 0.98, txt, va='top', ha='left', fontsize=10.5, linespacing=1.55)

fig.savefig('/workspace/downloads/v27_34_manggak_superstar_fix.png', dpi=110, facecolor='white')
print('saved /workspace/downloads/v27_34_manggak_superstar_fix.png')
