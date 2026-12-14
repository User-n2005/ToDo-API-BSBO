
BEGIN;

ALTER TABLE public.tasks
ALTER COLUMN deadline_at DROP NOT NULL;

ALTER TABLE public.tasks
ADD COLUMN IF NOT EXISTS is_urgent boolean NOT NULL DEFAULT false;

ALTER TABLE public.tasks
ADD COLUMN IF NOT EXISTS quadrant text NOT NULL DEFAULT 'Q4';

UPDATE public.tasks
SET is_urgent = COALESCE(
    deadline_at <= (now() AT TIME ZONE 'UTC')::date + 3,
    false
);

UPDATE public.tasks
SET quadrant = CASE
    WHEN is_important AND is_urgent THEN 'Q1'
    WHEN is_important AND NOT is_urgent THEN 'Q2'
    WHEN NOT is_important AND is_urgent THEN 'Q3'
    ELSE 'Q4'
END;

COMMIT;
