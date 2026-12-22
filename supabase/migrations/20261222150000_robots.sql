-- The robot store: robots that follow you. Glim lights your way (drawn in the game only), Lug carries a second log.
-- Pip, the garden robot, stays with the gardens (garden_robot). Same prices as RULES.robots in site/net.js.

alter table public.players add column robots text[] not null default '{}';

-- returns the coins you have left
create function public.buy_robot(p_id text, p_secret text, p_robot text) returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_robot when 'glim' then 60 when 'lug' then 200 end; left_over int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The robot store does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_robot = any(robots)) for update;
  if not found then raise exception 'This robot already lives with you'; end if;
  perform _pay_coins(p_id, price);
  update players set robots = array_append(robots, p_robot), updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

create function public.my_robots(p_id text, p_secret text) returns text[]
language sql stable security definer set search_path = public as $$ select robots from players where id = p_id and secret = p_secret $$;

grant execute on function public.buy_robot, public.my_robots to anon, authenticated;

-- a delivery is two logs when Lug walks with you: twice the coins, twice the wood
create or replace function public.deliver(p_id text, p_secret text) returns integer
language plpgsql security definer set search_path = public as $$
declare logs int; left_over int;
begin
  update players set carrying = null, coins = coins + 5 * case when 'lug' = any(robots) then 2 else 1 end, updated_at = now()
    where id = p_id and secret = p_secret and carrying = 'wood'
    returning case when 'lug' = any(robots) then 2 else 1 end, coins into logs, left_over;
  if not found then return null; end if;
  update village set wood = wood + logs where village.id = 1;
  return left_over;
end $$;
