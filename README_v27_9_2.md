# ToRi_Town v27.9.2 — 2026-12-13

다롱 님 스크린샷 두 장:
- `IMG_3552` — 전송 후 키보드가 닫혀도 조이스틱·액션·점프가 화면 위(미니맵 자리)에 붕 떠 있음.
- `IMG_3554` — 키보드가 올라오면 `채팅하기` 입력창·`보내기` 버튼이 **키보드 뒤로 가려짐**.

v27.9.1 에서 `--dock` 이 키보드 높이를 먹던 것은 고쳤고, 이번 판은 남은 절반 —
**키보드가 올라온 동안 채팅 바를 키보드 바로 위로 올리는 일** — 을 붙였다.

## 1. ⌨️ `visualViewport` 로 키보드 높이(`--kb`) 추적

```js
function chatKeyboardHeight() {
  const vv = window.visualViewport;
  if (!vv) return 0;
  const lay = Math.max(innerHeight, document.documentElement.clientHeight);
  const kb = Math.round(lay - vv.height - vv.offsetTop);
  if (!isFinite(kb) || kb < 80) return 0;      // 주소창 미세 변화는 0
  return Math.min(kb, Math.round(lay * 0.62)); // 비정상 값 상한
}
```

- `updateChatDock()` 이 이 값을 `--kb` 로 넣고, `#chatBar` 의 `bottom` 을
  `calc(8px + env(safe-area-inset-bottom) + var(--kb))` 로 바꿨다(가로모드 `12px` 도 같은 식).
  → 키보드가 올라오면 채팅 입력창·`보내기`·`채팅 접기` 가 **키보드 바로 위**에 선명하게 보인다.
- `vv.offsetTop` 까지 빼므로 사파리가 화면을 밀어 올린 경우에도 키보드 윗변에 딱 붙는다
  (예: `vv.height 500·offsetTop 120` → kb 224, 키보드 윗변 620 에 채팅 바 아래끝 612).
- 키보드가 닫히면(`kb = 0`) `--kb` 0 → 채팅 바가 원래 자리로 돌아온다.

## 2. 조이스틱·액션·점프는 키보드 높이를 절대 먹지 않는다

- `--dock`(버튼이 채팅창 위로 올라가는 높이)은 **채팅 바 자체의 `offsetHeight` + 10** 만 쓴다.
  `--kb` 는 `--dock` 계산에 들어가지 않는다 — 키보드가 열렸다 닫혀도 버튼이 누적해서 떠오르지 않는다.
- 상한은 `min(화면높이×0.40, 화면높이−300)` — 로그가 길어져도 미니맵·리프·이모트 HUD 를 덮지 않는다.
- 키보드가 올라온 동안 채팅 바가 이모트 줄 자리로 올라오므로 `body.kb-open` 일 때 이모트는
  `opacity:0`·`pointer-events:none` 으로 숨겼다(키보드가 내려가면 바로 다시 보인다).

## 3. 밀린 화면·늘어진 값 되돌리기

- `resetLayoutScroll()` 이 `scrollY`·`scrollTop` 을 0 으로 되돌리고,
  `refreshChatDockSoon()` 이 **즉시 + rAF + 100ms + 300ms** 네 번 다시 잰다.
- 부르는 곳: `#chatInput` `focus`/`blur`, `Chat.send()` 직후, `window` `scroll`·`resize`·
  `orientationchange`, `visualViewport` `resize`·`scroll`.
- `#chatInput` 글자 16px(iOS 자동 줌 방지)은 v27.9.1 그대로.

## 검수 (헤드리스 크롬 390×844, Supabase/WebSocket 차단 = 싱글 플레이)

Chromium 에는 아이폰 키보드가 없으므로 `window.visualViewport` 를 `height`·`offsetTop` 만 가진
객체로 바꿔 끼우고 `resize` 를 쏘아 키보드 열림/닫힘을 재현했다.

| 상황 | `--kb` | 채팅 바 아래끝 | 입력창 아래끝 | `--dock` | 조이스틱 |
|---|---|---|---|---|---|
| 키보드 없음 | 0px | 836 | 836 | 72px | 628–728 |
| 키보드 열림(vv 500) | **344px** | **492** | 492 | 72px (그대로) | 628–728 (그대로) |
| 키보드 열림 + 120px 밀림(vv 500·offsetTop 120) | **224px** | **612** (키보드 윗변 620) | 612 | 72px | 628–728 |
| 키보드 닫힘 + blur | **0px** | 836 | 836 | 72px | 628–728 |

- 키보드 열림 상태에서 `채팅하기`·`보내기` 가 키보드 윗변보다 위(=보이는 영역)에 있다.
- 키보드가 열렸다 닫혀도 `--dock` 이 72px 에서 움직이지 않는다(키보드 높이 누적 없음).
- 키보드 닫힘 뒤 조이스틱·액션·점프가 원래 하단 위치(조이스틱 628–728)로 돌아온다.
- `scrollY` 는 모든 단계에서 0.
- 340px 밀림 재현·로그가 길어진 뒤·가로모드(844×390, dock 상한 90px)·390×640·1280×720 모두
  콘솔/페이지 오류 0, 잡화점 코디 `무스탕`·`볼캡` 두 종 그대로(`c3`·`c4` `hide: 1`).

## 배포

- `DARONGMUN/ToRi_Town` `main` 커밋 `0ac674b` → GitHub Pages 빌드 `built`(같은 커밋).
- 라이브 https://darongmun.github.io/ToRi_Town/ `index.html` 이 로컬과 **바이트 동일**(2,001,778 bytes).
- 라이브에서 키보드 열림(vv 500)을 재현: `--kb` 344px · 채팅 바 아래끝 492(=키보드 윗변 500 보다 위) ·
  `--dock` 72px 그대로 · 이모트 `opacity 0`. 키보드 닫힘+blur: `--kb` 0px ·
  `--dock` 109px(채팅 로그 한 줄 99px+10) · 조이스틱 591–691 · 점프 593 · `scrollY` 0 · 오류 0.
- 화면 크기 390×844 · 390×640 · 844×390 · 1280×720 모두 오류 0(가로모드 dock 상한 90px).
- `work/ToRi_Town/index.html` = `work/pixel-music-world/index.html` (md5 동일). `work/v271/` 는 그대로.
- 검수 중 WebSocket/REST 를 막고 돌려 Supabase 에는 아무것도 남기지 않았다.

검수 이미지: `downloads/v27_9_chat_keyboard.png` (배포된 라이브, 키보드 열림 — 입력창·보내기가 키보드 위),
`downloads/v27_9_chat_keyboard_closed.png` (로컬, 키보드 닫힘 — 버튼 원위치),
`downloads/v27_9_chat_hud_fix.png` (배포된 라이브, 전송·키보드 닫힘 뒤 정상 하단),
`downloads/v27_9_chat_keyboard_local.png` (로컬 키보드 열림).
