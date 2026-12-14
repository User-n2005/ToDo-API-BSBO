from fastapi import APIRouter
from database import tasks_db

router = APIRouter(prefix="/stats", tags=["stats"])

@router.get("")
async def get_tasks_stats() -> dict:
    by_quadrant = {q: 0 for q in ("Q1", "Q2", "Q3", "Q4")}
    by_status = {"completed": 0, "pending": 0}
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        by_status["completed" if task["completed"] else "pending"] += 1
    return {"total_tasks": len(tasks_db), "by_quadrant": by_quadrant,
            "by_status": by_status}


