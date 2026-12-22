-- A fishing net from the hut (Gill & Gear): 40 coins, and every cast brings two fish instead of one. The same numbers as RULES.fishing.net in site/net.js.
-- With a net, the line on players holds a list of fish; with the rod one fish, as before, so a game that is still open keeps working.
create or replace function public.buy_tool(p_id text, p_secret text, p_tool text) returns integer
language plpgsql security definer set search_path = public as $$
declare price int := case p_tool when 'axe' then 8 when 'hammer' then 12 when 'net' then 40 end; left_over int;
begin
  if price is null then return null; end if;
  update players set coins = coins - price, tools = array_append(tools, p_tool), updated_at = now()
    where id = p_id and secret = p_secret and coins >= price and not (p_tool = any(tools)) returning coins into left_over;
  return left_over;
end $$;

-- Cast: which fish will bite. If you walk off, they stay for your next cast, so casting again and again finds no golden one.
create or replace function public.cast_line(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare p public.players; hooked jsonb; net boolean; want int;
begin
  select * into p from players where id = p_id and secret = p_secret for update;
  if not found or p.carrying is not null or jsonb_array_length(p.fish) >= 12 then return null; end if;
  net := 'net' = any(p.tools);
  want := case when net then least(2, 12 - jsonb_array_length(p.fish)) else 1 end;      -- one place left in the bag: one fish
  hooked := case jsonb_typeof(p.line) when 'array' then p.line when 'object' then jsonb_build_array(p.line) else '[]' end;
  while jsonb_array_length(hooked) < want loop
    -- a weighted pick: each kind draws a time, the shortest wins
    hooked := hooked || (select jsonb_build_array(jsonb_build_object('name', k.name, 'size', k.smallest + floor(random() * (k.biggest - k.smallest + 1))::int))
      from fish_kinds() k order by -ln(1 - random()) / k.weight limit 1);
  end loop;
  if not net then hooked := hooked->0; end if;
  update players set line = hooked, line_at = now(), updated_at = now() where id = p_id;
  return hooked;
end $$;

-- Ten seconds later they are in your bag (half a second of slack for clocks). Returns your bag.
create or replace function public.land_fish(p_id text, p_secret text) returns jsonb
language sql security definer set search_path = public as $$
  update players set fish = fish || case jsonb_typeof(line) when 'array' then line else jsonb_build_array(line) end, line = null, line_at = null, updated_at = now()
    where id = p_id and secret = p_secret and line is not null and line_at <= now() - interval '9.5 seconds'
      and jsonb_array_length(fish) + case jsonb_typeof(line) when 'array' then jsonb_array_length(line) else 1 end <= 12
    returning fish $$;
