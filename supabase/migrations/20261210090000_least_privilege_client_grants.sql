-- Least privilege for browser clients (anon / authenticated).
--
-- Why: the exploratory security tests (docs/evidence/SEC-AGENTES) showed that a
-- student holding their own JWT could talk to PostgREST directly and
--   * create an exam and record a fake "confirmed" decision for another student (AS-H01),
--   * insert answers without being admitted and then submit (AT-11),
--   * change an answer and its timestamp after navigation was locked (AT-13, AT-14),
--   * read which answers were correct before the review was enabled (AT-05),
--   * hit an infinite recursion in the course policies (HTTP 500, AT-34),
--   * insert events for themselves bypassing the API checks (H-01).
--
-- Every write in the system goes through the API, which uses the service role
-- and is not affected by these grants. The clients only read five tables
-- directly (profile, waiting room / live view through Realtime, and the
-- network diagnostics), so that is all they keep. RLS policies stay as the
-- second line of defence for those rows.

revoke all on all tables in schema public from anon, authenticated;

grant select on public.profiles to authenticated;
grant select on public.session_participants to authenticated;   -- Realtime: waiting room and live view
grant select on public.alerts to authenticated;                 -- Realtime: live alerts to the teacher
grant select on public.events to authenticated;                 -- Realtime: live timeline
grant select, insert on public.supervision_diagnostics to authenticated;

-- The student no longer inserts events directly: the API registers them.
drop policy if exists events_student_insert on public.events;

-- Tables created by future migrations start closed too; open them explicitly.
alter default privileges in schema public revoke all on tables from anon, authenticated;

-- The course policies reference each other (courses -> course_enrollments ->
-- courses). Postgres expands RLS policies before it checks table privileges, so
-- even without a grant a client got HTTP 500 "infinite recursion detected in
-- policy" (AT-34 / AS-H06) instead of a clean "permission denied". Clients no
-- longer touch these tables (the API uses the service role, which bypasses RLS),
-- so the policies go: RLS stays enabled and, with no policy, denies everything.
drop policy if exists courses_teacher_all on public.courses;
drop policy if exists courses_student_select on public.courses;
drop policy if exists course_enrollments_teacher_all on public.course_enrollments;
drop policy if exists course_enrollments_student_select on public.course_enrollments;
