import unittest
from unittest.mock import patch, Mock
import requests
from devork19_openweather import WeatherClient, WeatherError


class WeatherClientTests(unittest.TestCase):
    @patch("devork19_openweather.client.requests.get")
    def test_current(self, get):
        get.return_value.json.return_value = {"name": "London", "main": {"temp": 12}}
        result = WeatherClient("test-key").current("London")
        self.assertEqual(result["main"]["temp"], 12)
        self.assertEqual(get.call_args.kwargs["params"]["q"], "London")
        get.return_value.raise_for_status.assert_called_once()

    @patch("devork19_openweather.client.requests.get", side_effect=requests.Timeout())
    def test_timeout(self, get):
        with self.assertRaises(WeatherError):
            WeatherClient("test-key").current("London")

    def test_no_key(self):
        with self.assertRaises(ValueError):
            WeatherClient("")


if __name__ == "__main__":
    unittest.main()
