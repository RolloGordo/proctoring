-- Latido de la app de escritorio (hallazgos AT-19 y AT-20 de las pruebas con agentes).
--
-- Antes el servidor no esperaba nada de la supervisión: un cliente que bloqueaba
-- lo que mandaba la app, o que rendía en un navegador fingiendo ser la app, no se
-- distinguía de un estudiante sin señales. Ahora el proceso principal de la app
-- late cada 30 s; si deja de latir mientras el estudiante puede rendir, la API
-- registra un evento `supervision_lost` y el docente recibe la alerta.
--
-- El latido va en **su propia tabla**, fuera de Realtime: session_participants
-- está publicada y la sala del docente recarga la lista con cada cambio. Con 300
-- estudiantes latiendo cada 30 s serían 10 recargas por segundo en cada pantalla
-- del docente. Lo que sí va en session_participants es el corte
-- (supervision_lost_at), que es raro y es justo lo que el docente tiene que ver.
--
-- Todo lo escribe la API (service role). Los clientes no tienen grant sobre la
-- tabla nueva (los privilegios por defecto ya la dejan cerrada).

alter type public.event_type add value if not exists 'supervision_lost';

create table if not exists public.supervision_heartbeats (
  participant_id uuid primary key references public.session_participants (id) on delete cascade,
  last_heartbeat_at timestamptz not null,
  heartbeat_client text not null check (heartbeat_client in ('desktop', 'desktop_unverified'))
);

comment on table public.supervision_heartbeats is
  'Último latido de la app de escritorio por matrícula (AT-19/AT-20). Fuera de Realtime a propósito.';
comment on column public.supervision_heartbeats.heartbeat_client is
  'desktop: firma de la app verificada; desktop_unverified: sin firma válida o sin clave en la API.';

alter table public.supervision_heartbeats enable row level security;
revoke all on public.supervision_heartbeats from anon, authenticated;

alter table public.session_participants
  add column if not exists supervision_lost_at timestamptz;

comment on column public.session_participants.supervision_lost_at is
  'Cuándo se avisó al docente de que se cortó la supervisión. Se limpia al volver el latido.';
