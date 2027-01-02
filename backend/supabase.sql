-- Run in the intended NEW Supabase project using the SQL Editor as postgres.
-- Never add drift to the exposed schemas of the Data API.
begin;
create schema if not exists drift authorization postgres;
revoke all on schema drift from public, anon, authenticated;
revoke all on all tables in schema drift from public, anon, authenticated;
revoke all on all sequences in schema drift from public, anon, authenticated;
alter default privileges for role postgres in schema drift revoke all on tables from public, anon, authenticated;
alter default privileges for role postgres in schema drift revoke all on sequences from public, anon, authenticated;
commit;
select has_schema_privilege('anon','drift','USAGE') as anon_access,
       has_schema_privilege('authenticated','drift','USAGE') as user_access;
