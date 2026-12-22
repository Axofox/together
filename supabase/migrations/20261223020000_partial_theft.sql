-- Thieves take only part of a crop. How many ripe beds of a kind stay with the owner depends on what the tavern pays for it.
-- Comes after 20261222230000_garden_thieves.sql. The same numbers as RULES.garden.leave in site/net.js.
create function public._beds_left(p_pay integer) returns integer language sql immutable set search_path = public as $$
  select case when p_pay >= 20 then 3 when p_pay >= 10 then 2 else 1 end $$;
revoke execute on function public._beds_left from public, anon, authenticated;

-- as before, with the check for the beds that stay
create or replace function public.garden_steal(p_id text, p_secret text, p_garden uuid, p_bed int) returns public.gardens
language plpgsql security definer set search_path = public as $$
declare g public.gardens; b jsonb; c record; keep int; ripe int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into g from gardens where id = p_garden for update;                   -- the garden first, then the player: the same order everywhere
  if not found then raise exception 'This garden is gone'; end if;
  if g.owner = p_id then raise exception 'This is your own garden'; end if;
  g := _tend(g, _now_ms());
  b := case when p_bed between 0 and 8 then g.beds -> p_bed end;
  select * into c from crops() where crop = b ->> 'crop';
  if not found then raise exception 'Nothing grows here'; end if;
  if (b ->> 'at')::bigint + c.minutes * 60000 > _now_ms() + 5000 then raise exception 'Not ripe yet'; end if;
  keep := _beds_left(c.pay);
  select count(*) into ripe from jsonb_array_elements(g.beds) o where o ->> 'crop' = c.crop and (o ->> 'at')::bigint + c.minutes * 60000 <= _now_ms() + 5000;
  if ripe <= keep then raise exception '%', case when keep > 1 then format('The last %s ripe beds of this stay with the owner', keep) else 'The last ripe bed of this stays with the owner' end; end if;
  g.beds := jsonb_set(g.beds, array[p_bed::text], case when c.fruit
    then b || jsonb_build_object('at', _now_ms(), 'n', (b ->> 'n')::int + 1) else 'null'::jsonb end);
  update players set basket = _put(basket, c.crop, 1), updated_at = now() where id = p_id;
  insert into island_private.garden_thefts (owner, thief, crop) values (g.owner, p_id, c.crop);
  return _save_garden(g);
end $$;
