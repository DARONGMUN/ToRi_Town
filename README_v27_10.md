# ToRi_Town v27.10 — 2026-12-13

다롱 님 요청 세 가지를 한 판에 담았다.

1. **🦘 점프로 벤치 같은 낮은 소품 뛰어넘기** (`#8889` — "아 점프할 때 지금 보면 의자같은 사물을 뛰어 넘어가는 효과 넣을 수 있나??")
2. **🎼 악보 도감 12곡 제목을 실제 원곡 제목의 한글 발음으로** (`#8913` — "별빛 아르페지오 같이 곡 제목과 연관 없는 제목들 카페 그린처럼 한글발음으로 바꿔줘!")
3. **✨ 조이스틱·`지금 N명` 패널의 흐림(backdrop-filter) 제거** (17:12 추가 요청 — `IMG_3555` 개구락지마을처럼 맑은 반투명)
4. **🧹 방명록의 테스트용 글 제거** (17:24 추가 요청 — "방명록도 유저가 아닌 테스트용은 지워줘!")

---

## 1. 🦘 낮은 소품 뛰어넘기

### 왜 `S.block` 만 바꾸면 안 됐나
이 마을의 충돌은 **그림에서 파생된다**(`deriveSolids` — 방을 한 번 더 그려 픽셀 알파 ≥200 인 칸을 solid 로).
그래서 `S.block(19,12,4,1)` 같은 타일 블록은 최종 충돌에 남지 않고, 벤치의 실제 충돌은 **벤치 그림(44×16 px) 자리**에만 생긴다.
→ 낮은 소품 표시도 **px 사각형(`S.blockLowPx`)으로 등록하고, 파생이 끝난 뒤 `S.applyLow()` 가
그 사각형 안의 solid 칸만 low 로 칠하는** 방식으로 맞췄다.

```js
S.low = new Uint8Array(S.cw * S.ch);      // solid 이면서 "낮은" 칸
S.blockLowPx(x, y, w, h)                  // 그림 자리 등록 (그리기 2회 호출은 키로 중복 제거)
S.applyLow()                              // deriveSolids 끝에서: 사각형 ∩ solid → low
```

### 통과 규칙
- `low` 칸은 **언제나 solid 이기도 하다**. 그래서 순간이동(`findFreeTile`)·악보 자리 고르기(`tileFreeIn`)·
  일어나기(`standUp`) 같은 다른 경로는 예전 그대로 막힌다. 오직 **걷기 판정만** 공중에서 low 를 무시한다.

```js
const JUMP_CLEAR_Z = 8;
function jumpingOver() { return (player.z || 0) > JUMP_CLEAR_Z; }
function blockedBox(x, y, clearLow) {
  ... if (!solidAtWorld(px0, py0)) continue;
      if (clearLow && lowAtWorld(px0, py0)) continue;   // 공중 — 낮은 소품은 넘는다
      return true; }
```

- 점프 꼭대기 z≈26, `z > 8` 구간이 점프 시간의 약 80%(0.42s / 0.51s) → **뛰면 넘고, 걸으면 막힌다**.
- 점프 중에도 **건물 벽·맵 경계·분수대·가로등·나무**는 solid 그대로라 막힌다(분수대 실측: 걸어서 285 → 점프해도 285, 통과 없음).

### 낮은 소품으로 등록한 것 (광장)
| 소품 | 그림 자리 | 비고 |
|---|---|---|
| 벤치 4개 (19.6·30.6 × 12.4·17.6) | 46×17 px | 의자 2인석 |
| 안내 표지판 (20,19) | 18×17 px | |
| 카페 탁자 (31.6, 19.4) | 30×26 px | 둥근 상판 ~ 발치까지 |

### 착지 정리 (끼임 방지)
넘어온 소품 **위에 그대로 내려앉았을 때** 가장 가까운 빈 발자리를 찾아 0.1초 남짓 미끄러져 나간다.

```js
settleAfterJump()  →  nearestFreeSpot(x, y)  →  player.unstick = {x, y}
updatePlayer()     →  unstick 목표까지 260 px/s 로 이동 후 해제
```

---

## 2. 🎼 악보 도감 12곡 제목

`name`(도감 카드 제목)만 실제 원곡 제목의 한글 발음으로 바꿨다. 카드 아래 `♪ 원제` 는 그대로 남겨 원제를 함께 볼 수 있다.
(`id`·`tr`·`place`·`hint`·멜로디는 손대지 않았다 — 저장된 도감·Supabase `town_sheet` 는 `sheet_key` 만 쓴다.)

| # | 원제 | 전 | 후 |
|---|---|---|---|
| 1 | GLEN NA MARA | 새벽 광장 | **글렌 나 마라** |
| 2 | UNBREAKABLE | 픽셀 펑크 | **언브레이커블** |
| 3 | Clowd | 분수 왈츠 | **클라우드** |
| 4 | Night City | 네온 로드 | **나이트 시티** |
| 5 | Sweet Pumpkin | 오후의 동요 | **스위트 펌킨** |
| 6 | Old Story | 오래된 이야기 | **올드 스토리** |
| 7 | Neev | 별빛 아르페지오 | **니브** |
| 8 | By the hearth | 뜨개 자장가 | **바이 더 하스** |
| 9 | Walking on the Snow | 아침 산책 | **워킹 온 더 스노우** |
| 10 | Cafe Green | 카페 그린 | 카페 그린 (그대로) |
| 11 | Magic dice | 앵콜! | **매직 다이스** |
| 12 | Dream Walk | 꿈길 산책 | **드림 워크** |

---

## 3. ✨ 조이스틱·`지금 N명` 패널 흐림 제거

- `#stickBase` — `backdrop-filter:blur(2px)` **삭제**, 어두운 녹색 판 → 맑은 반투명
  `radial-gradient(circle at 50% 40%, rgba(255,255,255,.34), rgba(255,255,255,.22) 72%)` + `2.5px solid rgba(255,252,240,.85)`.
- `#onlinePanel` — `backdrop-filter:blur(3px)` **삭제**, `background: rgba(24,22,20,.42)` + 둥근 모서리 12px + 크림 글자 `text-shadow`.
- 둘 다 뒤 타일이 **흐려지지 않고 그대로 비치며**, 캔버스가 움직일 때 잔상 없이 즉시 따라온다(개구락지마을 `IMG_3555` 참고).
- 남겨 둔 blur(움직이는 캔버스 위 HUD 가 아니라서 손대지 않았다): `#chatLog`(3px), `.modal`(2px), `.mt-daw-ctl button`(2px).

---

## 4. 🧹 방명록 샘플(니트냥·픽셀러버) 제거

- `MR_DEFAULT.book` → **`[]`** (새 기기·초기화된 방에는 샘플이 아예 생기지 않는다).
- 이미 그 기기 `localStorage`(`pixelmusic.miniroom.v1`)에 들어가 있던 그 두 건은 `MiniRoom.load()` 가
  **닉네임과 내용이 둘 다 정확히 같을 때만** 샘플로 보고 지우고, 정리된 값을 다시 저장한다.
  → 진짜 유저가 쓴 글, 그리고 닉네임만 같은 다른 글(`니트냥: 나도 기타 쳐요!`)은 그대로 남는다.
- 서버 방명록(`public.town_miniroom_guestbook`)에는 손대지 않았다 — 확인해 보니 테스트 글이 없고
  실제 글 1건(`아둔토리다스` ← `배토리` "하이하이", 2026-12-13 14:49 KST)뿐이라 그대로 두었다.

검수: 새 기기 → `book: []` · 방명록 칸에 "아직 방명록이 비어 있어요 — 첫 한마디를 남겨 보세요!",
샘플 2건 + 실제 글 1건이 있던 기기 → `[아둔토리다스: 하이하이]` 만 남고 localStorage 도 같이 정리,
닉네임만 같은 실제 글 → 그대로 유지. 콘솔 오류 0.

## 검수 (헤드리스 크롬 390×844 · WebSocket/REST 차단 = 싱글 플레이)

| 확인 | 결과 |
|---|---|
| 걸어서 벤치 앞 | 발 y **199** 에서 멈춤 (벤치 윗변 200) |
| 점프하며 아래로 | y 205(벤치 위), z **26.6** → 착지 y **226** (벤치 끝 211 **반대편**), `blocked=false` |
| 분수대(높은 구조물) | 걸어서 285 → 점프해도 **285**, 통과 없음 |
| 벤치 위에 착지 | y 203 → 착지 후 **y 199**(가장 가까운 빈 바닥), `blocked=false`, unstick 잔여 없음 |
| `#stickBase` computed | `backdropFilter: none`, `webkitBackdropFilter: none` |
| `#onlinePanel` computed | `backdropFilter: none`, `backgroundColor: rgba(24,22,20,0.42)` |
| 도감 12곡 | 12장 모두 한글 발음 + `♪ 원제` (표와 일치) |
| 방 8곳 × 화면 4종(390×844·844×390·1280×720·390×640) | 콘솔/페이지 오류 **0**, 점프 후 z=0·끼임 없음 |

낮은 소품 6개 전수 검사 (걸으면 막히고 점프하면 반대편):

| 소품 | 걸어서 | 점프 |
|---|---|---|
| 벤치 좌상 / 우상 | 199 에서 멈춤 | 223 으로 착지 (벤치 끝 212 반대편) |
| 벤치 좌하 / 우하 | 283 에서 멈춤 | 308 로 착지 (벤치 끝 296 반대편) |
| 표지판 (x 322–338) | 317 에서 멈춤 | x 360 으로 착지 |
| 카페 탁자 (x 496–519) | 493 에서 멈춤 | x 540 · y 308 그대로 착지 |
| 잡화점 `c3`·`c4` | `hide: 1` 그대로 |

검수 이미지: `downloads/v27_10_jump_bench.png` (①막힘 ②벤치 위 공중 ③반대편 착지),
`downloads/v27_10_sheets_titles.png` (도감 12곡),
`downloads/v27_10_hud_noblur.png` (조이스틱·지금 1명 — 뒤 타일 선명).

## 배포
- `DARONGMUN/ToRi_Town` `main` **v27.10** 커밋 → GitHub Pages `built`.
- `work/ToRi_Town/index.html` = `work/pixel-music-world/index.html` (md5 동일). `work/v271/` 는 그대로.
- 검수 중 WebSocket/REST 를 막고 돌려 Supabase 에는 아무것도 남기지 않았다.
