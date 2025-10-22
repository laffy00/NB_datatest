"""
날씨 웹 애플리케이션 (Streamlit)
OpenWeather API를 사용하여 실시간 날씨 정보를 제공합니다.
"""

import streamlit as st
import requests
from datetime import datetime, timedelta
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Streamlit Cloud 배포를 위한 설정
# 로컬 실행 시 secrets.toml에서, 배포 시 Streamlit Cloud Secrets에서 가져옴
try:
    OPENWEATHER_API_KEY = st.secrets["OPENWEATHER_API_KEY"]
except:
    # 로컬 테스트용 (실제 배포 시에는 Streamlit Secrets 사용)
    OPENWEATHER_API_KEY = "2d8f9d155528ca36dfdf9a648bb18e57"

OPENWEATHER_BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"
OPENWEATHER_ONECALL_URL = "http://api.openweathermap.org/data/2.5/onecall"
OPENWEATHER_GEO_URL = "http://api.openweathermap.org/geo/1.0/reverse"
DEFAULT_CITY = "Seoul"
TEMPERATURE_UNIT = "metric"
LANGUAGE = "kr"


# 세션 상태 초기화
if 'favorites' not in st.session_state:
    st.session_state.favorites = []
if 'search_history' not in st.session_state:
    st.session_state.search_history = []
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False


# 한국어 -> 영문 도시명 매핑
CITY_NAME_KR_TO_EN = {
    # 한국
    '서울': 'Seoul',
    '부산': 'Busan',
    '인천': 'Incheon',
    '대구': 'Daegu',
    '대전': 'Daejeon',
    '광주': 'Gwangju',
    '울산': 'Ulsan',
    '수원': 'Suwon',
    '제주': 'Jeju',
    '평택': 'Pyeongtaek',
    '안양': 'Anyang',
    '성남': 'Seongnam',
    '창원': 'Changwon',
    '고양': 'Goyang',
    '용인': 'Yongin',
    '청주': 'Cheongju',
    '전주': 'Jeonju',
    '천안': 'Cheonan',
    '포항': 'Pohang',
    '강릉': 'Gangneung',
    '속초': 'Sokcho',
    
    # 일본
    '도쿄': 'Tokyo',
    '오사카': 'Osaka',
    '교토': 'Kyoto',
    '후쿠오카': 'Fukuoka',
    '삿포로': 'Sapporo',
    '나고야': 'Nagoya',
    '요코하마': 'Yokohama',
    
    # 중국
    '베이징': 'Beijing',
    '상하이': 'Shanghai',
    '광저우': 'Guangzhou',
    '홍콩': 'Hong Kong',
    '선전': 'Shenzhen',
    '청두': 'Chengdu',
    
    # 미국
    '뉴욕': 'New York',
    '로스앤젤레스': 'Los Angeles',
    '시카고': 'Chicago',
    '샌프란시스코': 'San Francisco',
    '시애틀': 'Seattle',
    '라스베가스': 'Las Vegas',
    '마이애미': 'Miami',
    '보스턴': 'Boston',
    '워싱턴': 'Washington',
    
    # 유럽
    '런던': 'London',
    '파리': 'Paris',
    '베를린': 'Berlin',
    '로마': 'Rome',
    '마드리드': 'Madrid',
    '바르셀로나': 'Barcelona',
    '암스테르담': 'Amsterdam',
    '프라하': 'Prague',
    '빈': 'Vienna',
    '취리히': 'Zurich',
    '뮌헨': 'Munich',
    '밀라노': 'Milan',
    '아테네': 'Athens',
    '리스본': 'Lisbon',
    '부다페스트': 'Budapest',
    '스톡홀름': 'Stockholm',
    '코펜하겐': 'Copenhagen',
    
    # 동남아시아
    '방콕': 'Bangkok',
    '싱가포르': 'Singapore',
    '쿠알라룸푸르': 'Kuala Lumpur',
    '자카르타': 'Jakarta',
    '마닐라': 'Manila',
    '하노이': 'Hanoi',
    '호치민': 'Ho Chi Minh City',
    
    # 오세아니아
    '시드니': 'Sydney',
    '멜버른': 'Melbourne',
    '오클랜드': 'Auckland',
    
    # 중동
    '두바이': 'Dubai',
    '아부다비': 'Abu Dhabi',
    '이스탄불': 'Istanbul',
    
    # 기타
    '모스크바': 'Moscow',
    '상트페테르부르크': 'Saint Petersburg',
    '토론토': 'Toronto',
    '밴쿠버': 'Vancouver',
    '멕시코시티': 'Mexico City',
}

# 한국 소도시 좌표 매핑 (OpenWeather API에 없는 도시들)
KOREA_SMALL_CITIES_COORDS = {
    '가평': {'lat': 37.8314, 'lon': 127.5094, 'name_en': 'Gapyeong'},
    '양평': {'lat': 37.4914, 'lon': 127.4947, 'name_en': 'Yangpyeong'},
    '여주': {'lat': 37.2976, 'lon': 127.6378, 'name_en': 'Yeoju'},
    '이천': {'lat': 37.2724, 'lon': 127.4352, 'name_en': 'Icheon'},
    '파주': {'lat': 37.7599, 'lon': 126.7802, 'name_en': 'Paju'},
    '김포': {'lat': 37.6154, 'lon': 126.7159, 'name_en': 'Gimpo'},
    '광명': {'lat': 37.4786, 'lon': 126.8644, 'name_en': 'Gwangmyeong'},
    '하남': {'lat': 37.5394, 'lon': 127.2148, 'name_en': 'Hanam'},
    '오산': {'lat': 37.1498, 'lon': 127.0773, 'name_en': 'Osan'},
    '안성': {'lat': 37.0079, 'lon': 127.2797, 'name_en': 'Anseong'},
    '의정부': {'lat': 37.7382, 'lon': 127.0337, 'name_en': 'Uijeongbu'},
    '남양주': {'lat': 37.6361, 'lon': 127.2168, 'name_en': 'Namyangju'},
    '시흥': {'lat': 37.3804, 'lon': 126.8028, 'name_en': 'Siheung'},
    '군포': {'lat': 37.3614, 'lon': 126.9352, 'name_en': 'Gunpo'},
    '의왕': {'lat': 37.3449, 'lon': 126.9683, 'name_en': 'Uiwang'},
    '구리': {'lat': 37.5943, 'lon': 127.1296, 'name_en': 'Guri'},
    '과천': {'lat': 37.4289, 'lon': 126.9875, 'name_en': 'Gwacheon'},
    '동두천': {'lat': 37.9034, 'lon': 127.0604, 'name_en': 'Dongducheon'},
    '양주': {'lat': 37.7853, 'lon': 127.0458, 'name_en': 'Yangju'},
    '춘천': {'lat': 37.8813, 'lon': 127.7300, 'name_en': 'Chuncheon'},
    '원주': {'lat': 37.3422, 'lon': 127.9202, 'name_en': 'Wonju'},
    '강릉': {'lat': 37.7519, 'lon': 128.8761, 'name_en': 'Gangneung'},
    '속초': {'lat': 38.2070, 'lon': 128.5918, 'name_en': 'Sokcho'},
    '삼척': {'lat': 37.4500, 'lon': 129.1656, 'name_en': 'Samcheok'},
    '태백': {'lat': 37.1640, 'lon': 128.9856, 'name_en': 'Taebaek'},
}

# 영문 -> 한글 도시명 매핑 (역방향)
CITY_NAME_EN_TO_KR = {v: k for k, v in CITY_NAME_KR_TO_EN.items()}

# 소도시 영문 -> 한글 매핑 추가
for kr_name, city_data in KOREA_SMALL_CITIES_COORDS.items():
    CITY_NAME_EN_TO_KR[city_data['name_en']] = kr_name


def convert_city_name(city_name):
    """
    한국어 도시명을 영문으로 변환합니다.
    
    Args:
        city_name (str): 도시 이름 (한글 또는 영문)
        
    Returns:
        str: 영문 도시 이름
    """
    # 앞뒤 공백 제거
    city_name = city_name.strip()
    
    # 한국어 도시명이면 영문으로 변환
    if city_name in CITY_NAME_KR_TO_EN:
        return CITY_NAME_KR_TO_EN[city_name]
    
    # 이미 영문이거나 매핑에 없으면 그대로 반환
    return city_name


def get_display_city_name(city_name_en, original_input=None):
    """
    영문 도시명을 표시용으로 변환 (한글로 검색했으면 한글로 표시)
    
    Args:
        city_name_en (str): 영문 도시 이름
        original_input (str): 원래 입력한 도시명
        
    Returns:
        str: 표시할 도시 이름
    """
    # 원래 입력이 한글이었으면 한글로 표시
    if original_input and original_input in CITY_NAME_KR_TO_EN:
        return original_input
    
    # 영문 도시명에 대응하는 한글명이 있으면 한글로 표시
    if city_name_en in CITY_NAME_EN_TO_KR:
        return CITY_NAME_EN_TO_KR[city_name_en]
    
    # 없으면 영문 그대로
    return city_name_en


def get_weather_data(city_name):
    """
    OpenWeather API를 호출하여 현재 날씨 데이터를 가져옵니다.
    
    Args:
        city_name (str): 도시 이름 (한글 또는 영문)
        
    Returns:
        dict: 날씨 데이터 또는 None (에러 시)
    """
    try:
        # 한국 소도시인 경우 좌표로 검색
        if city_name in KOREA_SMALL_CITIES_COORDS:
            coords = KOREA_SMALL_CITIES_COORDS[city_name]
            return get_weather_by_coords(coords['lat'], coords['lon'], city_name_kr=city_name)
        
        # 한글 도시명을 영문으로 변환
        city_name_en = convert_city_name(city_name)
        
        params = {
            'q': city_name_en,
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


def get_forecast_data(city_name):
    """
    5일 예보 데이터를 가져옵니다 (3시간 간격).
    
    Args:
        city_name (str): 도시 이름 (한글 또는 영문)
        
    Returns:
        dict: 예보 데이터 또는 None (에러 시)
    """
    try:
        # 한국 소도시인 경우 좌표로 검색
        if city_name in KOREA_SMALL_CITIES_COORDS:
            coords = KOREA_SMALL_CITIES_COORDS[city_name]
            params = {
                'lat': coords['lat'],
                'lon': coords['lon'],
                'appid': OPENWEATHER_API_KEY,
                'units': TEMPERATURE_UNIT,
                'lang': LANGUAGE
            }
        else:
            # 한글 도시명을 영문으로 변환
            city_name_en = convert_city_name(city_name)
            params = {
                'q': city_name_en,
                'appid': OPENWEATHER_API_KEY,
                'units': TEMPERATURE_UNIT,
                'lang': LANGUAGE
            }
        
        response = requests.get(OPENWEATHER_FORECAST_URL, params=params)
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.RequestException as e:
        st.error(f"예보 데이터를 가져오는데 실패했습니다: {str(e)}")
        return None


def get_weather_by_coords(lat, lon, city_name_kr=None):
    """
    위도/경도로 날씨 데이터를 가져옵니다.
    
    Args:
        lat (float): 위도
        lon (float): 경도
        city_name_kr (str): 한글 도시명 (옵션)
        
    Returns:
        dict: 날씨 데이터 또는 None (에러 시)
    """
    try:
        params = {
            'lat': lat,
            'lon': lon,
            'appid': OPENWEATHER_API_KEY,
            'units': TEMPERATURE_UNIT,
            'lang': LANGUAGE
        }
        
        response = requests.get(OPENWEATHER_BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        # 한국 소도시인 경우 한글 이름으로 대체
        if city_name_kr:
            data['name'] = city_name_kr
        
        return data
    
    except requests.exceptions.RequestException as e:
        st.error(f"위치 기반 날씨 데이터를 가져오는데 실패했습니다: {str(e)}")
        return None


def add_to_favorites(city_name, weather_data):
    """
    즐겨찾기에 도시 추가
    """
    favorite = {
        'city': city_name,
        'country': weather_data['sys']['country'],
        'temp': weather_data['main']['temp'],
        'description': weather_data['weather'][0]['description'],
        'saved_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # 중복 체크
    if not any(f['city'] == city_name for f in st.session_state.favorites):
        st.session_state.favorites.append(favorite)
        st.success(f"✅ {city_name}이(가) 즐겨찾기에 추가되었습니다!")
    else:
        st.warning(f"⚠️ {city_name}은(는) 이미 즐겨찾기에 있습니다.")


def remove_from_favorites(city_name):
    """
    즐겨찾기에서 도시 제거
    """
    st.session_state.favorites = [f for f in st.session_state.favorites if f['city'] != city_name]
    st.success(f"🗑️ {city_name}이(가) 즐겨찾기에서 제거되었습니다!")


def display_current_weather(weather_data, original_city_input=None):
    """
    현재 날씨 정보를 화면에 표시합니다.
    
    Args:
        weather_data (dict): 날씨 데이터
        original_city_input (str): 원래 입력한 도시명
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
    
    # 표시용 도시명 (한글 입력 시 한글로 표시)
    display_city = get_display_city_name(city, original_city_input)
    
    # 상단: 도시 이름과 즐겨찾기
    st.markdown("---")
    col_title, col_fav = st.columns([4, 1])
    with col_title:
        st.title(f"🌍 {display_city}, {country}")
        if display_city != city:
            st.caption(f"({city})")
    with col_fav:
        if st.button("⭐ 즐겨찾기", key=f"fav_{city}", use_container_width=True):
            add_to_favorites(display_city, weather_data)
    
    # 메인 날씨 정보 카드
    st.markdown("### 현재 날씨")
    
    col1, col2, col3 = st.columns([1, 2, 2])
    
    with col1:
        icon_url = f"http://openweathermap.org/img/wn/{icon}@4x.png"
        st.image(icon_url, width=150)
    
    with col2:
        st.markdown(f"## {temp}°C")
        st.markdown(f"**체감온도:** {feels_like}°C")
        st.markdown(f"**날씨:** {description.capitalize()}")
    
    with col3:
        st.metric("습도", f"{humidity}%", help="현재 대기 습도")
        st.metric("풍속", f"{wind_speed} m/s", help="바람의 속도")
        st.metric("기압", f"{pressure} hPa", help="대기압")
    
    # 업데이트 시간
    st.markdown("---")
    timestamp = datetime.fromtimestamp(weather_data['dt'])
    st.caption(f"📅 마지막 업데이트: {timestamp.strftime('%Y년 %m월 %d일 %H:%M:%S')}")


def display_hourly_forecast(forecast_data):
    """
    시간별 날씨 예보 표시 (24시간)
    """
    if not forecast_data:
        return
    
    st.markdown("---")
    st.markdown("### ⏰ 시간별 날씨 예보")
    st.caption("24시간 동안의 온도 변화를 확인하세요")
    
    # 처음 8개 데이터 포인트 (24시간, 3시간 간격)
    hourly_data = forecast_data['list'][:8]
    
    # 데이터 준비
    times = []
    temps = []
    feels_like = []
    descriptions = []
    icons = []
    
    for item in hourly_data:
        times.append(datetime.fromtimestamp(item['dt']).strftime('%H:%M'))
        temps.append(item['main']['temp'])
        feels_like.append(item['main']['feels_like'])
        descriptions.append(item['weather'][0]['description'])
        icons.append(item['weather'][0]['icon'])
    
    # 그래프 생성
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=times,
        y=temps,
        mode='lines+markers+text',
        name='온도',
        line=dict(color='#FF6B6B', width=4),
        marker=dict(size=10, symbol='circle'),
        text=[f"{t}°C" for t in temps],
        textposition="top center",
        textfont=dict(size=12, color='#FF6B6B')
    ))
    
    fig.add_trace(go.Scatter(
        x=times,
        y=feels_like,
        mode='lines+markers',
        name='체감온도',
        line=dict(color='#4ECDC4', width=3, dash='dot'),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title={
            'text': '시간별 온도 변화',
            'font': {'size': 20, 'color': '#262730'}
        },
        xaxis_title='시간',
        yaxis_title='온도 (°C)',
        hovermode='x unified',
        height=450,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=14)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # 시간별 상세 정보 - 카드 형식
    st.markdown("#### 📋 상세 정보")
    cols = st.columns(8)
    for i, (col, item) in enumerate(zip(cols, hourly_data)):
        with col:
            with st.container():
                st.markdown(f"**{times[i]}**")
                icon_url = f"http://openweathermap.org/img/wn/{icons[i]}.png"
                st.image(icon_url, width=50)
                st.markdown(f"🌡️ {temps[i]}°C")
                st.caption(descriptions[i][:6])


def display_daily_forecast(forecast_data):
    """
    일간 날씨 예보 표시 (5일)
    """
    if not forecast_data:
        return
    
    st.markdown("---")
    st.markdown("### 📅 5일 날씨 예보")
    st.caption("향후 5일간의 날씨 예보를 확인하세요")
    
    # 일별로 데이터 그룹화
    daily_data = {}
    for item in forecast_data['list']:
        date = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
        if date not in daily_data:
            daily_data[date] = []
        daily_data[date].append(item)
    
    # 각 날짜별 평균/최고/최저 계산
    daily_summary = []
    for date, items in list(daily_data.items())[:5]:
        temps = [item['main']['temp'] for item in items]
        daily_summary.append({
            'date': date,
            'day': datetime.strptime(date, '%Y-%m-%d').strftime('%m/%d'),
            'weekday': datetime.strptime(date, '%Y-%m-%d').strftime('%A'),
            'temp_max': max(temps),
            'temp_min': min(temps),
            'temp_avg': sum(temps) / len(temps),
            'description': items[0]['weather'][0]['description'],
            'icon': items[0]['weather'][0]['icon'],
            'humidity': sum([item['main']['humidity'] for item in items]) / len(items),
            'wind_speed': sum([item['wind']['speed'] for item in items]) / len(items)
        })
    
    # 요일 한글 변환
    weekday_kr = {
        'Monday': '월요일', 'Tuesday': '화요일', 'Wednesday': '수요일',
        'Thursday': '목요일', 'Friday': '금요일', 'Saturday': '토요일', 'Sunday': '일요일'
    }
    
    # 카드 형식으로 표시
    st.markdown("#### 📋 일별 요약")
    cols = st.columns(5)
    for i, (col, day) in enumerate(zip(cols, daily_summary)):
        with col:
            # 카드 스타일
            st.markdown(f"""
            <div style="background-color: #f0f2f6; padding: 15px; border-radius: 10px; text-align: center;">
                <h4>{day['day']}</h4>
                <p style="color: #666;">{weekday_kr.get(day['weekday'], day['weekday'])}</p>
            </div>
            """, unsafe_allow_html=True)
            
            icon_url = f"http://openweathermap.org/img/wn/{day['icon']}@2x.png"
            st.image(icon_url, width=80)
            
            col_max, col_min = st.columns(2)
            with col_max:
                st.metric("최고", f"{day['temp_max']:.0f}°", delta=None)
            with col_min:
                st.metric("최저", f"{day['temp_min']:.0f}°", delta=None)
            
            st.caption(f"💧 {day['humidity']:.0f}%")
            st.caption(day['description'])
    
    # 온도 추세 그래프
    st.markdown("---")
    st.markdown("#### 📈 온도 추세")
    
    fig = go.Figure()
    
    days = [d['day'] for d in daily_summary]
    temp_max = [d['temp_max'] for d in daily_summary]
    temp_min = [d['temp_min'] for d in daily_summary]
    temp_avg = [d['temp_avg'] for d in daily_summary]
    
    # 최고 온도
    fig.add_trace(go.Scatter(
        x=days, y=temp_max,
        name='최고 온도',
        line=dict(color='#FF6B6B', width=4),
        mode='lines+markers+text',
        marker=dict(size=10),
        text=[f"{t:.0f}°" for t in temp_max],
        textposition="top center",
        fill='tonexty',
        fillcolor='rgba(255, 107, 107, 0.1)'
    ))
    
    # 평균 온도
    fig.add_trace(go.Scatter(
        x=days, y=temp_avg,
        name='평균 온도',
        line=dict(color='#FFD93D', width=3, dash='dot'),
        mode='lines+markers',
        marker=dict(size=8)
    ))
    
    # 최저 온도
    fig.add_trace(go.Scatter(
        x=days, y=temp_min,
        name='최저 온도',
        line=dict(color='#4ECDC4', width=4),
        mode='lines+markers+text',
        marker=dict(size=10),
        text=[f"{t:.0f}°" for t in temp_min],
        textposition="bottom center",
        fill='tonexty',
        fillcolor='rgba(78, 205, 196, 0.1)'
    ))
    
    fig.update_layout(
        title={
            'text': '일별 온도 변화',
            'font': {'size': 20, 'color': '#262730'}
        },
        xaxis_title='날짜',
        yaxis_title='온도 (°C)',
        hovermode='x unified',
        height=450,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=14)
    )
    
    st.plotly_chart(fig, use_container_width=True)


def display_multi_city_comparison(cities):
    """
    여러 도시 날씨 비교
    """
    st.markdown("---")
    st.markdown("### 🌏 지역별 날씨 비교")
    st.caption("여러 도시의 현재 날씨를 한눈에 비교하세요")
    
    weather_data_list = []
    for city in cities:
        # 한글 도시명을 영문으로 변환
        city_en = convert_city_name(city)
        data = get_weather_data(city_en)
        if data:
            weather_data_list.append({
                'city': data['name'],
                'country': data['sys']['country'],
                'temp': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
                'description': data['weather'][0]['description'],
                'icon': data['weather'][0]['icon']
            })
    
    if not weather_data_list:
        st.warning("⚠️ 비교할 도시 데이터를 가져올 수 없습니다.")
        return
    
    # 카드 형식으로 표시
    st.markdown("#### 📋 도시별 현재 날씨")
    cols = st.columns(min(len(weather_data_list), 5))
    for i, (col, city_data) in enumerate(zip(cols, weather_data_list)):
        with col:
            # 카드 스타일
            st.markdown(f"""
            <div style="background-color: #f0f2f6; padding: 10px; border-radius: 10px; text-align: center;">
                <h4>{city_data['city']}</h4>
                <p style="color: #666; font-size: 12px;">{city_data['country']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            icon_url = f"http://openweathermap.org/img/wn/{city_data['icon']}@2x.png"
            st.image(icon_url, width=80)
            
            st.markdown(f"### {city_data['temp']:.1f}°C")
            st.caption(f"체감 {city_data['feels_like']:.1f}°C")
            st.caption(f"💧 {city_data['humidity']}%")
            st.caption(f"💨 {city_data['wind_speed']} m/s")
            st.caption(city_data['description'])
    
    # 비교 그래프
    st.markdown("---")
    st.markdown("#### 📊 비교 차트")
    
    fig = go.Figure()
    
    cities_names = [d['city'] for d in weather_data_list]
    
    # 온도 바 차트
    fig.add_trace(go.Bar(
        x=cities_names,
        y=[d['temp'] for d in weather_data_list],
        name='온도 (°C)',
        marker_color='#FF6B6B',
        text=[f"{d['temp']:.1f}°C" for d in weather_data_list],
        textposition='outside',
        yaxis='y'
    ))
    
    # 습도 라인 차트
    fig.add_trace(go.Scatter(
        x=cities_names,
        y=[d['humidity'] for d in weather_data_list],
        name='습도 (%)',
        marker_color='#4ECDC4',
        mode='lines+markers+text',
        text=[f"{d['humidity']}%" for d in weather_data_list],
        textposition='top center',
        yaxis='y2',
        line=dict(width=3)
    ))
    
    fig.update_layout(
        title={
            'text': '도시별 온도 & 습도 비교',
            'font': {'size': 20, 'color': '#262730'}
        },
        yaxis=dict(title='온도 (°C)', titlefont=dict(color='#FF6B6B'), tickfont=dict(color='#FF6B6B')),
        yaxis2=dict(
            title='습도 (%)',
            titlefont=dict(color='#4ECDC4'),
            tickfont=dict(color='#4ECDC4'),
            overlaying='y',
            side='right'
        ),
        barmode='group',
        height=450,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=14),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)


def display_favorites():
    """
    즐겨찾기 표시 및 관리
    """
    st.markdown("---")
    st.markdown("### ⭐ 즐겨찾기 관리")
    st.caption("자주 보는 도시를 저장하고 빠르게 접근하세요")
    
    if not st.session_state.favorites:
        st.info("💡 즐겨찾기에 저장된 도시가 없습니다.\n\n'현재 날씨' 탭에서 도시를 검색하고 '⭐ 즐겨찾기' 버튼을 눌러 저장하세요!")
        return
    
    # 즐겨찾기 카드로 표시
    for idx, fav in enumerate(st.session_state.favorites):
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 2, 1])
            
            with col1:
                st.markdown(f"### {fav['city']}, {fav['country']}")
            
            with col2:
                st.metric("온도", f"{fav['temp']}°C")
            
            with col3:
                st.markdown(f"**{fav['description']}**")
            
            with col4:
                st.caption(f"📅 {fav['saved_at']}")
            
            with col5:
                if st.button("🗑️ 삭제", key=f"remove_{idx}_{fav['city']}", use_container_width=True):
                    remove_from_favorites(fav['city'])
                    st.rerun()
            
            st.markdown("---")


def main():
    """
    메인 애플리케이션 함수
    """
    # 페이지 설정
    st.set_page_config(
        page_title="날씨 앱",
        page_icon="🌤️",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            'Get Help': None,
            'Report a bug': None,
            'About': "# 날씨 정보 대시보드\n실시간 날씨 정보를 확인하세요!"
        }
    )
    
    # 모바일 최적화 메타 태그
    st.markdown("""
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
    """, unsafe_allow_html=True)
    
    # 다크모드 적용
    if st.session_state.dark_mode:
        st.markdown("""
        <style>
        /* 전체 앱 배경 */
        .stApp {
            background-color: #0E1117;
            color: #FAFAFA;
        }
        
        /* 사이드바 다크모드 */
        [data-testid="stSidebar"] {
            background-color: #1E1E1E !important;
        }
        
        [data-testid="stSidebar"] .stMarkdown {
            color: #FAFAFA !important;
        }
        
        /* 메인 콘텐츠 */
        .main .block-container {
            background-color: #0E1117;
        }
        
        /* 모든 텍스트 */
        .stMarkdown, .stText, p, h1, h2, h3, h4, h5, h6, span, div {
            color: #FAFAFA !important;
        }
        
        /* 메트릭 */
        [data-testid="stMetricValue"] {
            color: #FAFAFA !important;
        }
        
        [data-testid="stMetricLabel"] {
            color: #B0B0B0 !important;
        }
        
        [data-testid="stMetricDelta"] {
            color: #B0B0B0 !important;
        }
        
        /* 입력 필드 */
        .stTextInput > div > div > input {
            background-color: #262730 !important;
            color: #FAFAFA !important;
            border: 1px solid #3D3D3D !important;
        }
        
        .stTextInput > label {
            color: #FAFAFA !important;
        }
        
        /* 선택 박스 */
        .stSelectbox > div > div {
            background-color: #262730 !important;
            color: #FAFAFA !important;
        }
        
        /* 버튼 */
        .stButton > button {
            background-color: #262730 !important;
            color: #FAFAFA !important;
            border: 1px solid #3D3D3D !important;
        }
        
        .stButton > button:hover {
            background-color: #3D3D3D !important;
            border-color: #4D4D4D !important;
        }
        
        .stButton > button[kind="primary"] {
            background-color: #FF6B6B !important;
            color: white !important;
        }
        
        .stButton > button[kind="primary"]:hover {
            background-color: #FF5252 !important;
        }
        
        /* 탭 */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #1E1E1E !important;
        }
        
        .stTabs [data-baseweb="tab"] {
            color: #B0B0B0 !important;
            background-color: #1E1E1E !important;
        }
        
        .stTabs [aria-selected="true"] {
            color: #FF6B6B !important;
            border-bottom-color: #FF6B6B !important;
        }
        
        /* 정보/경고/성공 박스 */
        .stAlert {
            background-color: #262730 !important;
            color: #FAFAFA !important;
        }
        
        /* 컨테이너 */
        [data-testid="stVerticalBlock"] {
            background-color: transparent !important;
        }
        
        /* 구분선 */
        hr {
            border-color: #3D3D3D !important;
        }
        
        /* 캡션 */
        .caption, .stCaption {
            color: #B0B0B0 !important;
        }
        
        /* 토글 */
        .stCheckbox > label {
            color: #FAFAFA !important;
        }
        
        /* Expander */
        .streamlit-expanderHeader {
            background-color: #262730 !important;
            color: #FAFAFA !important;
        }
        
        .streamlit-expanderContent {
            background-color: #1E1E1E !important;
            color: #FAFAFA !important;
        }
        
        /* 스피너 */
        .stSpinner > div {
            border-color: #FF6B6B !important;
        }
        
        /* 모바일 반응형 */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem !important;
                padding-right: 1rem !important;
            }
            
            [data-testid="stSidebar"] {
                background-color: #1E1E1E !important;
            }
            
            /* 컬럼 간격 조정 */
            [data-testid="column"] {
                padding: 0.5rem !important;
            }
            
            /* 폰트 크기 조정 */
            h1 {
                font-size: 1.8rem !important;
            }
            
            h2 {
                font-size: 1.5rem !important;
            }
            
            h3 {
                font-size: 1.3rem !important;
            }
            
            /* 메트릭 크기 조정 */
            [data-testid="stMetricValue"] {
                font-size: 1.5rem !important;
            }
        }
        </style>
        """, unsafe_allow_html=True)
    else:
        # 라이트 모드 모바일 반응형
        st.markdown("""
        <style>
        /* 모바일 반응형 */
        @media (max-width: 768px) {
            .main .block-container {
                padding-left: 1rem !important;
                padding-right: 1rem !important;
            }
            
            /* 컬럼 간격 조정 */
            [data-testid="column"] {
                padding: 0.5rem !important;
            }
            
            /* 폰트 크기 조정 */
            h1 {
                font-size: 1.8rem !important;
            }
            
            h2 {
                font-size: 1.5rem !important;
            }
            
            h3 {
                font-size: 1.3rem !important;
            }
            
            /* 메트릭 크기 조정 */
            [data-testid="stMetricValue"] {
                font-size: 1.5rem !important;
            }
            
            /* 버튼 크기 조정 */
            .stButton > button {
                font-size: 0.9rem !important;
                padding: 0.5rem 1rem !important;
            }
            
            /* 입력 필드 */
            .stTextInput > div > div > input {
                font-size: 1rem !important;
            }
        }
        
        @media (max-width: 480px) {
            h1 {
                font-size: 1.5rem !important;
            }
            
            h2 {
                font-size: 1.3rem !important;
            }
            
            [data-testid="stMetricValue"] {
                font-size: 1.2rem !important;
            }
        }
        </style>
        """, unsafe_allow_html=True)
    
    # 제목
    st.title("🌤️ 날씨 정보 대시보드")
    st.markdown("**실시간 날씨 정보를 확인하고 비교하세요**")
    st.markdown("---")
    
    # 탭 메뉴
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏠 현재 날씨",
        "⏰ 시간별 예보",
        "📅 일간/주간 예보",
        "🌏 지역별 비교",
        "📍 내 위치",
        "⭐ 즐겨찾기"
    ])
    
    # 사이드바
    with st.sidebar:
        st.markdown("## ⚙️ 검색")
        
        # 다크모드 토글
        dark_mode = st.toggle("🌙 다크모드", value=st.session_state.dark_mode)
        if dark_mode != st.session_state.dark_mode:
            st.session_state.dark_mode = dark_mode
            st.rerun()
        
        st.markdown("---")
        
        # 도시 입력
        city_input = st.text_input(
            "🔍 도시 이름",
            value=DEFAULT_CITY,
            help="한글 또는 영문으로 도시 이름을 입력하세요",
            placeholder="예: 서울, Seoul, 도쿄, Tokyo"
        )
        
        # 검색 버튼
        search_button = st.button("🌐 날씨 검색", use_container_width=True, type="primary")
        
        st.markdown("---")
        
        # 즐겨찾기 빠른 접근
        st.markdown("### ⭐ 빠른 접근")
        if st.session_state.favorites:
            for fav in st.session_state.favorites[:5]:  # 최대 5개만 표시
                if st.button(f"📍 {fav['city']}", key=f"quick_{fav['city']}", use_container_width=True):
                    city_input = fav['city']
                    search_button = True
        else:
            st.caption("즐겨찾기가 없습니다")
        
        st.markdown("---")
        
        # 사용 가능한 도시 예시
        with st.expander("�️ 도시 검색 가이드"):
            st.markdown("""
            **🇰🇷 한국**  
            서울, 부산, 인천, 대구, 제주
            
            **🇯🇵 일본**  
            도쿄, 오사카, 교토, 후쿠오카
            
            **🇨🇳 중국**  
            베이징, 상하이, 홍콩
            
            **🇺🇸 미국**  
            뉴욕, LA, 시카고, 샌프란시스코
            
            **🇪🇺 유럽**  
            런던, 파리, 베를린, 로마
            
            **🌏 동남아**  
            방콕, 싱가포르, 쿠알라룸푸르
            
            *영문으로도 검색 가능*
            """)
        
        st.markdown("---")
        st.caption("💡 OpenWeather API 제공")
        st.caption("🔄 실시간 업데이트")
    
    # 탭 1: 현재 날씨
    with tab1:
        if search_button or city_input:
            with st.spinner("🔄 날씨 정보를 가져오는 중..."):
                weather_data = get_weather_data(city_input)
                
                if weather_data:
                    display_current_weather(weather_data, original_city_input=city_input)
                    
                    # 검색 기록에 추가
                    if city_input not in st.session_state.search_history:
                        st.session_state.search_history.insert(0, city_input)
                        st.session_state.search_history = st.session_state.search_history[:10]  # 최대 10개
                else:
                    st.error("❌ 날씨 정보를 찾을 수 없습니다. 도시 이름을 확인해주세요.")
        else:
            # 초기 화면
            st.info("👈 왼쪽 사이드바에서 도시 이름을 입력하고 검색 버튼을 눌러주세요.")
            
            # 환영 메시지
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("""
                ## 환영합니다! 👋
                
                ### 🎯 주요 기능
                
                #### � 현재 날씨
                - 실시간 온도, 체감 온도, 습도, 풍속 정보
                - 즐겨찾기에 도시 저장
                
                #### ⏰ 시간별 예보
                - 24시간 동안의 온도 변화 그래프
                - 3시간 간격 상세 정보
                
                #### 📅 일간/주간 예보
                - 5일간의 날씨 예보
                - 최고/최저 온도 추세
                
                #### 🌏 지역별 비교
                - 여러 도시의 날씨 동시 비교
                - 온도와 습도 비교 차트
                
                #### 📍 내 위치
                - 위도/경도 기반 날씨 조회
                
                #### ⭐ 즐겨찾기
                - 저장된 도시 관리
                - JSON 파일로 내보내기
                """)
            
            with col2:
                st.markdown("""
                ### 🚀 시작하기
                
                1. **왼쪽 사이드바**에서 도시 이름 입력
                2. **한글** 또는 **영문** 모두 사용 가능
                3. **검색 버튼** 클릭
                
                ---
                
                ### 📝 예시
                
                **한글:**
                - 서울
                - 부산
                - 도쿄
                - 뉴욕
                
                **영문:**
                - Seoul
                - Busan
                - Tokyo
                - New York
                
                ---
                
                ### 🌙 다크모드
                
                왼쪽 사이드바에서  
                다크모드를 켜고 끌 수 있습니다!
                """)
    
    # 탭 2: 시간별 예보
    with tab2:
        if city_input:
            with st.spinner("시간별 예보를 가져오는 중..."):
                forecast_data = get_forecast_data(city_input)
                if forecast_data:
                    display_hourly_forecast(forecast_data)
                else:
                    st.warning("예보 데이터를 가져올 수 없습니다.")
        else:
            st.info("도시를 선택하여 시간별 예보를 확인하세요.")
    
    # 탭 3: 일간/주간 예보
    with tab3:
        if city_input:
            with st.spinner("일간 예보를 가져오는 중..."):
                forecast_data = get_forecast_data(city_input)
                if forecast_data:
                    display_daily_forecast(forecast_data)
                else:
                    st.warning("예보 데이터를 가져올 수 없습니다.")
        else:
            st.info("도시를 선택하여 일간 예보를 확인하세요.")
    
    # 탭 4: 지역별 비교
    with tab4:
        st.write("비교할 도시들을 입력하세요 (쉼표로 구분)")
        st.caption("💡 한글과 영문 모두 사용 가능합니다!")
        
        # 기본 도시 제안
        default_cities = "서울,도쿄,베이징,뉴욕,런던"
        cities_input = st.text_input(
            "도시 목록",
            value=default_cities,
            help="예: 서울,부산,도쿄 또는 Seoul,Tokyo,London"
        )
        
        if st.button("🔍 비교하기", key="compare_btn"):
            cities = [city.strip() for city in cities_input.split(',') if city.strip()]
            if cities:
                with st.spinner("도시 데이터를 가져오는 중..."):
                    display_multi_city_comparison(cities)
            else:
                st.warning("비교할 도시를 입력해주세요.")
    
    # 탭 5: 내 위치
    with tab5:
        st.subheader("📍 현재 위치 날씨")
        st.info("브라우저의 위치 정보를 사용하려면 JavaScript가 필요합니다.")
        
        col1, col2 = st.columns(2)
        with col1:
            lat_input = st.number_input("위도 (Latitude)", value=37.5665, format="%.4f")
        with col2:
            lon_input = st.number_input("경도 (Longitude)", value=126.9780, format="%.4f")
        
        if st.button("🌍 이 위치의 날씨 보기", key="location_btn"):
            with st.spinner("위치 기반 날씨 정보를 가져오는 중..."):
                weather_data = get_weather_by_coords(lat_input, lon_input)
                if weather_data:
                    display_current_weather(weather_data)
                else:
                    st.warning("위치 기반 날씨 정보를 가져올 수 없습니다.")
        
        st.markdown("---")
        st.caption("""
        **주요 도시 좌표:**
        - 서울: 37.5665, 126.9780
        - 부산: 35.1796, 129.0756
        - 뉴욕: 40.7128, -74.0060
        - 런던: 51.5074, -0.1278
        - 도쿄: 35.6762, 139.6503
        """)
    
    # 탭 6: 즐겨찾기
    with tab6:
        display_favorites()
        
        st.markdown("---")
        
        # 즐겨찾기 데이터 다운로드
        if st.session_state.favorites:
            favorites_json = json.dumps(st.session_state.favorites, indent=2, ensure_ascii=False)
            st.download_button(
                label="📥 즐겨찾기 다운로드 (JSON)",
                data=favorites_json,
                file_name=f"weather_favorites_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
            
            # 모두 삭제
            if st.button("🗑️ 즐겨찾기 모두 삭제", key="clear_all"):
                st.session_state.favorites = []
                st.rerun()


if __name__ == "__main__":
    main()
