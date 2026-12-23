-- Five pairs of ice skates from the tailor, each bought once. Same names and prices as RULES.skates in site/net.js; they all skate alike. They are kept with the tools, so nothing else changes.
create or replace function public.buy_tool(p_id text, p_secret text, p_tool text) returns integer
language plpgsql security definer set search_path = public as $$
declare net record; price int := case p_tool when 'axe' then 8 when 'hammer' then 12 when 'spoons' then 10 when 'trout' then 25 when 'runners' then 60 when 'swans' then 250 when 'royals' then 900 end; left_over int;
begin
  select * into net from fish_nets() n where n.id = p_tool;
  price := coalesce(price, net.price);
  if price is null then return null; end if;
  -- a new net starts empty, so its first cast shows what it can do
  update players set coins = coins - price, tools = array_append(tools, p_tool), line = case when net.id is null then line end, updated_at = now()
    where id = p_id and secret = p_secret and coins >= price and not (p_tool = any(tools)) and (net.needs is null or net.needs = any(tools)) returning coins into left_over;
  return left_over;
end $$;
