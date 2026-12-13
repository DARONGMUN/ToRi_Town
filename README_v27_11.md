# ToRi_Town v27.11 — 2026-12-13

다롱 님 요청 한 가지: **악보를 연주할 때 화면에 뜨는 문구를 곡의 영어 원제목 하나로.**

> "악보 연주 시 곡 제목만 표시 (안내 문구 제거)" → 추가 지시 "영어 원제목으로!"

---

## 1. 연주 시작할 때 — 안내 문구를 걷고 제목만

### 전 (v27.10)
```js
toast('🎼 「' + sheet.name + '」 연주 · ♪ ' + sheetSongTitle(sheet) + ' · 이동하면 멈춰요', 2900);
```
→ `🎼 「카페 그린」 연주 · ♪ Cafe Green · 이동하면 멈춰요`

### 후 (v27.11)
```js
toast('♪ ' + sheetSongTitle(sheet), 2900);
```
→ `♪ Cafe Green`

- `sheet.name`(한글 발음 제목)은 연주 중 화면에서 빠졌다. `sheetSongTitle()` 이 돌려주는 **영어 원제목**(`sheet.song`)만 남는다.
- "연주", "이동하면 멈춰요" 같은 안내는 전부 제거.

## 2. 연주 멈출 때 — 토스트 없음

```js
// v27.11 — 연주를 멈출 때도 안내 토스트를 띄우지 않는다
// (전: if (!silent) toast('🎵 연주를 멈췄어요', 1600);)
```
`Busk.stop()` 은 이제 조용히 끝난다. 곡이 자연히 끝나도(`BuskAudio.onEnd` → `Busk.stop(true)`) 같은 경로라 안내가 뜨지 않는다.

## 3. 이웃이 연주할 때 — 제목만, 영어로

```js
// 전
Perf.send({ kind: 'busk', track: ..., title: sheet.name });
toast('🎶 ' + nick + ' 님이 「' + d.title + '」을 연주해요', 2200);

// 후
Perf.send({ kind: 'busk', track: ..., title: sheetSongTitle(sheet) });
toast('🎶 ' + nick + (d.title ? ' · ♪ ' + d.title : ''), 2200);
```
멀티에서 다른 사람이 악보를 연주할 때도 `🎶 배토리2 · ♪ Cafe Green` 처럼 **영어 원제목만** 뜬다.

## 4. 그대로 둔 것

- **악보 도감 카드 목록의 한글 발음 제목**(`글렌 나 마라`, `카페 그린` …)과 그 아래 `♪ GLEN NA MARA` 줄 — 다롱 님이 "도감 카드 목록의 한글 발음 제목은 그대로 유지"라고 했다.
- 악보를 처음 주울 때 뜨는 `🎼 악보를 찾았어요 — 「카페 그린」 (10/12)` 토스트 — 연주 안내가 아니라 **획득 알림**이고, 곧바로 `Busk.start()` 의 제목 토스트로 바뀐다.
- 캐릭터 머리 위 말풍선은 원래부터 연주 중에 띄우지 않는다(v19.4 — 얼굴을 가려서).
- `#buskPill` · `#buskCard` CSS 와 `paintBuskCard()` 스텁은 지금 화면에 쓰이지 않는(v14 시절) 잔여 코드라 손대지 않았다.

---

## 검수 (390×844 · dsf 2 · 오프라인, Supabase 쓰기 없음)

| 확인 | 결과 |
|---|---|
| 도감 `▶ 연주하기` 탭 → 토스트 | `♪ Cafe Green` ✅ |
| `__pxw.busk.start(allSheets[0])` | `♪ GLEN NA MARA` ✅ |
| `allSheets[8]` | `♪ Walking on the Snow` ✅ |
| `Busk.stop()` 뒤 토스트 | 뜨지 않음 ✅ |
| 도감 카드 12장 한글 제목 | 그대로 ✅ (`글렌 나 마라 \| ♪ GLEN NA MARA` …) |
| pageerror | 0 ✅ |

- 검수 이미지: `downloads/v27_11_busk_title_only.png` (연주 중 `♪ Cafe Green` 만 보이는 화면), `downloads/v27_11_sheets_still_korean.png` (도감 한글 제목 유지)
- `work/pixel-music-world/index.html` 도 같은 내용으로 동기화했다. `c3`(별 비니 세트)·`c4`(헤드폰 세트) `hide: 1` 유지 확인.
