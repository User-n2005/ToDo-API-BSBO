# ToDo API v2
PostgreSQL (Supabase), SQLAlchemy asyncio. Set DATABASE_URL in .env, run migration.sql once on the practice 12 database, install requirements and start uvicorn main:app --reload. Swagger: /docs. Health: /health.
Tasks: /api/v2/tasks (GET, POST), /{task_id} (GET, PUT, DELETE), /{task_id}/complete (PATCH), /quadrant/{quadrant}, /search?q=..., /status/{status}. Statistics: /api/v2/stats/ and /api/v2/stats/deadlines.
Deadline is a date; days_remaining is calculated in UTC. Three days or fewer (including overdue) means urgent. Quadrants are calculated from importance and urgency. Deadline statistics include pending tasks only.
