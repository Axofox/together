-- each player proves who they are with a secret only their browser knows
alter table public.players add column secret text;
update public.players set secret = md5(random()::text) where secret is null;
alter table public.players alter column secret set not null;

-- nobody can read the secret column through the API
revoke select on public.players from anon, authenticated;
grant select (id, name, look, x, y, coins, carrying, updated_at) on public.players to anon, authenticated;

create or replace function public.tree_regrow() returns interval language sql immutable set search_path = public
as $$ select interval '20 minutes' $$;

drop function public.join_island(text, text, smallint, real, real);
drop function public.save_position(text, real, real);
drop function public.chop_tree(text, integer);
drop function public.deliver(text);
drop function public.buy_drink(text);
drop function public.build(text, text, real, real, real);

create or replace function public._me(p_id text, p_secret text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from players where id = p_id and secret = p_secret);
$$;
revoke all on function public._me from public, anon, authenticated;

create or replace function public.join_island(p_id text, p_secret text, p_name text, p_look smallint, p_x real, p_y real)
returns table (id text, name text, look smallint, x real, y real, coins integer, carrying text)
language plpgsql security definer set search_path = public as $$
begin
  if char_length(p_secret) < 16 then raise exception 'bad secret'; end if;
  insert into players as pl (id, secret, name, look, x, y) values (p_id, p_secret, left(trim(p_name), 24), p_look, p_x, p_y)
  on conflict (id) do update set name = left(trim(excluded.name), 24), look = excluded.look, updated_at = now()
    where pl.secret = excluded.secret;
  if not _me(p_id, p_secret) then raise exception 'that name belongs to another browser'; end if;
  return query select pl.id, pl.name, pl.look, pl.x, pl.y, pl.coins, pl.carrying from players pl where pl.id = p_id;
end $$;

create or replace function public.save_position(p_id text, p_secret text, p_x real, p_y real)
returns void language sql security definer set search_path = public as $$
  update players set x = p_x, y = p_y, updated_at = now() where id = p_id and secret = p_secret;
$$;

create or replace function public.chop_tree(p_id text, p_secret text, p_tree integer)
returns boolean language plpgsql security definer set search_path = public as $$
begin
  if not _me(p_id, p_secret) then return false; end if;
  if (select carrying from players where id = p_id) is not null then return false; end if;
  insert into cut_trees (tree, cut_at, cut_by) values (p_tree, now(), p_id)
  on conflict (tree) do update set cut_at = now(), cut_by = p_id
    where cut_trees.cut_at < now() - tree_regrow();
  if not found then return false; end if;
  update players set carrying = 'wood', updated_at = now() where id = p_id;
  return true;
end $$;

create or replace function public.deliver(p_id text, p_secret text)
returns integer language plpgsql security definer set search_path = public as $$
begin
  update players set carrying = null, coins = coins + 5, updated_at = now()
  where id = p_id and secret = p_secret and carrying = 'wood';
  if not found then return null; end if;
  update village set wood = wood + 1 where village.id = 1;
  return (select coins from players where id = p_id);
end $$;

create or replace function public.buy_drink(p_id text, p_secret text)
returns integer language plpgsql security definer set search_path = public as $$
begin
  update players set coins = coins - 2, updated_at = now() where id = p_id and secret = p_secret and coins >= 2;
  if not found then return null; end if;
  return (select coins from players where id = p_id);
end $$;

create or replace function public.build(p_id text, p_secret text, p_kind text, p_x real, p_y real, p_yaw real)
returns public.buildings language plpgsql security definer set search_path = public as $$
declare b public.buildings;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_kind <> 'hut' then raise exception 'unknown building'; end if;
  if (select wood from village where village.id = 1) < 10 then raise exception 'The storehouse needs 10 wood'; end if;
  update players set coins = coins - 30, updated_at = now() where id = p_id and coins >= 30;
  if not found then raise exception 'You need 30 coins'; end if;
  update village set wood = wood - 10 where village.id = 1;
  insert into buildings (owner, kind, x, y, yaw) values (p_id, p_kind, p_x, p_y, p_yaw) returning * into b;
  return b;
end $$;

revoke all on function public.join_island, public.save_position, public.chop_tree, public.deliver, public.buy_drink, public.build from public;
grant execute on function public.join_island, public.save_position, public.chop_tree, public.deliver, public.buy_drink, public.build to anon, authenticated;

-- start clean: remove the test player and test data
delete from public.cut_trees; delete from public.players; update public.village set wood = 0, stone = 0;
