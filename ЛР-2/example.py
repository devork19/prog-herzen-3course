import os
from devork19_openweather import WeatherClient, WeatherError

try:
    client = WeatherClient(os.environ.get("OPENWEATHER_API_KEY"))
    weather = client.current("Saint Petersburg")
    print("Город:", weather["name"])
    print("Температура:", weather["main"]["temp"], "°C")
    print("Погода:", weather["weather"][0]["description"])
except (WeatherError, ValueError) as error:
    print("Ошибка:", error)
