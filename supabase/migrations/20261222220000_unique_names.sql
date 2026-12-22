-- No two players share a name. Capitals, extra spaces and invisible characters make no difference: "Axo" = " axo ".
-- (One home per player is already guarded by the index one_home_per_player.)

create function public._name_key(p_name text) returns text
language sql immutable set search_path = '' as $$
  select lower(btrim(regexp_replace(
    regexp_replace(normalize(p_name, NFKC), '[\u00AD\u200B-\u200F\u2060\uFE0E\uFE0F\uFEFF]', '', 'g'), '\s+', ' ', 'g')));
$$;

-- Players who already share a name: a registered one, or else the one who was here last, keeps it. The others get a number.
do $$
declare p record; n int; fresh text;
begin
  for p in
    select id, name from (
      select pl.id, pl.name, pl.updated_at, row_number() over (
        partition by public._name_key(pl.name) order by (a.player_id is null), pl.updated_at desc, pl.id) as place
      from public.players pl left join island_private.accounts a on a.player_id = pl.id) ranked
    where place > 1 order by updated_at desc, id
  loop
    n := 2;
    loop
      fresh := left(btrim(p.name), 20) || ' ' || n;
      exit when not exists (select from public.players where public._name_key(name) = public._name_key(fresh));
      n := n + 1;
    end loop;
    update public.players set name = fresh where id = p.id;
  end loop;
end $$;

create unique index one_player_per_name on public.players (public._name_key(name));

-- asked by the name form before you join; the index above has the last word
create function public.name_free(p_id text, p_name text) returns boolean
language sql stable security definer set search_path = '' as $$
  select not exists (select from public.players where public._name_key(name) = public._name_key(left(btrim(p_name), 24)) and id is distinct from p_id);
$$;
revoke all on function public.name_free from public;
grant execute on function public.name_free to anon, authenticated;

-- A new player can't take a name that is in use. Someone who is already here keeps their own name instead, so a
-- browser that still remembers a shared name gets back onto the island. Registered names don't change, as before.
create or replace function public.join_island(p_id text, p_secret text, p_name text, p_look smallint, p_x real, p_y real)
returns table (id text, name text, look smallint, x real, y real, coins integer, carrying text)
language plpgsql security definer set search_path = '' as $$
declare wanted text := left(btrim(p_name), 24);
begin
  if coalesce(length(p_secret),0)<16 then raise exception 'bad secret'; end if;
  if not public.name_free(p_id, wanted) then
    select pl.name into wanted from public.players pl where pl.id=p_id;
    if not found then raise unique_violation; end if;
  end if;
  insert into public.players as pl (id,secret,name,look,x,y)
  values (p_id,p_secret,wanted,p_look,p_x,p_y)
  on conflict on constraint players_pkey do update set
    name=case when exists(select from island_private.accounts where player_id=pl.id)
      then pl.name else excluded.name end,
    look=excluded.look,updated_at=now()
  where pl.secret=excluded.secret;
  if not found then raise exception 'Session ended. Log in again.'; end if;
  return query select pl.id,pl.name,pl.look,pl.x,pl.y,pl.coins,pl.carrying from public.players pl where pl.id=p_id;
exception when unique_violation then
  raise exception 'That name is taken. Choose another one.' using errcode='unique_violation';
end $$;
