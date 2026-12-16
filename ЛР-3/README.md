# Лабораторная работа 3. Protobuf и gRPC

Цель работы - изучить сериализацию Protocol Buffers и взаимодействие сервисов по gRPC, а затем запустить сервис рекомендаций книг и веб-приложение локально.

## Состав проекта

- `Protobuf_gRPC_практика.ipynb` - исходный учебный ноутбук.
- `protos/` - схемы сообщений и сервисов, включая версии схемы пользователя.
- `greeter_server.py`, `greeter_client.py` - сервер и клиент приветствия.
- `stats_server.py` - примеры трёх видов потоковых вызовов.
- `library_server.py` - сервис книг с ошибками, метаданными, дедлайнами и reflection.
- `microservices/` - сервис рекомендаций, Marketplace, Dockerfile и Compose.
- `generate.py` - генерация Python-модулей из всех `.proto`.
- `run_practice.py` - запуск примеров Protobuf, Stats и LibraryService из ноутбука.
- `check_services.py` - локальная проверка Greeter и двух микросервисов.

Файлы сервисов и схемы перенесены из учебного ноутбука; добавлены команды запуска и проверки для Windows. В ноутбуке разные версии Greeter создаются последовательно; здесь сохранена последняя версия с методом `SayMyName`.

## Подготовка в Windows

Открыть PowerShell в папке работы:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python generate.py
```

Для запуска не обязательно активировать окружение: можно вместо `python` указывать `.\.venv\Scripts\python.exe`. Python 3.10+; локальная проверка выполнена на Python 3.12.

## Примеры Protobuf и gRPC

```powershell
python run_practice.py
```

Скрипт последовательно показывает сериализацию книги, сравнение с JSON, типы полей, кодирование чисел и совместимость схем. Затем запускает Stats и LibraryService и выполняет вызовы с потоками, метаданными, ошибками, дедлайном и асинхронным клиентом. Вывод выполненной проверки сохранён в `practice_output.txt`.

Для отдельного запуска Greeter нужны два терминала:

```powershell
python greeter_server.py
```

Во втором терминале:

```powershell
python greeter_client.py
```

Сервер останавливается через Ctrl+C. Перед запуском Recommendations его нужно остановить: оба сервиса используют порт 50051.

## Recommendations и Marketplace

В первом терминале:

```powershell
cd microservices/recommendations
..\..\.venv\Scripts\python.exe recommendations.py
```

Во втором терминале из корня проекта:

```powershell
cd microservices/marketplace
..\..\.venv\Scripts\python.exe -m uvicorn marketplace:app --port 8000
```

Открыть `http://127.0.0.1:8000/docs` или отправить запрос:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/v1/recommendations?user_id=1&category=science_fiction&max_results=2'
```

Marketplace получает список книг от Recommendations через gRPC. При недоступном Recommendations возвращается HTTP 503; неверный `max_results` даёт 422.

## Проверки

```powershell
python generate.py
python run_practice.py
python check_services.py
cd microservices/recommendations
..\..\.venv\Scripts\python.exe -m pytest -q
```

При проверке Greeter вернул приветствия и ответ `SayMyName`; потоковый сервис вернул сумму и средние значения. LibraryService вернул `NOT_FOUND`, `INVALID_ARGUMENT`, `UNAUTHENTICATED` и `DEADLINE_EXCEEDED` для соответствующих сценариев. Тесты Recommendations: **5 passed**. Интеграционная проверка: список из двух книг - HTTP 200, неверные параметры - 422, остановленный сервис рекомендаций - 503. Ответы и названия книг могут отличаться, так как выбор случайный.

## Docker Compose

В папке `microservices` предусмотрен запуск `docker compose up --build`; контейнеры можно остановить командой `docker compose down`. Docker Desktop на компьютере при подготовке работы отсутствовал, поэтому запуск контейнеров не проверялся. Локальный запуск проверен.

## Вывод

Сообщения Protobuf сериализуются в бинарный формат, а gRPC использует сгенерированный контракт для вызова методов между процессами. Проверено взаимодействие двух сервисов: HTTP-запрос к Marketplace преобразуется в gRPC-запрос за рекомендациями.
