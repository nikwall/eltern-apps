-- Datenbank der Eltern-Apps. Einmal im SQL-Editor des Supabase-Projekts ausführen, danach .geheim/zugang.sql.
-- Fasst nur eigene ea_-Objekte an und lässt sich gefahrlos wiederholen.
--
-- Anders als bei vinifeli kommt niemand direkt an die Tabellen. Alles läuft über Funktionen, die
-- zuerst den Schlüssel prüfen. Gespeichert sind nur die Prüfsummen der Schlüssel.

create table if not exists public.ea_zugang (
  rolle text primary key check (rolle in ('mama', 'papa', 'panel')),
  pruefsumme text not null unique check (pruefsumme ~ '^[0-9a-f]{64}$')
);

create table if not exists public.ea_bilder (
  id uuid primary key default gen_random_uuid(),
  daten text not null check (daten like 'data:image/jpeg;base64,%' and char_length(daten) <= 1500000),
  erstellt timestamptz not null default now()
);

create table if not exists public.ea_inhalte (
  id uuid primary key default gen_random_uuid(),
  app text not null check (app in ('mama', 'papa')),
  rubrik text not null check (rubrik in ('gruss', 'region', 'raetsel')),
  tag date not null,
  inhalt jsonb not null check (jsonb_typeof(inhalt) = 'object' and pg_column_size(inhalt) <= 40000),
  status text not null default 'entwurf' check (status in ('entwurf', 'bereit')),
  quelle text not null default 'hand' check (quelle in ('hand', 'claude')),
  geaendert timestamptz not null default now(),
  unique (app, rubrik, tag)
);

create table if not exists public.ea_rueckmeldungen (
  id uuid primary key default gen_random_uuid(),
  app text not null check (app in ('mama', 'papa')),
  art text not null check (art in ('herz', 'antwort', 'wunsch')),
  inhalt uuid references public.ea_inhalte (id) on delete set null,
  text text not null default '' check (char_length(text) <= 2000),
  erledigt boolean not null default false,
  erstellt timestamptz not null default now()
);

create table if not exists public.ea_auftraege (
  id uuid primary key default gen_random_uuid(),
  app text not null check (app in ('mama', 'papa')),
  rubrik text not null check (rubrik in ('gruss', 'region', 'raetsel')),
  tag date not null,
  text text not null default '' check (char_length(text) <= 2000),
  status text not null default 'offen' check (status in ('offen', 'fertig', 'fehler')),
  ergebnis text not null default '' check (char_length(ergebnis) <= 2000),
  erstellt timestamptz not null default now()
);

create table if not exists public.ea_einstellungen (
  app text primary key check (app in ('mama', 'papa')),
  daten jsonb not null default '{}'::jsonb check (jsonb_typeof(daten) = 'object' and pg_column_size(daten) <= 10000)
);
insert into public.ea_einstellungen (app) values ('mama'), ('papa') on conflict do nothing;

-- Regeln an, aber keine einzige Freigabe: Über die offene Schnittstelle ist alles zu.
alter table public.ea_zugang enable row level security;
alter table public.ea_bilder enable row level security;
alter table public.ea_inhalte enable row level security;
alter table public.ea_rueckmeldungen enable row level security;
alter table public.ea_auftraege enable row level security;
alter table public.ea_einstellungen enable row level security;
revoke all on public.ea_zugang, public.ea_bilder, public.ea_inhalte, public.ea_rueckmeldungen,
  public.ea_auftraege, public.ea_einstellungen from anon, authenticated;

-- Wer gehört zu diesem Schlüssel? Unbekannter Schlüssel bricht ab.
create or replace function public.ea_rolle(schluessel text) returns text
language plpgsql stable security definer set search_path = '' as $$
declare r text;
begin
  select z.rolle into r from public.ea_zugang z
   where z.pruefsumme = encode(sha256(convert_to(coalesce(schluessel, ''), 'UTF8')), 'hex');
  if r is null then raise exception 'Zugang verweigert' using errcode = '42501'; end if;
  return r;
end $$;

create or replace function public.ea_nur_panel(schluessel text) returns void
language plpgsql stable security definer set search_path = '' as $$
begin
  if public.ea_rolle(schluessel) <> 'panel' then raise exception 'Zugang verweigert' using errcode = '42501'; end if;
end $$;

create or replace function public.ea_heute() returns date
language sql stable set search_path = '' as $$ select (now() at time zone 'Europe/Berlin')::date $$;

-- Für die Apps der Eltern -----------------------------------------------------------------

-- Je Rubrik der jüngste freigegebene Inhalt bis heute. Künftiges verlässt die Datenbank nicht.
create or replace function public.ea_app_lesen(schluessel text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare r text := public.ea_rolle(schluessel);
begin
  if r = 'panel' then raise exception 'Zugang verweigert' using errcode = '42501'; end if;
  return jsonb_build_object(
    'app', r,
    'heute', public.ea_heute(),
    'einstellungen', (select jsonb_build_object('anrede', e.daten->'anrede', 'absender', e.daten->'absender', 'ort', e.daten->'ort')
                        from public.ea_einstellungen e where e.app = r),
    'inhalte', coalesce((select jsonb_agg(to_jsonb(x)) from (
        select distinct on (i.rubrik) i.id, i.rubrik, i.tag, i.inhalt
          from public.ea_inhalte i
         where i.app = r and i.status = 'bereit' and i.tag <= public.ea_heute()
         order by i.rubrik, i.tag desc) x), '[]'::jsonb),
    'gesendet', coalesce((select jsonb_agg(to_jsonb(y)) from (
        select m.id, m.art, m.inhalt, m.text, m.erstellt from public.ea_rueckmeldungen m
         where m.app = r and (m.erstellt at time zone 'Europe/Berlin')::date = public.ea_heute()
         order by m.erstellt) y), '[]'::jsonb));
end $$;

-- Ein Bild gibt es nur, wenn es in einem schon sichtbaren Gruß der eigenen App steckt.
create or replace function public.ea_bild(schluessel text, bild uuid) returns text
language plpgsql stable security definer set search_path = '' as $$
declare r text := public.ea_rolle(schluessel); d text;
begin
  select b.daten into d from public.ea_bilder b where b.id = bild and (r = 'panel' or exists (
    select 1 from public.ea_inhalte i where i.app = r and i.status = 'bereit'
       and i.tag <= public.ea_heute() and i.inhalt->>'bild' = bild::text));
  return d;
end $$;

create or replace function public.ea_melden(schluessel text, art text, inhalt uuid, text text) returns uuid
language plpgsql volatile security definer set search_path = '' as $$
declare r text := public.ea_rolle(schluessel); neu uuid; t text := btrim(coalesce(ea_melden.text, ''));
begin
  if r = 'panel' then raise exception 'Zugang verweigert' using errcode = '42501'; end if;
  if ea_melden.art <> 'herz' and t = '' then raise exception 'Text fehlt' using errcode = '22023'; end if;
  if ea_melden.inhalt is not null and not exists (select 1 from public.ea_inhalte i where i.id = ea_melden.inhalt and i.app = r) then
    raise exception 'Inhalt unbekannt' using errcode = '22023';
  end if;
  if (select count(*) from public.ea_rueckmeldungen m where m.app = r and m.erstellt > now() - interval '1 day') >= 100 then
    raise exception 'Zu viele Nachrichten heute' using errcode = '22023';
  end if;
  -- Ein zweites Herz zum selben Inhalt nimmt das erste nicht doppelt auf.
  if ea_melden.art = 'herz' then
    select m.id into neu from public.ea_rueckmeldungen m
     where m.app = r and m.art = 'herz' and m.inhalt is not distinct from ea_melden.inhalt limit 1;
    if neu is not null then return neu; end if;
  end if;
  insert into public.ea_rueckmeldungen (app, art, inhalt, text)
  values (r, ea_melden.art, ea_melden.inhalt, t) returning id into neu;
  return neu;
end $$;

create or replace function public.ea_herz_weg(schluessel text, inhalt uuid) returns void
language plpgsql volatile security definer set search_path = '' as $$
declare r text := public.ea_rolle(schluessel);
begin
  delete from public.ea_rueckmeldungen m where m.app = r and m.art = 'herz' and m.inhalt = ea_herz_weg.inhalt;
end $$;

-- Für das Panel und die Aufgabe am Laptop -------------------------------------------------

create or replace function public.ea_panel_lesen(schluessel text, von date) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  return jsonb_build_object(
    'heute', public.ea_heute(),
    'einstellungen', (select jsonb_object_agg(e.app, e.daten) from public.ea_einstellungen e),
    'inhalte', coalesce((select jsonb_agg(to_jsonb(i) order by i.tag) from public.ea_inhalte i where i.tag >= von), '[]'::jsonb),
    'rueckmeldungen', coalesce((select jsonb_agg(to_jsonb(m) order by m.erstellt desc) from (
        select * from public.ea_rueckmeldungen order by erstellt desc limit 300) m), '[]'::jsonb),
    'auftraege', coalesce((select jsonb_agg(to_jsonb(a) order by a.erstellt desc) from (
        select * from public.ea_auftraege order by erstellt desc limit 100) a), '[]'::jsonb));
end $$;

create or replace function public.ea_panel_inhalt(schluessel text, app text, rubrik text, tag date, inhalt jsonb, status text, quelle text)
returns uuid language plpgsql volatile security definer set search_path = '' as $$
#variable_conflict use_column
declare neu uuid;
begin
  perform public.ea_nur_panel(schluessel);
  insert into public.ea_inhalte as i (app, rubrik, tag, inhalt, status, quelle)
  values (ea_panel_inhalt.app, ea_panel_inhalt.rubrik, ea_panel_inhalt.tag, ea_panel_inhalt.inhalt, ea_panel_inhalt.status, ea_panel_inhalt.quelle)
  on conflict (app, rubrik, tag) do update
     set inhalt = excluded.inhalt, status = excluded.status, quelle = excluded.quelle, geaendert = now()
  returning i.id into neu;
  return neu;
end $$;

create or replace function public.ea_panel_inhalt_weg(schluessel text, id uuid) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  delete from public.ea_inhalte i where i.id = ea_panel_inhalt_weg.id;
end $$;

create or replace function public.ea_panel_bild(schluessel text, daten text) returns uuid
language plpgsql volatile security definer set search_path = '' as $$
declare neu uuid;
begin
  perform public.ea_nur_panel(schluessel);
  insert into public.ea_bilder (daten) values (ea_panel_bild.daten) returning ea_bilder.id into neu;
  return neu;
end $$;

create or replace function public.ea_panel_einstellungen(schluessel text, app text, daten jsonb) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  update public.ea_einstellungen e set daten = ea_panel_einstellungen.daten where e.app = ea_panel_einstellungen.app;
end $$;

create or replace function public.ea_panel_erledigt(schluessel text, id uuid, erledigt boolean) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  update public.ea_rueckmeldungen m set erledigt = ea_panel_erledigt.erledigt where m.id = ea_panel_erledigt.id;
end $$;

create or replace function public.ea_panel_auftrag(schluessel text, app text, rubrik text, tag date, text text) returns uuid
language plpgsql volatile security definer set search_path = '' as $$
declare neu uuid;
begin
  perform public.ea_nur_panel(schluessel);
  insert into public.ea_auftraege (app, rubrik, tag, text)
  values (ea_panel_auftrag.app, ea_panel_auftrag.rubrik, ea_panel_auftrag.tag, btrim(ea_panel_auftrag.text)) returning ea_auftraege.id into neu;
  return neu;
end $$;

create or replace function public.ea_panel_auftrag_stand(schluessel text, id uuid, status text, ergebnis text) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  update public.ea_auftraege a set status = ea_panel_auftrag_stand.status, ergebnis = ea_panel_auftrag_stand.ergebnis
   where a.id = ea_panel_auftrag_stand.id;
end $$;

create or replace function public.ea_panel_auftrag_weg(schluessel text, id uuid) returns void
language plpgsql volatile security definer set search_path = '' as $$
begin
  perform public.ea_nur_panel(schluessel);
  delete from public.ea_auftraege a where a.id = ea_panel_auftrag_weg.id;
end $$;

-- Nur die Funktionen für außen sind aufrufbar, die Prüf-Helfer nicht.
do $$
declare f record;
begin
  for f in select p.oid::regprocedure as sig, p.proname from pg_proc p join pg_namespace n on n.oid = p.pronamespace
            where n.nspname = 'public' and p.proname like 'ea\_%' loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    if f.proname not in ('ea_rolle', 'ea_nur_panel', 'ea_heute') then
      execute format('grant execute on function %s to anon', f.sig);
    end if;
  end loop;
end $$;
