import requests
import json
from config.settings import KAKAO_REST_API_KEY

def get_route_data(start_lat, start_lon, end_lat, end_lon):
    """
    카카오 모빌리티 API를 호출하여 이동 시간과 경로(좌표 리스트)를 반환합니다.
    """
    url = "https://apis-navi.kakaomobility.com/v1/directions"
    
    # 카카오 API는 lat, lon 순서가 아니라 x(lon), y(lat) 순서입니다.
    origin = f"{start_lon},{start_lat}"
    destination = f"{end_lon},{end_lat}"
    
    headers = {
        "Authorization": f"KakaoAK {KAKAO_REST_API_KEY}",
        "Content-Type": "application/json"
    }
    
    params = {
        "origin": origin,
        "destination": destination,
        "priority": "RECOMMEND", # 추천 경로
        "car_fuel": "GASOLINE",
        "car_hipass": False,
        "alternatives": False,
        "road_details": False
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status() # 200 OK가 아니면 에러 발생
        
        data = response.json()
        
        # 경로가 없는 경우 처리
        if not data.get("routes"):
            return None, []
            
        route = data["routes"][0]
        summary = route["summary"]
        
        # 1. 이동 시간 (초 단위 -> 분 단위 변환)
        duration_min = round(summary["duration"] / 60)
        
        # 2. 상세 경로 좌표 파싱 (Vertex)
        # 카카오 API는 좌표를 [x, y, x, y...] 형태의 일렬 리스트로 줍니다.
        # 이를 다시 [{lat: y, lon: x}, ...] 형태로 변환해야 지도에 그릴 수 있습니다.
        path_points = []
        for section in route["sections"]:
            for road in section["roads"]:
                vertexes = road["vertexes"]
                # 2개씩 묶어서 처리 (x, y)
                for i in range(0, len(vertexes), 2):
                    x = vertexes[i]
                    y = vertexes[i+1]
                    path_points.append({"lat": y, "lon": x})
                    
        return duration_min, path_points

    except Exception as e:
        print(f"❌ 길찾기 API 오류: {e}")
        return None, []