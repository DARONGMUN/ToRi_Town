# ToRi_Town v27.2 — 2026-12-13

다롱 님 요청: 유튜브 링크 7개를 받아 **미니룸 주크박스 BGM**으로 넣기.

## 넣은 곡 (전부 밴드 인마이포켓 · Tiger Lee 공식 채널)

| # | 주크박스 이름 | 원곡 제목 | 원본 링크 | 길이 | 리프 |
|---|---|---|---|---|---|
| 1 | 괴인 | 괴인 - In My Pocket | https://youtu.be/1Bu-RP3qdF4 | 3:36 | 150 |
| 2 | In My Pocket | In My Pocket - In My Pocket | https://youtu.be/B6EK-2Oko5s | 4:02 | 180 |
| 3 | Lose Control | Lose Control - In My Pocket | https://youtu.be/9FTdC0eweZU | 3:50 | 180 |
| 4 | 프로키온 | 프로키온 - Tiger Lee | https://youtu.be/QHZ-qSFxnOY | 3:39 | 200 |
| 5 | 우리의 밤 | 우리의 밤(Our Own Night) (Feat. ToRi) - Tiger Lee | https://youtu.be/OQ9dgcloEhI | 3:58 | 200 |
| 6 | 망각선 | [Official Audio] The Line of Oblivion (망각선) - In My Pocket | https://youtu.be/qHCYQyTqnus | 4:00 | 250 |
| 7 | 남산 | 남산 (Feat. Tori) - Tiger Lee | https://youtu.be/eF39ufG_-tI | 4:12 | 250 |

## 바꾼 것

- `LEAF_BGM` — 임의로 넣어 두었던 합성음 3곡(어쿠스틱 기타 · 밤하늘 피아노 · 신디 로파이)을
  위 7곡으로 교체했습니다. **마을 BGM(무료)** 은 그대로 맨 앞에 둡니다.
- 음원은 `assets/audio/bgm/01-goin.mp3` ~ `07-namsan.mp3` (MP3 96 kbps · 44.1 kHz · 스테레오).
  원본 192 kbps 를 재인코딩해 곡당 2.6~3.0 MB, 7곡 합계 19 MB 입니다. 곡은 `<audio>` 로
  재생될 때만 내려받으므로 첫 화면 로딩에는 영향이 없습니다.
- 구매·적용 흐름은 v27 그대로입니다 — 리프를 내고 사면(`Leaf.buy('bgm', id)`) 내 방 BGM 으로
  저장되고, `avatar.bgm` 으로 서버(`town_minirooms`)에 함께 올라가서 **방문자도 같은 곡을 듣습니다.**
- 기존에 저장된 방 BGM 값(`hearth`·`dream`·`cafe`)은 이제 없는 id 라 마을 BGM 으로 안전하게
  돌아갑니다(`Jukebox.track()` 이 첫 항목으로 폴백).
- 공연장 리듬게임·작업실이 쓰는 12곡(08·10·12번 포함)은 그대로 두었습니다.

## 확인

| 확인 | 결과 |
|---|---|
| 주크박스 버튼 | 8개 (마을 BGM + 7곡) |
| 7곡 재생 | 전곡 `readyState 4` · `duration` 원본과 일치 · `paused=false` · 미디어 에러 0 |
| 콘솔·페이지 오류 | 0건 |
| 음원 디코드 검사 | 7곡 모두 `ffmpeg` 오류 출력 0줄 |

검수 이미지
- `downloads/v27_3_jukebox_7bgm.png` — 라이브 주크박스 7곡 목록
