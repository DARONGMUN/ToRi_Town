-- ============================================================
-- ToRi_Town v27.13 · 🎼 공연장 리듬게임 마을 공용 순위표
--   · town_scores : (닉네임, 파트, 스타일) 한 줄 = 그 조합의 최고 기록 하나
--       파트   bass · guitar · drums · mic
--       스타일 tile · fret · mix · star    → 4 × 4 = 16개 순위표
--   · 읽기는 누구나, 쓰기는 SECURITY DEFINER 함수(save_town_score)로만.
--     (표에 직접 INSERT/UPDATE/DELETE 권한은 주지 않는다)
--   · 연습모드(practice)는 순위표에 올리지 않는다.
--   · 배토리 · 아둔토리다스 · 진짜토리 등 기존 표는 건드리지 않는다 (새 표만 만든다)
-- ============================================================

create table if not exists public.town_scores (
  nick       text        not null,
  inst       text        not null,
  style      text        not null,
  score      integer     not null default 0,
  acc        integer     not null default 0,
  combo      integer     not null default 0,
  mode       text        not null default 'show',
  plays      integer     not null default 1,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (nick, inst, style)
);

alter table public.town_scores enable row level security;

revoke all on table public.town_scores from anon;
revoke all on table public.town_scores from authenticated;
revoke all on table public.town_scores from public;
grant select on table public.town_scores to anon, authenticated;

drop policy if exists town_scores_read on public.town_scores;
create policy town_scores_read on public.town_scores
  for select to anon, authenticated using (true);

create index if not exists town_scores_board_idx
  on public.town_scores (inst, style, score desc, acc desc);

-- ---------- 한 판의 결과를 올린다 (최고 기록만 남긴다) ----------
create or replace function public.save_town_score(
  p_nick text, p_inst text, p_style text,
  p_score integer, p_acc integer, p_combo integer,
  p_mode text default 'show'
) returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick  text := left(btrim(coalesce(p_nick, '')), 10);
  v_inst  text := case when p_inst  in ('bass','guitar','drums','mic') then p_inst  else 'bass' end;
  v_style text := case when p_style in ('tile','fret','mix','star')    then p_style else 'tile' end;
  v_score integer := greatest(0, least(1000000, coalesce(p_score, 0)));
  v_acc   integer := greatest(0, least(100,     coalesce(p_acc,   0)));
  v_combo integer := greatest(0, least(9999,    coalesce(p_combo, 0)));
  v_mode  text    := case when p_mode = 'practice' then 'practice' else 'show' end;
  r public.town_scores;
begin
  if char_length(v_nick) = 0 then
    return jsonb_build_object('ok', false, 'error', 'no_nick');
  end if;
  -- 연습모드는 순위표에 올리지 않는다
  if v_mode = 'practice' then
    return jsonb_build_object('ok', true, 'skipped', 'practice');
  end if;

  select * into r from public.town_scores
   where nick = v_nick and inst = v_inst and style = v_style;

  if found then
    if v_score > r.score or (v_score = r.score and v_acc > r.acc) then
      update public.town_scores
         set score = v_score, acc = v_acc, combo = v_combo, mode = v_mode,
             plays = r.plays + 1, updated_at = now(), created_at = now()
       where nick = v_nick and inst = v_inst and style = v_style;
    else
      update public.town_scores
         set plays = r.plays + 1, updated_at = now()
       where nick = v_nick and inst = v_inst and style = v_style;
    end if;
  else
    insert into public.town_scores (nick, inst, style, score, acc, combo, mode)
    values (v_nick, v_inst, v_style, v_score, v_acc, v_combo, v_mode);
  end if;

  select * into r from public.town_scores
   where nick = v_nick and inst = v_inst and style = v_style;
  return jsonb_build_object('ok', true, 'nick', r.nick, 'inst', r.inst, 'style', r.style,
                            'score', r.score, 'acc', r.acc, 'combo', r.combo, 'plays', r.plays);
end;
$$;

revoke all on function public.save_town_score(text, text, text, integer, integer, integer, text) from public;
grant execute on function public.save_town_score(text, text, text, integer, integer, integer, text) to anon, authenticated;

-- 확인용: 지금 들어 있는 기록 (없으면 빈 표)
-- select inst, style, nick, score, acc, combo, updated_at
--   from public.town_scores order by inst, style, score desc limit 50;
