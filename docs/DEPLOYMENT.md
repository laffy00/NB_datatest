# Streamlit Cloud 배포 가이드

## 📋 배포 전 체크리스트

- [ ] GitHub 계정이 있다
- [ ] 저장소가 Public이다
- [ ] OpenWeather API 키를 가지고 있다
- [ ] `requirements.txt` 파일이 있다
- [ ] 메인 앱 파일(`app.py`)이 루트 디렉토리에 있다

## 🚀 단계별 배포 가이드

### 1️⃣ GitHub 저장소 생성 및 푸시

```powershell
# Git 초기화 (처음 한 번만)
git init

# 모든 파일 추가
git add .

# 커밋
git commit -m "날씨 앱 초기 배포"

# 메인 브랜치로 변경
git branch -M main

# GitHub 저장소 연결 (본인의 저장소 URL로 변경)
git remote add origin https://github.com/your-username/weather-app.git

# 푸시
git push -u origin main
```

### 2️⃣ Streamlit Cloud 배포

1. **Streamlit Cloud 접속**
   - https://share.streamlit.io/ 방문
   
2. **GitHub 로그인**
   - "Continue with GitHub" 클릭
   - 권한 승인
   
3. **새 앱 생성**
   - "New app" 버튼 클릭
   
4. **저장소 설정**
   - Repository: `your-username/weather-app`
   - Branch: `main`
   - Main file path: `app.py`
   
5. **Deploy!**
   - "Deploy!" 버튼 클릭
   - 배포 진행 상황 확인

### 3️⃣ API 키 Secrets 설정 (중요!)

**⚠️ 주의: API 키를 코드에 직접 넣지 마세요!**

1. **배포 완료 후**
   - 앱 페이지 우측 상단 **"⋮"** (점 3개) 클릭
   
2. **Settings 메뉴**
   - "Settings" 선택
   
3. **Secrets 추가**
   - 왼쪽 메뉴에서 "Secrets" 클릭
   - 다음 내용 입력:
   
   ```toml
   OPENWEATHER_API_KEY = "your_actual_api_key_here"
   ```
   
4. **저장**
   - "Save" 버튼 클릭
   - 앱이 자동으로 재시작됩니다

### 4️⃣ 배포 URL 확인

배포가 완료되면 다음과 같은 URL이 생성됩니다:
```
https://your-username-weather-app-randomid.streamlit.app
```

이 URL을 공유하여 누구나 앱에 접속할 수 있습니다!

## 🔄 업데이트 방법

코드를 수정한 후:

```powershell
git add .
git commit -m "업데이트 내용"
git push
```

GitHub에 푸시하면 Streamlit Cloud가 자동으로 감지하고 재배포합니다!

## ⚙️ 고급 설정

### 커스텀 도메인 (Pro 플랜)

Streamlit Cloud Pro 플랜에서는 커스텀 도메인을 설정할 수 있습니다.

### Python 버전 지정

`.streamlit/config.toml`에서 Python 버전 지정:

```toml
[server]
pythonVersion = "3.11"
```

### 리소스 제한

무료 플랜 제한사항:
- 1GB RAM
- 1 CPU core
- 공개 앱만 가능

## 🐛 문제 해결

### 배포 실패

1. **requirements.txt 확인**
   - 모든 패키지가 올바르게 명시되어 있는지 확인
   
2. **로그 확인**
   - Streamlit Cloud 대시보드에서 "Manage app" → "Logs" 확인
   
3. **API 키 확인**
   - Secrets가 올바르게 설정되었는지 확인

### 앱이 느림

- 무료 플랜은 리소스가 제한적입니다
- 캐싱(`@st.cache_data`)을 활용하세요

### API 오류

- OpenWeather API 키가 활성화되었는지 확인
- API 호출 제한(무료: 60 calls/min)을 확인

## 📚 추가 리소스

- [Streamlit Cloud 공식 문서](https://docs.streamlit.io/streamlit-community-cloud)
- [Streamlit Secrets 관리](https://docs.streamlit.io/streamlit-community-cloud/deploy-your-app/secrets-management)
- [GitHub 가이드](https://docs.github.com/en/get-started)

## 💡 팁

- 배포 전에 로컬에서 충분히 테스트하세요
- API 키는 절대 코드에 하드코딩하지 마세요
- `.gitignore`로 민감한 파일을 보호하세요
- README에 배포 URL을 추가하여 사용자가 쉽게 접속하도록 하세요

## 🎉 완료!

이제 전 세계 누구나 접속할 수 있는 날씨 앱이 완성되었습니다!
