-- More drinks at the tavern and the market tables: beer, vodka, tequila and palinca. The same numbers as RULES.drinks in site/net.js.
-- p_menu: which wishes the game that asks can draw. A tab opened before this update asks without it and only ever fancies the old dishes.
alter table public.players drop constraint players_craving_check;
alter table public.players add constraint players_craving_check check (craving in ('cider', 'kettle', 'soup', 'omelette', 'beer', 'vodka', 'tequila', 'palinca', 'company'));

-- only what the tavern can serve right now, and company only when somebody is here. With the longer menu both count double, so they come up as often as before.
drop function public._pick_craving(text);
create function public._pick_craving(p_id text, p_menu integer) returns text language sql volatile security definer set search_path = public as $$
  select w from unnest(array['cider', 'kettle', 'soup']
    || case when p_menu >= 2 then array['beer', 'vodka', 'tequila', 'palinca'] else '{}' end
    || case when exists (select from farm where kitchen > 0) then array_fill('omelette'::text, array[case when p_menu >= 2 then 4 else 2 end]) else '{}' end
    || case when exists (select from _company(p_id)) then array_fill('company'::text, array[case when p_menu >= 2 then 4 else 2 end]) else '{}' end) w order by random() limit 1 $$;

-- as before, and it says which menu the tavern has
drop function public.crave(text, text);
create function public.crave(p_id text, p_secret text, p_menu integer default 1) returns jsonb language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found then return null; end if;
  if p.updated_at < now() - interval '1 minute' then p.crave_next := greatest(p.crave_next, now() + interval '4 minutes'); end if;    -- just back: first settle in
  if p.craving is not null and p.crave_until <= now() then p.craving := null; p.crave_next := now() + interval '20 minutes'; end if;
  if p.craving = 'omelette' and not exists (select from farm where kitchen > 0) then p.craving := _pick_craving(p_id, p_menu); end if;  -- sold out: something else then
  if p.craving is null and p.crave_next <= now() and coalesce(p.happy_until, '-infinity') <= now() then
    p.craving := _pick_craving(p_id, p_menu); p.crave_until := now() + interval '8 minutes';
  end if;
  update players set craving = p.craving, crave_until = p.crave_until, crave_next = p.crave_next where id = p_id;
  return jsonb_build_object('what', p.craving, 'left', extract(epoch from p.crave_until - now()),
    'next', extract(epoch from p.crave_next - now()), 'happy', greatest(0, coalesce(extract(epoch from p.happy_until - now()), 0)), 'menu', 2);
end $$;

-- p_payer buys p_what for p_eater. Returns the coins left, null: not on the menu, sold out or too expensive.
create or replace function public._serve(p_payer text, p_secret text, p_eater text, p_what text) returns integer language plpgsql security definer set search_path = public as $$
declare f public.farm; c int;
  price int := case p_what when 'cider' then 2 when 'kettle' then 5 when 'soup' then 4 when 'omelette' then 6 when 'beer' then 3 when 'vodka' then 6 when 'tequila' then 7 when 'palinca' then 8 end;
  gives int := case p_what when 'cider' then 20 when 'kettle' then 60 when 'soup' then 45 when 'omelette' then 100 when 'beer' then 32 when 'vodka' then 68 when 'tequila' then 78 when 'palinca' then 88 end;
begin
  if p_what = 'omelette' then
    perform 1 from farm order by id for update;
    select * into f from farm where kitchen > 0 order by kitchen desc, id limit 1;
    if not found then return null; end if;
  end if;
  update players set coins = coins - price where id = p_payer and secret = p_secret and coins >= price returning coins into c;
  if c is null then return null; end if;
  update players p set stamina = least(100, _stamina_now(p) + gives), stamina_at = now() where id = p_eater;
  update players set updated_at = now() where id = p_payer;
  if p_what = 'omelette' then
    update farm set kitchen = kitchen - 1, jar = jar + case when owner <> p_payer then 2 else 0 end, rev = rev + 1 where id = f.id;
  end if;
  return c;
end $$;
create or replace function public.buy_drink(p_id text, p_secret text, p_drink text default 'cider') returns integer
language sql security definer set search_path = public as $$ select _buy(p_id, p_secret, p_drink) where p_drink in ('cider', 'kettle', 'soup', 'beer', 'vodka', 'tequila', 'palinca') $$;

revoke execute on function public._pick_craving from public, anon, authenticated;
revoke execute on function public.crave from public;
grant execute on function public.crave to anon, authenticated;
