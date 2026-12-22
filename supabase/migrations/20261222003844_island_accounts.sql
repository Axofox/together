-- Account names are unique among registered players. Guests keep their existing IDs.
create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;
create schema if not exists island_private;
revoke all on schema island_private from public, anon, authenticated;
create table island_private.accounts (
  player_id text primary key references public.players(id) on delete cascade,
  username text not null unique,
  password_hash text not null,
  failures int not null default 0,
  retry_at timestamptz
);
alter table island_private.accounts enable row level security;
revoke all on island_private.accounts from public, anon, authenticated;

alter table public.players drop constraint players_look_check;
alter table public.players add constraint players_look_check check (look between 1 and 128);

-- Each login issues a new bearer credential for the existing game RPCs. The
-- previous device can no longer change this player. No password is returned.
create function public.island_account(
  p_action text, p_name text, p_password text, p_id text, p_secret text,
  p_look smallint, p_x real, p_y real
) returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  label text := btrim(p_name);
  a island_private.accounts%rowtype;
  pl public.players%rowtype;
  token text;
  candidate text;
begin
  if p_action in ('resume','logout') then
    select p.* into pl from public.players p join island_private.accounts ac on ac.player_id=p.id
      where p.id=p_id and p.secret=p_secret for update of p;
    if not found then return jsonb_build_object('error','expired'); end if;
    if p_action='logout' then
      update public.players set secret=encode(extensions.gen_random_bytes(32),'hex') where id=pl.id;
      return jsonb_build_object('ok',true);
    end if;
    return jsonb_build_object('id',pl.id,'name',pl.name,'look',pl.look);
  end if;
  if p_action is null or p_action not in ('create','login')
     or coalesce(length(label),0) not between 1 and 24 or coalesce(length(p_password),0)=0
  then return jsonb_build_object('error','invalid'); end if;
  -- Fixed-length input keeps every byte of long UTF-8 passwords significant to bcrypt.
  candidate := encode(extensions.digest(p_password,'sha256'),'hex');
  token := encode(extensions.gen_random_bytes(32),'hex');
  if p_action='create' then
    if coalesce(length(p_secret),0)<16 or p_id is null or p_look is null or p_look not between 1 and 128
    then return jsonb_build_object('error','invalid'); end if;
    if exists(select from island_private.accounts where username=lower(label))
    then return jsonb_build_object('error','taken'); end if;
    -- The conflict guard proves ownership before converting a guest. Duplicate
    -- registrations roll the whole conversion back, including credential rotation.
    insert into public.players as p (id,secret,name,look,x,y)
      values (p_id,token,label,p_look,p_x,p_y)
      on conflict (id) do update set secret=token,name=label,look=p_look,updated_at=now()
      where p.secret=p_secret and not exists(select from island_private.accounts where player_id=p.id)
      returning * into pl;
    if not found then return jsonb_build_object('error','expired'); end if;
    insert into island_private.accounts(player_id,username,password_hash)
      values (pl.id,lower(label),extensions.crypt(candidate,extensions.gen_salt('bf',11)));
  else
    select * into a from island_private.accounts where username=lower(label) for update;
    if not found then return jsonb_build_object('error','credentials'); end if;
    if a.retry_at>now() then return jsonb_build_object('error','wait'); end if;
    if extensions.crypt(candidate,a.password_hash) is distinct from a.password_hash then
      update island_private.accounts set failures=(failures+1)%5,
        retry_at=case when failures>=4 then now()+interval '1 minute' end where player_id=a.player_id;
      return jsonb_build_object('error','credentials');
    end if;
    update island_private.accounts set failures=0,retry_at=null where player_id=a.player_id;
    update public.players set secret=token,updated_at=now() where id=a.player_id returning * into pl;
  end if;
  return jsonb_build_object('id',pl.id,'name',pl.name,'look',pl.look,'token',token);
exception when unique_violation then
  return jsonb_build_object('error','taken');
end $$;
revoke all on function public.island_account from public;
grant execute on function public.island_account to anon,authenticated;

-- A profile update may change the outfit but cannot rename a registered account.
create or replace function public.join_island(p_id text, p_secret text, p_name text, p_look smallint, p_x real, p_y real)
returns table (id text, name text, look smallint, x real, y real, coins integer, carrying text)
language plpgsql security definer set search_path = '' as $$
begin
  if coalesce(length(p_secret),0)<16 then raise exception 'bad secret'; end if;
  insert into public.players as pl (id,secret,name,look,x,y)
  values (p_id,p_secret,left(btrim(p_name),24),p_look,p_x,p_y)
  on conflict on constraint players_pkey do update set
    name=case when exists(select from island_private.accounts where player_id=pl.id)
      then pl.name else excluded.name end,
    look=excluded.look,updated_at=now()
  where pl.secret=excluded.secret;
  if not found then raise exception 'Session ended. Log in again.'; end if;
  return query select pl.id,pl.name,pl.look,pl.x,pl.y,pl.coins,pl.carrying from public.players pl where pl.id=p_id;
end $$;
