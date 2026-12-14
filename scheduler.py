
from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from database import AsyncSessionLocal
from models import Task
from utils import calculate_urgency, determine_quadrant


async def update_task_urgency():
    print(f"[{datetime.now(timezone.utc)}] Пересчет срочности задач")

    async with AsyncSessionLocal() as db:
        try:
            result = await db.scalars(
                select(Task).where(Task.completed.is_(False))
            )

            tasks = result.all()
            updated_count = 0

            for task in tasks:
                urgency = calculate_urgency(task.deadline_at)
                quadrant = determine_quadrant(
                    task.is_important, urgency
                )

                if task.is_urgent != urgency or task.quadrant != quadrant:
                    task.is_urgent = urgency
                    task.quadrant = quadrant
                    updated_count += 1

            await db.commit()

            print(f"Проверено задач: {len(tasks)}")
            print(f"Обновлено задач: {updated_count}")

        except Exception as error:
            await db.rollback()
            print(f"Ошибка планировщика: {error}")
            raise


def start_scheduler():
    scheduler = AsyncIOScheduler(timezone="UTC")

    scheduler.add_job(
        update_task_urgency,
        trigger="cron",
        hour=9,
        minute=0,
        id="update_urgency",
        replace_existing=True
    )


    scheduler.start()
    print("Планировщик задач запущен")

    return scheduler
