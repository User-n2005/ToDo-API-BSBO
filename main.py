<<<<<<< HEAD
from fastapi import FastAPI
from routers import tasks
from schemas import TaskCreate
=======
from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any
from datetime import datetime
>>>>>>> db5e44abf3cb6a64ea6cca94d8bd86c16b86cb17

app = FastAPI(
    title="ToDo лист API",
    description="API для управления задачами с использованием матрицы Эйзенхауэра",
    version="1.0.0",
<<<<<<< HEAD
    contact={"name": "User-n2005"},
)

app.include_router(tasks.router)
=======
    contact={
        "name": "User-n2005"
    }
)

# Временное хранилище (позже будет заменено на PostgreSQL)
tasks_db: List[Dict[str, Any]] = [
    {
        "id": 1,
        "title": "Сдать проект по FastAPI",
        "description": "Завершить разработку API и написать документацию",
        "is_important": True,
        "is_urgent": True,
        "quadrant": "Q1",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 2,
        "title": "Изучить SQLAlchemy",
        "description": "Прочитать документацию и попробовать примеры",
        "is_important": True,
        "is_urgent": False,
        "quadrant": "Q2",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 3,
        "title": "Сходить на лекцию",
        "description": None,
        "is_important": False,
        "is_urgent": True,
        "quadrant": "Q3",
        "completed": False,
        "created_at": datetime.now()
    },
    {
        "id": 4,
        "title": "Посмотреть сериал",
        "description": "Новый сезон любимого сериала",
        "is_important": False,
        "is_urgent": False,
        "quadrant": "Q4",
        "completed": True,
        "created_at": datetime.now()
    },
]


@app.get("/tasks")
async def get_all_tasks() -> dict:
    return {
        "count": len(tasks_db),
        "tasks": tasks_db
    }
>>>>>>> db5e44abf3cb6a64ea6cca94d8bd86c16b86cb17


@app.get("/")
async def welcome() -> dict:
    return {
<<<<<<< HEAD
        "message": "Привет, студент!",
        "api_title": app.title,
        "api_description": app.description,
        "api_version": app.version,
        "api_author": app.contact["name"],
    }


@app.post("/tasks")
async def create_task(task: TaskCreate) -> dict:
    return {"message": "Запись успешно создана!", "task": task.model_dump()}
=======
        "title": app.title,
        "description": app.description,
        "version": app.version,
        "contact": app.contact
    }


@app.get("/tasks/quadrant/{quadrant}")
async def get_tasks_by_quadrant(quadrant: str) -> dict:
    if quadrant not in ["Q1", "Q2", "Q3", "Q4"]:
        raise HTTPException(
            status_code=400,
            detail="Неверный квадрант. Используйте: Q1, Q2, Q3, Q4"
        )

    filtered_tasks = [
        task
        for task in tasks_db
        if task["quadrant"] == quadrant
    ]

    return {
        "quadrant": quadrant,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    }





# 1. Статистика задач
@app.get("/tasks/stats")
async def get_tasks_stats() -> dict:
    by_quadrant = {
        "Q1": 0,
        "Q2": 0,
        "Q3": 0,
        "Q4": 0
    }

    by_status = {
        "completed": 0,
        "pending": 0
    }

    for task in tasks_db:
        quadrant = task["quadrant"]
        by_quadrant[quadrant] += 1

        if task["completed"]:
            by_status["completed"] += 1
        else:
            by_status["pending"] += 1

    return {
        "total_tasks": len(tasks_db),
        "by_quadrant": by_quadrant,
        "by_status": by_status
    }



@app.get("/tasks/status/{status}")
async def get_tasks_by_status(status: str) -> dict:
    if status not in ["completed", "pending"]:
        raise HTTPException(
            status_code=404,
            detail="Статус не найден"
        )

    filtered_tasks = [
        task for task in tasks_db
        if task["completed"] == (status == "completed")
    ]

    return {
        "status": status,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    }


@app.get("/tasks/search")
async def search_tasks(q: str) -> dict:
    q = q.strip()

    if len(q) < 2:
        raise HTTPException(
            status_code=400,
            detail="Запрос должен содержать минимум 2 символа"
        )

    filtered_tasks = [
        task for task in tasks_db
        if q.lower() in task["title"].lower()
        or q.lower() in (task["description"] or "").lower()
    ]

    if not filtered_tasks:
        raise HTTPException(
            status_code=404,
            detail="Задачи не найдены"
        )

    return {
        "query": q,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    }


# 2. Получение задачи по ID — обязательно ниже!
@app.get("/tasks/{task_id}")
async def get_task_by_id(task_id: int) -> dict:
    for task in tasks_db:
        if task["id"] == task_id:
            return task

    raise HTTPException(
        status_code=404,
        detail="Задача не найдена"
    )
>>>>>>> db5e44abf3cb6a64ea6cca94d8bd86c16b86cb17
