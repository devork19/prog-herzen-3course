# Лабораторная работа 4. Сокращение ссылок

Цель работы - разработать сервис коротких ссылок с использованием FastAPI и Redis. По инструкции используется один экземпляр Redis; распределение данных между несколькими узлами в этой работе не реализуется.

## Устройство

- `url_shortener/app.py` - HTTP-маршруты и проверка адресов через Pydantic.
- `url_shortener/redis_client.py` - асинхронное чтение и атомарная запись `SET NX`.
- `url_shortener/repository.py` - создание кода SHA-256 и разрешение коллизий.
- `tests/test_links.py` - проверки API с отдельной тестовой базой Redis.
- `pyproject.toml`, `uv.lock`, `Dockerfile`, `compose.yaml` - зависимости и запуск.

Клиент Redis создаётся при старте приложения через `lifespan` и закрывается при остановке. Параметр `REDIS_URL` по умолчанию равен `redis://localhost:6379/0`, `BASE_URL` - `http://localhost:8080`.

## Подготовка

Требуются Python 3.11, uv и Docker Desktop с Compose. Команды ниже выполняются в PowerShell из папки работы. Установить зависимости:

```powershell
uv sync --locked
```

Если `uv` установлен через `py -m pip install uv`, но команда `uv` недоступна, используйте `py -m uv` вместо `uv`.

## Запуск

```powershell
docker compose up --build
```

После запуска открыть `http://localhost:8080/docs`. Второй терминал можно использовать для запросов:

```powershell
$result = Invoke-RestMethod -Method Post -Uri http://localhost:8080/links -ContentType 'application/json' -Body '{"url":"https://example.org/"}'
$result
Invoke-RestMethod "http://localhost:8080/links/$($result.code)"
curl.exe -i "http://localhost:8080/$($result.code)"
docker compose exec redis redis-cli GET "link:$($result.code)"
```

POST возвращает `201` и поля `code`, `short_url`; поиск - `200` и исходный URL; переход - `307` с адресом в `Location`. Неверный URL даёт `422`, неизвестный код - `404`. Повторная отправка одного адреса возвращает тот же код.

Данные Redis сохраняются в Docker volume. Проверить работу после перезапуска приложения:

```powershell
docker compose restart app
# Подождите несколько секунд, пока приложение снова запустится.
Invoke-RestMethod "http://localhost:8080/links/$($result.code)"
docker compose down
```

## Проверка коллизии

При работающем Compose заранее занять код для тестового адреса:

```powershell
$code = uv run python -c "import hashlib; print(hashlib.sha256(b'https://example.org/').hexdigest()[:6])"
docker compose exec redis redis-cli SET "link:$code" 'https://other.example/'
Invoke-RestMethod -Method Post -Uri http://localhost:8080/links -ContentType 'application/json' -Body '{"url":"https://example.org/"}'
docker compose exec redis redis-cli GET "link:$code"
```

Новый код должен иметь суффикс `-1`, а по исходному ключу останется `https://other.example/`. Для повторного запуска сценария удалите созданные тестовые ключи вручную через `redis-cli DEL`, указав только нужные ключи.

## Тесты

Тесты очищают базу 15 и поэтому требуют **отдельный тестовый Redis** на порту 6380. Команды выполняются из папки работы:

```powershell
docker run --rm -d --name shortener-test-redis -p 127.0.0.1:6380:6379 redis:7-alpine
docker exec shortener-test-redis redis-cli PING
uv run --locked pytest -q
docker stop shortener-test-redis
```

Проверяются создание и поиск, перенаправление, неверные данные, неизвестный код, повторная отправка и коллизия. Два варианта неверных данных дают семь отдельных тестов.

## Результаты

Зависимости установлены через `uv`, использован Python 3.11.18. Сервис собран и запущен через Docker Compose, Redis прошёл проверку готовности. Все семь тестов прошли с отдельным контейнером Redis: `7 passed`. При проверке `https://example.org/` получил код `8198d1`; Redis вернул исходный адрес, и после перезапуска приложения поиск по тому же коду снова вернул его. Тесты также проверили перенаправление, неверный ввод, неизвестный код, повторную отправку и коллизию.

## Вывод

Разработан сервис, который хранит соответствие кода и URL и перенаправляет по короткому адресу. Атомарная запись Redis с `NX` не позволяет перезаписать существующую ссылку при коллизии.
