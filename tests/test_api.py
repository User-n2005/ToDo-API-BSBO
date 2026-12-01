import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_welcome():
    r = client.get('/')
    assert r.status_code == 200
    assert set(r.json()) == {'message', 'api_title', 'api_description', 'api_version', 'api_author'}


def test_all_tasks():
    r = client.get('/tasks')
    assert r.status_code == 200
    assert r.json()['count'] == 4
    assert [t['id'] for t in r.json()['tasks']] == [1, 2, 3, 4]


@pytest.mark.parametrize('q, task_id', [('Q1', 1), ('Q2', 2), ('Q3', 3), ('Q4', 4)])
def test_quadrant(q, task_id):
    r = client.get(f'/tasks/quadrant/{q}')
    assert r.status_code == 200
    assert r.json()['count'] == 1
    assert r.json()['tasks'][0]['id'] == task_id
    assert r.json()['tasks'][0]['quadrant'] == q


@pytest.mark.parametrize('task_id', [1, 2, 3, 4])
def test_id(task_id):
    r = client.get(f'/tasks/{task_id}')
    assert r.status_code == 200
    assert r.json()['id'] == task_id


def test_stats():
    r = client.get('/tasks/stats')
    assert r.status_code == 200
    assert r.json() == {'total_tasks': 4, 'by_quadrant': {'Q1': 1, 'Q2': 1, 'Q3': 1, 'Q4': 1}, 'by_status': {'completed': 1, 'pending': 3}}


@pytest.mark.parametrize('status, ids', [('completed', [4]), ('pending', [1, 2, 3])])
def test_status(status, ids):
    r = client.get(f'/tasks/status/{status}')
    assert r.status_code == 200
    assert r.json()['count'] == len(ids)
    assert [t['id'] for t in r.json()['tasks']] == ids
    assert all(t['completed'] == (status == 'completed') for t in r.json()['tasks'])


@pytest.mark.parametrize('q, task_id', [('проект', 1), ('сериал', 4), ('лекция', 3), ('ПРОЕКТ', 1), ('документацию', 1)])
def test_search(q, task_id):
    r = client.get('/tasks/search', params={'q': q})
    assert r.status_code == 200
    assert task_id in [t['id'] for t in r.json()['tasks']]


@pytest.mark.parametrize('path, code', [('/tasks/quadrant/Q7', 400), ('/tasks/999', 404), ('/tasks/status/unknown', 404), ('/tasks/search?q=a', 422), ('/tasks/search?q=несуществующаязадача', 404)])
def test_errors(path, code):
    r = client.get(path)
    assert r.status_code == code
    assert 'detail' in r.json()


def test_post_valid():
    data = {'title': 'Новая задача', 'is_important': True, 'is_urgent': False}
    r = client.post('/tasks', json=data)
    assert r.status_code == 200
    assert r.json()['task']['title'] == data['title']
    assert client.get('/tasks').json()['count'] == 4


@pytest.mark.parametrize('data', [
    {'title': '', 'is_important': 'yes', 'wrong_field': 123},
    {'title': 'Задача', 'is_important': 'yes', 'is_urgent': False},
    {'title': 'Задача', 'is_important': True},
    {'title': 'x'*201, 'is_important': True, 'is_urgent': False},
    {'title': 'Задача', 'is_important': True, 'is_urgent': False, 'wrong_field': 123},
])
def test_post_invalid(data):
    r = client.post('/tasks', json=data)
    assert r.status_code == 422
    assert r.json()['detail']
