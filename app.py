
import streamlit as st
import pandas as pd
import joblib
import math

# 페이지 설정
st.set_page_config(
    page_title="ScoutAI",
    page_icon="⚽",
    layout="wide"
)
# 비밀번호 로그인
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("⚽ ScoutAI")
    st.subheader("로그인이 필요합니다.")

    password = st.text_input("비밀번호를 입력하세요", type="password")

    if st.button("로그인"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("비밀번호가 올바르지 않습니다.")

    st.stop()
# 사이드바 메뉴
st.sidebar.title("⚽ ScoutAI")
st.sidebar.caption("Football Intelligence Platform")

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Player Valuation",
        "Undervalued Players",
        "Player Comparison",
        "AI Scouting"
    ]
)

st.sidebar.divider()
st.sidebar.caption("AI-Powered Football Analytics")

# ScoutAI 디자인 설정
st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #f1f5f9;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stMetric"] {
        background-color: #1e293b;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #334155;
    }

    h1, h2, h3 {
        color: #f8fafc !important;
    }

    div.stButton > button {
        background-color: #16a34a;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 20px;
        font-weight: bold;
    }

    div.stButton > button:hover {
        background-color: #15803d;
        color: white;
    }
    /* 데이터 테이블 디자인 */
    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 12px;
        overflow: hidden;
    }

    /* 입력창 디자인 */
    [data-testid="stNumberInput"],
    [data-testid="stSelectbox"] {
        border-radius: 8px;
    }

    /* 구분선 디자인 */
    hr {
        border-color: #334155;
    }

    /* 설명 문구 */
    p {
        color: #cbd5e1;
    }

</style>
""", unsafe_allow_html=True)

# AI 모델 및 데이터 불러오기
model = joblib.load("scoutai_model.pkl")
df = pd.read_csv("scoutai_dataset.csv")

# 제목
st.title("⚽ ScoutAI")
st.subheader("AI-Powered Football Scouting & Transfer Intelligence")

st.divider()

if menu == "Player Valuation":
    # 선수 가치 예측


    st.markdown(
        """
<div style="background:linear-gradient(120deg,#172554,#14532d);padding:24px;border-radius:14px;margin-bottom:20px;">
    <h2 style="color:white;margin:0;">💰 PLAYER VALUATION</h2>
    <p style="color:#d1fae5;margin-top:8px;">Estimate football player market value using AI.</p>
</div>
        """,
        unsafe_allow_html=True
    )

    st.write("선수의 기본 정보를 입력하면 AI가 예상 시장가치를 분석합니다.")


    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("선수 나이", min_value=15, max_value=45, value=24)

        position = st.selectbox(
            "포지션",
            ["Attack", "Midfield", "Defender", "Goalkeeper"]
        )

        sub_position = st.selectbox(
            "세부 포지션",
            ["Centre-Forward", "Left Winger", "Right Winger",
            "Attacking Midfield", "Central Midfield",
            "Defensive Midfield", "Centre-Back",
            "Left-Back", "Right-Back", "Goalkeeper"]
        )

    with col2:
        foot = st.selectbox("주발", ["right", "left", "both"])

        height = st.number_input(
            "키 (cm)",
            min_value=150,
            max_value=210,
            value=180
        )

    if st.button("AI 시장가치 예측"):
        input_data = pd.DataFrame([{
            "age": age,
            "position": position,
            "sub_position": sub_position,
            "foot": foot,
            "height_in_cm": height
        }])

        prediction = model.predict(input_data)[0]
        predicted_value = max(0, math.expm1(prediction))

        st.success(f"AI 예상 시장가치: €{predicted_value:,.0f}")

    st.divider()
elif menu == "Undervalued Players":
    # 저평가 선수 탐색
    st.header("Undervalued Players")
    st.write("AI가 실제 시장가치보다 높게 평가한 선수를 찾아냅니다.")

    if st.button("저평가 선수 분석 시작"):

        undervalued_df = df.copy()

        undervalued_df["date"] = pd.to_datetime(
            undervalued_df["date"]
        )

        undervalued_df = undervalued_df.sort_values(
            by="date",
            ascending=False
        )

        undervalued_df = undervalued_df.drop_duplicates(
            subset="player_id",
            keep="first"
        )

        input_data = undervalued_df[
            ["age", "position", "sub_position", "foot", "height_in_cm"]
        ]

        predictions = model.predict(input_data)

        undervalued_df["AI_Predicted_Value"] = predictions

        undervalued_df["AI_Predicted_Value"] = (
            undervalued_df["AI_Predicted_Value"].apply(
                lambda x: max(0, math.expm1(x))
            )
        )

        undervalued_df["Undervaluation"] = (
            undervalued_df["AI_Predicted_Value"]
            - undervalued_df["market_value_in_eur"]
        )

        result = undervalued_df[
            undervalued_df["Undervaluation"] > 0
        ].sort_values(
            by="Undervaluation",
            ascending=False
        )

        st.subheader("Top 10 Undervalued Players")

        st.dataframe(
            result[
                ["name", "age", "position",
                "market_value_in_eur",
                "AI_Predicted_Value",
                "Undervaluation"]
            ].head(10),
            use_container_width=True
        )
elif menu == "Player Comparison":
    # 선수 비교 기능
    st.divider()

    st.header("Player Comparison")
    st.write("두 선수를 선택하여 AI 시장가치를 비교합니다.")

    players = df.copy()

    players["date"] = pd.to_datetime(
        players["date"],
        errors="coerce"
    )

    players = players.sort_values(
        by="date",
        ascending=False
    )

    players = players.drop_duplicates(
        subset="player_id",
        keep="first"
    )

    players = players.dropna(
        subset=["name", "age", "position", "sub_position",
                "foot", "height_in_cm", "market_value_in_eur"]
    )

    player_ids = players["player_id"].tolist()

    if len(player_ids) >= 2:

        col1, col2 = st.columns(2)

        with col1:
            player1_id = st.selectbox(
                "첫 번째 선수",
                player_ids,
                format_func=lambda x: players.loc[
                    players["player_id"] == x, "name"
                ].iloc[0]
            )

        with col2:
            player2_id = st.selectbox(
                "두 번째 선수",
                player_ids,
                index=1,
                format_func=lambda x: players.loc[
                    players["player_id"] == x, "name"
                ].iloc[0]
            )

        if st.button("두 선수 비교하기"):

            player1 = players[
                players["player_id"] == player1_id
            ].iloc[0]

            player2 = players[
                players["player_id"] == player2_id
            ].iloc[0]

            comparison_data = pd.DataFrame([
                player1[["age", "position", "sub_position",
                        "foot", "height_in_cm"]].to_dict(),
                player2[["age", "position", "sub_position",
                        "foot", "height_in_cm"]].to_dict()
            ])

            predictions = model.predict(comparison_data)

            values = [
                max(0, math.expm1(x)) for x in predictions
            ]

            st.divider()

            col1, col2 = st.columns(2)

            with col1:
                st.subheader(player1["name"])
                st.metric("나이", f'{player1["age"]:.0f}세')
                st.metric("포지션", player1["position"])
                st.metric(
                    "실제 시장가치",
                    f'€{player1["market_value_in_eur"]:,.0f}'
                )
                st.metric(
                    "AI 예상 시장가치",
                    f'€{values[0]:,.0f}'
                )

            with col2:
                st.subheader(player2["name"])
                st.metric("나이", f'{player2["age"]:.0f}세')
                st.metric("포지션", player2["position"])
                st.metric(
                    "실제 시장가치",
                    f'€{player2["market_value_in_eur"]:,.0f}'
                )
                st.metric(
                    "AI 예상 시장가치",
                    f'€{values[1]:,.0f}'
                )

            comparison_chart = pd.DataFrame({
                "선수": [player1["name"], player2["name"]],
                "실제 시장가치": [
                    player1["market_value_in_eur"],
                    player2["market_value_in_eur"]
                ],
                "AI 예상 시장가치": values
            })

            st.subheader("Market Value Comparison")

            st.bar_chart(
                comparison_chart.set_index("선수")
            )

    else:
        st.warning("비교할 수 있는 선수가 부족합니다.")
elif menu == "AI Scouting":
    # AI 선수 추천 기능
    st.divider()

    st.header("AI Scouting Recommendation")
    st.write("구단의 영입 조건에 맞는 선수를 AI가 추천합니다.")

    col1, col2, col3 = st.columns(3)

    with col1:
        max_age = st.slider(
            "최대 선수 나이",
            min_value=18,
            max_value=40,
            value=27
        )

    with col2:
        selected_position = st.selectbox(
            "희망 포지션",
            ["All", "Attack", "Midfield", "Defender", "Goalkeeper"],
            key="scout_position"
        )

    with col3:
        budget = st.number_input(
            "최대 영입 예산 (€)",
            min_value=1000000,
            max_value=200000000,
            value=30000000,
            step=1000000
        )

    if st.button("AI 영입 후보 추천"):
        players = df.copy()
        players["date"] = pd.to_datetime(players["date"], errors="coerce")
        players = players.sort_values("date", ascending=False)
        players = players.drop_duplicates(subset="player_id", keep="first")
        players = players.dropna(subset=["name", "age", "position", "market_value_in_eur"])
        scout_df = players.copy()

        scout_df = scout_df[
            (scout_df["age"] <= max_age) &
            (scout_df["market_value_in_eur"] <= budget)
        ]

        if selected_position != "All":
            scout_df = scout_df[
                scout_df["position"] == selected_position
            ]

        if not scout_df.empty:

            features = scout_df[
                ["age", "position", "sub_position",
                "foot", "height_in_cm"]
            ]

            predictions = model.predict(features)

            scout_df["AI_Predicted_Value"] = [
                max(0, math.expm1(x)) for x in predictions
            ]

            scout_df["Potential_Saving"] = (
                scout_df["AI_Predicted_Value"]
                - scout_df["market_value_in_eur"]
            )

            result = scout_df.sort_values(
                by="Potential_Saving",
                ascending=False
            )

            st.subheader("Recommended Players")

            st.dataframe(
                result[
                    ["name", "age", "position",
                    "market_value_in_eur",
                    "AI_Predicted_Value",
                    "Potential_Saving"]
                ].head(10),
                use_container_width=True
            )

        else:
            st.warning("조건에 맞는 선수가 없습니다.")

if menu == "Dashboard":

    # Dashboard
    st.divider()

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #172554, #14532d);
        padding: 28px;
        border-radius: 15px;
        margin-bottom: 25px;
    ">
        <h1 style="color:white; margin-bottom:8px;">
            ⚽ SCOUTAI DASHBOARD
        </h1>
        <p style="color:#d1fae5; margin:0;">
            AI-Powered Football Scouting & Transfer Intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("전체 선수 데이터의 통계 및 분석 결과입니다.")

    dashboard_df = df.copy()

    dashboard_df["date"] = pd.to_datetime(
        dashboard_df["date"],
        errors="coerce"
    )

    dashboard_df = dashboard_df.sort_values(
        by="date",
        ascending=False
    )

    dashboard_df = dashboard_df.drop_duplicates(
        subset="player_id",
        keep="first"
    )

    dashboard_df = dashboard_df.dropna(
        subset=["name", "age", "position", "market_value_in_eur"]
    )

    # 주요 지표
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Players", f"{len(dashboard_df):,}명")

    with col2:
        st.metric("Average Age", f'{dashboard_df["age"].mean():.0f}세')

    with col3:
        st.metric(
            "Average Market Value",
            f'€{dashboard_df["market_value_in_eur"].mean() / 1000000:.2f}M'
        )

    st.divider()

    # 시장가치 TOP 10
    st.subheader("🏆 Top 10 Most Valuable Players")

    top_players = dashboard_df.sort_values(
        by="market_value_in_eur",
        ascending=False
    ).head(10)

    st.dataframe(
        top_players[
            ["name", "age", "position", "market_value_in_eur"]
        ].reset_index(drop=True),
        use_container_width=True
    )

    st.divider()

    # 포지션별 선수 분포
    st.subheader("⚽ Player Distribution by Position")

    position_counts = dashboard_df["position"].value_counts()

    st.bar_chart(position_counts)


dashboard_df = df.copy()

dashboard_df["date"] = pd.to_datetime(
    dashboard_df["date"],
    errors="coerce"
)

dashboard_df = dashboard_df.sort_values(
    by="date",
    ascending=False
)

dashboard_df = dashboard_df.drop_duplicates(
    subset="player_id",
    keep="first"
)

dashboard_df = dashboard_df.dropna(
    subset=["name", "age", "position", "market_value_in_eur"]
)

# 주요 지표
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Players",
        f"{len(dashboard_df):,}명"
    )

with col2:
    st.metric(
        "Average Age",
        f'{dashboard_df["age"].mean():.0f}세'
    )

with col3:
    st.metric(
        "Average Market Value",
        f'€{dashboard_df["market_value_in_eur"].mean() / 1000000:.2f}M'
    )

st.divider()

# 시장가치 TOP 10
st.subheader("🏆 Top 10 Most Valuable Players")

top_players = dashboard_df.sort_values(
    by="market_value_in_eur",
    ascending=False
).head(10)

st.dataframe(
    top_players[
        ["name", "age", "position", "market_value_in_eur"]
    ].reset_index(drop=True),
    use_container_width=True
)

st.divider()

# 포지션별 선수 분포
st.subheader("⚽ Player Distribution by Position")

position_counts = dashboard_df["position"].value_counts()

st.bar_chart(position_counts)
