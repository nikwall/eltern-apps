-- Rückkanal: welche Tipps Brigitte und Martin in den Apps entfernen. Einmal im SQL-Editor von Supabase ausführen.
-- Fasst nur eigene ea_-Objekte an und lässt sich gefahrlos wiederholen.
-- Melden darf jeder, der die App hat, lesen nur, wer den Schlüssel vom Laptop kennt. Gespeichert ist nur dessen Prüfsumme.
create table if not exists public.ea_entfernt (
  app text not null check (app in ('brigitte', 'martin')),
  beitrag text not null check (beitrag ~ '^[a-z0-9-]{1,40}$'),
  erstellt timestamptz not null default now(),
  primary key (app, beitrag)
);
create table if not exists public.ea_leser (pruefsumme text primary key check (pruefsumme ~ '^[0-9a-f]{64}$'));
alter table public.ea_entfernt enable row level security;
alter table public.ea_leser enable row level security;
revoke all on public.ea_entfernt, public.ea_leser from anon, authenticated;

create or replace function public.ea_entfernt_melden(app text, beitrag text) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  if (select count(*) from public.ea_entfernt e where e.erstellt > now() - interval '1 day') >= 60 then
    raise exception 'Zu viele Meldungen heute' using errcode = '22023';
  end if;
  insert into public.ea_entfernt (app, beitrag) values (ea_entfernt_melden.app, ea_entfernt_melden.beitrag) on conflict do nothing;
end $$;

create or replace function public.ea_entfernt_lesen(schluessel text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.ea_leser l where l.pruefsumme = encode(sha256(convert_to(coalesce(schluessel, ''), 'UTF8')), 'hex')) then
    raise exception 'Zugang verweigert' using errcode = '42501';
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object('app', e.app, 'beitrag', e.beitrag, 'zeit', e.erstellt) order by e.erstellt) from public.ea_entfernt e), '[]'::jsonb);
end $$;

revoke all on function public.ea_entfernt_melden(text, text), public.ea_entfernt_lesen(text) from public, anon, authenticated;
grant execute on function public.ea_entfernt_melden(text, text), public.ea_entfernt_lesen(text) to anon;
