create or replace function public.remove_building(p_id text, p_secret text, p_building uuid)
returns integer language plpgsql security definer set search_path to 'public' as $$
begin
  if not _me(p_id, p_secret) then return null; end if;
  delete from buildings where id = p_building and owner = p_id;
  if not found then return null; end if;
  update players set coins = coins + 15, updated_at = now() where id = p_id;   -- half the price back
  return (select coins from players where id = p_id);
end $$;
