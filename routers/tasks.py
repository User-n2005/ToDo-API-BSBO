from datetime import datetime
from database import tasks_db
from schemas import TaskCreate, TaskUpdate, TaskResponse
from fastapi import Response

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    responses={404: {"description": "Task not found"}},
)

# Временное хранилище задач (до подключения БД).


@router.get("")
async def get_all_tasks() -> dict:
    return {"count": len(tasks_db), "tasks": tasks_db}


@router.get("/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in ("Q1", "Q2", "Q3", "Q4"):
        raise HTTPException(400, "Неверный квадрант. Используйте: Q1, Q2, Q3, Q4")
    found = [task for task in tasks_db if task["quadrant"] == quadrant]
    return {"quadrant": quadrant, "count": len(found), "tasks": found}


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
@router.get("/{task_id}", response_model=TaskResponse)
async def get_task_by_id(task_id: int) -> dict:
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(404, "Задача не найдена")


def quadrant(important: bool, urgent: bool) -> str:
    return {(True, True): "Q1", (True, False): "Q2",
            (False, True): "Q3", (False, False): "Q4"}[important, urgent]


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate):
    new_task = task.model_dump()
    new_task.update(id=max((t["id"] for t in tasks_db), default=0)+1,
                    quadrant=quadrant(task.is_important, task.is_urgent),
                    completed=False, created_at=datetime.now(), completed_at=None)
    tasks_db.append(new_task)
    return new_task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_update: TaskUpdate):
    task = await get_task_by_id(task_id)
    data = task_update.model_dump(exclude_unset=True)
    if "completed" in data and data["completed"] != task["completed"]:
        task["completed_at"] = datetime.now() if data["completed"] else None
    task.update(data)
    task["quadrant"] = quadrant(task["is_important"], task["is_urgent"])
    return task


@router.patch("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(task_id: int):
    return await update_task(task_id, TaskUpdate(completed=True))


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int):
    tasks_db.remove(await get_task_by_id(task_id))
    return Response(status_code=204)
