# ToRi_Town v25.1 · 리듬게임 4건 · 작업실 드럼 좌표 · 캐릭터 잔여 정리

라이브: https://darongmun.github.io/ToRi_Town/  ·  저장소 `DARONGMUN/ToRi_Town` `main`
로컬 원본: `work/pixel-music-world/` (소스 `src22/`, 빌드 `python3 build22.py` → `index.html`)

## 1. 공연장 리듬게임 (`src22/rhythm.js`)

- **드럼 시작 지연 제거** — `RH_LEAD_BY_INST = {drums:0.45, mic:0.9, bass:2.5, guitar:2.5}`.
  드럼은 링이 스스로 0.55초에 걸쳐 수렴하므로 0.45초부터 바로 노트가 나온다(첫 노트 0.943초,
  예전에는 2.5초 이후만 남겨서 한동안 빈 화면이었다).
- **보컬 첫 노트 등장 시간 앞당김** — 낙하 속도(`RH_APPROACH` 2.45초)는 그대로 두고 리드만
  0.9초로 낮췄다. 2.45초 낙하이므로 시작 순간에 이미 첫 노트가 화면 ⅓ 지점에 떠 있다.
- **일렉·보컬 노트를 드럼·베이스와 같은 반투명 네온으로** — `rhNeonTile()` (6칸 지판) 과
  보컬 보석(`rhDrawMic`)을 rgba 유리 본체 + 네온 글로우 테두리 + 흰 하이라이트로 다시 그렸다.
- **멜로디 싱크 세밀화** — `melodyLine()` 의 양자화를 고쳤다. 예전에는 모든 온셋을 16분음표
  격자(±126ms)로 밀어 넣어서, 격자에서 60%가량 벗어난 보컬·기타 온셋이 통째로 어긋났다.
  이제 **격자에서 45ms 이내일 때만** 격자에 붙이고, 그 밖의 싱커페이션은 검출된 실제 시각
  그대로 둔다(`stems/onsets.json` · `concert_onsets.js`).

## 2. 작업실 드럼 터치 좌표 (`src22/studio19.js`, `src22/style.css`)

- **원인**: 세로 폰에서 작업실이 90° 돌아가면 `.si-drumkit` 의 높이가 mount 뒤에 줄어드는데
  (녹음 바가 아래에 붙는다), 캔버스 버퍼는 mount 때 잰 814×294 그대로여서 CSS 가 814×255 로
  눌러 그렸다. → 사진·히트 판정·흰 파동이 서로 다른 좌표계(세로로 14% 어긋남)에 놓였다.
- **수정**: `resize()` 가 버퍼와 레이아웃 크기를 항상 같게 유지하고, `ResizeObserver` +
  rAF/120ms/420ms 정착 패스로 첫 프레임부터 맞춘다. `local()`·`paint()` 도 매번 재측정한다.
- **흰 파동**: 누른 지점에도 흰 링을 그리고(`DrumKit.tap`), 패드의 파동은 그 드럼의 타원 위에
  그대로 그린다 — 이제 손가락 자리와 울린 드럼을 눈으로 대조할 수 있다.
- **닫기 ✕ 잘림**: 회전 레이아웃의 `.si-wrap` 여백을 `6px 16px` 로, `.si-close`/`.si-exit` 를
  `min-height:42px` 로 키워 왼쪽 아래 글자가 잘리지 않는다.

## 3. 캐릭터 잔여 정리 (`tools251/fix_char251.py`)

- **연주·기본**: 그녀의 그림에서 티/어깨/바지가 한 덩어리로 어둡게 칠해져 있어 바지·어깨·소매가
  `hair` 로 구워져 있었다 → 몸통 안쪽(종이에 닿지 않는 곳)은 `tee`, 허리 아래는 `trousers` 코드로
  되돌렸다. 옷 안쪽 `hair` 0개.
- **기본 서기 6표정 · 기본 앉기 a/b/c**: 옷 안쪽에 박힌 머리색 점을 옷 코드로 치환, 닫힌 옷 구멍
  안의 머리색도 전부 옷 코드로(`hole_hair`), 떨어져 떠 있는 검은 점 제거(`drop_floating`).
- **연주·볼캡 이마**(IMG_3429): 캡 챙 아래 이마가 종이 흰색으로 구워져 있었다 → 얼굴이 둘러싼
  흰 덩어리만 피부(`#f9dcc0`)로 되돌렸다(별·하이라이트는 그대로).
- **굵은 도트 외곽선**: 실루엣 링을 3px 급으로(`distance<=3.4 & 국소 두께>=4.2`), 머리카락 안쪽
  **주요 갈래선(25px 이상)** 을 1px 더 두껍게 그어 노랑 머리에서도 선이 살아나게 했다.
- **ToRi FIGHT 발차기**: `poseOf()` 가 kick·승룡(dp)·초필에 `kick` 스프라이트를 그린다(예전엔
  펀치 그림). 목 뒤 머리 가닥은 이미 `A/B`(hair) 코드라 염색을 따라간다(데이터 확인).

## 검증

- `python3 tools251/drumcheck.py` — 390×844(회전)에서 SNARE·CRASH·FLOOR 중앙을 눌러 각각 그
  드럼이 울리고 흰 링이 그 드럼 위에 찍히는 컷 → `downloads/v25_1_drum_hit_check.png`
- `python3 tools251/rhythmcheck.py` — 일렉·보컬 반투명 네온 + 드럼/보컬 즉시 시작 →
  `downloads/v25_1_rhythm_neon.png`
- `python3 tools251/charsheet251.py` — `downloads/v25_1_char_check.png`, `downloads/v25_1_perf_basic.png`
- 로컬·라이브 콘솔 에러 0, `<title>ToRi_Town v25.1 · 픽셀 음악 마을`
