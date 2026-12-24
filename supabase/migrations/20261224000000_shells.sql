-- Sea shells: every 12 minutes the tide brings ten shells to a stretch of beach. The places are the same for everyone, the shells are each player's own:
-- nobody can take yours, and yours are other kinds than your friend's.
-- Nothing runs in the background: a tide's number is the moment it came (number * 12 minutes), and what it brings a player is worked out from the
-- player and the number. Where they lie is worked out from the number on every screen (placesOfShells in site/shells.js).
-- The same numbers as RULES.shells in site/net.js, the same kinds as site/shells.json.
create function public.shell_kinds() returns table (kind text, rare text) language sql immutable as $$
  values ('fan_peach', 'common'), ('fan_rose', 'common'), ('fan_cream', 'common'), ('cockle_honey', 'common'), ('cockle_blush', 'common'), ('cockle_cocoa', 'common'),
    ('limpet_straw', 'common'), ('limpet_berry', 'common'), ('limpet_cream', 'common'),
    ('whelk', 'special'), ('auger', 'special'), ('snail', 'special'), ('cowrie', 'special'), ('clam', 'rare'), ('nautilus', 'rare') $$;

alter table public.players add column shells jsonb not null default '{}';            -- in your bag: { kind: how many }
alter table public.players add column shell_tide bigint not null default 0;          -- the last tide you picked something up from
alter table public.players add column shell_taken int not null default 0;            -- which of its ten, one bit each

create function public._tide() returns bigint language sql stable set search_path = public as $$ select floor(extract(epoch from now()) / 720)::bigint $$;

-- the shell at place p_i (0 to 9) of a tide, for one player: first how rare (75, 20, 5 of 100), then which one
create function public._shell_at(p_id text, p_tide bigint, p_i int) returns text language sql stable set search_path = public as $$
  with d as (select md5(p_id || ':' || p_tide || ':' || p_i) as h),
    r as (select ('x' || substr(h, 1, 7))::bit(28)::int % 100 as a, ('x' || substr(h, 9, 7))::bit(28)::int as b from d),
    k as (select kind, row_number() over (order by kind) - 1 as n, count(*) over () as many
      from shell_kinds(), r where rare = case when r.a < 75 then 'common' when r.a < 95 then 'special' else 'rare' end)
  select k.kind from k, r where k.n = r.b % k.many $$;

-- what this tide brought you, what you have taken of it (bits), how long it stays (ms), and your bag; null for a stranger
create function public.my_shells(p_id text, p_secret text) returns jsonb language sql stable security definer set search_path = public as $$
  select jsonb_build_object('tide', _tide(), 'ms', ceil(extract(epoch from to_timestamp((_tide() + 1) * 720) - now()) * 1000)::int,
      'kinds', (select jsonb_agg(_shell_at(p.id, _tide(), i) order by i) from generate_series(0, 9) i),
      'taken', case when p.shell_tide = _tide() then p.shell_taken else 0 end, 'bag', p.shells)
    from players p where p.id = p_id and p.secret = p_secret $$;

create function public.pick_shell(p_id text, p_secret text, p_tide bigint, p_i int) returns jsonb language plpgsql security definer set search_path = public as $$
declare p public.players;
begin
  if not _me(p_id, p_secret) then raise exception 'unknown player'; end if;
  if p_tide is distinct from _tide() then raise exception 'The sea has taken it back.'; end if;
  if p_i is null or p_i not between 0 and 9 then raise exception 'There is no shell'; end if;
  update players set shells = _put(shells, _shell_at(id, p_tide, p_i), 1), shell_taken = (case when shell_tide = p_tide then shell_taken else 0 end) | (1 << p_i), shell_tide = p_tide, updated_at = now()
    where id = p_id and not (shell_tide = p_tide and shell_taken & (1 << p_i) <> 0) returning * into p;
  if not found then raise exception 'You have this one already'; end if;
  return jsonb_build_object('taken', p.shell_taken, 'bag', p.shells);
end $$;

revoke execute on function public._tide, public._shell_at from public, anon, authenticated;
revoke execute on function public.my_shells, public.pick_shell from public;
grant execute on function public.shell_kinds, public.my_shells, public.pick_shell to anon, authenticated;
