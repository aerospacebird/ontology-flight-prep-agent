"""
Week 4: Streamlit UI – Agent v4
실행: cd /home/workdir/artifacts && streamlit run ui/app.py
"""
import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "agent"))

st.set_page_config(page_title="AeroPrep v4", page_icon="✈️", layout="wide")
st.title("✈️ AeroPrep – Ontology 기반 비행준비 에이전트 v4")
st.caption("실시간 METAR + NOTAM + 연료추정 + Ontology Constraints")

with st.sidebar:
    st.header("비행 정보")
    flight_id = st.text_input("Flight ID", value="KE123")
    departure = st.text_input("출발 (ICAO)", value="RKSI").upper()
    arrival = st.text_input("도착 (ICAO)", value="RJTT").upper()
    aircraft = st.text_input("기종", value="A321")
    fuel_on_board = st.number_input("연료 탑재량 (kg, 선택)", min_value=0, value=0, step=100)
    imsafe = st.checkbox("IMSAFE 완료", value=False)
    run_button = st.button("🚀 비행준비 실행", type="primary", use_container_width=True)

col1, col2 = st.columns([1.2, 0.8])

if run_button:
    with st.spinner("기상·NOTAM·연료·제약 분석 중..."):
        try:
            from flight_prep_agent_v4 import run_flight_prep
            fob = float(fuel_on_board) if fuel_on_board and fuel_on_board > 0 else None
            result = run_flight_prep(
                flight_id=flight_id,
                departure=departure,
                arrival=arrival,
                aircraft=aircraft,
                imsafe_completed=imsafe,
                fuel_on_board=fob,
            )
            assessment = result.get("risk_assessment", {})
            fuel = result.get("fuel_data", {})
            score = assessment.get("overallRiskScore", 0)
            rec = result.get("recommendation", "Conditional")

            with col1:
                st.subheader("📋 브리핑")
                st.text(result.get("briefing", ""))

            with col2:
                st.subheader("📊 대시보드")
                st.metric("위험 점수", f"{score}/100")
                st.progress(min(score / 100.0, 1.0))
                if rec == "Go":
                    st.success(f"✅ {rec}")
                elif rec == "Conditional":
                    st.warning(f"⚠️ {rec}")
                else:
                    st.error(f"🛑 {rec}")

                st.markdown("**연료 (추정)**")
                st.write(f"요구: {fuel.get('requiredFuel')} kg")
                st.write(f"권장: {fuel.get('recommendedOnBoard')} kg")
                margin = fuel.get("marginCheck") or {}
                st.write(f"여유: {margin.get('margin_pct')}% – {margin.get('message')}")

                st.markdown("**Ontology Constraints**")
                for c in assessment.get("appliedConstraints", []) or ["없음"]:
                    st.code(c)

                with st.expander("상세 JSON"):
                    st.json({"risk": assessment, "fuel": fuel})

            st.success("v4 분석 완료")
        except Exception as e:
            st.error(str(e))
            st.exception(e)
else:
    st.info("👈 비행 정보를 입력한 뒤 실행하세요.")
    st.markdown("""
    ### v4 기능
    - 실시간 METAR (NOAA)
    - 확장 NOTAM 샘플
    - 연료/성능 간이 추정
    - Ontology 제약 엔진
    - IMSAFE / 연료 여유 반영
    """)
