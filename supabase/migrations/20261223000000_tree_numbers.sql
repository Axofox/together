-- Permanent tree numbers. A tree's number was its place among the Studio's trees, so deleting one in the Studio and
-- publishing moved every stump and planted tree behind it to a neighbour. Now Publish writes the number into the tree
-- ("tree" on the object in the live island) and keeps it for as long as the tree (its id) is there. New trees get
-- numbers nobody used before. An island published before this has no numbers yet: there the place still counts, and the
-- next Publish turns it into the permanent number. Nothing in cut_trees changes.

create function public._is_tree(kind text) returns boolean language sql immutable set search_path = '' as $$
  select coalesce(kind ~ '^(oak|beech|birch|pine)_[A-D](_young|_sapling)?$', false) $$;

-- the trees of the published Studio island. The game reads the number the same way (L.trees in site/main.js)
create or replace function public._island_trees() returns table (tree int, x float8, y float8, wood text)
language sql stable security definer set search_path = public as $$
  select coalesce((o ->> 'tree')::int, (row_number() over (order by i))::int - 1), (o ->> 'x')::float8, (o ->> 'y')::float8,
    case when kind ~ '^(oak_|beech_B)' then 'oak' when kind ~ '^beech_' then 'apple' when kind ~ '^birch_' then 'birch' else 'pine' end
  from (select e.i, e.o, e.o ->> 'type' as kind from island_edits, jsonb_array_elements(state -> 'objects') with ordinality e(o, i) where slot = 'live') t
  where _is_tree(kind) $$;

-- Publish: the draft becomes the live island, its trees with their numbers. Only Studio developers.
create or replace function public.publish_island() returns timestamptz
  language plpgsql security definer set search_path = '' as
$$
declare d public.island_edits; top int; numbered jsonb;
begin
  if not public.is_studio_developer() then raise exception 'not a studio developer'; end if;
  perform 1 from public.village where id = 1 for update;                   -- no axe falls in between, and one Publish at a time
  select * into d from public.island_edits where slot = 'draft';
  if not found then raise exception 'no draft to publish'; end if;
  select greatest((select max(tree) from public._island_trees()), (select max(tree) from public.cut_trees), -1) into top;
  with live as (                                                           -- the numbers trees have now
    select distinct on (id) id, tree from (
      select e.o ->> 'id' as id, coalesce((e.o ->> 'tree')::int, (row_number() over (order by e.i))::int - 1) as tree
      from public.island_edits, jsonb_array_elements(state -> 'objects') with ordinality e(o, i)
      where slot = 'live' and public._is_tree(e.o ->> 'type')) t where id is not null order by id, tree
  ), things as (
    select e.o, e.i, public._is_tree(e.o ->> 'type') as is_tree, row_number() over (partition by e.o ->> 'id' order by e.i) as copy
    from jsonb_array_elements(d.state -> 'objects') with ordinality e(o, i)
  ), known as (
    select t.o, t.i, t.is_tree, coalesce(l.tree, top + (count(*) filter (where t.is_tree and l.tree is null) over (order by t.i))::int) as tree
    from things t left join live l on t.is_tree and t.copy = 1 and l.id = t.o ->> 'id'
  )
  select jsonb_agg(case when is_tree then o || jsonb_build_object('tree', tree) else o end order by i)
    into numbered from known;
  insert into public.island_edits (slot, state, updated_at, updated_by)
    values ('live', d.state || jsonb_build_object('objects', coalesce(numbered, '[]')), now(), auth.uid())
    on conflict (slot) do update set state = excluded.state, updated_at = excluded.updated_at, updated_by = excluded.updated_by;
  return now();
end $$;
revoke execute on function public._is_tree from public, anon, authenticated;
