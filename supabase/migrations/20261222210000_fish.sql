-- Fish are worth coins: the tavern buys them. The same numbers as RULES.fishing in site/net.js.
-- The database picks the fish when you cast, so nobody can invent one, and hands it over ten seconds later.
alter table public.players add column fish jsonb not null default '[]';        -- your catch, [{name, size}], 12 at most
alter table public.players add column line jsonb;                              -- the fish on your hook, {name, size}
alter table public.players add column line_at timestamptz;

create function public.fish_kinds() returns table (name text, smallest int, biggest int, weight int, pay int) language sql immutable set search_path = public as $$
  values ('perch', 14, 30, 32, 1), ('trout', 22, 45, 30, 2), ('carp', 30, 70, 22, 2), ('pike', 45, 95, 13, 4), ('golden fish', 10, 18, 3, 12) $$;

-- Cast: which fish will bite. If you walk off, that fish stays on the hook for your next cast, so casting again and again finds no golden one.
create function public.cast_line(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; hooked jsonb;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found or p.carrying is not null or jsonb_array_length(p.fish) >= 12 then return null; end if;
  hooked := p.line;
  if hooked is null then
    -- a weighted pick: each kind draws a time, the shortest wins
    select jsonb_build_object('name', k.name, 'size', k.smallest + floor(random() * (k.biggest - k.smallest + 1))::int) into hooked
      from fish_kinds() k order by -ln(1 - random()) / k.weight limit 1;
  end if;
  update players set line = hooked, line_at = now(), updated_at = now() where id = p_id;
  return hooked;
end $$;

-- Ten seconds later it is in your bag (half a second of slack for clocks). Returns your bag.
create function public.land_fish(p_id text, p_secret text) returns jsonb
language sql security definer set search_path = public as $$
  update players set fish = fish || jsonb_build_array(line), line = null, line_at = null, updated_at = now()
    where id = p_id and secret = p_secret and line is not null and line_at <= now() - interval '9.5 seconds' and jsonb_array_length(fish) < 12
    returning fish $$;

-- let one go: its place in the bag, from 0. Returns your bag.
create function public.release_fish(p_id text, p_secret text, p_at integer) returns jsonb
language sql security definer set search_path = public as $$
  update players set fish = fish - p_at, updated_at = now() where id = p_id and secret = p_secret and p_at >= 0 returning fish $$;

-- the tavern kitchen buys the whole catch; returns your coins
create function public.sell_fish(p_id text, p_secret text) returns integer
language sql security definer set search_path = public as $$
  update players set coins = coins + (select sum(k.pay) from jsonb_array_elements(fish) f join fish_kinds() k on k.name = f->>'name'), fish = '[]', updated_at = now()
    where id = p_id and secret = p_secret and fish <> '[]' returning coins $$;

create function public.my_fish(p_id text, p_secret text) returns jsonb
language sql stable security definer set search_path = public as $$ select fish from players where id = p_id and secret = p_secret $$;

revoke execute on function public.cast_line, public.land_fish, public.release_fish, public.sell_fish, public.my_fish from public;
grant execute on function public.fish_kinds, public.cast_line, public.land_fish, public.release_fish, public.sell_fish, public.my_fish to anon, authenticated;
