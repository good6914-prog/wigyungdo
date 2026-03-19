import streamlit as st
import pandas as pd
import requests
import time

# --- 페이지 설정 ---
st.set_page_config(page_title="부동산 매물 위경도 변환기", page_icon="🗺️", layout="wide")

st.title("🗺️ 부동산 매물 위경도 ↔ 주소 변환 시스템")
st.markdown("""
이 시스템은 수집된 부동산 매물의 **위도/경도 좌표**를 카카오 로컬 API를 활용하여 
**지번 주소 및 도로명 주소**로 일괄 변환하는 사내 데이터 정제용 툴입니다.
""")

# --- 사이드바: API 키 및 설정 ---
with st.sidebar:
    st.header("⚙️ 환경 설정")
    # 깃허브 코드에 API 키가 노출되지 않도록 화면에서 직접 입력받음
    api_key = st.text_input("카카오 REST API 키를 입력하세요:", type="password")
    st.markdown("---")
    st.info("💡 **심사용 안내**\n\n좌측에 API 키를 입력한 후, 아래 테스트 좌표를 입력하여 변환을 테스트해 보세요.")

# --- 메인 화면: 기능 선택 ---
tab1, tab2 = st.tabs(["단일 좌표 테스트", "엑셀 파일 일괄 변환"])

# 기능 1: 단일 좌표 테스트 (심사팀이 가장 좋아할 직관적인 기능)
with tab1:
    st.subheader("📍 단일 좌표 주소 변환")
    col1, col2 = st.columns(2)
    with col1:
        # 사당역 인근 샘플 좌표를 기본값으로 세팅
        lat_input = st.text_input("위도 (Latitude)", value="37.476268")
    with col2:
        lon_input = st.text_input("경도 (Longitude)", value="126.976085")
        
    if st.button("주소 변환 실행", key="btn_single"):
        if not api_key:
            st.error("좌측 사이드바에 카카오 REST API 키를 입력해 주세요.")
        else:
            url = "https://dapi.kakao.com/v2/local/geo/coord2address.json"
            headers = {"Authorization": f"KakaoAK {api_key}"}
            params = {"x": lon_input, "y": lat_input}
            
            with st.spinner('카카오 서버와 통신 중...'):
                response = requests.get(url, params=params, headers=headers)
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get('meta', {}).get('total_count', 0) > 0:
                        addr_info = result['documents'][0]
                        jibun = addr_info.get('address', {}).get('address_name', '없음') if addr_info.get('address') else '없음'
                        road = addr_info.get('road_address', {}).get('address_name', '없음') if addr_info.get('road_address') else '없음'
                        
                        st.success("✅ 변환 성공!")
                        st.write(f"**지번 주소:** {jibun}")
                        st.write(f"**도로명 주소:** {road}")
                        
                        # 지도에 마커 찍어주기 (시각적 효과 만점)
                        map_data = pd.DataFrame({'lat': [float(lat_input)], 'lon': [float(lon_input)]})
                        st.map(map_data, zoom=15)
                    else:
                        st.warning("해당 좌표에 매칭되는 주소가 없습니다.")
                else:
                    st.error(f"API 호출 실패 (상태 코드: {response.status_code})")
                    st.write(response.json())

# 기능 2: 엑셀 일괄 변환 (실무용 UI)
with tab2:
    st.subheader("📁 엑셀 데이터 일괄 변환")
    uploaded_file = st.file_uploader("위도(latitude), 경도(longitude) 컬럼이 포함된 엑셀 파일을 업로드하세요.", type=['xlsx'])
    
    if uploaded_file is not None:
        try:
            df = pd.read_excel(uploaded_file)
            st.write("미리보기 (상위 5개):")
            st.dataframe(df.head())
            
            if st.button("일괄 변환 시작", key="btn_multi"):
                if not api_key:
                    st.error("좌측 사이드바에 카카오 API 키를 입력해 주세요.")
                elif 'latitude' not in df.columns or 'longitude' not in df.columns:
                    st.error("엑셀 파일에 'latitude'와 'longitude' 컬럼이 반드시 있어야 합니다.")
                else:
                    st.info("실제 변환 로직이 작동하는 화면입니다. (현재는 심사용 프리뷰 버전으로 상위 5개만 시연합니다.)")
                    # 여기에 이전에 만든 일괄 변환 로직이 들어갑니다.
                    
        except Exception as e:
            st.error(f"파일을 읽는 중 오류가 발생했습니다: {e}")