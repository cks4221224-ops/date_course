import json
from config.settings import KAKAO_API_KEY

def create_map_html(course_data, detailed_paths=None):
    """
    course_data: 장소 정보 리스트 (마커용)
    detailed_paths: 실제 도로 경로 좌표 리스트 (선 그리기용) - [Optional]
    """
    
    course_json = json.dumps(course_data, ensure_ascii=False)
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
        
        <script type="text/javascript" src="https://dapi.kakao.com/v2/maps/sdk.js?appkey={KAKAO_API_KEY}&libraries=services"></script>
        
        <script>
            var container = document.getElementById('map');
            var options = {{ center: new kakao.maps.LatLng(37.5665, 126.9780), level: 3 }};
            var map = new kakao.maps.Map(container, options);

            var places = {course_json};
            var detailedPaths = {paths_json}; 
            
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

            // 2. 경로 그리기
            if (detailedPaths.length > 0) {{
                for (var i = 0; i < detailedPaths.length; i++) {{
                    var pathSegment = detailedPaths[i];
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