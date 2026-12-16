import hashlib
import pytest
import redis
from fastapi.testclient import TestClient
from url_shortener.app import app


@pytest.fixture
def client(monkeypatch):
    # База предназначена только для отдельного тестового контейнера.
    url = 'redis://localhost:6380/15'
    monkeypatch.setenv('REDIS_URL', url)
    monkeypatch.setenv('BASE_URL', 'http://localhost:8080')
    storage = redis.Redis.from_url(url, decode_responses=True)
    storage.flushdb()
    with TestClient(app, follow_redirects=False) as test_client:
        yield test_client, storage
    storage.flushdb()
    storage.close()


def test_create_and_lookup(client):
    api, _ = client
    result = api.post('/links', json={'url': 'https://example.org/'})
    assert result.status_code == 201
    code = result.json()['code']
    assert result.json()['short_url'] == f'http://localhost:8080/{code}'
    assert api.get(f'/links/{code}').json() == {'code': code, 'url': 'https://example.org/'}


def test_redirect(client):
    api, _ = client
    code = api.post('/links', json={'url': 'https://example.org/'}).json()['code']
    response = api.get(f'/{code}')
    assert response.status_code == 307
    assert response.headers['location'] == 'https://example.org/'


@pytest.mark.parametrize('payload', [{}, {'url': 'example'}])
def test_invalid_url(client, payload):
    assert client[0].post('/links', json=payload).status_code == 422


def test_missing_code(client):
    api, _ = client
    assert api.get('/links/unknown').status_code == 404
    assert api.get('/unknown').status_code == 404


def test_same_url(client):
    api, _ = client
    first = api.post('/links', json={'url': 'https://example.org/'}).json()
    second = api.post('/links', json={'url': 'https://example.org/'}).json()
    assert first['code'] == second['code']


def test_collision(client):
    api, storage = client
    url = 'https://example.org/'
    code = hashlib.sha256(url.encode()).hexdigest()[:6]
    storage.set(f'link:{code}', 'https://other.example/')
    created = api.post('/links', json={'url': url})
    assert created.status_code == 201
    assert created.json()['code'] == f'{code}-1'
    assert api.get(f'/links/{code}-1').json()['url'] == url
    assert storage.get(f'link:{code}') == 'https://other.example/'
