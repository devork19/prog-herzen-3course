# Лабораторная работа 2. Пакет для OpenWeather

Пакет `devork19-openweather` получает текущую погоду по названию города через OpenWeather API. Исходный проект для рефакторинга не был предоставлен, поэтому клиент создан заново.

## Установка для разработки

```powershell
py -m pip install -e .
```

Для настоящих запросов нужен личный ключ OpenWeather. В PowerShell задайте его только для текущего окна:

```powershell
$env:OPENWEATHER_API_KEY = 'ваш-ключ'
py example.py
```

Ключ нельзя публиковать в репозитории. Параметр `units="metric"` задаёт температуру в градусах Цельсия.

```python
import os
from devork19_openweather import WeatherClient

client = WeatherClient(os.environ["OPENWEATHER_API_KEY"])
data = client.current("Saint Petersburg")
print(data["main"]["temp"])
```

При ошибке запроса возникает `WeatherError`, при отсутствии ключа или названия города - `ValueError`.

## Проверка и сборка

```powershell
py -m unittest discover -s tests
py -m pip install build twine
py -m build
py -m twine check dist/*
```

Публикация выполняется командой `py -m twine upload --repository testpypi dist/*` после настройки аккаунта TestPyPI и API-токена. Имя пакета и адрес страницы нужно проверить после публикации. Ссылка на исходный код указана в `pyproject.toml`; папка ЛР-2 появится в репозитории после загрузки работы.

Пакет опубликован в TestPyPI: [devork19-openweather 0.1.0](https://test.pypi.org/project/devork19-openweather/0.1.0/).
