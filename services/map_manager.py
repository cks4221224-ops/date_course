import json
from config.settings import KAKAO_API_KEY

def create_map_html(course_data, detailed_paths=None):
    """
    course_data: 장소 정보 리스트 (마커용)
    detailed_paths: 실제 도로 경로 좌표 리스트 (선 그리기용) - [Optional]
    """
    
    course_json = json.dumps(course_data, ensure_ascii=False)
    
    # 상세 경로가 있으면 그것을 쓰고, 없으면 그냥 직선 연결을 위해 빈 배열 처리
    # detailed_paths가 [[{lat,lon},...], [{lat,lon},...]] 형태여야 함
    paths_json = json.dumps(detailed_paths, ensure_ascii=False) if detailed_paths else "[]"

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>html, body, #map {{width: 100%; height: 100%; margin: 0; padding: 0;}}</style>
    </head>
    <body>
        <div id="map"></div>
        <script type="text/javascript" src="//dapi.kakao.com/v2/maps/sdk.js?appkey={KAKAO_API_KEY}"></script>
        <script>
            var container = document.getElementById('map');
            var options = {{ center: new kakao.maps.LatLng(37.5665, 126.9780), level: 3 }};
            var map = new kakao.maps.Map(container, options);

            var places = {course_json};
            var detailedPaths = {paths_json}; // 파이썬에서 받은 상세 경로 데이터
            
            var bounds = new kakao.maps.LatLngBounds();

            // 1. 마커 표시
            for (var i = 0; i < places.length; i++) {{
                var place = places[i];
                var position = new kakao.maps.LatLng(place.lat, place.lon);
                
                var marker = new kakao.maps.Marker({{ position: position, map: map }});
                var infowindow = new kakao.maps.InfoWindow({{
                    content: '<div style="padding:5px;font-size:12px;">' + (i+1) + '. ' + place.place + '</div>'
                }});
                infowindow.open(map, marker);
                bounds.extend(position);
            }}

            // 2. 경로 그리기 (상세 경로가 있으면 도로 따라 그리기)
            if (detailedPaths.length > 0) {{
                // 경로 구간별로 선을 그립니다 (A->B, B->C)
                for (var i = 0; i < detailedPaths.length; i++) {{
                    var pathSegment = detailedPaths[i]; // 한 구간의 좌표 리스트
                    var linePath = [];
                    
                    for (var j = 0; j < pathSegment.length; j++) {{
                        linePath.push(new kakao.maps.LatLng(pathSegment[j].lat, pathSegment[j].lon));
                    }}
                    
                    var polyline = new kakao.maps.Polyline({{
                        path: linePath,
                        strokeWeight: 5,
                        strokeColor: '#FF3366',
                        strokeOpacity: 0.8,
                        strokeStyle: 'solid'
                    }});
                    polyline.setMap(map);
                }}
            }} else {{
                // 상세 경로가 없으면 기존처럼 직선 연결 (예외 처리)
                var linePath = [];
                for (var i = 0; i < places.length; i++) {{
                    linePath.push(new kakao.maps.LatLng(places[i].lat, places[i].lon));
                }}
                var polyline = new kakao.maps.Polyline({{
                    path: linePath, strokeWeight: 5, strokeColor: '#FF3366', strokeOpacity: 0.8, strokeStyle: 'shortdash'
                }});
                polyline.setMap(map);
            }}

            if (places.length > 0) {{ map.setBounds(bounds); }}
        </script>
    </body>
    </html>
    """
    return html_code