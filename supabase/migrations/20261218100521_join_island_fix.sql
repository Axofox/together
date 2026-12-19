create or replace function public.join_island(p_id text, p_secret text, p_name text, p_look smallint, p_x real, p_y real)
returns table (id text, name text, look smallint, x real, y real, coins integer, carrying text)
language plpgsql security definer set search_path = public as $$
#variable_conflict use_column
begin
  if char_length(p_secret) < 16 then raise exception 'bad secret'; end if;
  insert into players as pl (id, secret, name, look, x, y) values (p_id, p_secret, left(trim(p_name), 24), p_look, p_x, p_y)
  on conflict on constraint players_pkey do update set name = left(trim(excluded.name), 24), look = excluded.look, updated_at = now()
    where pl.secret = excluded.secret;
  if not _me(p_id, p_secret) then raise exception 'that player belongs to another browser'; end if;
  return query select pl.id, pl.name, pl.look, pl.x, pl.y, pl.coins, pl.carrying from players pl where pl.id = p_id;
end $$;
grant execute on function public.join_island to anon, authenticated;
