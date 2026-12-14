BEGIN;
SET LOCAL TIME ZONE 'UTC';
ALTER TABLE public.tasks ADD COLUMN IF NOT EXISTS deadline_at date;
UPDATE public.tasks SET deadline_at = (now() AT TIME ZONE 'UTC')::date + CASE WHEN is_urgent THEN 2 ELSE 10 END WHERE deadline_at IS NULL;
ALTER TABLE public.tasks ALTER COLUMN deadline_at SET NOT NULL;
ALTER TABLE public.tasks DROP COLUMN is_urgent, DROP COLUMN quadrant;
ALTER TABLE public.tasks ALTER COLUMN created_at TYPE timestamptz USING created_at AT TIME ZONE 'UTC', ALTER COLUMN completed_at TYPE timestamptz USING completed_at AT TIME ZONE 'UTC';
COMMIT;
