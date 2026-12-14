# ToRi_Town v27.18 — 2026-12-14

다롱 님의 두 요청을 한 판에 담았다.

> `#9850` "집 외관도 기본 크림은 벽돌색으로 이름 바꾸고 은색, 금색(반짝효과 추가) 500리프
> 블루, 레드, 블랙, 화이트 300리프 추가해줘!"
>
> `#9886` "혹시 헤어컬러 이런 색 추가 가능할까? 이름은 솜사탕" (사진 `IMG_3603`)

---

## 1. 🏠 내 집 외관 — 크림 → 벽돌색, 새 외관 6종

| 순서 | 이름 | 가격 | 내부 id | 특징 |
|---|---|---|---|---|
| 1 | **벽돌색** (예전 '크림 하우스') | 0 (기본) | `cream` | 이름만 바뀜 — id 는 그대로 |
| 2 | 민트 코티지 | 300 | `mint` | 그대로 |
| 3 | 라벤더 하우스 | 400 | `violet` | 그대로 |
| 4 | **블루** | 300 | `blue` | 하늘색 벽 · 짙은 파란 지붕 |
| 5 | **레드** | 300 | `red` | 살구빛 벽 · 진한 빨간 지붕 |
| 6 | **블랙** | 300 | `black` | 검은 벽 · 따뜻한 불빛 창 |
| 7 | **화이트** | 300 | `white` | 하얀 벽 · 연한 잿빛 지붕 |
| 8 | **은색** | 500 | `silver` | 메탈릭 실버 + 벽 광택(`sheen`) |
| 9 | **금색** | 500 | `gold` | 골드 + 벽 광택 + **반짝효과**(`sparkle`) |

- 기본 외관의 **내부 id `cream` 은 그대로** 두었다. 이미 저장된 내 집 외관(localStorage)
  과 서버 `town_minirooms.house_style`, 이웃 화면이 모두 이 id 를 가리키기 때문이다.
  이름(`HOUSE_STYLES[].name`)만 `벽돌색` 으로 바꿨다.
- `HOUSE_STYLES` 에 6종을 더했으니 `HOUSE_STYLE_MAP` · `drawPlotHouse` · `drawHouse` ·
  외관 상점(`renderHouseStyles`) · `Leaf.name('house', id)` 이 자동으로 따라간다.
- 가격은 `LEAF_HOUSES` 에: `blue/red/black/white: 300`, `silver/gold: 500`.

### ✨ 금색 반짝효과

- `houseSparkle(c, x, y, w, h, { t, seed, dim })` — 집 크기로 만든 씨앗에서 열두 점을 잡고,
  점마다 위상을 달리해 `sin` 으로 밝아졌다 어두워진다. 밝은 순간에는 십자 별빛 + 따뜻한 김
  (radial glow)이 함께 커진다. 같은 집은 늘 같은 자리에서 반짝인다.
- **마을**: `drawHouse`/`drawPlotHouse` 가 장면 캔버스에 한 번 박아 두고(`dim 0.92`),
  `render()` 가 매 프레임 `drawHouseSparkles(ctx, t)` 로 한 겹 더 그린다 → 실제로 반짝인다.
  내 집(`drawHouse`)과 이웃 집터(`drawPlotHouse`, `p.ownerRoom.house_style === 'gold'`) 모두.
- **미리보기**: 외관 상점 카드의 `drawHouse` 도 같은 정지 장면에 반짝임을 그려서, 사기 전에
  카드에서도 별빛이 보인다.
- 은색·금색은 `sheen` 으로 벽에 비스듬한 금속 광택 두 줄을 얹는다.

## 2. 🍭 헤어컬러 '솜사탕'

- 잡화점 염색약 목록(`LEAF_DYES`)에 7번째로 추가: 상품 ID `d7`, leaf ID `cotton`,
  **280 리프** (기존 특별 염색약 150~250 보다 한 단계 위).
- 색은 hex 하나로 담을 수 없어서 `state.hairColor` 에 **`'@cotton'`** 이라는 이름표를 담는다.
  `HAIR_GRADS['@cotton']` 이 정지점(stops)을 갖고, 그림을 구울 때 머리칸의 y 위치를
  0(머리 맨 위)~1(머리 끝)로 나눠 색을 뽑는다(`hairGradBand`).
  - 위 → 아래: `#9fd9f7`(파스텔 하늘색) → `#b2d6f8` → `#c2b3f0`(연보라) → `#eeb7de` → `#f8c8e5`(파스텔 핑크)
  - 음영칸은 같은 색 −22 (`HAIR_SHADE_PCT`) 라서 머리 볼륨은 그대로.
- 적용된 그림 전부: 서기(`spr5Paint` · `sprFightPaint`), 앉기(`seatCanvas`), 코디 서기
  (`outfitPaint`), 코디 앉기(`outfitSeatCanvas`), 연주(`perfCanvas`).
- `snapColour` 가 그라데이션 이름표를 건드리지 않게 막아 두어서, 새로고침·`내 정보 지키기`
  복원·다른 기기에서도 `@cotton` 이 그대로 살아남는다.
- 잡화점 카드의 색 견본은 CSS `linear-gradient`(`HAIR_GRADS[...].swatch`)로 보여 준다.

## 3. 저장·공유 확인 (headless, Supabase 쓰기·WS 차단)

- `Shop.buy('d7')` → `Shop.equip('d7')` → `state.hairColor === '@cotton'`, 리프 280 차감,
  `Leaf.has('dye','cotton')` 참.
- `MiniRoom.avatar()` 의 JSON 에 `"hairColor":"@cotton"` 이 실려 다른 사람 화면·미니룸
  방문에도 같은 머리로 보인다.
- `acctSnapshot()` 의 `pixelmusic.profile.v3` 안에 `@cotton` 이 남고, **새로고침 뒤에도**
  `state.hairColor === '@cotton'`.
- `c3`(별 비니)·`c4`(헤드폰) 의 `hide: 1` 은 그대로 — 손대지 않았다.

## 4. 손대지 않은 것

- `work/v271/`, `work/v2716_c3/`, `work/v2716_audit/` 는 다른 작업 폴더라 건드리지 않았다.
- 기존 코디 2종의 `hide: 1`, 캐릭터 마스크·굽기 절차, 마을 배치·충돌 수치는 그대로.
