-- Stamina: chopping makes you tired, drinks help, sleep at home and sitting down are free. The same numbers as RULES.stamina and RULES.drinks in site/net.js.
-- Nothing runs in the background: the row holds what you had at stamina_at, and _stamina_now adds the rest you got since then.
alter table public.players add column stamina real not null default 100 check (stamina between 0 and 100);
alter table public.players add column stamina_at timestamptz not null default now();
alter table public.players add column rest text check (rest in ('sit', 'sleep'));        -- null: up and about

create function public.chop_cost(p_wood text) returns integer language sql immutable set search_path = public as $$
  select case p_wood when 'oak' then 4 else 3 end $$;

-- seconds from empty to full in your own bed; null without a finished home. While the builders are busy it is the level before.
create function public._sleep_seconds(p_id text) returns integer language sql stable security definer set search_path = public as $$
  select (array[60, 50, 40, 30, 20])[level - (done_at > now())::int] from buildings where owner = p_id and kind = 'home' $$;

-- Sitting fills you up in 180 seconds. So does being away: a game that is open saves its place every 5 seconds.
create function public._stamina_now(p public.players) returns real language sql stable security definer set search_path = public as $$
  select least(100, p.stamina + 100 * greatest(0,
    case p.rest when 'sit' then extract(epoch from now() - p.stamina_at) / 180
                when 'sleep' then extract(epoch from now() - p.stamina_at) / _sleep_seconds(p.id) end,
    case when p.updated_at < now() - interval '1 minute' then extract(epoch from now() - greatest(p.updated_at, p.stamina_at)) / 180 end))::real $$;

-- sit down ('sit'), go to bed ('sleep') or get up (null). Gives back your stamina; null for a player who is new here.
create function public.rest(p_id text, p_secret text, p_kind text) returns real
language plpgsql security definer set search_path = public as $$
declare left_over real;
begin
  if p_kind = 'sleep' and _sleep_seconds(p_id) is null then p_kind := null; end if;       -- no bed
  update players p set stamina = _stamina_now(p), stamina_at = now(), rest = p_kind where id = p_id and secret = p_secret returning stamina into left_over;
  return left_over;
end $$;

-- the two steps of a chop: is there enough stamina left, and take it after the tree fell
create function public._can_chop(p_id text, p_wood text) returns boolean language sql stable security definer set search_path = public as $$
  select _stamina_now(p) >= chop_cost(p_wood) from players p where id = p_id $$;
create function public._tire(p_id text, p_wood text) returns void language sql security definer set search_path = public as $$
  update players p set stamina = greatest(0, _stamina_now(p) - chop_cost(p_wood)), stamina_at = now(), rest = null where id = p_id $$;

create or replace function public.chop_tree(p_id text, p_secret text, p_tree integer)
returns boolean language plpgsql security definer set search_path = public as $$
declare t record; free int;
begin
  if not _me(p_id, p_secret) then return false; end if;
  if (select carrying from players where id = p_id) is not null then return false; end if;
  perform 1 from village where id = 1 for update;                          -- one axe at a time, so nobody takes one of the last 10
  select count(*) filter (where ready and own is null) into free from _forest();
  select * into t from _forest() where tree = p_tree;
  if not found or not t.ready or t.own <> p_id or (t.own is null and free <= 10) then return false; end if;
  if t.wood = 'oak' and not exists (select 1 from players where id = p_id and 'axe' = any(tools)) then return false; end if;
  if not _can_chop(p_id, t.wood) then return false; end if;                                 -- too tired
  insert into cut_trees (tree, cut_at, cut_by) values (p_tree, now(), p_id)
  on conflict (tree) do update set cut_at = excluded.cut_at, cut_by = excluded.cut_by, regrow_at = null, planted_by = null;
  perform _tire(p_id, t.wood);
  update players set carrying = 'wood', log = t.wood, updated_at = now() where id = p_id;
  if t.own is null and free - 1 <= 10 then update village set seeds_open = true where id = 1 and not seeds_open; end if;
  return true;
end $$;

-- one function with a default, so a game that is still open from before keeps buying cider
drop function public.buy_drink(text, text);
create function public.buy_drink(p_id text, p_secret text, p_drink text default 'cider') returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_drink when 'cider' then 2 when 'kettle' then 5 end; gives int := case p_drink when 'cider' then 20 when 'kettle' then 60 end; left_over int;
begin
  update players p set coins = coins - price, stamina = least(100, _stamina_now(p) + gives), stamina_at = now(), updated_at = now()
    where id = p_id and secret = p_secret and coins >= price returning coins into left_over;
  return left_over;
end $$;

revoke execute on function public._sleep_seconds, public._stamina_now, public._can_chop, public._tire from public, anon, authenticated;
revoke execute on function public.rest, public.buy_drink from public;
grant execute on function public.rest, public.buy_drink, public.chop_cost to anon, authenticated;
