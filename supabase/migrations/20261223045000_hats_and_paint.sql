-- Hats and home colours, for show only. Hats are bought once and worn as often as you like, paint is paid each time.
-- Same names and prices as RULES.hats and RULES.paint in site/net.js. Models: tools/hats.py.
alter table public.players add column hats text[] not null default '{}', add column hat text;
alter table public.buildings add column door text, add column roof text;          -- null: the way it was built

-- bought is worn; returns the coins you have left
create function public.buy_hat(p_id text, p_secret text, p_hat text) returns integer
language plpgsql security definer set search_path = public as $$
declare left_over int; price int := case p_hat when 'beanie' then 30 when 'straw' then 50 when 'acorn' then 90 when 'mushroom' then 150 when 'teapot' then 350 when 'inventor' then 900 end;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The tool shop does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_hat = any(hats)) for update;
  if not found then raise exception 'This hat is yours already'; end if;
  perform _pay_coins(p_id, price);
  update players set hats = array_append(hats, p_hat), hat = p_hat, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

-- null: take it off
create function public.wear_hat(p_id text, p_secret text, p_hat text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update players set hat = p_hat, updated_at = now() where id = p_id and (p_hat is null or p_hat = any(hats));
  if not found then raise exception 'This hat is not yours'; end if;
end $$;

create function public.my_hats(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select jsonb_build_object('hats', hats, 'hat', hat) from players where id = p_id and secret = p_secret $$;

-- p_part: door (with the shutters) or roof. p_color null: back to how it was built, free
create function public.paint_home(p_id text, p_secret text, p_part text, p_color text) returns public.buildings
language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_part is null or p_part not in ('door', 'roof') or p_color not in ('teal', 'sky', 'plum', 'rose', 'berry', 'honey', 'moss', 'slate') then raise exception 'There is no such paint'; end if;
  select * into b from buildings where owner = p_id and kind = 'home' for update;
  if not found then raise exception 'You have no home yet'; end if;
  if b.done_at > now() then raise exception 'The builders are still busy'; end if;
  if p_part = 'roof' and b.level < 2 then raise exception 'The roof needs a home of level 2'; end if;
  if (case p_part when 'door' then b.door else b.roof end) is not distinct from p_color then raise exception 'It has this colour already'; end if;
  if p_color is not null then perform _pay_coins(p_id, case p_part when 'door' then 25 else 75 end); end if;
  update buildings set door = case p_part when 'door' then p_color else door end, roof = case p_part when 'roof' then p_color else roof end where id = b.id returning * into b;
  return b;
end $$;

revoke execute on function public.buy_hat, public.wear_hat, public.my_hats, public.paint_home from public;
grant execute on function public.buy_hat, public.wear_hat, public.my_hats, public.paint_home to anon, authenticated;
