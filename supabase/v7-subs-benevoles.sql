-- v7 (02/01) : à lancer UNE fois dans Supabase > SQL Editor > New query > Run.
-- Sans danger : n'efface rien, peut être relancé.
-- But : l'inscription bénévole (bouton "Être tenu informé des battues") écrit désormais
-- téléphone + secteur/GPS directement dans la table des abonnés, au lieu de passer
-- par la messagerie (testimonies/inbox) comme avant.

alter table public.subscribers add column if not exists phone text;
alter table public.subscribers add column if not exists zone  text;
alter table public.subscribers add column if not exists lat   double precision;
alter table public.subscribers add column if not exists lon   double precision;

drop policy if exists "public insert subscribers" on public.subscribers;
create policy "public insert subscribers" on public.subscribers for insert to anon, authenticated
  with check (
    email ~* '^[^@\s]+@[^@\s]+\.[^@\s]+$' and char_length(email) <= 200
    and char_length(coalesce(phone,'')) <= 40
    and char_length(coalesce(zone,'')) <= 200
    and (lat is null or lat between -90 and 90)
    and (lon is null or lon between -180 and 180)
  );
