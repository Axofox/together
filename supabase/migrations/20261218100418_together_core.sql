-- Together: shared island state for a small friends game.
-- No accounts: each browser keeps a random player id. Tables are readable by
-- everyone; changes that move coins or goods go through the functions below,
-- so the rules (prices, pay) live in one place.

create table public.players (
  id text primary key check (char_length(id) between 8 and 64),
  name text not null check (char_length(name) between 1 and 24),
  look smallint not null default 1 check (look between 1 and 4),
  x real not null default 0,
  y real not null default 0,
  coins integer not null default 20 check (coins >= 0),
  carrying text check (carrying in ('wood')),
  updated_at timestamptz not null default now()
);

create table public.village (
  id smallint primary key default 1 check (id = 1),
  wood integer not null default 0,
  stone integer not null default 0
);
insert into public.village (id) values (1);

create table public.cut_trees (
  tree integer primary key,
  cut_at timestamptz not null default now(),
  cut_by text references public.players(id) on delete set null
);

create table public.buildings (
  id uuid primary key default gen_random_uuid(),
  owner text references public.players(id) on delete set null,
  kind text not null check (kind in ('hut')),
  x real not null, y real not null, yaw real not null default 0,
  created_at timestamptz not null default now(),
  done_at timestamptz not null default now() + interval '20 seconds'
);

alter table public.players enable row level security;
alter table public.village enable row level security;
alter table public.cut_trees enable row level security;
alter table public.buildings enable row level security;

create policy "everyone reads players" on public.players for select to anon, authenticated using (true);
create policy "everyone reads village" on public.village for select to anon, authenticated using (true);
create policy "everyone reads cut trees" on public.cut_trees for select to anon, authenticated using (true);
create policy "everyone reads buildings" on public.buildings for select to anon, authenticated using (true);

-- trees regrow after this long
create or replace function public.tree_regrow() returns interval language sql immutable as $$ select interval '20 minutes' $$;

-- join or come back: create the player, or update name and look; returns the saved row
create or replace function public.join_island(p_id text, p_name text, p_look smallint, p_x real, p_y real)
returns public.players language plpgsql security definer set search_path = public as $$
declare r public.players;
begin
  insert into players (id, name, look, x, y) values (p_id, left(trim(p_name), 24), p_look, p_x, p_y)
  on conflict (id) do update set name = left(trim(excluded.name), 24), look = excluded.look, updated_at = now()
  returning * into r;
  return r;
end $$;

-- remember where you are (called every few seconds and on leaving)
create or replace function public.save_position(p_id text, p_x real, p_y real)
returns void language sql security definer set search_path = public as $$
  update players set x = p_x, y = p_y, updated_at = now() where id = p_id;
$$;

-- chop a tree: only if it's standing (never cut, or regrown) and your hands are free
create or replace function public.chop_tree(p_id text, p_tree integer)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if (select carrying from players where id = p_id) is not null then return false; end if;
  insert into cut_trees (tree, cut_at, cut_by) values (p_tree, now(), p_id)
  on conflict (tree) do update set cut_at = now(), cut_by = p_id
    where cut_trees.cut_at < now() - tree_regrow();
  if not found then return false; end if;
  update players set carrying = 'wood', updated_at = now() where id = p_id;
  return true;
end $$;

-- deliver what you carry to the storehouse: goes into the shared pool, you get paid
create or replace function public.deliver(p_id text)
returns integer language plpgsql security definer set search_path = public as $$
declare pay integer := 5;
begin
  update players set carrying = null, coins = coins + pay, updated_at = now()
  where id = p_id and carrying = 'wood';
  if not found then return null; end if;
  update village set wood = wood + 1 where id = 1;
  return (select coins from players where id = p_id);
end $$;

-- buy a drink at the tavern
create or replace function public.buy_drink(p_id text)
returns integer language plpgsql security definer set search_path = public as $$
begin
  update players set coins = coins - 2, updated_at = now() where id = p_id and coins >= 2;
  if not found then return null; end if;
  return (select coins from players where id = p_id);
end $$;

-- build a hut: 30 coins and 10 wood from the shared storehouse
create or replace function public.build(p_id text, p_kind text, p_x real, p_y real, p_yaw real)
returns public.buildings language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if p_kind <> 'hut' then raise exception 'unknown building'; end if;
  if (select wood from village where id = 1) < 10 then raise exception 'not enough wood in the storehouse'; end if;
  update players set coins = coins - 30, updated_at = now() where id = p_id and coins >= 30;
  if not found then raise exception 'not enough coins'; end if;
  update village set wood = wood - 10 where id = 1;
  insert into buildings (owner, kind, x, y, yaw) values (p_id, p_kind, p_x, p_y, p_yaw) returning * into b;
  return b;
end $$;

revoke all on function public.join_island, public.save_position, public.chop_tree, public.deliver, public.buy_drink, public.build from public;
grant execute on function public.join_island, public.save_position, public.chop_tree, public.deliver, public.buy_drink, public.build to anon, authenticated;

alter publication supabase_realtime add table public.cut_trees, public.buildings, public.village, public.players;
