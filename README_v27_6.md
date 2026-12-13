# ToRi_Town v27.6 — 2026-12-13

다롱 님: "캐릭터 저장할 수 있는 방법을 만들고 싶은데 쿠키삭제 되면 캐릭터가 사라지잖아
아이디 비밀번호 넣으면 저장되는 형식 어떻게 만들 수 있을까" →
"개구락지 마을이 내정보 지키기 버튼이 생겨서 이름 비밀번호 등록해서 바로 저장했거든 그런형식으로!"

## 만든 것 — 🔐 내 정보 지키기

### 1. ⚙️ 설정(소리) 카드 맨 아래 `🔐 내 정보 지키기`
개구락지마을 설정창과 같은 자리·같은 크림/브라운 톤. 누르면 **내 정보 지키기** 모달이 열린다.

### 2. 보관함 모달
- **아직 보호 전**: 닉네임 + `비밀번호(4자 이상)` + `비밀번호 확인` → **등록하기**.
  등록하는 순간 지금 기기의 저장 상태를 통째로 서버에 올린다.
- **보호 중**: `✓ 보호 중 · 자동 저장 중` + `마지막 저장 오늘 오후 3:51` + `지금 저장` +
  `불러오기`(두 번 눌러 확인) + `비밀번호 변경`(지금 비밀번호 → 새 비밀번호).

### 3. 시작 화면
- 닉네임을 넣고 [다음]을 누르면 서버에 그 닉네임이 보호되어 있는지 먼저 확인한다.
  - 보호되어 있으면 **비밀번호 확인 패널**이 열리고, 맞으면 서버 저장본을 이 기기에 쓴 뒤
    새로고침해서 **바로 마을로 입장**한다 (남이 내 닉네임을 그냥 덮어쓰지 못하게).
  - 이 기기가 이미 그 계정의 주인이면(로컬에 계정 기록이 있으면) 비밀번호를 다시 묻지 않는다.
  - 서버에 없는 닉네임이거나 연결이 없으면 지금처럼 캐릭터 만들기로 넘어간다.
- 닉네임 아래 `🔐 보호 중인 닉네임 불러오기` — 쿠키를 지운 뒤나 다른 기기에서 쓰는 명시적 경로.

### 4. 자동 저장
마을에 있는 동안 3.5초마다 저장 상태를 비교해 바뀐 게 있으면 1.5초 뒤 서버에 올린다.
올리는 항목(`ACCT_KEYS`):

| 저장 키 | 내용 |
|---|---|
| `pixelmusic.profile.v3` | 닉네임 · 머리색 · 염색약 색 · 상의/하의/신발 · 뱃지 |
| `pixelmusic.riff.v1` | 리프 잔액 |
| `pixelmusic.shop.v3` | 산 코디(`owned`) · 입은 것(`equipped`) |
| `pixelmusic.leaf.v27` | 염색약 · 뱃지 · 집 외관 · 테마 · 가구 · 주크박스 BGM · 스티커 |
| `pixelmusic.house.v1` | 내 집 외관 |
| `pixelmusic.miniroom.v1` | 미니룸 가구 배치 · 말풍선 · 방 BGM |
| `pixelmusic.arcade.v1` | 인형뽑기 인형·소품 |
| `pixelmusic.deco.v2` | 방 꾸미기 상태 |
| `pixelmusic.sheets.v1` | 찾은 악보 |

다른 기기에서 더 최근에 저장한 기록이 있으면 자동 저장을 멈추고 채팅·토스트로 알린 뒤
`불러오기`를 권한다(이 기기의 옛 기록으로 덮어쓰지 않게).

## 서버 (Supabase `ekidphmglmeeewhurdck`)

`sql/v27_6_accounts.sql` 그대로 적용됨.

- `public.town_accounts(nickname pk, pass_hash, data jsonb, created_at, updated_at)`
  — RLS 켜짐 + anon/authenticated 권한 회수 → **표를 직접 읽으면 401**. `pass_hash` 는 밖으로 나가지 않는다.
- RPC (전부 `SECURITY DEFINER`, `search_path=public,pg_temp`, anon 실행 허용)
  - `tori_account_status(p_nick)` → `{exists, nickname, updated_at}`
  - `tori_register_account(p_nick, p_hash, p_data)` → `{ok}` / `nickname_taken` / `bad_nickname` / `too_big`
  - `tori_login_account(p_nick, p_hash)` → `{ok, data, updated_at}` / `bad_password`
  - `tori_save_account(p_nick, p_hash, p_data)` → `{ok, updated_at}` / `bad_password`
  - `tori_change_password(p_nick, p_old_hash, p_new_hash)` → `{ok}` / `bad_password`
- 비밀번호는 클라이언트에서 `SHA-256(닉네임 + ':' + 비밀번호 + ':tori_town_v1')`.
  `crypto.subtle` 이 없는 환경(file://)에서는 같은 값을 내는 내장 SHA-256으로 대체한다.
- 데이터 상한 1MB. 닉네임 1~10자.

## 확인

| 확인 | 결과 |
|---|---|
| 설정 카드 `🔐 내 정보 지키기` | 있음 · 크림/브라운 톤 |
| 등록 → `✓ 보호 중 · 자동 저장 중` + 마지막 저장 시각 | 정상 |
| 리프·프로필 변경 → 자동 저장 | 서버 `riff 777` · `profile` 반영 확인 |
| 새 기기(저장소 비움) → 닉네임 입력 → 비밀번호 확인 | 틀린 비밀번호는 거부, 맞으면 복원 후 자동 입장 (리프 777 · 닉네임 복원) |
| 같은 기기 재입장 | 비밀번호를 다시 묻지 않음 |
| 비밀번호 변경 | 옛 비밀번호 `bad_password`, 새 비밀번호 로그인 성공 |
| `불러오기` | 두 번 눌러 실행 · 서버 기록으로 복원 후 자동 입장 |
| 표 직접 조회 (`/rest/v1/town_accounts`) | 401 permission denied (해시 노출 없음) |
| 콘솔·페이지 오류 | 0건 |
| 테스트 계정 | 모두 삭제 (`town_accounts` 0행) — 배토리·아둔토리다스 데이터는 건드리지 않음 |

검수 이미지
- `downloads/v27_6_protect_account.png` — 설정 카드 맨 아래 버튼
- `downloads/v27_6_protect_modal.png` — 내 정보 지키기 모달(등록 전)
- `downloads/v27_6_protect_done.png` — 등록 뒤(보호 중 · 마지막 저장)
- `downloads/v27_6_protect_lock.png` — 시작 화면 비밀번호 확인 패널
