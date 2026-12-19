alter table players add column if not exists tools text[] not null default '{}';

create or replace function public.buy_tool(p_id text, p_secret text, p_tool text)
returns integer language plpgsql security definer set search_path to 'public' as $$
declare price int;
begin
  price := case p_tool when 'axe' then 8 when 'hammer' then 12 else null end;
  if price is null then return null; end if;
  update players set coins = coins - price, tools = array_append(tools, p_tool), updated_at = now()
    where id = p_id and secret = p_secret and coins >= price and not (p_tool = any(tools));
  if not found then return null; end if;
  return (select coins from players where id = p_id);
end $$;

create or replace function public.my_tools(p_id text, p_secret text)
returns text[] language sql security definer set search_path to 'public' as $$
  select tools from players where id = p_id and secret = p_secret;
$$;
