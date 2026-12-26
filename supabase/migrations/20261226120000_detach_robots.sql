-- Detach a robot: it stops following you until you take it along again. A detached robot moves from players.robots to
-- players.parked, so every rule that looks at robots (Lug's second log in deliver and at the castle) counts only the ones with you.

alter table public.players add column parked text[] not null default '{}';

-- p_on: take it along (true) or leave it behind (false)
create function public.set_robot(p_id text, p_secret text, p_robot text, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_on then
    update players set parked = array_remove(parked, p_robot), robots = array_append(robots, p_robot), updated_at = now() where id = p_id and p_robot = any(parked);
  else
    update players set robots = array_remove(robots, p_robot), parked = array_append(parked, p_robot), updated_at = now() where id = p_id and p_robot = any(robots);
  end if;
  if not found then raise exception 'That robot does not live with you'; end if;
end $$;

create function public.my_parked(p_id text, p_secret text) returns text[]
language sql stable security definer set search_path = public as $$ select parked from players where id = p_id and secret = p_secret $$;

grant execute on function public.set_robot, public.my_parked to anon, authenticated;

-- a detached robot is still yours: the store does not sell it twice
create or replace function public.buy_robot(p_id text, p_secret text, p_robot text) returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_robot when 'glim' then 60 when 'lug' then 300 when 'gust' then 400 end; left_over int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The robot store does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_robot = any(robots || parked)) for update;
  if not found then raise exception 'This robot already lives with you'; end if;
  if p_robot = 'lug' then perform _need_home(p_id, 3, 'Lug'); end if;
  if p_robot = 'gust' then perform _need_home(p_id, 4, 'Gust'); end if;
  perform _pay_coins(p_id, price);
  update players set robots = array_append(robots, p_robot), updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;
