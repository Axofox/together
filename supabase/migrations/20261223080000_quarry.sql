-- The quarry: everyone breaks stone for the village, and the two finest homes need it. The same numbers as RULES.quarry, RULES.homes and
-- RULES.stamina in site/net.js. The stone is kept in village.stone, which is there since the first day and was never used.
-- One stone takes 8 seconds in the game; 6 is the least here, so a slow connection is no reason to lose one.

alter table public.players add column stone_at timestamptz;              -- when you broke your last stone

-- what each level costs, now with stone for levels 4 and 5
drop function public.home_costs();
create function public.home_costs() returns table (level int, coins int, wood int, stone int)
language sql immutable set search_path = public as $$
  values (1, 30, 10, 0), (2, 90, 20, 0), (3, 250, 40, 0), (4, 700, 80, 40), (5, 1600, 140, 80);
$$;
grant execute on function public.home_costs to anon, authenticated;

create or replace function public._pay_home(p_id text, p_level int) returns void
language plpgsql security definer set search_path = public as $$
declare c record; v record;
begin
  select * into c from home_costs() h where h.level = p_level;
  select * into v from village where village.id = 1 for update;
  if v.wood < c.wood then raise exception 'The wood workshop needs % wood', c.wood; end if;
  if v.stone < c.stone then raise exception 'The quarry needs % stone', c.stone; end if;
  update players set coins = coins - c.coins, updated_at = now() where id = p_id and coins >= c.coins;
  if not found then raise exception 'You need % coins', c.coins; end if;
  update village set wood = wood - c.wood, stone = stone - c.stone where village.id = 1;
end $$;
revoke execute on function public._pay_home from public, anon, authenticated;

create or replace function public.chop_cost(p_wood text) returns integer language sql immutable set search_path = public as $$
  select case when p_wood in ('oak', 'stone') then 4 else 3 end $$;

-- one stone for the village and 2 coins for you. Returns { coins, stone }, or null when you are too tired
create function public.break_stone(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; left_over int; pile int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into p from players where id = p_id for update;
  if p.carrying is not null then raise exception 'Put the log away first'; end if;
  if p.stone_at > now() - interval '6 seconds' then raise exception 'The stone is still whole'; end if;
  if not _can_chop(p_id, 'stone') then return null; end if;
  perform _tire(p_id, 'stone');
  update players set coins = coins + 2, stone_at = now(), updated_at = now() where id = p_id returning coins into left_over;
  update village set stone = stone + 1 where village.id = 1 returning stone into pile;
  return jsonb_build_object('coins', left_over, 'stone', pile);
end $$;
grant execute on function public.break_stone to anon, authenticated;
