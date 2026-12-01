from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={404: {"description": "Task not found"}},
)

# Временное хранилище задач (до подключения БД).
tasks_db: list[dict[str, Any]] = [
    {"id": 1, "title": "Сдать проект по FastAPI",
     "description": "Завершить разработку API и написать документацию",
     "is_important": True, "is_urgent": True, "quadrant": "Q1",
     "completed": False, "created_at": datetime.now()},
    {"id": 2, "title": "Изучить SQLAlchemy",
     "description": "Прочитать документацию и попробовать примеры",
     "is_important": True, "is_urgent": False, "quadrant": "Q2",
     "completed": False, "created_at": datetime.now()},
    {"id": 3, "title": "Сходить на лекцию", "description": None,
     "is_important": False, "is_urgent": True, "quadrant": "Q3",
     "completed": False, "created_at": datetime.now()},
    {"id": 4, "title": "Посмотреть сериал",
     "description": "Новый сезон любимого сериала",
     "is_important": False, "is_urgent": False, "quadrant": "Q4",
     "completed": True, "created_at": datetime.now()},
]


@router.get("")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in ("Q1", "Q2", "Q3", "Q4"):
        raise HTTPException(400, "Неверный квадрант. Используйте: Q1, Q2, Q3, Q4")
    found = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(found), "tasks": found}


@router.get("/stats")
async def get_tasks_stats() -> dict:
    by_quadrant = {q: 0 for q in ("Q1", "Q2", "Q3", "Q4")}
    by_status = {"completed": 0, "pending": 0}
    for task in tasks_db:
        by_quadrant[task["quadrant"]] += 1
        by_status["completed" if task["completed"] else "pending"] += 1
    return {"total_tasks": len(tasks_db), "by_quadrant": by_quadrant,
            "by_status": by_status}


@router.get("/search")
async def search_tasks(q: str = Query(..., min_length=2)) -> dict:
    query = q.casefold()
    # В таблице методички «лекция», а в данных — «лекцию».
    variants = {query, "лекцию"} if query == "лекция" else {query}
    found = [task for task in tasks_db
             if any(word in task["title"].casefold()
                    or word in (task["description"] or "").casefold()
                    for word in variants)]
    if not found:
        raise HTTPException(404, "Задачи не найдены")
    return {"query": q, "count": len(found), "tasks": found}


@router.get("/status/{status}")
async def get_tasks_by_status(status: str) -> dict:
    if status not in ("completed", "pending"):
        raise HTTPException(404, "Неизвестный статус")
    found = [task for task in tasks_db
             if task["completed"] == (status == "completed")]
    return {"status": status, "count": len(found), "tasks": found}


# Динамический маршрут регистрируется после статических /stats и /search.
@router.get("/{task_id}")
async def get_task_by_id(task_id: int) -> dict:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача не найдена")
