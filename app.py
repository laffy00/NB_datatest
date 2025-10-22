"""
날씨 웹 애플리케이션 (Streamlit)
OpenWeather API를 사용하여 실시간 날씨 정보를 제공합니다.
"""

import streamlit as st
import requests
from datetime import datetime

# Streamlit Cloud 배포를 위한 설정
# 로컬 실행 시 secrets.toml에서, 배포 시 Streamlit Cloud Secrets에서 가져옴
try:
    OPENWEATHER_API_KEY = st.secrets["OPENWEATHER_API_KEY"]
except:
    # 로컬 테스트용 (실제 배포 시에는 Streamlit Secrets 사용)
    OPENWEATHER_API_KEY = "2d8f9d155528ca36dfdf9a648bb18e57"

OPENWEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"
DEFAULT_CITY = "Seoul"
TEMPERATURE_UNIT = "metric"
LANGUAGE = "kr"


def get_weather_data(city_name):
    """
    OpenWeather API를 호출하여 현재 날씨 데이터를 가져옵니다.
    
    Args:
        city_name (str): 도시 이름
        
    Returns:
        dict: 날씨 데이터 또는 None (에러 시)
    """
    try:
        params = {
            'q': city_name,
            'appid': OPENWEATHER_API_KEY,
            'units': TEMPERATURE_UNIT,
            'lang': LANGUAGE
        }
        
        response = requests.get(OPENWEATHER_BASE_URL, params=params)
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"날씨 데이터를 가져오는데 실패했습니다: {str(e)}")
        return None


def display_current_weather(weather_data):
    """
    현재 날씨 정보를 화면에 표시합니다.
    
    Args:
        weather_data (dict): 날씨 데이터
    """
    if not weather_data:
        return
    
    # 기본 정보 추출
    city = weather_data['name']
    country = weather_data['sys']['country']
    temp = weather_data['main']['temp']
    feels_like = weather_data['main']['feels_like']
    humidity = weather_data['main']['humidity']
    pressure = weather_data['main']['pressure']
    wind_speed = weather_data['wind']['speed']
    description = weather_data['weather'][0]['description']
    icon = weather_data['weather'][0]['icon']
    
    # 제목
    st.header(f"🌍 {city}, {country}의 현재 날씨")
    
    # 날씨 아이콘과 설명
    col1, col2 = st.columns([1, 2])
    
    with col1:
        icon_url = f"http://openweathermap.org/img/wn/{icon}@2x.png"
        st.image(icon_url, width=100)
    
    with col2:
        st.metric(label="온도", value=f"{temp}°C")
        st.write(f"**날씨:** {description.capitalize()}")
    
    # 상세 정보
    st.subheader("📊 상세 정보")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(label="체감 온도", value=f"{feels_like}°C")
    
    with col2:
        st.metric(label="습도", value=f"{humidity}%")
    
    with col3:
        st.metric(label="풍속", value=f"{wind_speed} m/s")
    
    # 추가 정보
    st.write(f"**기압:** {pressure} hPa")
    
    # 업데이트 시간
    timestamp = datetime.fromtimestamp(weather_data['dt'])
    st.caption(f"마지막 업데이트: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")


def main():
    """
    메인 애플리케이션 함수
    """
    # 페이지 설정
    st.set_page_config(
        page_title="날씨 앱",
        page_icon="🌤️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 제목
    st.title("🌤️ 날씨 정보 대시보드")
    st.markdown("---")
    
    # 사이드바
    with st.sidebar:
        st.header("⚙️ 설정")
        
        # 도시 입력
        city_input = st.text_input(
            "도시 이름을 입력하세요",
            value=DEFAULT_CITY,
            help="영문 또는 한글로 도시 이름을 입력하세요 (예: Seoul, London, Tokyo)"
        )
        
        # 검색 버튼
        search_button = st.button("🔍 날씨 검색", use_container_width=True)
        
        st.markdown("---")
        
        # 정보
        st.subheader("ℹ️ 정보")
        st.info(
            "이 앱은 OpenWeather API를 사용하여 "
            "실시간 날씨 정보를 제공합니다."
        )
        
        # 사용 가능한 도시 예시
        with st.expander("📍 도시 예시"):
            st.write("""
            - Seoul (서울)
            - Busan (부산)
            - Incheon (인천)
            - London (런던)
            - Tokyo (도쿄)
            - New York (뉴욕)
            - Paris (파리)
            """)
    
    # 메인 컨텐츠
    if search_button or city_input:
        with st.spinner("날씨 정보를 가져오는 중..."):
            weather_data = get_weather_data(city_input)
            
            if weather_data:
                display_current_weather(weather_data)
            else:
                st.warning("날씨 정보를 찾을 수 없습니다. 도시 이름을 확인해주세요.")
    else:
        # 초기 화면
        st.info("👈 사이드바에서 도시 이름을 입력하고 검색 버튼을 눌러주세요.")
        
        # 환영 메시지
        st.markdown("""
        ### 환영합니다! 👋
        
        이 날씨 앱에서는 다음 기능을 제공합니다:
        
        - 🌡️ **실시간 온도 정보**
        - 💧 **습도 및 기압 정보**
        - 💨 **풍속 정보**
        - 📝 **날씨 상태 설명**
        
        시작하려면 왼쪽 사이드바에서 도시 이름을 입력해주세요!
        """)


if __name__ == "__main__":
    main()
