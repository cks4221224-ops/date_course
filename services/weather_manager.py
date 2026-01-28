import requests
import os
from config.settings import OPENWEATHER_API_KEY

def get_current_weather(city_name="Seoul"):
    """
    OpenWeatherMap API를 사용하여 날씨 정보를 가져옵니다.
    키가 없거나 에러 발생 시 '맑음'을 반환합니다.
    """
    if not OPENWEATHER_API_KEY:
        return "정보 없음 (맑음 가정)", "☀️"

    try:
        # 한글 도시명을 영어로 대충 매핑 (실무에선 위경도로 찾는 게 정확함)
        # 여기서는 편의상 검색어가 들어오면 무조건 서울 날씨를 가져오거나, 
        # API가 알아듣길 기대하며 query로 던집니다.
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={OPENWEATHER_API_KEY}&units=metric&lang=kr"
        
        response = requests.get(url)
        if response.status_code != 200:
            # 도시 이름을 못 찾으면 서울(Seoul)로 재시도
            url = f"http://api.openweathermap.org/data/2.5/weather?q=Seoul&appid={OPENWEATHER_API_KEY}&units=metric&lang=kr"
            response = requests.get(url)

        data = response.json()
        
        # 데이터 추출
        temp = round(data['main']['temp'])
        description = data['weather'][0]['description']
        weather_main = data['weather'][0]['main'].lower() # Rain, Clear, Clouds...

        # 이모지 매핑
        icon = "🌤️"
        if "rain" in weather_main: icon = "☔"
        elif "cloud" in weather_main: icon = "☁️"
        elif "clear" in weather_main: icon = "☀️"
        elif "snow" in weather_main: icon = "☃️"

        return f"{description}, {temp}도", icon

    except Exception as e:
        print(f"⚠️ 날씨 조회 실패: {e}")
        return "정보 없음 (맑음 가정)", "☀️"