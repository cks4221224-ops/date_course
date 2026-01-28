import json
from openai import OpenAI
from config.settings import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

# [수정] weather_info 파라미터 추가
def generate_date_course(location, budget, theme, weather_info="맑음"):
    """
    날씨 정보를 포함하여 OpenAI에게 데이트 코스를 요청
    """
    
    # 2. 시스템 프롬프트 업데이트 (날씨 반영 지시)
    system_instruction = f"""
    당신은 한국의 데이트 코스 전문가 'AX Master'입니다.
    
    [현재 상황]
    - 날씨: {weather_info}
    - 만약 비가 오거나 날씨가 나쁘다면, 반드시 '실내' 위주의 장소를 추천하세요.
    - 날씨가 좋다면 야외 테라스나 산책로를 적극 추천하세요.
    
    사용자의 요청에 따라 [식사 -> 카페 -> 활동] 순서의 3단계 코스를 추천해야 합니다.
    반드시 아래의 JSON 형식을 엄격하게 지켜서 답변하세요. 
    좌표(lat, lon)는 해당 장소의 대략적인 위치를 추정해서 넣으세요.
    
    {{
        "course": [
            {{
                "step": 1,
                "place": "상호명",
                "type": "식사",
                "desc": "추천 이유 (날씨 고려됨)",
                "lat": 37.xxxx,
                "lon": 127.xxxx
            }},
            ... (2, 3단계 동일)
        ],
        "total_budget": "예상 총 비용"
    }}
    """

    user_prompt = f"""
    - 지역: {location}
    - 총 예산: {budget}만원
    - 테마: {theme}
    
    위 조건과 현재 날씨({weather_info})에 딱 맞는 최고의 데이트 코스 3곳을 추천해줘.
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"}
        )

        result_text = response.choices[0].message.content
        data = json.loads(result_text)
        return data

    except Exception as e:
        print(f"❌ OpenAI API 호출 중 오류 발생: {e}")
        return None