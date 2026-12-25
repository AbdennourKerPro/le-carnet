-- Une ligne par personne : toute la progression, fusionnée par le navigateur.
create table public.progression (
  user_id uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  contenu jsonb not null check (jsonb_typeof(contenu) = 'object' and octet_length(contenu::text) < 2000000),
  version bigint not null default 1,
  modifie_le timestamptz not null default now()
);

alter table public.progression enable row level security;

-- Aucun accès sans connexion, et chacun ne voit que sa ligne.
revoke all on table public.progression from anon, authenticated;
grant select, insert, update on table public.progression to authenticated;

create policy "Lire sa progression" on public.progression
  for select to authenticated using ((select auth.uid()) = user_id);
create policy "Créer sa progression" on public.progression
  for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "Modifier sa progression" on public.progression
  for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
