-- Clover, the forester: a robot that belongs to the whole island. Everyone puts coins into one jar; when 400 are in it, it starts to work.
-- It gathers a seed and plants it where a tree was cut, one a minute, of the kind that stood there. Its trees are free for everyone at once.
-- Nothing runs in the background: _forester_work does what fell due since somebody last asked, also while nobody was on the island.
-- The same numbers as RULES.forester in site/net.js.
create table public.forester (
  id smallint primary key default 1 check (id = 1),
  jar integer not null default 0 check (jar between 0 and 400),
  tree integer,                                     -- the stump it works for now, null: nothing to plant
  due timestamptz,                                  -- the moment its seed goes into the ground
  planted integer not null default 0                -- trees so far
);
insert into public.forester (id) values (1);
alter table public.forester enable row level security;
create policy "everyone reads the forester" on public.forester for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.forester from anon, authenticated;
alter publication supabase_realtime add table public.forester;

create table public.forester_givers (player text primary key references public.players(id) on delete cascade, coins integer not null check (coins > 0));
alter table public.forester_givers enable row level security;          -- no policy: only through forester()
revoke all on public.forester_givers from anon, authenticated;

-- as before, and new: a tree that Clover planted belongs to nobody
create or replace function public._forest() returns table (tree int, wood text, stump boolean, ready boolean, own text)
language sql stable security definer set search_path = public as $$
  select t.tree, coalesce(c.wood, t.wood), c.tree is not null and c.regrow_at is null, c.tree is null or coalesce(c.regrow_at <= now(), false),
    case when c.regrow_at + interval '5 minutes' > now() and c.planted_by <> 'forester' then c.planted_by end
  from _island_trees() t left join cut_trees c on c.tree = t.tree
  where sqrt((t.x + 94) ^ 2 + (t.y + 46) ^ 2) > 12
    and not exists (select 1 from _shop_plots() s where _on_plot(t.x, t.y, s.x, s.y, s.yaw, s.x0, s.y0, s.x1, s.y1))
    and not exists (select 1 from buildings b where b.kind = 'home' and _on_plot(t.x, t.y, b.x, b.y, b.yaw, -6.1, -4.9, 6.9, 4.1))
    and not exists (select 1 from gardens g where _on_plot(t.x, t.y, g.x, g.y, g.yaw, -7.3, -6.8, 7.3, 6.8)) $$;

-- true while there is nothing for it to do now: not bought yet, still busy with its stump, or no stump on the island
create function public._forester_rests(r public.forester) returns boolean language sql stable security definer set search_path = public as $$
  select r.jar < 400 or case when r.tree is null then not exists (select 1 from cut_trees where regrow_at is null)
    else r.due > now() and exists (select 1 from cut_trees where tree = r.tree and regrow_at is null) end $$;

create function public._forester_work() returns void language plpgsql security definer set search_path = public as $$
declare r public.forester; ids int[]; xs float8[]; ys float8[]; i int; x0 float8; y0 float8; best float8; d float8; next int;
begin
  select * into r from forester where id = 1;
  if _forester_rests(r) then return; end if;                                 -- most calls end here, without waiting for anybody
  select * into r from forester where id = 1 for update;
  if _forester_rests(r) then return; end if;                                 -- somebody else's call was faster
  select array_agg(f.tree order by f.tree), array_agg(t.x order by f.tree), array_agg(t.y order by f.tree) into ids, xs, ys
    from _forest() f join _island_trees() t on t.tree = f.tree where f.stump;
  loop
    i := array_position(ids, r.tree);
    if i is not null then
      if r.due > now() then exit; end if;                                    -- this one is still to come
      update cut_trees set regrow_at = r.due + interval '50 seconds', planted_by = 'forester' where tree = r.tree and regrow_at is null;
      if found then r.planted := r.planted + 1; end if;
      x0 := xs[i]; y0 := ys[i]; ids[i] := null;
    elsif r.tree is not null then                                            -- somebody planted there, or built on it
      select x, y into x0, y0 from _island_trees() where tree = r.tree;
    end if;
    next := null; best := null;                                              -- on to the nearest stump
    for j in 1 .. coalesce(array_length(ids, 1), 0) loop
      if ids[j] is null then continue; end if;
      d := coalesce((xs[j] - x0) ^ 2 + (ys[j] - y0) ^ 2, j);
      if best is null or d < best then best := d; next := ids[j]; end if;
    end loop;
    r.due := case when next is not null then least(coalesce(r.due, now()), now()) + interval '1 minute' end;
    r.tree := next;
    if next is null then exit; end if;
  end loop;
  update forester set tree = r.tree, due = r.due, planted = r.planted where id = 1;
end $$;

-- What everyone sees: the jar, who filled it, and what it is up to. ms: until the seed is in the ground.
create function public.forester() returns jsonb language plpgsql security definer set search_path = public as $$
begin
  perform _forester_work();
  return (select jsonb_build_object('jar', f.jar, 'tree', f.tree, 'ms', (extract(epoch from f.due - now()) * 1000)::int, 'planted', f.planted,
    'givers', coalesce((select jsonb_agg(jsonb_build_object('name', p.name, 'coins', g.coins) order by g.coins desc, p.name) from forester_givers g join players p on p.id = g.player), '[]'))
    from forester f where f.id = 1);
end $$;

-- Coins into the jar, never more than still fit. Returns your coins.
create function public.forester_give(p_id text, p_secret text, p_coins int) returns integer
language plpgsql security definer set search_path = public as $$
declare had int; n int;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_coins is null or p_coins < 1 then raise exception 'The jar takes coins'; end if;
  select jar into had from forester where id = 1 for update;
  n := least(p_coins, 400 - had);
  if n = 0 then raise exception 'The jar is full already'; end if;
  perform _pay_coins(p_id, n);
  insert into forester_givers values (p_id, n) on conflict (player) do update set coins = forester_givers.coins + excluded.coins;
  update forester set jar = jar + n where id = 1;
  perform _forester_work();
  return (select coins from players where id = p_id);
end $$;

revoke execute on function public._forester_rests, public._forester_work from public, anon, authenticated;
revoke execute on function public.forester, public.forester_give from public;
grant execute on function public.forester, public.forester_give to anon, authenticated;
