# ToRi_Town v27.8 — 2026-12-13

다롱 님 (점프 중 스크린샷 `attachments/2026-12-13/IMG_3549-…jpg` 와 함께):
- "점프하면 닉네임이 캐릭터 몸통을 가려!"

## 1. 🦘 점프할 때 이름표·말풍선도 몸과 함께 오른다

- 원인: 몸은 `spr5Draw` 에서 `y0 - jz` 로 **월드 좌표에서 z 만큼** 들리는데,
  이름표(`drawNameTag`)·말풍선(`drawBubble`)은 `w2s(x, y)` 의 **땅 높이**에 그대로 붙어 있었다.
  → 공중에서 이름표가 몸통(가슴)에 걸렸다.
- 수정: `drawOverlay` 안에서 점프 높이를 **화면 픽셀로** 환산해 같이 올린다.
  `const liftOf = (z) => Math.max(0, +z || 0) * cam.zoom;`
  - 내 캐릭터: `drawNameTag(…, sp.y - chPx - 3 - playerLift, …)` — `playerLift = Busk.sheet ? 0 : liftOf(player.z)`
  - 다른 온라인 유저: `qLift = (q.perfT || 0) > 0 ? 0 : liftOf(q.z)` — 이름표·말풍선(`q.bubble`) 둘 다
  - 내 말풍선(`state.bubbles`, 이모트·채팅 💬): `sp.y -= chPx + 6 + (peer ? liftOf(peer.z) : playerLift)`
  - 화면 밖 컬링(`sp0.y - chPx - qLift`)도 같은 값으로 맞춰, 화면 위로 떠 있을 때 이름표가 갑자기 사라지지 않는다.
- `z×zoom` 인 이유: 몸의 들림은 월드 픽셀(`drawImage(…, y0 - jz)`)이고 화면은 `dpr×zoom` 변환이라,
  화면에서의 들림은 `z×cam.zoom` 이다. 캐릭터 화면 높이(`charScreenH()*cam.zoom`)와 같은 좌표계라
  **머리 위 간격(3px)이 점프 내내 그대로** 유지된다.
- 연주 중(`Busk.sheet`, 원격은 `perfT>0`)은 기타 그림(`perfDraw`)이 z 를 쓰지 않아 몸이 그대로이므로
  이름표도 땅에 붙여 둔다 — 그릴 때와 같은 기준.
- 표정(이모트)은 스프라이트 안에 구워져 있어 몸과 함께 움직인다(따로 손댈 것 없음).
- 시트·캐릭터 그림·코디(`c1`·`c2`, `c3`·`c4` `hide: 1` 유지)·서버·RPC·음원은 그대로.

## 검수 (헤드리스 크롬, Supabase/WebSocket 차단 상태 = 싱글 플레이)

이름표(UI 캔버스)와 캐릭터 머리 위(게임 캔버스)의 y 를 픽셀로 재서 비교했다. 폰 390×844, `cam.zoom` 2.05, 실측 점프 정점 `player.z` = 28.63.

| 항목 | v27.7 (이전) | v27.8 (지금) |
|---|---|---|
| `z=0` 이름표 위쪽 y (CSS) | 356.5 | 356.5 (같음) |
| `z=7` (7×2.05=14.4) | 356.5 (안 움직임) | 342.0 (−14.5) |
| `z=14` (28.7) | 356.5 | 328.0 (−28.5) |
| `z=21` (43.1) | 356.5 | 313.5 (−43.0) |
| `z=28.63` (58.7) | 356.5 | 298.0 (−58.5) |
| **라이브 빌드, 정점** 이름표 y (dev px) | 713–737 (안 움직임) | 596–620 |
| **라이브 빌드, 정점** 머리 위 y (dev px) | 627 | 627 (같음) |
| **이름표 ↔ 머리 틈** (dev px) | 지면 7 → 정점 **−110** (몸통을 덮음) | 지면 7 → 정점 **7** (그대로) |
| 정점에서 이름표와 머리 사이 | 몸통(가슴)을 덮음 | 3px 틈 유지 |
| 다른 유저(원격 캐릭터) z=24 | 얼굴을 덮음 | 머리 위로 따라 올라감 |
| 다른 유저 말풍선 z=24 | 머리 위 고정(몸과 어긋남) | 이름표 위로 함께 올라감 |
| 내 말풍선/이모트 점프 중 | 몸통을 덮음 | 이름표 위로 함께 올라감 |
| 앉기(이름표 숨김)·연주 중 | 그대로 | 그대로 |
| 콘솔/페이지 오류 | — | 없음 |

## 배포

- `DARONGMUN/ToRi_Town` `main` 커밋 `bb34ac3` → GitHub Pages 빌드 `built` (같은 커밋).
- 라이브 https://darongmun.github.io/ToRi_Town/ 에서 다시 열어 확인: 점프 정점에서 이름표와 머리 위가 같은 117px(dev) 올라가 틈 7px 유지,
  잡화점 코디는 `무스탕 세트`·`볼캡 세트` 두 종 그대로(`c3`·`c4` `hide: 1`), 페이지/콘솔 오류 없음.
- `work/ToRi_Town/index.html` = `work/pixel-music-world/index.html` (md5 동일). `work/v271/` 는 건드리지 않았다.
- 검수 중 WebSocket/REST 를 막고 돌려 Supabase 에는 아무것도 남기지 않았다(단일 플레이).

검수 이미지: `downloads/v27_8_jump_nametag.png` (이전↔지금 비교),
`downloads/v27_8_jump_nametag_peer.png` (다른 유저 + 말풍선),
`downloads/v27_8_jump_nametag_full.png` (폰 화면 전체),
`downloads/v27_8_jump_nametag_live.png` (배포된 라이브 빌드, 서 있을 때↔정점), `downloads/v27_8_jump_nametag_full.png` (폰 전체)
