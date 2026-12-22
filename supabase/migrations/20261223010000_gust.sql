-- Gust, a robot that blows you along: you walk a quarter faster (the walking itself happens in the game, paceOf in site/net.js).
-- Costs 400 coins and asks for a home of level 4. Same numbers as RULES.robots in site/net.js. Glim and Lug stay as they were.
create or replace function public.buy_robot(p_id text, p_secret text, p_robot text) returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_robot when 'glim' then 60 when 'lug' then 300 when 'gust' then 400 end; left_over int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The robot store does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_robot = any(robots)) for update;
  if not found then raise exception 'This robot already lives with you'; end if;
  if p_robot = 'lug' then perform _need_home(p_id, 3, 'Lug'); end if;
  if p_robot = 'gust' then perform _need_home(p_id, 4, 'Gust'); end if;
  perform _pay_coins(p_id, price);
  update players set robots = array_append(robots, p_robot), updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;
