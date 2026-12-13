# ToRi_Town v27.9.1 — 2026-12-13

다롱 님 (아이폰 사파리 스크린샷 `attachments/2026-12-13/IMG_3552-…jpg`):
- "채팅 입력 후 보내기를 누르면(키보드가 닫힌 뒤에도) 조이스틱·액션·점프·이모트 버튼이
  화면 위쪽(미니맵/리프/이모트 위치)까지 올라간 채로 내려오지 않는다!"

이번 판은 v27.9(뜨개 전시판 샘플 3점 삭제) 위에 얹은 긴급 수정이다.

## 1. 💬 원인 — `--dock` 이 "채팅창 높이"가 아니라 "화면 밑에서 잰 거리"였다

- 조이스틱·액션·점프·이모트는 모두 `bottom:calc(var(--dock) + …)` 로 떠 있다.
  `updateChatDock()` 이 그 값을 `dock = vh - bar.getBoundingClientRect().top` 으로 계산했다.
- 이 식은 **채팅창 높이 + 화면 아래 여백**을 재는 식이라, `rect.top` 이 줄어드는 순간
  (아이폰 사파리가 입력창에 포커스를 주며 페이지/visual viewport 를 밀어 올릴 때) 줄어든 만큼이
  그대로 `--dock` 에 더해진다. 실측으로 340px 밀리면 dock 이 72 → 412px 이 된다.
- 키보드가 닫혀도 `bar` 의 크기는 그대로라 `ResizeObserver` 가 울리지 않고, blur·전송 뒤에
  다시 재는 코드도 없어서 **한 번 밀린 값이 그대로 남았다**(스크린샷의 상태).
- 아이폰 사파리는 `#chatInput` 글자가 16px 미만이면 포커스 때 **자동 줌**을 걸어
  visual viewport 를 더 어긋나게 만든다. 이 코드의 입력창은 12px 이었다.

## 2. 고친 것

- `updateChatDock()` 을 `dock = Math.min(chatBar.offsetHeight + 10, 상한)` 으로 바꿨다.
  - `offsetHeight` 는 스크롤·visual viewport·키보드와 무관한 **채팅창 자체의 높이**라,
    화면이 밀려도 값이 변하지 않는다.
  - 상한 `cap = min(vh×0.40, vh−300)` — 채팅 로그가 아무리 길어도 조이스틱이 화면 위쪽 40%를
    넘어 미니맵·리프·이모트 HUD 를 덮지 않는다.
- `resetLayoutScroll()` · `refreshChatDock()` · `refreshChatDockSoon()` 추가:
  밀린 `scrollY`/`scrollTop` 을 0 으로 되돌리고 `--dock` 을 다시 잡는다.
  **즉시 + requestAnimationFrame + 120ms + 350ms** 네 번.
- 부르는 곳: `#chatInput` `focus` / `blur`, `Chat.send()` 전송 직후, `window` `scroll`,
  `resize`, `orientationchange`, `visualViewport` 의 `resize`·`scroll`.
- `#chatInput` 글자 크기 **12px → 16px**(`padding` 8px→6px 로 높이는 그대로).
  iOS 자동 줌이 걸리지 않는다.
- 뜨개방 샘플 삭제(v27.9)와 무관한 부분(캐릭터·코디 `c3`·`c4` `hide: 1`·서버·음원·전시판 로직)은 그대로.

## 검수 (헤드리스 크롬 390×844, Supabase/WebSocket 차단 = 싱글 플레이)

사파리의 "포커스 때 화면이 340px 밀림"을 `#chatBar` 를 340px 위로 옮기고 `scroll`·`visualViewport scroll`
이벤트를 쏴서 재현했다.

| 시점 | `--dock` | 채팅창 높이 | 조이스틱 아래끝 ↔ 채팅창 위 | 점프 버튼 위 |
|---|---|---|---|---|
| 채팅 펼침(로그 없음) | 72px | 62px | 46px 위 | 630px |
| 채팅 접음 | **0px** | 20px | — | 702px |
| 포커스 + 340px 밀림 (이전 코드였다면 412px) | **72px** | 62px | 46px 위 | 630px |
| `보내기` → 키보드 닫힘(밀림 해제·blur·resize) | **109px** | 99px | 46px 위 | 593px |
| 로그 4줄 더 쌓인 뒤 | **148px** | 138px | 46px 위 | 554px |
| 다시 접음 | **0px** | 20px | — | 702px |

- 조이스틱·액션·점프 모두 채팅창 바로 위에서 멈추고, 미니맵(아래끝 87px)보다 아래에 있다.
- `#chatInput` 계산 글자 크기 **16px**.
- 콘솔/페이지 오류 0.

## 배포

- `DARONGMUN/ToRi_Town` `main` 커밋 `d4bd166` → GitHub Pages 빌드 `built`(같은 커밋).
- 라이브 https://darongmun.github.io/ToRi_Town/ `index.html` 이 로컬과 **바이트 동일**(2,000,411 bytes).
- 라이브에서 다시 열어 확인: 뜨개 전시판 `0점 전시 중`·카드 0장, 채팅 펼침 `--dock` 72px →
  340px 밀림에도 72px → `보내기`·키보드 닫힘 뒤 109px(채팅창 99px+10)로 내려앉음,
  조이스틱 아래끝 691px ↔ 채팅창 위 736.7px(46px 틈), 입력창 16px, 페이지/콘솔 오류 0.
- 화면 크기 390×844 · 390×640 · 844×390 · 1280×720 모두 오류 0(가로모드는 상한 90px 로
  채팅창과 18px 틈). 잡화점 코디 `무스탕`·`볼캡` 두 종 그대로(`c3`·`c4` `hide: 1`).
- `work/ToRi_Town/index.html` = `work/pixel-music-world/index.html` (md5 동일).
- `work/v271/` 는 건드리지 않았다.
- 검수 중 WebSocket/REST 를 막고 돌려 Supabase 에는 아무것도 남기지 않았다(단일 플레이).

검수 이미지: `downloads/v27_9_chat_hud_fix.png` (배포된 라이브 빌드, 전송·키보드 닫힘 뒤 정상 하단 위치),
`downloads/v27_9_chat_hud_fix_local.png` (로컬 빌드 같은 장면),
`downloads/v27_9_chat_hud_fix_long.png` (로그가 길어진 뒤),
`downloads/v27_9_knit_clean_live.png` (라이브 뜨개 전시판 — 샘플 0점).
