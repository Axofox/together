-- Island Studio sign-in: accounts listed here may open the Studio.
-- Made by hand on 2026-12-21 without a file; this records it. Safe to run again.
create table if not exists public.studio_developers (
  user_id uuid primary key references auth.users(id) on delete cascade
);
alter table public.studio_developers enable row level security;
revoke all on public.studio_developers from anon, authenticated;
grant select on public.studio_developers to authenticated;
drop policy if exists studio_read_self on public.studio_developers;
create policy studio_read_self on public.studio_developers
  for select to authenticated using (user_id = (select auth.uid()));
