import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from redis.exceptions import RedisError

from .redis_client import RedisClient
from .repository import LinkRepository, NoFreeCode


class LinkCreate(BaseModel):
    url: HttpUrl


class LinkCreated(BaseModel):
    code: str
    short_url: str


class LinkInfo(BaseModel):
    code: str
    url: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    storage = RedisClient(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))
    app.state.repository = LinkRepository(storage)
    try:
        yield
    finally:
        await storage.close()


app = FastAPI(title='Сервис сокращения ссылок', lifespan=lifespan)


@app.post('/links', status_code=status.HTTP_201_CREATED, response_model=LinkCreated)
async def create_link(data: LinkCreate, request: Request):
    try:
        code = await request.app.state.repository.create(str(data.url))
    except (NoFreeCode, RedisError) as error:
        raise HTTPException(status_code=503, detail='Сервис временно недоступен') from error
    base = os.getenv('BASE_URL', 'http://localhost:8080').rstrip('/')
    return {'code': code, 'short_url': f'{base}/{code}'}


async def find_url(code, request):
    try:
        url = await request.app.state.repository.find(code)
    except RedisError as error:
        raise HTTPException(status_code=503, detail='Хранилище недоступно') from error
    if url is None:
        raise HTTPException(status_code=404, detail='Ссылка не найдена')
    return url


@app.get('/links/{code}', response_model=LinkInfo)
async def get_link(code: str, request: Request):
    return {'code': code, 'url': await find_url(code, request)}


@app.get('/{code}')
async def redirect_link(code: str, request: Request):
    return RedirectResponse(await find_url(code, request), status_code=307)
