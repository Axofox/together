-- Homes grow on their own plot: level 1 hut, 2 cottage, 3 manor (Tina, 2026-12-21: 3 levels).
-- Prices and times are first guesses. The game shows the same numbers from HOMES in site/net.js.
alter table public.buildings add column level smallint not null default 1 check (level between 1 and 3);

-- upgrade your own home by one level. p_level is the level you want: a double tap asks for the same level
-- twice, so it can only be paid once. The new level counts as finished at done_at.
create or replace function public.upgrade_building(p_id text, p_secret text, p_building uuid, p_level integer)
returns public.buildings language plpgsql security definer set search_path to 'public' as $$
declare b public.buildings; cost_coins int; cost_wood int; takes interval;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into b from buildings where id = p_building and owner = p_id for update;
  if not found then raise exception 'This is not your home'; end if;
  if b.done_at > now() then raise exception 'The builders are still busy here'; end if;
  if p_level is distinct from b.level + 1 or p_level > 3 then raise exception 'This home can''t get that upgrade'; end if;
  if p_level = 2 then cost_coins := 60;  cost_wood := 20; takes := interval '1 minute';
  else                cost_coins := 150; cost_wood := 40; takes := interval '3 minutes';
  end if;
  -- any exception below undoes everything, so coins never go without the upgrade
  update players set coins = coins - cost_coins, updated_at = now() where id = p_id and coins >= cost_coins;
  if not found then raise exception 'You need % coins', cost_coins; end if;
  update village set wood = wood - cost_wood where village.id = 1 and wood >= cost_wood;
  if not found then raise exception 'The storehouse needs % wood', cost_wood; end if;
  update buildings set level = p_level, done_at = now() + takes where id = p_building returning * into b;
  return b;
end $$;
revoke all on function public.upgrade_building from public;
grant execute on function public.upgrade_building to anon, authenticated;

-- removing a home gives back half of all the coins that went into it: 15, 45 or 120
create or replace function public.remove_building(p_id text, p_secret text, p_building uuid)
returns integer language plpgsql security definer set search_path to 'public' as $$
declare lvl int;
begin
  if not _me(p_id, p_secret) then return null; end if;
  delete from buildings where id = p_building and owner = p_id returning level into lvl;
  if not found then return null; end if;
  update players set coins = coins + case lvl when 1 then 15 when 2 then 45 else 120 end, updated_at = now() where id = p_id;
  return (select coins from players where id = p_id);
end $$;
