import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
from services.ai_planner import generate_date_course
from services.map_manager import create_map_html
from services.route_manager import get_route_data
from services.weather_manager import get_current_weather

# --- 1. 페이지 설정 ---
st.set_page_config(
    page_title="💖 AI 데이트 코스 마스터",
    page_icon="💑",
    layout="wide"
)

# --- [디자인] 커스텀 CSS 적용 ---
st.markdown("""
    <style>
    /* 폰트 적용 (배달의민족 주아체) */
    @import url('https://fonts.googleapis.com/css2?family=Jua&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Jua', sans-serif !important;
    }
    
    /* 전체 배경색 (연한 핑크빛 크림색) */
    .stApp {
        background-color: #FFF5F7;
    }
    
    /* 메인 타이틀 색상 */
    h1 {
        color: #FF6B81 !important;
        text-shadow: 2px 2px 4px #E6E6FA;
    }
    
    /* 서브헤더 색상 */
    h2, h3 {
        color: #FF8DA1 !important;
    }
    
    /* 버튼 스타일 (그라데이션 + 둥근 모서리) */
    .stButton>button {
        background: linear-gradient(45deg, #FF9A9E, #FECFEF) !important;
        color: white !important;
        border-radius: 20px !important;
        border: none !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
        font-size: 18px !important;
        transition: all 0.3s ease !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 8px rgba(0,0,0,0.15) !important;
    }
    
    /* 입력창 및 카드 스타일 */
    .stTextInput>div>div, .stNumberInput>div>div, .stSelectbox>div>div {
        border-radius: 15px !important;
        border: 2px solid #FFC0CB !important;
        background-color: white !important;
    }
    
    /* 사이드바 배경 */
    [data-testid="stSidebar"] {
        background-color: #FFF0F5;
        border-right: 2px solid #FFB6C1;
    }
    
    /* Expander (아코디언) 스타일 */
    .streamlit-expanderHeader {
        background-color: white !important;
        border-radius: 10px !important;
        color: #FF6B81 !important;
        font-weight: bold !important;
    }
    
    /* Info 박스 스타일 */
    .stAlert {
        background-color: #E6E6FA !important;
        border: 1px solid #9370DB !important;
        color: #483D8B !important;
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. 세션 상태 초기화 ---
if "course_data" not in st.session_state: st.session_state.course_data = None
if "map_html" not in st.session_state: st.session_state.map_html = None
if "total_move_time" not in st.session_state: st.session_state.total_move_time = 0
if "history" not in st.session_state: st.session_state.history = []

# --- 3. 사이드바 ---
with st.sidebar:
    # 상단 귀여운 아이콘 이미지
    st.image("https://cdn-icons-png.flaticon.com/512/2904/2904973.png", width=100)
    st.header("💌 우리들의 데이트")
    
    location = st.text_input("📍 어디로 갈까?", value="성수동")
    budget = st.number_input("💰 예산은 얼마?", 1, 1000, 15, format="%d")
    theme = st.selectbox("🎨 오늘의 무드", ["로맨틱/분위기", "맛집 부수기", "신나는 액티비티", "힐링/산책"])
    
    st.write("") # 여백
    generate_btn = st.button("✨ 마법같은 코스 추천받기", type="primary")

    if st.session_state.history:
        st.divider()
        st.subheader("📜 우리의 추억 보관함")
        for i, item in enumerate(reversed(st.session_state.history)):
            label = f"❤️ {item['location']} ({item['timestamp']})"
            if st.button(label, key=f"hist_{i}"):
                st.session_state.course_data = item['data']
                st.session_state.map_html = item['map']
                st.session_state.total_move_time = item['time']
                st.rerun()

# --- 4. 메인 화면 ---
st.title("💖 AI 데이트 플래너")
st.markdown("**'오늘은 또 뭐 하지?'** 고민 끝! 완벽한 하루를 선물해 드릴게요.")

weather_str, weather_icon = get_current_weather(location)
# 예쁜 카드 형태로 날씨 표시
st.markdown(f"""
<div style="padding: 15px; border-radius: 15px; background-color: white; box-shadow: 0 2px 5px rgba(0,0,0,0.05); text-align: center; margin-bottom: 20px;">
    <span style="font-size: 24px;">{weather_icon}</span>
    <span style="font-size: 18px; color: #555;"> 현재 <b>{location}</b> 날씨는 <b>{weather_str}</b>네요!</span>
</div>
""", unsafe_allow_html=True)

# --- 5. 로직 실행 ---
if generate_btn:
    with st.spinner(f"🧚‍♀️ 요정들이 '{location}' 핫플을 찾고 있어요..."):
        result = generate_date_course(location, budget, theme, weather_info=weather_str)
        
        if result:
            course_list = result['course']
            full_paths = [] 
            total_time = 0
            
            for i in range(len(course_list) - 1):
                start = course_list[i]
                end = course_list[i+1]
                minutes, path_points = get_route_data(start['lat'], start['lon'], end['lat'], end['lon'])
                
                if minutes is not None:
                    total_time += minutes
                    full_paths.append(path_points)
                    result['course'][i]['move_time'] = f"🚗 슝슝~ 약 {minutes}분 이동"
                else:
                    full_paths.append([])

            map_code = create_map_html(course_list, detailed_paths=full_paths)
            st.session_state.course_data = result
            st.session_state.map_html = map_code
            st.session_state.total_move_time = total_time
            
            history_item = {
                "timestamp": datetime.now().strftime("%m/%d %H:%M"),
                "location": location,
                "theme": theme,
                "data": result,
                "map": map_code,
                "time": total_time
            }
            st.session_state.history.append(history_item)
            st.balloons() # 🎉 성공 시 풍선 효과

# --- 6. 결과 렌더링 ---
if st.session_state.course_data and st.session_state.map_html:
    data = st.session_state.course_data
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown(f"### 🎀 {location} 추천 코스")
        
        # [삭제됨] 지출 그래프(bar_chart) 부분 제거

        for item in data["course"]:
            with st.expander(f"{item['step']}단계: {item['place']} ({item['type']})", expanded=True):
                st.write(item['desc'])
                
                # 비용 정보는 텍스트로만 심플하게 표시
                if "cost" in item:
                    st.caption(f"💳 예상 비용: {item['cost']:,}원")
                
                if 'move_time' in item: 
                    st.info(item['move_time'])
                
                search_query = f"{location} {item['place']}"
                st.link_button(f"🔍 '{item['place']}' 더 알아보기", f"https://search.naver.com/search.naver?query={search_query}")

    with col2:
        st.markdown("### 🗺️ 같이 걸을 지도")
        # 지도 컨테이너에 그림자 추가
        st.markdown('<div style="box-shadow: 0 4px 10px rgba(0,0,0,0.1); border-radius: 15px; overflow: hidden;">', unsafe_allow_html=True)
        components.html(st.session_state.map_html, height=500)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.success(f"총 예상 소요 예산은 약 **{data.get('total_budget')}** 입니다! 💕")

else:
    # 초기 화면 안내 메시지
    st.markdown("""
    <div style="text-align: center; color: #888; margin-top: 50px;">
        <h3>👈 왼쪽에서 조건을 선택하고<br>설레는 데이트를 시작해보세요!</h3>
    </div>
    """, unsafe_allow_html=True)