-- Clover wrote its row even when there was nothing to plant. Every write goes to every screen as a realtime message, and every screen
-- answered by asking again: with a stump left that can't be planted (under a building), that never ended (513,000 writes in four days).
-- Now the row is only written when something changed. Same function as in 20261223030000_forester.sql otherwise.
create or replace function public._forester_work() returns void language plpgsql security definer set search_path = public as $$
declare r public.forester; ids int[]; xs float8[]; ys float8[]; i int; x0 float8; y0 float8; best float8; d float8; next int;
begin
  select * into r from forester where id = 1;
  if _forester_rests(r) then return; end if;                                 -- most calls end here, without waiting for anybody
  select * into r from forester where id = 1 for update;
  if _forester_rests(r) then return; end if;                                 -- somebody else's call was faster
  select array_agg(f.tree order by f.tree), array_agg(t.x order by f.tree), array_agg(t.y order by f.tree) into ids, xs, ys
    from _forest() f join _island_trees() t on t.tree = f.tree where f.stump;
  loop
    i := array_position(ids, r.tree);
    if i is not null then
      if r.due > now() then exit; end if;                                    -- this one is still to come
      update cut_trees set regrow_at = r.due + interval '50 seconds', planted_by = 'forester' where tree = r.tree and regrow_at is null;
      if found then r.planted := r.planted + 1; end if;
      x0 := xs[i]; y0 := ys[i]; ids[i] := null;
    elsif r.tree is not null then                                            -- somebody planted there, or built on it
      select x, y into x0, y0 from _island_trees() where tree = r.tree;
    end if;
    next := null; best := null;                                              -- on to the nearest stump
    for j in 1 .. coalesce(array_length(ids, 1), 0) loop
      if ids[j] is null then continue; end if;
      d := coalesce((xs[j] - x0) ^ 2 + (ys[j] - y0) ^ 2, j);
      if best is null or d < best then best := d; next := ids[j]; end if;
    end loop;
    r.due := case when next is not null then least(coalesce(r.due, now()), now()) + interval '1 minute' end;
    r.tree := next;
    if next is null then exit; end if;
  end loop;
  update forester set tree = r.tree, due = r.due, planted = r.planted where id = 1
    and (tree, due, planted) is distinct from (r.tree, r.due, r.planted);    -- nothing new: write nothing, or every screen is told and asks again
end $$;
