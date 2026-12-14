# ToRi_Town v27.30 — 2026-12-15

다롱 님 `[#11088]` · `[#11117]`

> “헤드폰 480 비니 560으로!”
> “게임 들어갈 때 … 첫 화면에 곡 선택 누르면 기존에 있던 선택 란으로 … 괴인 망각선 Coming soon 이렇게 해놓고 괴인 누르면 기존 창 뜨고”
> “기록도 서버 공용 순위표에 넣어줘!”
> “잡화점도 집 외관 코디 염색 뱃지 이렇게 두고 선택하면 그 창으로 가게끔! … 게임방 선택창 느낌 그대로”
> “게임방 건물 이름이 Tori’s pick던데 GAME ZONE 으로 바꿔줘!”

---

## 1. 🧥 코디 5종 최신판 · 잡화점 정식 오픈

| 코디 | 데이터 | 서기 | 앉기 | 연주 | 가격 |
|---|---|---|---|---|---|
| c0 기본 | `v2716_audit/out/fixed_c012_v11.json` `base` · `seat` | 6표정 | a/b/c | `perf.plain` | 기본(무료) |
| c1 무스탕 | 같은 파일 `outfit.m*` · `seatoutfit.m` · `perf.m` | 6표정 | a/b/c | 기타 | **560** |
| c2 볼캡 | 같은 파일 `outfit.b*` · `seatoutfit.b` · `perf.b` | 6표정 | a/b/c | 기타 | **480** |
| c3 별 비니 | `v2716_c3/c3_sprites_v3.json` + `v2720_perf/perf_nh_v3.json` | 6표정 | a/b/c | 기타 | **560** |
| c4 헤드폰 | `v2716/out/sprites2716_v2.json` + `v2720_perf/perf_nh_v3.json` | 6표정 | a/b/c | 기타 | **480** |

- **화남/당황 순서**: 게임은 `OUTFIT_EMO = { … shock: 3, angry: 4 … }` 로 읽는다. 시트 데이터는
  무스탕(m)·볼캡(b)만 3번이 화남, 4번이 당황이라 **데이터에서 m3↔m4, b3↔b4 를 맞바꿔** 넣었다.
  별 비니(n)·헤드폰(h)은 원래 3=당황, 4=화남이라 그대로. (렌더로 네 세트 모두 확인)
- c3·c4 의 `hide: 1` 을 걷어 잡화점에 정식으로 올렸다 (가격 560 / 480).
- 스프라이트 교체는 `index.html` 의 다섯 블록만 바꾼다:
  `SPR6_RLE`(c0 서기) · `SEAT_SPR`(c0 앉기) · `OUTFIT_SPR`(c0~c4) · `OUTFIT_SEAT_SPR`(c0~c4) · `PERF_SPR`(c0~c4).
  원본 JSON 과 **픽셀 단위 0 diff** 로 왕복 검증했다 (`work/v2730_ui/merge_sprites.py`).

## 2. 🛍️ 잡화점 2단계 — 게임방 선택창 느낌

| 단계 | 내용 |
|---|---|
| 1단계 `#shopHome` | 🎸 보유 리프 + 큰 카드 4개: **🏠 집 외관 · 🧥 코디 · 🎨 염색 · 🏷️ 뱃지** (아케이드 게임 목록과 같은 `.am-game` 카드) |
| 2단계 `#shopCatPane` | 고른 상점만 보여 준다. 머리에 **`← 잡화점`**, 제목·부제·안내가 그 상점 것으로 바뀐다 |
| 기능 | 기존 그대로 — 미리보기 캐릭터, `[구매하기]` 확인, 보유/입고 있음 표시, 입기/벗기, 염색 물들이기, 뱃지 달기 |
| 집 외관 | 카드를 누르면 기존 **내 집 외관** 창(`houseModal`)이 열린다 |

`SHOP_CATS` 는 탭 목록에서 첫 화면 카드 정의(아이콘·설명·안내)로 바뀌었고, `shopStep`(home/cat)으로 화면을 가른다.

## 3. 🎤 공연장 2단계 — 곡 선택 → 연주 설정

| 단계 | 내용 |
|---|---|
| 1단계 `#csPickPane` | 지금 쓰던 네모 곡 카드 그대로 위 줄 **「괴인」 | 「망각선」**, **괴인 아래 칸에 「Coming soon」** 카드(점선·흐림, 누르면 `🌙 다음 곡은 준비 중이에요`). 아래 `[🏆 순위표]` |
| 2단계 `#csSetupPane` | 곡 카드를 누르면 열린다. 머리에 **`← 곡 선택`** + 고른 곡 이름·부제, 그 아래 악기 4 · 방식 4 · 모드 2 · `[▶ 연주 시작]` · 이 조합 TOP 3 · `[🏆 순위표]` |
| 곡 늘리기 | `RH_SONG_ORDER` 에 곡을 더하면 첫 화면 카드가 그대로 한 칸씩 늘어난다 (Coming soon 은 맨 끝) |

`openConcert()` 는 늘 1단계부터 열리고, 2단계에서 고른 악기·방식·모드는 그대로 기억한다.

## 4. 🏆 서버 공용 순위표에 곡 칸

`RhythmCloud` 는 v27.22 부터 `town_scores.song`(goyin/manggak)을 함께 읽고 쓴다.
`sql/v27_22_song_scores.sql` 이 적용돼 `song` 칸과 `save_town_score(…, p_song)` 이 동작하는 것을 확인했다
(`select=song` 200 · 연습 모드 RPC 호출 `{"ok":true,"skipped":"practice"}`).

## 5. 🎮 게임방 건물 이름 → `GAME ZONE`

| 위치 | 전 | 후 |
|---|---|---|
| 광장 건물 네온 간판 | `ToRi's Pick!` | **`GAME ZONE`** (아래 `ARCADE` 유지) |
| `BUILDINGS` 오락실 `name` · `sign` | 아케이드 / ToRi's Pick! | **GAME ZONE** / **GAME ZONE** |
| 입장 카드 | 아케이드 들어가기 | **GAME ZONE 들어가기** (`ARCADE · 터치해서 입장`) |
| 미니맵·전체 지도 라벨 | ToRi's Pick!/아케이드 | **GAME ZONE** |
| 현재 위치·장면 설명 | 아케이드 | **GAME ZONE · 오락기와 댄스 패드** |
| 악보 힌트 2곳 | 아케이드 앞 화단 / 아케이드 뒤 골목 | **GAME ZONE 앞 화단 / GAME ZONE 뒤 골목** |

안쪽 게임 선택창의 미니게임 이름(`ToRi's Pick!` · `ToRi FIGHT` · `PICK CLAW`)과 오락기 그림은 **그대로**다.

## 6. 🎵 「망각선」 새 채보

`manggakseon_rhythm/style_charts_v2730.json` 을 `MANGGAK_STYLE_CHARTS` 에 넣고 `MANGGAK_META`
(파트별 240 · 롱노트 · 처음/끝 시각)를 새 값으로 맞췄다. 16조합 모두 **240노트**, 연습 모드는
`buildManggakChart` 가 센 박·롱노트를 남겨 130~202노트.

## 7. 확인 (로컬 → 라이브 `https://darongmun.github.io/ToRi_Town/`, 커밋 `e73030b`)

| 무엇 | 결과 |
|---|---|
| 스프라이트 5종 | 원본 JSON 대비 0 diff · `OUTFIT_SPR` 24/24 · `PERF_SPR` b,m,plain,n,h · `OUTFIT_SEAT_SPR` m,b,n,h 로드 |
| 화남·당황 | 무스탕·볼캡 3=당황·4=화남, 비니·헤드폰과 동일 (렌더 시트 `downloads/v27_30_face_order_check.png`) |
| 잡화점 1→2단계 | 카드 `집 외관|코디|염색|뱃지` → 코디 4종 `560|480|560|480` → 비니·헤드폰 구매·착용, ← 복귀, 염색 7종·뱃지 12종, 집 외관 창 |
| 공연장 1→2단계 | `괴인|망각선|Coming soon` (Coming soon → `🌙 다음 곡은 준비 중이에요`) → 설정 화면(악기 4·방식 4·모드 2), ← 복귀 |
| 순위표 | 곡 탭 `괴인|망각선 NEW` · 괴인 서버 기록 `배토리 64,350` 표시, 망각선은 아직 빈 표 |
| 망각선 채보 | 16조합 240 · 연주 시작 시 `RH.notes` 240 · `useAudio true` · `aligned true` · 자동 타격 15타(14 PERFECT) |
| GAME ZONE | 광장 간판·입장 카드·전체 지도·건물 안 방 이름표(SCENES) 모두 GAME ZONE |
| 작은 화면 | 320×568에서 잡화점·공연장 1·2단계 모두 한 화면 |
| JS 오류 | 없음 |
| 라이브 반영 | 라이브 `index.html` 이 커밋본과 **SHA-256 동일** (`ab3dfaaf…`) |

## 8. 파일

- `work/v2730_ui/merge_sprites.py` — 스프라이트 5블록 교체 (0 diff 왕복 검증)
- `work/v2730_ui/merge_chart.py` — `MANGGAK_STYLE_CHARTS`·`MANGGAK_META` 교체
- `work/v2730_ui/test_ui.py` — 잡화점·공연장 2단계 자동 검수 (스크린샷 `work/v2730_ui/shots/`)
- `downloads/v27_30_face_order_check.png` — 네 세트 3·4번 표정 확인 시트
