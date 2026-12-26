-- Shoes from the tailor, for show only. Bought once and worn as often as you like, like the hats.
-- Same names and prices as RULES.shoes in site/net.js. Models: tools/shoe_shop.py.
alter table public.players add column shoes text[] not null default '{}', add column shoe text;

-- bought is worn; returns the coins you have left
create function public.buy_shoes(p_id text, p_secret text, p_shoe text) returns integer
language plpgsql security definer set search_path = public as $$
declare left_over int; price int := case p_shoe when 'clogs' then 25 when 'bunnies' then 45 when 'ducks' then 80 when 'frogs' then 140 when 'wings' then 320 when 'steamers' then 850 end;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The tailor does not sell that'; end if;
  perform 1 from players where id = p_id and not (p_shoe = any(shoes)) for update;
  if not found then raise exception 'These shoes are yours already'; end if;
  perform _pay_coins(p_id, price);
  update players set shoes = array_append(shoes, p_shoe), shoe = p_shoe, updated_at = now() where id = p_id returning coins into left_over;
  return left_over;
end $$;

-- null: back into your own boots
create function public.wear_shoes(p_id text, p_secret text, p_shoe text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update players set shoe = p_shoe, updated_at = now() where id = p_id and (p_shoe is null or p_shoe = any(shoes));
  if not found then raise exception 'These shoes are not yours'; end if;
end $$;

create function public.my_shoes(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select jsonb_build_object('shoes', shoes, 'shoe', shoe) from players where id = p_id and secret = p_secret $$;

revoke execute on function public.buy_shoes, public.wear_shoes, public.my_shoes from public;
grant execute on function public.buy_shoes, public.wear_shoes, public.my_shoes to anon, authenticated;
