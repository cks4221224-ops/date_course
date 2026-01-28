import os
from dotenv import load_dotenv

# 1. .env 파일 로드 (환경변수를 메모리에 올림)
load_dotenv()

# 2. 키 가져오기
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
KAKAO_API_KEY = os.getenv("KAKAO_MAP_API_KEY")
KAKAO_REST_API_KEY = os.getenv("KAKAO_REST_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
# 3. 검증 로직 (키가 없으면 에러를 띄워서 개발자가 알 수 있게 함)
if not OPENAI_API_KEY:
    raise ValueError("⚠️ 오류: .env 파일에 OPENAI_API_KEY가 없습니다.")

if not KAKAO_API_KEY:
    raise ValueError("⚠️ 오류: .env 파일에 KAKAO_MAP_API_KEY가 없습니다.")

if not KAKAO_REST_API_KEY:
    raise ValueError("⚠️ 오류: .env 파일에 KAKAO_REST_API_KEY가 없습니다.")
# 다른 파일에서 이 변수들을 import해서 사용합니다.
# 예: from config.settings import OPENAI_API_KEY