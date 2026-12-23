-- Special things that turn up on the island: one every six minutes, gone after ten, the same for everyone, and whoever is there first has it.
-- Sell them at the tool shop, or show one of each kind on the stand in front of your home.
-- Nothing runs in the background: a find's number is the moment it turned up (number * 6 minutes), and whoever asks first draws its kind.
-- Where it lies is worked out from the number on every screen (placeOfFind in site/finds.js).
-- The same numbers as RULES.finds in site/net.js.
create function public.find_kinds() returns table (kind text, w int, pay int) language sql immutable as $$
  values ('cog', 30, 3), ('key', 25, 6), ('spyglass', 18, 12), ('musicbox', 13, 25), ('beetle', 8, 50), ('star', 6, 100) $$;

create table public.finds (
  slot bigint primary key,
  kind text not null,
  taken boolean not null default false
);
alter table public.finds enable row level security;
create policy "everyone reads the finds" on public.finds for select to anon, authenticated using (true);
revoke insert, update, delete, truncate on public.finds from anon, authenticated;
alter publication supabase_realtime add table public.finds;       -- friends see at once that one was picked up

alter table public.players add column finds jsonb not null default '{}';          -- in your bag: { kind: how many }
alter table public.buildings add column shown text[] not null default '{}';       -- on the stand in front of the home, one of each kind

-- the numbers of what may lie on the island now, the newest first
create function public._find_slots() returns setof bigint language sql stable set search_path = public as $$
  select s from (select floor(extract(epoch from now()) / 360)::bigint as last) t, generate_series(t.last, t.last - 1, -1) s
    where to_timestamp(s * 360) + interval '10 minutes' > now() $$;

-- what lies there now, how long still (ms), and when to ask again (next)
create function public.island_finds() returns jsonb language plpgsql security definer set search_path = public as $$
begin
  if exists (select from _find_slots() s where not exists (select from finds f where f.slot = s)) then
    insert into finds (slot, kind)
      select s, (select k.kind from (select f.kind, sum(f.w) over (order by f.w desc, f.kind) as upto from find_kinds() f) k where k.upto > d.r order by k.upto limit 1)
        from (select s, random() * 100 as r from _find_slots() s) d
      on conflict do nothing;
    delete from finds where slot < (select min(s) from _find_slots() s);
  end if;
  return jsonb_build_object(
    'next', ceil(extract(epoch from to_timestamp((floor(extract(epoch from now()) / 360) + 1) * 360) - now()) * 1000)::int,
    'list', coalesce((select jsonb_agg(jsonb_build_object('slot', f.slot, 'kind', f.kind, 'ms', floor(extract(epoch from to_timestamp(f.slot * 360) + interval '10 minutes' - now()) * 1000)::int) order by f.slot desc)
      from finds f where not f.taken and f.slot in (select _find_slots())), '[]'));
end $$;

create function public.my_finds(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select finds from players where id = p_id and secret = p_secret $$;

-- every call below returns your coins and what is in your bag; the last two also what stands in front of your home
create function public.pick_find(p_id text, p_secret text, p_slot bigint) returns jsonb
language plpgsql security definer set search_path = public as $$
declare what text; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update finds set taken = true where slot = p_slot and not taken and slot in (select _find_slots()) returning kind into what;
  if not found then raise exception 'It is gone. Somebody was faster.'; end if;
  update players set finds = _put(finds, what, 1), updated_at = now() where id = p_id returning * into p;
  return jsonb_build_object('coins', p.coins, 'finds', p.finds);
end $$;

-- take some out of the bag
create function public._use_find(p_id text, p_kind text, p_n int) returns void
language plpgsql security definer set search_path = public as $$
begin
  update players set finds = case when (finds ->> p_kind)::int = p_n then finds - p_kind else _put(finds, p_kind, -p_n) end, updated_at = now()
    where id = p_id and p_n >= 1 and (finds ->> p_kind)::int >= p_n;
  if not found then raise exception 'You don''t have that many'; end if;
end $$;

create function public.sell_find(p_id text, p_secret text, p_kind text, p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  perform _use_find(p_id, p_kind, p_n);
  update players set coins = coins + p_n * (select k.pay from find_kinds() k where k.kind = p_kind) where id = p_id returning * into p;
  return jsonb_build_object('coins', p.coins, 'finds', p.finds);
end $$;

create function public.show_find(p_id text, p_secret text, p_kind text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare b public.buildings; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  select * into b from buildings where owner = p_id and kind = 'home' for update;
  if not found then raise exception 'You have no home yet'; end if;
  if p_kind = any(b.shown) then raise exception 'One of these stands there already'; end if;
  perform _use_find(p_id, p_kind, 1);
  update buildings set shown = array_append(shown, p_kind) where id = b.id returning * into b;
  select * into p from players where id = p_id;
  return jsonb_build_object('coins', p.coins, 'finds', p.finds, 'shown', to_jsonb(b.shown));
end $$;

create function public.unshow_find(p_id text, p_secret text, p_kind text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare b public.buildings; p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  update buildings set shown = array_remove(shown, p_kind) where owner = p_id and kind = 'home' and p_kind = any(shown) returning * into b;
  if not found then raise exception 'It does not stand there'; end if;
  update players set finds = _put(finds, p_kind, 1), updated_at = now() where id = p_id returning * into p;
  return jsonb_build_object('coins', p.coins, 'finds', p.finds, 'shown', to_jsonb(b.shown));
end $$;

-- a home that is taken down: what stood in front of it goes back into the owner's bag
create function public._pack_finds() returns trigger language plpgsql security definer set search_path = public as $$
declare k text;
begin
  foreach k in array old.shown loop update players set finds = _put(finds, k, 1) where id = old.owner; end loop;
  return old;
end $$;
create trigger pack_finds after delete on public.buildings for each row when (old.shown <> '{}') execute function public._pack_finds();

revoke execute on function public._find_slots, public._use_find, public._pack_finds from public, anon, authenticated;
revoke execute on function public.island_finds, public.my_finds, public.pick_find, public.sell_find, public.show_find, public.unshow_find from public;
grant execute on function public.find_kinds, public.island_finds, public.my_finds, public.pick_find, public.sell_find, public.show_find, public.unshow_find to anon, authenticated;
