-- ============================================================
-- ToRi_Town v27.22 · 🎼 공연장 순위표에 '곡' 칸 더하기
--   · town_scores : (닉네임, 곡, 파트, 스타일) 한 줄 = 그 조합의 최고 기록 하나
--       곡     goyin(괴인) · manggak(망각선)
--       파트   bass · guitar · drums · mic
--       스타일 tile · fret · mix · star      → 2 × 4 × 4 = 32개 순위표
--   · 이미 쌓인 기록은 song = 'goyin' (「괴인」) 으로 그대로 남는다.
--   · save_town_score 에 p_song 을 더한다 (기본값 'goyin' — 예전 호출도 그대로 동작)
--
--   실행: Supabase 대시보드 → SQL Editor 에 이 파일을 붙여 한 번 실행.
--   (표를 만들던 v27_13_scores.sql 을 이미 실행한 뒤에 돌린다. 여러 번 돌려도 안전.)
-- ============================================================

begin;

-- ---------- 1. 곡 칸 ----------
alter table public.town_scores add column if not exists song text not null default 'goyin';
update public.town_scores set song = 'goyin' where song is null;

-- ---------- 2. 기본키를 (닉네임, 곡, 파트, 스타일) 로 ----------
alter table public.town_scores drop constraint if exists town_scores_pkey;
alter table public.town_scores add constraint town_scores_pkey primary key (nick, song, inst, style);

create index if not exists town_scores_song_board_idx
  on public.town_scores (song, inst, style, score desc, acc desc);

-- ---------- 3. 한 판의 결과를 올리는 함수 (곡 포함) ----------
drop function if exists public.save_town_score(text, text, text, integer, integer, integer, text);
drop function if exists public.save_town_score(text, text, text, integer, integer, integer, text, text);

create or replace function public.save_town_score(
  p_nick text, p_inst text, p_style text,
  p_score integer, p_acc integer, p_combo integer,
  p_mode text default 'show', p_song text default 'goyin'
) returns jsonb
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  v_nick  text := left(btrim(coalesce(p_nick, '')), 10);
  v_song  text := case when p_song  in ('goyin','manggak')                    then p_song  else 'goyin' end;
  v_inst  text := case when p_inst  in ('bass','guitar','drums','mic')         then p_inst  else 'bass'  end;
  v_style text := case when p_style in ('tile','fret','mix','star')            then p_style else 'tile'  end;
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
   where nick = v_nick and song = v_song and inst = v_inst and style = v_style;

  if found then
    if v_score > r.score or (v_score = r.score and v_acc > r.acc) then
      update public.town_scores
         set score = v_score, acc = v_acc, combo = v_combo, mode = v_mode,
             plays = r.plays + 1, updated_at = now(), created_at = now()
       where nick = v_nick and song = v_song and inst = v_inst and style = v_style;
    else
      update public.town_scores
         set plays = r.plays + 1, updated_at = now()
       where nick = v_nick and song = v_song and inst = v_inst and style = v_style;
    end if;
  else
    insert into public.town_scores (nick, song, inst, style, score, acc, combo, mode)
    values (v_nick, v_song, v_inst, v_style, v_score, v_acc, v_combo, v_mode);
  end if;

  select * into r from public.town_scores
   where nick = v_nick and song = v_song and inst = v_inst and style = v_style;
  return jsonb_build_object('ok', true, 'nick', r.nick, 'song', r.song, 'inst', r.inst, 'style', r.style,
                            'score', r.score, 'acc', r.acc, 'combo', r.combo, 'plays', r.plays);
end;
$$;

revoke all on function public.save_town_score(text, text, text, integer, integer, integer, text, text) from public;
grant execute on function public.save_town_score(text, text, text, integer, integer, integer, text, text) to anon, authenticated;

commit;

-- 확인용: 곡별로 지금 들어 있는 기록
-- select song, inst, style, nick, score, acc, combo, updated_at
--   from public.town_scores order by song, inst, style, score desc limit 80;
