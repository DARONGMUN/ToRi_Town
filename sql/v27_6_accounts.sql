-- ============================================================
-- ToRi_Town v27.6 · 🔐 내 정보 지키기 (클라우드 계정 보관함)
--   · town_accounts : 닉네임 1개당 한 줄, 비밀번호는 클라이언트가 만든 SHA-256 해시만 저장
--   · 표는 RLS + 권한 회수로 막고, SECURITY DEFINER 함수만 해시를 서버 안에서 검사한다.
--   · 배토리 · 아둔토리다스 행은 건드리지 않는다 (이 스크립트는 새 표만 만든다).
-- ============================================================

create table if not exists public.town_accounts (
  nickname    text primary key,
  pass_hash   text not null,
  data        jsonb not null default '{}'::jsonb,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

alter table public.town_accounts enable row level security;
revoke all on table public.town_accounts from anon;
revoke all on table public.town_accounts from authenticated;
revoke all on table public.town_accounts from public;

-- ---------- 닉네임이 보호되어 있는지 + 마지막 저장 시각 ----------
create or replace function public.tori_account_status(p_nick text)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick text := btrim(coalesce(p_nick, ''));
  r public.town_accounts;
begin
  if char_length(v_nick) = 0 or char_length(v_nick) > 10 then
    return jsonb_build_object('exists', false);
  end if;
  select * into r from public.town_accounts where nickname = v_nick;
  if not found then
    return jsonb_build_object('exists', false);
  end if;
  return jsonb_build_object('exists', true, 'nickname', r.nickname, 'updated_at', r.updated_at);
end;
$$;

-- ---------- 처음 등록 (지금 기기의 저장 상태를 통째로 올린다) ----------
create or replace function public.tori_register_account(p_nick text, p_hash text, p_data jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick text := btrim(coalesce(p_nick, ''));
  v_data jsonb := coalesce(p_data, '{}'::jsonb);
  v_now  timestamptz := now();
begin
  if char_length(v_nick) = 0 or char_length(v_nick) > 10 then
    return jsonb_build_object('ok', false, 'error', 'bad_nickname');
  end if;
  if p_hash is null or char_length(p_hash) < 32 then
    return jsonb_build_object('ok', false, 'error', 'bad_hash');
  end if;
  if octet_length(v_data::text) > 1000000 then
    return jsonb_build_object('ok', false, 'error', 'too_big');
  end if;
  insert into public.town_accounts (nickname, pass_hash, data, created_at, updated_at)
  values (v_nick, p_hash, v_data, v_now, v_now)
  on conflict (nickname) do nothing;
  if not found then
    return jsonb_build_object('ok', false, 'error', 'nickname_taken');
  end if;
  return jsonb_build_object('ok', true, 'nickname', v_nick, 'updated_at', v_now);
end;
$$;

-- ---------- 불러오기 (닉네임 + 해시가 맞을 때만 저장본을 돌려준다) ----------
create or replace function public.tori_login_account(p_nick text, p_hash text)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick text := btrim(coalesce(p_nick, ''));
  r public.town_accounts;
begin
  select * into r from public.town_accounts where nickname = v_nick;
  if not found then
    return jsonb_build_object('ok', false, 'error', 'not_found');
  end if;
  if r.pass_hash <> coalesce(p_hash, '') then
    return jsonb_build_object('ok', false, 'error', 'bad_password');
  end if;
  return jsonb_build_object('ok', true, 'nickname', r.nickname, 'data', r.data, 'updated_at', r.updated_at);
end;
$$;

-- ---------- 자동 저장 (해시가 맞을 때만 덮어쓴다) ----------
create or replace function public.tori_save_account(p_nick text, p_hash text, p_data jsonb)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick text := btrim(coalesce(p_nick, ''));
  v_data jsonb := coalesce(p_data, '{}'::jsonb);
  v_now  timestamptz := now();
begin
  if octet_length(v_data::text) > 1000000 then
    return jsonb_build_object('ok', false, 'error', 'too_big');
  end if;
  update public.town_accounts
     set data = v_data, updated_at = v_now
   where nickname = v_nick and pass_hash = coalesce(p_hash, '');
  if not found then
    return jsonb_build_object('ok', false, 'error', 'bad_password');
  end if;
  return jsonb_build_object('ok', true, 'nickname', v_nick, 'updated_at', v_now);
end;
$$;

-- ---------- 비밀번호 변경 ----------
create or replace function public.tori_change_password(p_nick text, p_old_hash text, p_new_hash text)
returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick text := btrim(coalesce(p_nick, ''));
  v_now  timestamptz := now();
begin
  if p_new_hash is null or char_length(p_new_hash) < 32 then
    return jsonb_build_object('ok', false, 'error', 'bad_hash');
  end if;
  update public.town_accounts
     set pass_hash = p_new_hash, updated_at = v_now
   where nickname = v_nick and pass_hash = coalesce(p_old_hash, '');
  if not found then
    return jsonb_build_object('ok', false, 'error', 'bad_password');
  end if;
  return jsonb_build_object('ok', true, 'nickname', v_nick, 'updated_at', v_now);
end;
$$;

revoke all on function public.tori_account_status(text) from public;
revoke all on function public.tori_register_account(text, text, jsonb) from public;
revoke all on function public.tori_login_account(text, text) from public;
revoke all on function public.tori_save_account(text, text, jsonb) from public;
revoke all on function public.tori_change_password(text, text, text) from public;

grant execute on function public.tori_account_status(text) to anon, authenticated;
grant execute on function public.tori_register_account(text, text, jsonb) to anon, authenticated;
grant execute on function public.tori_login_account(text, text) to anon, authenticated;
grant execute on function public.tori_save_account(text, text, jsonb) to anon, authenticated;
grant execute on function public.tori_change_password(text, text, text) to anon, authenticated;
