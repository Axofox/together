-- Run in an isolated database after migrations. Test data rolls back.
begin;
do $$
declare
  a jsonb; b jsonb; c jsonb;
  guest text := 'test-guest-77';
  pw text := 'x';
  oldkey text := 'test-guest-credential';
  snapshot record;
begin
  perform public.join_island(guest,oldkey,'Guest',2::smallint,8,7);
  perform public.buy_tool(guest,oldkey,'axe');
  a:=public.island_account('create','Fern',pw,guest,oldkey,128::smallint,0,0);
  assert a->>'id'=guest and a->>'look'='128' and a->>'token'<>oldkey;
  assert public.my_tools(guest,oldkey) is null;
  b:=public.island_account('create',' fern ','other','newguest',oldkey,3::smallint,0,0);
  assert b->>'error'='taken';
  b:=public.island_account('login','Fern','wrong',null,null,null,null,null);
  assert b->>'error'='credentials';
  select * into snapshot from public.join_island(guest,a->>'token','rename',110::smallint,0,0);
  assert snapshot.name='Fern' and snapshot.coins=12 and snapshot.x=8;
  b:=public.island_account('login','FERN',pw,null,null,null,null,null);
  assert b->>'id'=guest and b->>'look'='110' and b->>'token'<>a->>'token';
  assert public.my_tools(guest,b->>'token')=array['axe'];
  assert not has_schema_privilege('anon','island_private','USAGE');
  c:=public.island_account('resume',null,null,guest,a->>'token',null,null,null);
  assert c->>'error'='expired';
  c:=public.island_account('logout',null,null,guest,b->>'token',null,null,null);
  assert c->>'ok'='true';
  assert public.my_tools(guest,b->>'token') is null;
  for i in 1..5 loop
    c:=public.island_account('login','fern','wrong',null,null,null,null,null);
  end loop;
  c:=public.island_account('login','fern',pw,null,null,null,null,null);
  assert c->>'error'='wait';
end $$;
rollback;
