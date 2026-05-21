#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
北京天气查询程序
使用 Open-Meteo API 获取北京实时天气和未来7天预报
无需 API Key，完全免费
"""

import requests
import json
import sys
from datetime import datetime


class BeijingWeather:
    """北京天气查询类"""

    # 北京坐标
    LATITUDE = 39.9042
    LONGITUDE = 116.4074

    # Open-Meteo API 地址
    BASE_URL = "https://api.open-meteo.com/v1/forecast"

    # 天气代码映射
    WEATHER_CODES = {
        0: "☀️ 晴天",
        1: "🌤️ 大部晴",
        2: "⛅ 多云",
        3: "☁️ 阴天",
        45: "🌫️ 雾",
        48: "🌫️ 冻雾",
        51: "🌦️ 小毛毛雨",
        53: "🌦️ 中毛毛雨",
        55: "🌧️ 大毛毛雨",
        56: "🌧️ 冻毛毛雨(小)",
        57: "🌧️ 冻毛毛雨(大)",
        61: "🌧️ 小雨",
        63: "🌧️ 中雨",
        65: "🌧️ 大雨",
        66: "🌧️ 冻雨(小)",
        67: "🌧️ 冻雨(大)",
        71: "🌨️ 小雪",
        73: "🌨️ 中雪",
        75: "❄️ 大雪",
        77: "🌨️ 雪粒",
        80: "🌦️ 阵雨(小)",
        81: "🌦️ 阵雨(中)",
        82: "⛈️ 阵雨(大)",
        85: "🌨️ 阵雪(小)",
        86: "❄️ 阵雪(大)",
        95: "⛈️ 雷暴",
        96: "⛈️ 雷暴+冰雹(小)",
        99: "⛈️ 雷暴+冰雹(大)",
    }

    # 风向映射
    WIND_DIRECTIONS = [
        "北风", "东北风", "东北风", "东风", "东风", "东南风",
        "东南风", "南风", "南风", "西南风", "西南风", "西风",
        "西风", "西北风", "西北风", "北风"
    ]

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "BeijingWeather/1.0"
        })

    def _get_weather_description(self, code):
        """根据天气代码获取描述"""
        return self.WEATHER_CODES.get(code, f"未知({code})")

    def _get_wind_direction(self, degrees):
        """根据角度获取风向"""
        index = round(degrees / 22.5) % 16
        return self.WIND_DIRECTIONS[index]

    def fetch_weather(self):
        """获取北京天气数据"""
        params = {
            "latitude": self.LATITUDE,
            "longitude": self.LONGITUDE,
            "current": [
                "temperature_2m",
                "relative_humidity_2m",
                "apparent_temperature",
                "weather_code",
                "wind_speed_10m",
                "wind_direction_10m",
                "pressure_msl",
                "precipitation",
            ],
            "daily": [
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "wind_speed_10m_max",
                "sunrise",
                "sunset",
            ],
            "timezone": "Asia/Shanghai",
            "forecast_days": 7,
        }

        try:
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ 获取天气数据失败: {e}")
            sys.exit(1)

    def display_current(self, data):
        """显示当前天气"""
        current = data.get("current", {})
        if not current:
            print("❌ 无法获取当前天气数据")
            return

        temp = current.get("temperature_2m", "N/A")
        feels_like = current.get("apparent_temperature", "N/A")
        humidity = current.get("relative_humidity_2m", "N/A")
        weather_code = current.get("weather_code", 0)
        wind_speed = current.get("wind_speed_10m", "N/A")
        wind_dir = current.get("wind_direction_10m", 0)
        pressure = current.get("pressure_msl", "N/A")
        precipitation = current.get("precipitation", 0)

        print("=" * 50)
        print("🏙️  北京天气 — 当前实况")
        print("=" * 50)
        print(f"  🌡️  温度: {temp}°C")
        print(f"  🤗 体感: {feels_like}°C")
        print(f"  💧 湿度: {humidity}%")
        print(f"  {self._get_weather_description(weather_code)}")
        print(f"  🌬️  风力: {self._get_wind_direction(wind_dir)} {wind_speed} km/h")
        print(f"  📊 气压: {pressure} hPa")
        print(f"  🌧️  降水: {precipitation} mm")
        print("=" * 50)

    def display_forecast(self, data):
        """显示未来7天预报"""
        daily = data.get("daily", {})
        if not daily:
            print("❌ 无法获取预报数据")
            return

        dates = daily.get("time", [])
        weather_codes = daily.get("weather_code", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precip = daily.get("precipitation_sum", [])
        wind_max = daily.get("wind_speed_10m_max", [])
        sunrise = daily.get("sunrise", [])
        sunset = daily.get("sunset", [])

        print()
        print("📅 未来7天预报")
        print("-" * 50)

        for i in range(len(dates)):
            date_str = dates[i]
            weekday = self._get_weekday(date_str)
            weather = self._get_weather_description(weather_codes[i])
            hi = temp_max[i]
            lo = temp_min[i]
            rain = precip[i]
            wind = wind_max[i]

            today = datetime.now().strftime("%Y-%m-%d")
            tag = " ← 今天" if date_str == today else ""

            print(f"  {date_str} {weekday}{tag}")
            print(f"    {weather}  {lo}°C ~ {hi}°C")
            print(f"    🌧️降水 {rain}mm  🌬️最大风速 {wind}km/h")
            if i == 0 and sunrise and sunset:
                sr_time = sunrise[i].split('T')[1] if 'T' in sunrise[i] else sunrise[i]
                ss_time = sunset[i].split('T')[1] if 'T' in sunset[i] else sunset[i]
                print(f"    🌅日出 {sr_time}  🌇日落 {ss_time}")
            print()

    def _get_weekday(self, date_str):
        """获取星期几"""
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            return weekdays[dt.weekday()]
        except ValueError:
            return ""

    def run(self):
        """主运行方法"""
        print("\n🔍 正在获取北京天气数据...")
        data = self.fetch_weather()
        self.display_current(data)
        self.display_forecast(data)


def main():
    """主入口"""
    weather = BeijingWeather()
    weather.run()


if __name__ == "__main__":
    main()
