# 「망각선」 임시 리듬게임 — 작업 노트 (2026-12-14)

라이브 `work/ToRi_Town/index.html` 은 **손대지 않았다**. 별도 페이지
`work/ToRi_Town/manggakseon_test.html` 로만 만들었고, GitHub Pages 에 올려
<https://darongmun.github.io/ToRi_Town/manggakseon_test.html> 에서 아이폰 사파리로 바로 칠 수 있다.

## 파일

| 파일 | 내용 |
|---|---|
| `analyze_manggak.py` | `assets/audio/manggakseon/stem_{bass,guitar,vocals,drums}.mp3` 를 librosa 로 분석해 4파트 노트를 뽑는다 (기존 「괴인」 v25.8 `analyze_stems258.py` + `analyze_vocal259.py` 이식). 결과 `charts.json`. |
| `build_page.py` | `charts.json` + `page_template.html` → `work/ToRi_Town/manggakseon_test.html` (한 파일, 오디오는 `assets/audio/manggakseon/web128/`) |
| `page_template.html` | 테스트 페이지 원본(엔진·UI). 고칠 때는 여기를 고치고 `build_page.py` 를 다시 돌린다. |
| `charts.json` | 파트별 노트 원본 (`t` 초 · `lane` · `dur` · `v` 세기 · `f` 피치 · `pad{c,r}`) |

## 채보 — 16조합 모두 노트 240개로 통일 (2026-12-14 저녁)

| 파트 | 노트 | 롱노트 | 비고 |
|---|---|---|---|
| 베이스 | 240 | 12 | 1.95~110.5초, 저역 온셋 임계값 0.30→0.20으로 낮춰 8분음표 그루브까지 (261 후보 → 240) |
| 일렉 | 240 | 7 | 0.45~110.5초, 인트로 0:00~0:26·아웃트로 1:43~1:51 포함 (431 원본 → 솎기 307 → 240) |
| 드럼 | 240 | 0 | 킥·스네어·햇 대역 온셋, 1초 최대 4타 상한 · 12패드 20타씩 고르게 |
| 보컬 | 240 | 25 | 보컬 구절 16곳 + 비는 구간 기타 멜로디 87개 |

**왜 16조합이 전부 같은가** — 파트 원본을 240타로 맞추고, 페이지의 `fitChartToStyle` 이
한 타도 버리지 않게 맞췄기 때문이다. 예전에는 드럼이 4·6·5레인 보드에서 같은 칸 연타로
16타가 버려져 207/223 으로 갈렸는데, `place_drum_columns()` 로 패드의 **열**을 0.125초
간격으로 미리 배치해 어떤 보드에서도 겹치지 않는다. `trim_to()` 는 긴 소리·센 소리·
외로운 소리를 남기고 약하고 붙어 있는 잔타부터 덜어내 240 으로 솎는다.

16조합(파트 × 스타일)은 페이지 안에서 기존 `fitChartToStyle` 규칙(12패드 균등 분포 → 인접 패드 이동,
같은 칸 연타 방지) 그대로 만들고, **16조합 전부 정확히 240타**다.

## 판정·연출 (라이브 게임 v27.18 과 같은 값)

- 낙하 2.45초 · PERFECT 110ms · GOOD 230ms · MISS 250ms · 카운트다운 3·2·1
- 스타일 4종: 피아노타일 4레인 / 6프렛 / 터치믹스 12패드 / 슈퍼스타 5레인
  (터치믹스가 곧 드럼 패드 판이다. 라이브 게임의 네 번째 스타일은 「슈퍼스타」)
- 음원은 원곡 한 트랙(`web128/manggakseon_full_cut.mp3`, 111초)만 재생. 스템은 채보용.
- WebAudio `AudioBufferSourceNode` + `lead` 예약 → 차트 시계가 오디오 시계를 따라간다.
  디코드가 늦으면 판을 되감지 않고 그 자리에 세워 두었다가 음원이 따라오면 이어 간다.

## 다음 단계 (본 게임에 합칠 때)

1. `MANGGAK`(차트 JSON) + `MANGGAK_META` 를 `index.html` 의 `STEM_CHARTS` 옆에 넣고 곡 선택을 붙인다.
2. `manggakseon_test.html` 의 `songTime()`·`staggerLanes()`·보드 그리기는 index.html 과 같은 코드라 그대로 옮겨 쓸 수 있다.
3. 라이브 배포 전에 `index.html` 백업 커밋을 먼저 남긴다.
