"""Получение текущей погоды через OpenWeather API."""

import requests


class WeatherError(Exception):
    """Ошибка запроса погоды или ответа сервиса."""


class WeatherClient:
    def __init__(self, api_key, timeout=10):
        if not api_key:
            raise ValueError("Укажите API-ключ OpenWeather")
        self.api_key = api_key
        self.timeout = timeout

    def current(self, city, units="metric", lang="ru"):
        """Вернуть ответ API с текущей погодой для города."""
        if not city or not city.strip():
            raise ValueError("Укажите название города")
        try:
            response = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={"q": city, "appid": self.api_key, "units": units, "lang": lang},
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            # Не выводим URL исключения: в его параметрах находится ключ.
            status = error.response.status_code if error.response is not None else None
            message = f"Ошибка OpenWeather (HTTP {status})" if status else "Не удалось связаться с OpenWeather"
            raise WeatherError(message) from error
        except ValueError as error:
            raise WeatherError("Некорректный ответ OpenWeather") from error
