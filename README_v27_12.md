# ToRi_Town v27.12 — 2026-12-13

다롱 님 제보 두 줄에서 시작했다.

> (20:32) "지금 진짜토리 미니룸을 못찾겠어 게다가 파도타기로 들어가면 내꺼만 보이는 것 같은데 확인해줄래?"
> (20:37 스크린샷 IMG_3571) 방 안은 배토리 방(하늘색 창가·박토리 성공기원)인데 상단은 `🏠 내 미니룸`, 편집 패널까지 그대로.
> (20:39) "그리고 미니룸 사이사이를 벌려줘 거기도 캐릭터가 지나갈 수 있게"

---

## 1. 🌊 파도타기·남의 미니룸 방문이 내 방으로 돌아오던 원인

`MiniRoom.visit(nick)` 이 **방 상태를 세운 뒤에** `openModal('miniroomModal')` 을 불렀다.
그런데 `openModal()` 은 열려 있던 창을 먼저 `closeModal()` 로 닫고, 그 창이 미니룸이면
`MiniRoom.leaveRoom()` 을 불러 `mode='mine'`, `visitData=null`, `open_=false` 로 **되돌린다**.

```js
// 전 (v27.11)
this.mode = 'visit';
this.ownerNick = nick;
this.visitData = { …진짜토리 방… };
this.open_ = true;
openModal('miniroomModal');   // ← leaveRoom() 이 위 세 줄을 전부 되돌린다
this.paintHeader();           // 그래서 '🏠 내 미니룸'
this.draw();                  // room() = visitData || load() → 내 방
```

파도타기 버튼도 방명록 닉네임도 **미니룸 창이 열린 채로만 눌리는** 자리에 있어서, 이 경로는
항상 이 순서를 탔다. 그래서 남의 방 데이터는 지워지고 캔버스에는 내 방이 그려졌으며,
`open_` 이 false 라 방명록은 '불러오는 중…'에서 멈추고 9초 폴링도 꺼졌다.
(캔버스 아래 명패만 `ownerNick` 을 읽어 '진짜토리의 미니룸'으로 남아 다롱 님이 본 화면이 됐다.)

### 고침 — 창을 먼저 열고, 그 다음 방 상태
```js
// 후 (v27.12)
if (typeof openModal === 'function') openModal('miniroomModal');
else m.classList.add('show');
this.mode = 'visit';
this.ownerNick = nick;
this.visitData = { … };
this.open_ = true;
this.paintHeader();
```
`open()` 도 같은 순서로 바꿨다(집 안에서 `🏠 내 방으로` 를 눌러도 방명록이 멈추지 않게).

## 2. 광장 집터에 새 이웃 문패가 안 뜨던 것

`MiniRoomNet.changed()` 가 광장 그림을 다시 굽는 조건이 `SCENES.plaza.built` 일 때뿐이었다.
이미 한 번 지나간 판에서는 나중에 등록한 이웃의 집·문패가 **영영** 그려지지 않는다.
진짜토리는 20:30:48 에 등록됐고 다롱 님 화면은 그 전에 굽힌 판이었다.
→ 조건을 풀어 `rebuildScene('plaza')` 를 항상 부르고, 목록을 더 자주 맞춘다.

| 언제 | 새로 받는 곳 |
|---|---|
| 앱으로 돌아올 때 | `visibilitychange` (iOS 가 뒤로 다녀오면 25초 타이머를 멈춘다) |
| 마을로 돌아올 때 | `enterScene('plaza')` |
| 미니룸을 열 때 | `MiniRoom.open()` |
| 파도타기 목록이 비었을 때 | `wave()` 가 `refresh()` 한 번 뒤 다시 고름 |

## 3. 집터 사이 간격

`PLOT_ROWS = [32, 37, 42]` → **`[31, 37, 43]`**
집 줄 사이 빈 줄이 1줄 → 2줄(위아래 각각)로 늘어 캐릭터(충돌 폭 ±6px)가 집 사이로 지나간다.

---

## 검증 (라이브 https://darongmun.github.io/ToRi_Town/ · 배토리로 접속 · Supabase 쓰기 0건)

| 확인 | 결과 |
|---|---|
| 🌊 파도타기 → 진짜토리 방 | 제목 `🏠 진짜토리의 미니룸`, 부제 `놀러 온 방 · 방명록에 한마디 남겨 보세요`, 편집 패널 없음, 주크박스 '이 방의 BGM', 방명록 정상 로드 ✅ |
| 방문 중 파도타기 한 번 더 | `🏠 아둔토리다스의 미니룸` 으로 이동, 방명록 '배토리 · 하이하이 · 5시간 전' 표시 ✅ |
| `🏠 내 방으로` | `🏠 내 미니룸` + 편집 패널 복귀, 방명록 정상 ✅ |
| 광장 집터 문패 | `🏠 진짜토리` · `🏠 아둔토리다스` 표시 ✅ |
| 집 사이 통로 | 충돌 BFS: 세로 30행→46행, 가로 x=52까지 끊김 없이 통과 ✅ |
| pageerror | 0 ✅ |
| DB | GET 만. 테스트 세션의 `town_minirooms` POST·RPC 는 브라우저에서 403 차단 ✅ |

- 검수 이미지: `downloads/v27_12_surf_visit_view.png`, `downloads/v27_12_plaza_neighbor_signs.png`, `downloads/v27_12_plot_gap_walk.png`
- `work/pixel-music-world/index.html` 동일 내용 동기화. `c3`(별 비니)·`c4`(헤드폰) `hide: 1` 유지 확인.

## 남은 것
- 진짜토리 님이 채팅에 남긴 제보: "공연장 리듬게임 노트가 이상하고, 화면이 깨지거나 나가면 초기화되며 노트가 안 내려온다" — 다음 수정 후보.
- 미니룸 방문 뷰에서 주크박스·스티커 판은 그대로 보인다(읽기 전용: "이 방의 BGM은 방 주인이 골라요"). 편집 패널(테마·가구·한마디)만 숨긴다.
