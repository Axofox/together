-- The farmers market: one egg, milk, truffle or wool, bought for coins. The price is twice what the tavern pays (RULES.market.goods in site/net.js),
-- and the half the tavern would pay goes to whoever runs that farm, unless that is the buyer. So buying and selling again never earns anything.
create function public.buy_goods(p_id text, p_secret text, p_good text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare price int := case p_good when 'egg' then 6 when 'milk' then 18 when 'truffle' then 32 when 'wool' then 12 end; seller text; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if price is null then raise exception 'The market does not sell that'; end if;
  if p_good = 'egg' then
    select owner into seller from farm where owner is not null and owner <> p_id order by random() limit 1;
  else
    select f.owner into seller from pasture f join pasture_kinds() k on k.id = f.id where k.good = p_good and f.owner <> p_id;
  end if;
  perform 1 from players where id in (p_id, seller) order by id for update;
  update players set coins = coins - price,
      eggs = eggs + case when p_good = 'egg' then 1 else 0 end,
      goods = case when p_good = 'egg' then goods else _put(goods, p_good, 1) end,
      updated_at = now()
    where id = p_id and coins >= price returning * into p;
  if not found then raise exception 'You need % coins', price; end if;
  update players set coins = coins + price / 2 where id = seller;
  return jsonb_build_object('coins', p.coins, 'eggs', p.eggs, 'goods', p.goods, 'owner', seller, 'share', case when seller is null then 0 else price / 2 end);
end $$;
revoke execute on function public.buy_goods from public;
grant execute on function public.buy_goods to anon, authenticated;

-- The market's plot, so the count of trees left leaves out the trees that stand under it (MARKET in site/marketplan.js). The rest as before.
create or replace function public._shop_plots() returns table (x float8, y float8, yaw float8, x0 float8, y0 float8, x1 float8, y1 float8)
language sql immutable set search_path = public as $$
  values (-151.6::float8, 5.8::float8, 0::float8, -6.6::float8, -7.2::float8, 9.2::float8, 3.6::float8),   -- tavern
    (-159.7, -13.35, pi() / 2, -7, -5.3, 7, 4.4),   -- greenhouse
    (-151.4, -23.95, pi() / 2, -6.2, -5, 6.2, 4.6),   -- wood workshop
    (-140.4, -21.88, -pi() / 2, -5.6, -5, 6, 4.4),   -- tool shop
    (-127.8, -16.4, pi(), -5.9, -5.2, 8, 4.4),   -- robot store
    (-126.65, -5.3, 0, -6.3, -5, 8.1, 4.4),   -- tailor
    (-145.8, -10.9, 0, -5.5, -5.5, 5.5, 5.5),   -- square
    (-145.8, -10.9, 0, -5.5, 3.5, -0.5, 11.5),   -- path north to the tavern
    (-145.8, -10.9, 0, -11.5, -2.5, -3.5, 2.5),   -- path west to the greenhouse
    (-145.8, -10.9, 0, -2.5, -23.5, 2.5, -3.5),   -- path south
    (-145.8, -10.9, 0, 3.5, -2.5, 23.5, 2.5),   -- path east
    (-75, -3.5, 0, -2.8, -19.6, 2.8, -15.2),   -- shore end of the fishing hut's bridge
    (-66.5, -62, pi() / 2, -14.5, -13.6, 14.5, 13.2) $$;   -- farmers market
