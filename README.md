<<<<<<< HEAD
# ToDo лист API — FastAPI, часть 2

Учебное API матрицы Эйзенхауэра. Четыре исходные задачи хранятся в памяти. Проект восстановлен по отчёту части 1 без доступа к исходному GitHub.

## Запуск (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Swagger: http://127.0.0.1:8000/docs; ReDoc: http://127.0.0.1:8000/redoc.

## Маршруты

- GET / — метаданные API.
- GET /tasks — все задачи, count=4.
- GET /tasks/quadrant/{quadrant} — Q1–Q4; Q7 → 400.
- GET /tasks/stats — статистика.
- GET /tasks/search?q=проект — поиск по названию/описанию, минимум 2 символа; короткий запрос → 422.
- GET /tasks/status/{status} — completed/pending; неизвестный статус → 404.
- GET /tasks/{task_id} — задача по ID; отсутствующая → 404.
- POST /tasks — демонстрация Pydantic. Возвращает тело, не изменяя хранилище (как пример методички). Невалидное тело → 422.

Статические пути /stats и /search объявлены перед /{task_id}. Статистика остаётся в tasks.py по примеру методички; stats.py зарезервирован. Для «лекция» учтена словоформа «лекцию» (не полноценная морфология).

## Тесты и снимки Swagger

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m playwright install chromium
# В другом терминале при запущенном сервере:
python tools/capture_swagger.py
```

Скрипт сохраняет 22 снимка в screenshots/. Требуется интернет для CDN Swagger и загрузки Chromium. Скрипт не проверен в реальном Swagger из-за отсутствия сети в среде подготовки. При необходимости выполните запросы вручную: /docs → нужный метод → Try it out → параметры → Execute. Снимите Request URL, Code, Response body. Откройте main.py и routers/tasks.py в VS Code и сделайте снимки кода.

## Обновление GitHub

Репозиторий части 1: https://github.com/User-n2005/ToDo-API-BSBO. История архива отдельная, восстановленная. Не заменяйте ею существующую историю и не используйте force push. В своей рабочей копии выполните git status и git pull --ff-only, затем перенесите main.py, schemas.py, routers/, tests/, tools/, requirements-dev.txt; объедините requirements.txt, .gitignore, README.md с существующими файлами. Не удаляйте прочие файлы проекта. После проверок:

```powershell
git add main.py schemas.py routers requirements.txt
git commit -m "refactor: organize task endpoints and validate requests"
git add tests tools requirements-dev.txt README.md .gitignore
git commit -m "test: cover FastAPI endpoints and document Swagger checks"
git push origin main
```
=======

# ToDo лист API

## Описание проекта

Учебный проект REST API для управления задачами
с использованием матрицы Эйзенхауэра.

Задачи распределяются по четырём квадрантам:
- Q1 — важные и срочные
- Q2 — важные и несрочные
- Q3 — неважные и срочные
- Q4 — неважные и несрочные

## Технологии

- Python 3.11+
- FastAPI
- Uvicorn
- Git и GitHub

## Установка и запуск

1. Клонировать репозиторий:

   git clone https://github.com/USERNAME/ToDo-API-BSBO.git

2. Перейти в каталог проекта:

   cd ToDo-API-BSBO

3. Создать виртуальное окружение:

   python -m venv venv

4. Активировать окружение (Windows Git Bash):

   source venv/Scripts/activate

5. Установить зависимости:

   python -m pip install -r requirements.txt

6. Запустить приложение:

   uvicorn main:app --reload

Документация API:
http://127.0.0.1:8000/docs

## Endpoints

- GET / — информация о приложении
- GET /tasks — список всех задач
- GET /tasks/stats — статистика
- GET /tasks/{task_id} — задача по ID
- GET /tasks/quadrant/{quadrant} — фильтрация по квадранту
- GET /tasks/status/{status} — фильтрация по статусу
- GET /tasks/search?q=слово — поиск задач

## Статистика

API подсчитывает:
- Общее количество задач
- Количество задач в каждом квадранте
- Количество выполненных задач
- Количество невыполненных задач

## Автор

ФИО: Панова Наталья

Практическая работа №1 по FastAPI.
>>>>>>> db5e44abf3cb6a64ea6cca94d8bd86c16b86cb17
