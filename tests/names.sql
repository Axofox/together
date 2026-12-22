-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  a text := 'test-names-a'; b text := 'test-names-b'; k text := 'test-names-secret-1'; r record; j jsonb; refused boolean := false;
begin
  perform public.join_island(a,k,'Name Test',1::smallint,0,0);

  -- a new player can't take it, however it is written
  assert not public.name_free(b,' name   TEST ') and not public.name_free(b,E'Name\u200B Test') and public.name_free(a,'name test') and public.name_free(b,'Name Test 2');
  begin perform public.join_island(b,k,' name  TEST',1::smallint,0,0); exception when unique_violation then refused := true; end;
  assert refused and not exists(select from public.players where id=b);
  j := public.island_account('create','name test','pw',b,k,1::smallint,0,0);
  assert j->>'error'='taken' and not exists(select from public.players where id=b);

  -- someone who is already here keeps their own name instead
  perform public.join_island(b,k,'Other Test',1::smallint,0,0);
  select * into r from public.join_island(b,k,'Name Test',3::smallint,0,0);
  assert r.name='Other Test' and r.look=3;
  select * into r from public.join_island(a,k,'NAME TEST',1::smallint,0,0);
  assert r.name='NAME TEST', 'your own name in other letters is fine';

  -- a name that was given up is free again
  perform public.join_island(a,k,'Third Test',1::smallint,0,0);
  select * into r from public.join_island(b,k,'Name Test',1::smallint,0,0);
  assert r.name='Name Test';

  -- one home each
  update public.players set coins=500 where id=a;
  update public.village set wood=500;
  perform public.build(a,k,'home',5000,5000,0);
  refused := false;
  begin perform public.build(a,k,'home',5100,5100,0); exception when others then refused := sqlerrm='You already have a home'; end;
  assert refused and (select count(*) from public.buildings where owner=a)=1;
end $$;
rollback;
