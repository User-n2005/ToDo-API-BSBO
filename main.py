from fastapi import FastAPI
from routers import tasks, stats

app = FastAPI(title='ToDo лист API',
              description='API для управления задачами по матрице Эйзенхауэра',
              version='1.0.0', contact={'name': 'User-n2005'})
app.include_router(tasks.router, prefix='/api/v1')
app.include_router(stats.router, prefix='/api/v1')


@app.get('/')
async def welcome():
    return {'message': 'Привет, студент!', 'api_title': app.title,
            'api_description': app.description, 'api_version': app.version,
            'api_author': app.contact['name']}
