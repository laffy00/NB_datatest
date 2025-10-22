"""
날씨 앱 설정 파일
OpenWeather API 키와 기타 설정을 관리합니다.
"""

# OpenWeather API 설정
OPENWEATHER_API_KEY = "2d8f9d155528ca36dfdf9a648bb18e57"
OPENWEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"

# 기본 설정
DEFAULT_CITY = "Seoul"
TEMPERATURE_UNIT = "metric"  # metric (섭씨), imperial (화씨), standard (켈빈)
LANGUAGE = "kr"  # 한국어로 날씨 설명 받기
