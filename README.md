# 🌤️ 날씨 정보 웹 애플리케이션

Streamlit과 OpenWeather API를 사용하여 실시간 날씨 정보를 제공하는 웹 애플리케이션입니다.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app-url.streamlit.app)

## ✨ 주요 기능

- 🌡️ **실시간 온도 정보**: 현재 온도 및 체감 온도 표시
- ⏰ **시간별 날씨 예보**: 24시간 시간별 날씨 (3시간 간격)
- 📅 **일간/주간 날씨 예보**: 5일간의 상세 날씨 예보
- 🌏 **지역별 날씨 비교**: 여러 도시의 날씨 동시 비교
- 📍 **현재 위치 날씨**: 위도/경도 기반 날씨 조회
- ⭐ **즐겨찾기 기능**: 자주 보는 도시 저장 및 관리
-  **습도 및 기압**: 상세한 기상 정보 제공
- 💨 **풍속 정보**: 실시간 바람 속도
- 📝 **날씨 상태**: 한국어로 날씨 상태 설명
- 🔍 **한글 검색 지원**: 한글 도시명으로 검색 가능 (서울, 부산, 도쿄 등)
- 🌙 **다크모드**: 눈에 편한 다크 테마 지원
- 📱 **모바일 반응형**: 스마트폰, 태블릿에서도 최적화된 UI

## 📋 필요 사항

- Python 3.7 이상
- OpenWeather API 키 (무료)

## 🚀 설치 방법

### 1. 저장소 클론 또는 다운로드

```bash
git clone <repository-url>
cd NB_datatest
```

### 2. 가상환경 생성 (선택사항이지만 권장)

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. 필요한 패키지 설치

```powershell
pip install -r requirements.txt
```

## 🔑 API 키 설정

OpenWeather API 키는 이미 `program/config.py` 파일에 설정되어 있습니다.

새로운 API 키를 사용하려면:
1. [OpenWeather](https://openweathermap.org/api)에서 무료 계정 생성
2. API 키 발급
3. `program/config.py` 파일의 `OPENWEATHER_API_KEY` 값 수정

```python
OPENWEATHER_API_KEY = "여기에_새로운_API_키_입력"
```

## 💻 실행 방법

### 로컬 실행

```powershell
# 1. 패키지 설치
pip install -r requirements.txt

# 2. 애플리케이션 실행
streamlit run app.py
```

명령어 실행 후 자동으로 브라우저가 열리며, 일반적으로 `http://localhost:8501`에서 실행됩니다.

### ☁️ Streamlit Cloud 배포

#### 1단계: GitHub 저장소 준비

```powershell
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/your-username/your-repo-name.git
git push -u origin main
```

#### 2단계: Streamlit Cloud 배포

1. **Streamlit Cloud 접속**: https://share.streamlit.io/
2. **GitHub 계정으로 로그인**
3. **"New app" 클릭**
4. **저장소 선택**: `your-username/your-repo-name`
5. **메인 파일 경로**: `app.py`
6. **Deploy 클릭**

#### 3단계: Secrets 설정 (중요!)

배포 후 API 키를 안전하게 설정:

1. 배포된 앱 페이지에서 **"Settings" → "Secrets"** 클릭
2. 다음 내용을 입력:

```toml
OPENWEATHER_API_KEY = "your_api_key_here"
```

3. **Save** 클릭
4. 앱이 자동으로 재시작됩니다

## 📂 프로젝트 구조

```
NB_datatest/
├── app.py                    # 메인 애플리케이션 파일 (배포용)
├── requirements.txt          # 필요한 패키지 목록
├── README.md                 # 프로젝트 문서
├── .gitignore               # Git 제외 파일 목록
├── .streamlit/
│   ├── secrets.toml         # API 키 (로컬용, Git에 업로드 안 됨)
│   └── config.toml          # Streamlit 테마 설정
├── program/
│   ├── weather_app.py       # 원본 앱 파일
│   └── config.py            # 설정 파일
├── assets/                  # 이미지 및 리소스
├── docs/                    # 추가 문서
└── showcase/                # 스크린샷 및 데모
```

## 🎯 사용 방법

1. **애플리케이션 실행**: 위의 실행 방법대로 앱을 시작합니다.
2. **도시 검색**: 왼쪽 사이드바에서 원하는 도시 이름을 입력합니다.
   - **한글**: 서울, 부산, 인천, 도쿄, 베이징, 뉴욕, 런던, 파리 등
   - **영문**: Seoul, Tokyo, London, New York, Paris 등
3. **검색 버튼 클릭**: "🔍 날씨 검색" 버튼을 클릭합니다.
4. **결과 확인**: 메인 화면에서 날씨 정보를 확인합니다.
5. **탭 이동**: 상단 탭을 클릭하여 다양한 기능을 이용합니다.

### 📱 탭 메뉴
- **🏠 현재 날씨**: 실시간 날씨 정보 및 즐겨찾기 추가
- **⏰ 시간별 예보**: 24시간 시간별 날씨 그래프
- **📅 일간/주간 예보**: 5일간의 날씨 예보 및 온도 추세
- **🌏 지역별 비교**: 여러 도시 날씨 동시 비교
- **📍 내 위치**: 위도/경도로 날씨 조회
- **⭐ 즐겨찾기**: 저장된 도시 관리 및 JSON 다운로드

## 📊 제공 정보

- **현재 온도**: 섭씨 온도 (°C)
- **체감 온도**: 실제로 느껴지는 온도
- **습도**: 현재 대기 습도 (%)
- **풍속**: 바람의 속도 (m/s)
- **기압**: 대기압 (hPa)
- **날씨 설명**: 맑음, 흐림, 비 등의 상태 (한국어)
- **날씨 아이콘**: 시각적 날씨 표현
- **시간별 예보**: 24시간 온도 변화 그래프
- **5일 예보**: 일별 최고/최저 온도 및 추세
- **도시별 비교**: 여러 도시 날씨 동시 비교

## 🌍 지원 도시 (한글 검색)

### 한국
서울, 부산, 인천, 대구, 대전, 광주, 울산, 수원, 제주, 강릉, 속초 등

### 일본
도쿄, 오사카, 교토, 후쿠오카, 삿포로, 나고야, 요코하마

### 중국
베이징, 상하이, 홍콩, 광저우, 선전, 청두

### 미국
뉴욕, 로스앤젤레스, 시카고, 샌프란시스코, 시애틀, 라스베가스, 마이애미, 보스턴, 워싱턴

### 유럽
런던, 파리, 베를린, 로마, 마드리드, 바르셀로나, 암스테르담, 프라하, 빈, 취리히, 뮌헨, 밀라노 등

### 동남아시아
방콕, 싱가포르, 쿠알라룸푸르, 자카르타, 마닐라, 하노이, 호치민

### 기타
시드니, 멜버른, 두바이, 이스탄불, 모스크바, 토론토, 밴쿠버 등

*위에 없는 도시는 영문 이름으로 검색 가능합니다.*

## 🛠️ 커스터마이징

### 기본 도시 변경

`program/config.py` 파일에서 `DEFAULT_CITY` 값을 수정:

```python
DEFAULT_CITY = "Busan"  # 부산으로 변경
```

### 온도 단위 변경

`program/config.py` 파일에서 `TEMPERATURE_UNIT` 값을 수정:

```python
TEMPERATURE_UNIT = "metric"    # 섭씨 (°C)
# TEMPERATURE_UNIT = "imperial"  # 화씨 (°F)
# TEMPERATURE_UNIT = "standard"  # 켈빈 (K)
```

### 언어 변경

`program/config.py` 파일에서 `LANGUAGE` 값을 수정:

```python
LANGUAGE = "kr"  # 한국어
# LANGUAGE = "en"  # 영어
```

## 🔧 문제 해결

### 패키지 설치 오류

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### API 호출 오류

- API 키가 올바른지 확인
- 인터넷 연결 상태 확인
- 도시 이름 철자 확인 (영문으로 입력 권장)

### Streamlit 실행 오류

```powershell
# Streamlit 재설치
pip uninstall streamlit
pip install streamlit
```

## 📝 향후 개선 사항

- [x] 시간별 날씨 예보 (24시간)
- [x] 5일 날씨 예보
- [x] 여러 도시 비교 기능
- [x] 즐겨찾기 도시 저장
- [x] 한글 도시명 검색 지원
- [ ] 날씨 알림 기능
- [ ] 더 많은 한글 도시명 추가
- [ ] 날씨 위젯 공유 기능
- [ ] 과거 날씨 데이터 조회

## 📄 라이선스

이 프로젝트는 교육 목적으로 제작되었습니다.

## 🙏 감사의 말

- [OpenWeather API](https://openweathermap.org/) - 날씨 데이터 제공
- [Streamlit](https://streamlit.io/) - 웹 애플리케이션 프레임워크

## 📧 문의

프로젝트에 대한 질문이나 제안사항이 있으시면 이슈를 등록해주세요.
