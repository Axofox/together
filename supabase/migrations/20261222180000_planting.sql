-- Planting. A cut tree stays a stump until somebody plants a new one there; the new tree grows for 50 seconds.
-- The last 10 trees are protected. The first time only 10 are left, the greenhouse starts to sell tree seeds.
-- The same numbers as RULES.trees in site/net.js.

-- a stump has no regrow_at. wood: the kind that was planted (null: the tree that always stood here). Trees that are growing back now still do.
alter table public.cut_trees alter column regrow_at drop not null;
alter table public.cut_trees add column wood text, add column planted_by text;
alter table public.village add column seeds_open boolean not null default false;

-- the trees of the published Studio island; the number of a tree is its place among them
create function public._island_trees() returns table (tree int, x float8, y float8, wood text)
language sql stable security definer set search_path = public as $$
  select (row_number() over (order by i))::int - 1, (o ->> 'x')::float8, (o ->> 'y')::float8,
    case when kind ~ '^(oak_|beech_B)' then 'oak' when kind ~ '^beech_' then 'apple' when kind ~ '^birch_' then 'birch' else 'pine' end
  from (select e.i, e.o, e.o ->> 'type' as kind from island_edits, jsonb_array_elements(state -> 'objects') with ordinality e(o, i) where slot = 'live') t
  where kind ~ '^(oak|beech|birch|pine)_[A-D](_young|_sapling)?$' $$;

-- is this point on a plot (x0, y0, x1, y1 in the plot's own metres)?
create function public._on_plot(px float8, py float8, x float8, y float8, yaw float8, x0 float8, y0 float8, x1 float8, y1 float8) returns boolean
language sql immutable set search_path = public as $$
  select (px - x) * cos(yaw) + (py - y) * sin(yaw) between x0 and x1 and (py - y) * cos(yaw) - (px - x) * sin(yaw) between y0 and y1 $$;

-- The plots of the shops, grown by their margin and 1 metre more (clearTreesFor in site/main.js): replace this function when a shop moves
create function public._shop_plots() returns table (x float8, y float8, yaw float8, x0 float8, y0 float8, x1 float8, y1 float8)
language sql immutable set search_path = public as $$
  values (-150.5::float8, -1.0::float8, 0::float8, -6.6::float8, -7.2::float8, 9.2::float8, 3.6::float8),     -- tavern
    (-157.8, -19.4, pi(), -7, -5.3, 7, 4.4),                                                                    -- greenhouse
    (-122.8, -19.4, pi(), -5.9, -5.2, 8, 4.4) $$;                                                               -- robot store

-- Every tree that stands or stood, without those that made room for a building. A home's and a garden's plot: PLOT and
-- GARDEN in site/, with the same margins; 12 metres around the lantern tree are free.
-- ready: can be cut. own: whoever planted it cuts it first, for 5 minutes after it has grown.
create function public._forest() returns table (tree int, wood text, stump boolean, ready boolean, own text)
language sql stable security definer set search_path = public as $$
  select t.tree, coalesce(c.wood, t.wood), c.tree is not null and c.regrow_at is null, c.tree is null or coalesce(c.regrow_at <= now(), false),
    case when c.regrow_at + interval '5 minutes' > now() then c.planted_by end
  from _island_trees() t left join cut_trees c on c.tree = t.tree
  where sqrt((t.x + 94) ^ 2 + (t.y + 46) ^ 2) > 12
    and not exists (select 1 from _shop_plots() s where _on_plot(t.x, t.y, s.x, s.y, s.yaw, s.x0, s.y0, s.x1, s.y1))
    and not exists (select 1 from buildings b where b.kind = 'home' and _on_plot(t.x, t.y, b.x, b.y, b.yaw, -6.1, -4.9, 6.9, 4.1))
    and not exists (select 1 from gardens g where _on_plot(t.x, t.y, g.x, g.y, g.yaw, -7.3, -6.8, 7.3, 6.8)) $$;

-- the number on everybody's screen. free: trees that anyone may cut, the last 10 of them are protected
create function public.forest() returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('left', count(*) filter (where ready), 'free', count(*) filter (where ready and own is null),
    'growing', count(*) filter (where not ready and not stump), 'stumps', count(*) filter (where stump), 'open', (select seeds_open from village where id = 1)) from _forest() $$;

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
  insert into cut_trees (tree, cut_at, cut_by) values (p_tree, now(), p_id)
  on conflict (tree) do update set cut_at = excluded.cut_at, cut_by = excluded.cut_by, regrow_at = null, planted_by = null;
  update players set carrying = 'wood', log = t.wood, updated_at = now() where id = p_id;
  if t.own is null and free - 1 <= 10 then update village set seeds_open = true where id = 1 and not seeds_open; end if;
  return true;
end $$;

-- Tree seeds. With no coins and no seeds the gardener gives you a pine seed, so nobody is ever stuck. Returns your shed.
create function public.buy_tree_seeds(p_id text, p_secret text, p_wood text, p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare price int := case p_wood when 'pine' then 1 when 'apple' then 1 when 'birch' then 2 when 'oak' then 3 end; me players; s jsonb;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if not (select seeds_open from village where id = 1) then raise exception 'Tree seeds come when only 10 trees are left'; end if;
  if price is null or p_n is null or p_n not between 1 and 99 then raise exception 'The greenhouse does not sell that'; end if;
  select * into me from players where id = p_id for update;
  if not (p_wood = 'pine' and p_n = 1 and me.coins = 0 and me.carrying is null
    and not exists (select 1 from jsonb_object_keys(me.shed) k where k like 'tree\_%')) then perform _pay_coins(p_id, price * p_n); end if;
  update players set shed = _put(shed, 'tree_' || p_wood, p_n), updated_at = now() where id = p_id returning shed into s;
  return s;
end $$;

-- a seed goes in where a stump is
create function public.plant_tree(p_id text, p_secret text, p_tree int, p_wood text) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform 1 from cut_trees where tree = p_tree and regrow_at is null for update;
  if not found or not exists (select 1 from _forest() where tree = p_tree) then raise exception 'Something grows here already'; end if;
  if not _use_shed(p_id, 'tree_' || p_wood, 1) then raise exception 'You have no seeds left. The greenhouse sells them.'; end if;
  update cut_trees set regrow_at = now() + interval '50 seconds', wood = p_wood, planted_by = p_id where tree = p_tree;
  return true;
end $$;

drop function public.tree_regrow();
drop function public.tree_wood(integer);
revoke execute on function public._island_trees, public._on_plot, public._shop_plots, public._forest from public, anon, authenticated;
grant execute on function public.forest, public.buy_tree_seeds, public.plant_tree to anon, authenticated;
