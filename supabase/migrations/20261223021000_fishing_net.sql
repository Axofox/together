-- Fishing nets from the hut (Gill & Gear), three levels: two fish with every cast, a shoal of small fish, more rare fish.
-- The same numbers as RULES.fishing.nets in site/net.js.
create function public.fish_nets() returns table (id text, level int, price int, needs text, fewest int, most int, bag int) language sql immutable set search_path = public as $$
  values ('net', 1, 40, null, 2, 2, 12), ('shoalnet', 2, 120, 'net', 5, 15, 24), ('goldnet', 3, 350, 'shoalnet', 2, 2, 24) $$;

-- what bites: with the rod and the first net the weights in fish_kinds, the other two have their own
create function public._bites(p_net text) returns table (name text, weight int) language sql immutable set search_path = public as $$
  select k.name, case p_net
      when 'shoalnet' then case k.name when 'perch' then 85 when 'trout' then 15 else 0 end
      when 'goldnet' then case k.name when 'perch' then 12 when 'trout' then 23 when 'carp' then 25 when 'pike' then 30 else 10 end
      else k.weight end from fish_kinds() k $$;

-- how many fish fit in your bag: the bigger nets come with a bigger one
create function public._fish_bag(p_tools text[]) returns int language sql immutable set search_path = public as $$
  select coalesce(max(bag), 12) from fish_nets() where id = any(p_tools) $$;

create or replace function public.buy_tool(p_id text, p_secret text, p_tool text) returns integer
language plpgsql security definer set search_path = public as $$
declare net record; price int := case p_tool when 'axe' then 8 when 'hammer' then 12 end; left_over int;
begin
  select * into net from fish_nets() n where n.id = p_tool;
  price := coalesce(price, net.price);
  if price is null then return null; end if;
  -- a new net starts empty, so its first cast shows what it can do
  update players set coins = coins - price, tools = array_append(tools, p_tool), line = case when net.id is null then line end, updated_at = now()
    where id = p_id and secret = p_secret and coins >= price and not (p_tool = any(tools)) and (net.needs is null or net.needs = any(tools)) returning coins into left_over;
  return left_over;
end $$;

-- Cast: which fish will bite. If you walk off, they stay for your next cast, so casting again and again finds no golden one.
-- p_net: the net you throw; empty: your best one, or the rod. With the rod the answer is one fish, as before, with a net a list,
-- so a game that is still open keeps working.
drop function public.cast_line(text, text);
create function public.cast_line(p_id text, p_secret text, p_net text default null) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; net record; hooked jsonb; want int; room int;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found or p.carrying is not null then return null; end if;
  room := _fish_bag(p.tools) - jsonb_array_length(p.fish);
  if room <= 0 then return null; end if;
  select * into net from fish_nets() n where n.id = any(p.tools) order by (n.id is not distinct from p_net) desc, n.level desc limit 1;
  hooked := case jsonb_typeof(p.line) when 'array' then p.line when 'object' then jsonb_build_array(p.line) else '[]' end;
  if hooked = '[]' then
    want := case when net.id is null then 1 else net.fewest + floor(random() * (net.most - net.fewest + 1))::int end;
    for i in 1..want loop
      -- a weighted pick: each kind draws a time, the shortest wins
      hooked := hooked || (select jsonb_build_array(jsonb_build_object('name', k.name, 'size', k.smallest + floor(random() * (k.biggest - k.smallest + 1))::int))
        from fish_kinds() k join _bites(net.id) b using (name) where b.weight > 0 order by -ln(1 - random()) / b.weight limit 1);
    end loop;
  end if;
  while jsonb_array_length(hooked) > room loop hooked := hooked - (-1); end loop;      -- only as many as still fit
  if net.id is null then hooked := hooked->0; end if;
  update players set line = hooked, line_at = now(), updated_at = now() where id = p_id;
  return hooked;
end $$;

-- Ten seconds later they are in your bag (half a second of slack for clocks). Returns your bag.
create or replace function public.land_fish(p_id text, p_secret text) returns jsonb
language sql security definer set search_path = public as $$
  update players set fish = fish || case jsonb_typeof(line) when 'array' then line else jsonb_build_array(line) end, line = null, line_at = null, updated_at = now()
    where id = p_id and secret = p_secret and line is not null and line_at <= now() - interval '9.5 seconds'
      and jsonb_array_length(fish) + case jsonb_typeof(line) when 'array' then jsonb_array_length(line) else 1 end <= _fish_bag(tools)
    returning fish $$;

revoke execute on function public.cast_line, public._bites, public._fish_bag from public;
revoke execute on function public._bites, public._fish_bag from anon, authenticated;
grant execute on function public.fish_nets, public.cast_line to anon, authenticated;
