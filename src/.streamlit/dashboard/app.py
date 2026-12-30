import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape

import streamlit as st
import pandas as pd
import plotly.express as px
from src.weather_api import (
    get_current_weather,
    get_current_air_pollution,
    get_weather_forecast
)

# =========================================================
# PROJECT PATH & BACKEND IMPORT
# =========================================================

ROOT = next(
    (
        parent
        for parent in Path(__file__).resolve().parents
        if (parent / "src" / "weather_api.py").exists()
    ),
    Path(__file__).resolve().parents[1],
)

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


# Weather API
try:
    from src.weather_api import (
        get_current_weather,
        get_current_air_pollution,
    )

    WEATHER_IMPORT_ERROR = None

except Exception as exc:
    get_current_weather = None
    get_current_air_pollution = None
    WEATHER_IMPORT_ERROR = str(exc)


# AQI Forecast Backend
try:
    from src.aqi_forecast import generate_aqi_forecast

    FORECAST_IMPORT_ERROR = None

except Exception as exc:
    generate_aqi_forecast = None
    FORECAST_IMPORT_ERROR = str(exc)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="AtmosAI | Weather Intelligence",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# DARK THEME CSS
# =========================================================

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #090611 0%,
            #110B20 55%,
            #160D2B 100%
        );
        color: #F5F0FF;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1600px;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #100B1D,
            #17102B
        );
        border-right: 1px solid #352253;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #E5DDF5 !important;
    }

    h1, h2, h3, h4 {
        color: #FFFFFF !important;
    }

    p, label {
        color: #C9BCE0;
    }

    div[data-testid="stRadio"] div[role="radiogroup"] {
        gap: 9px;
    }

    div[data-testid="stRadio"] label {
        background: #1B1430;
        border: 1px solid #35264F;
        padding: 10px 12px;
        border-radius: 12px;
        transition: all 0.25s ease;
    }

    div[data-testid="stRadio"] label:hover {
        background: #30204D;
        border-color: #9B6BFF;
    }

    div[data-testid="stRadio"] label:has(input:checked) {
        background: linear-gradient(
            100deg,
            #542C91,
            #38215F
        );
        border-color: #B78AFF;
        box-shadow: 0 0 14px rgba(157, 103, 255, 0.2);
    }

    div[data-testid="stRadio"] label:has(input:checked) p {
        color: #FFFFFF !important;
        font-weight: 700;
    }

    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] {
        background: #1B1430 !important;
        color: #FFFFFF !important;
        border: 1px solid #493367 !important;
        border-radius: 12px !important;
    }

    .stButton button {
        background: linear-gradient(
            100deg,
            #8B5CF6,
            #6D28D9
        );
        color: #FFFFFF;
        border: 1px solid #A78BFA;
        border-radius: 12px;
        font-weight: 700;
        min-height: 42px;
        transition: all 0.25s ease;
    }

    .stButton button:hover {
        background: linear-gradient(
            100deg,
            #A78BFA,
            #8B5CF6
        );
        color: #FFFFFF;
        border-color: #DDD6FE;
        box-shadow: 0 0 18px rgba(139, 92, 246, 0.35);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(
            145deg,
            #1C1530,
            #171126
        );
        border: 1px solid #382653;
        border-radius: 20px;
        padding: 10px;
        transition: all 0.25s ease;
    }

    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #9565D9;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            #211638,
            #171126
        );
        border: 1px solid #49336A;
        border-radius: 18px;
        padding: 18px;
        transition: all 0.25s ease;
    }

    [data-testid="stMetric"]:hover {
        border-color: #A78BFA;
        box-shadow: 0 0 18px rgba(139, 92, 246, 0.18);
        transform: translateY(-2px);
    }

    [data-testid="stMetricLabel"] {
        color: #C4B5FD !important;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
    }

    hr {
        border-color: #392653 !important;
    }

    [data-testid="stPlotlyChart"] {
        background: #171126;
        border: 1px solid #382653;
        border-radius: 18px;
        padding: 8px;
    }

    [data-testid="stCaptionContainer"] {
        color: #A99ABD;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# CONSTANTS
# =========================================================

AQI_LABELS = {
    1: "Good",
    2: "Fair",
    3: "Moderate",
    4: "Poor",
    5: "Very Poor",
}

AQI_COLORS = {
    1: "#22C55E",
    2: "#84CC16",
    3: "#F59E0B",
    4: "#F97316",
    5: "#EF4444",
}

NAV_ITEMS = [
    "🌤️ Weather Overview",
    "🕒 24-Hour Forecast",
    "✨ AI Weather Report",
    "🤖 Agent Activity",
    "📊 Data Analytics",
    "📈 Model Performance",
    "🧠 Explainable AI",
    "🔍 Drift Monitoring",
    "📜 System Logs",
]


# =========================================================
# LIVE DATA LOADER
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def load_live_data(city):

    if get_current_weather is None:
        raise RuntimeError(
            f"Weather API import failed: {WEATHER_IMPORT_ERROR}"
        )

    weather = get_current_weather(city)

    latitude = weather["coord"]["lat"]
    longitude = weather["coord"]["lon"]

    pollution = get_current_air_pollution(
        latitude,
        longitude,
    )

    if not pollution.get("list"):
        raise ValueError("No air pollution data received.")

    air = pollution["list"][0]

    return weather, air


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_weather_icon(condition):

    condition = condition.lower()

    if "thunder" in condition:
        return "⛈️"

    if "rain" in condition or "drizzle" in condition:
        return "🌧️"

    if "snow" in condition:
        return "❄️"

    if any(
        word in condition
        for word in ["mist", "fog", "haze", "smoke"]
    ):
        return "🌫️"

    if "few clouds" in condition:
        return "🌤️"

    if "cloud" in condition:
        return "☁️"

    if "clear" in condition:
        return "☀️"

    return "🌡️"


def section_heading(title, subtitle):

    st.subheader(title)
    st.caption(subtitle)


def show_metric(label, value, help_text=None):

    st.metric(
        label=label,
        value=value,
        help=help_text,
    )


def empty_state(title, description, icon="📊"):

    st.markdown("---")

    st.markdown(
        f"""
        <div style="
            text-align:center;
            font-size:45px;
            padding-top:20px;
        ">
            {escape(icon)}
        </div>

        <h3 style="text-align:center;color:#F8FAFC">
            {escape(title)}
        </h3>
        """,
        unsafe_allow_html=True,
    )

    st.info(description)


def get_aqi_category(value):

    try:
        value = int(round(float(value)))
        return AQI_LABELS.get(value, "Unavailable")

    except (ValueError, TypeError):
        return "Unavailable"


def get_aqi_color(value):

    try:
        value = int(round(float(value)))
        return AQI_COLORS.get(value, "#94A3B8")

    except (ValueError, TypeError):
        return "#94A3B8"


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("# 🌤️ AtmosAI")
    st.caption("WEATHER INTELLIGENCE")

    st.divider()

    st.markdown("### Workspace")

    selected_page = st.radio(
        "Navigation",
        NAV_ITEMS,
        label_visibility="collapsed",
    )

    page = selected_page.split(" ", 1)[1]

    st.divider()

    st.markdown("### 📍 Location")

    city = st.text_input(
        "City Name",
        value="Karachi",
        placeholder="Enter city name",
    )

    if st.button(
        "↻ Refresh Live Data",
        use_container_width=True,
    ):

        load_live_data.clear()

        st.session_state.pop(
            "live_api_status",
            None,
        )

        st.session_state.pop(
            "live_api_city",
            None,
        )

        st.rerun()

    st.divider()

    st.markdown("### System Status")

    if get_current_weather is None:

        st.error("OpenWeather API import failed")

    elif (
        st.session_state.get("live_api_status") == "success"
        and st.session_state.get("live_api_city") == city.strip()
    ):

        st.success("Live weather connected")

    elif (
        st.session_state.get("live_api_status") == "error"
        and st.session_state.get("live_api_city") == city.strip()
    ):

        st.error("Live weather unavailable")

    else:

        st.info("OpenWeather API ready")

    if generate_aqi_forecast is None:
        st.warning("AQI forecast backend unavailable")
    else:
        st.success("AQI forecast backend ready")

    st.caption("Data cache: 5 minutes")

    st.divider()

    st.caption("AtmosAI · Weather & AQI Forecasting")


# =========================================================
# MAIN HEADER
# =========================================================

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.title("Weather Dashboard")

    st.caption(
        "Intelligent weather and air quality monitoring"
    )

with header_col2:

    st.markdown(
        f"### 📍 {escape(city or 'Select city')}",
        unsafe_allow_html=True,
    )

st.divider()


# =========================================================
# PAGE 1: WEATHER OVERVIEW
# =========================================================

if page == "Weather Overview":

    section_heading(
        "🌤️ Weather Overview",
        "Live weather conditions and air quality information.",
    )

    if not city.strip():
        st.warning("Please enter a city name.")
        st.stop()

    try:

        with st.spinner("Fetching live weather data..."):

            weather, air = load_live_data(city.strip())

        st.session_state["live_api_status"] = "success"
        st.session_state["live_api_city"] = city.strip()

        main_weather = weather.get("main", {})

        temperature = main_weather.get("temp", "N/A")
        feels_like = main_weather.get("feels_like", "N/A")
        humidity = main_weather.get("humidity", "N/A")

        condition = weather.get(
            "weather", [{}]
        )[0].get(
            "description", "Unknown"
        ).title()

        wind = weather.get("wind", {})

        wind_speed = wind.get("speed", "N/A")
        wind_direction = wind.get("deg", "N/A")

        aqi = air.get("main", {}).get("aqi", "N/A")

        pollutants = air.get("components", {})

        weather_icon = get_weather_icon(condition)

        aqi_label = AQI_LABELS.get(aqi, "Unavailable")
        aqi_color = AQI_COLORS.get(aqi, "#94A3B8")

        location = weather.get("name", city)

        country = weather.get("sys", {}).get("country", "")

        if country == "PK":
            country = "Pakistan"

        location_text = (
            f"{location}, {country}"
            if country
            else location
        )

        observation_time = datetime.fromtimestamp(
            air["dt"],
            tz=ZoneInfo("UTC"),
        ).astimezone(
            ZoneInfo("Asia/Karachi")
        )

        day_text = observation_time.strftime("%A")
        clock_text = observation_time.strftime("%I:%M %p")
        date_text = observation_time.strftime("%d %B %Y")

        # WEATHER CARD + METRICS

        hero_col, metrics_col = st.columns(
            [1.1, 2],
            gap="medium",
        )

        with hero_col:

            with st.container(border=True):

                st.markdown(
                    f"### {day_text} · {clock_text} PKT"
                )

                st.markdown(
                    f"📍 **{escape(location_text)}**",
                    unsafe_allow_html=True,
                )

                temp_col, icon_col = st.columns([2, 1])

                with temp_col:

                    st.markdown(
                        f"""
                        <h1 style="
                            font-size:60px;
                            color:#B8DCEB;
                        ">
                            {escape(str(temperature))}°C
                        </h1>
                        """,
                        unsafe_allow_html=True,
                    )

                    st.markdown(f"**{escape(condition)}**")

                with icon_col:

                    st.markdown(
                        f"""
                        <div style="
                            font-size:60px;
                            text-align:center;
                        ">
                            {escape(weather_icon)}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                st.divider()

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:

                    st.caption("Feels Like")
                    st.markdown(f"**{feels_like} °C**")

                    st.caption("Wind Speed")
                    st.markdown(f"**{wind_speed} m/s**")

                with detail_col2:

                    st.caption("Humidity")
                    st.markdown(f"**{humidity}%**")

                    st.caption("Wind Direction")
                    st.markdown(f"**{wind_direction}°**")

            st.caption(
                f"Last observation: {date_text} · "
                f"{clock_text} PKT"
            )

        with metrics_col:

            metric_col1, metric_col2, metric_col3 = st.columns(3)

            with metric_col1:

                show_metric(
                    "🌫️ Air Quality",
                    aqi,
                    aqi_label,
                )

            with metric_col2:

                show_metric(
                    "🌡️ Temperature",
                    f"{temperature} °C",
                )

            with metric_col3:

                show_metric(
                    "💧 Humidity",
                    f"{humidity}%",
                )

            st.markdown("<br>", unsafe_allow_html=True)

            metric_col4, metric_col5, metric_col6 = st.columns(3)

            with metric_col4:

                show_metric(
                    "🌧️ Precipitation",
                    "N/A",
                    "Current weather endpoint does not provide this value.",
                )

            with metric_col5:

                show_metric(
                    "☀️ UV Index",
                    "N/A",
                    "Current weather endpoint does not provide this value.",
                )

            with metric_col6:

                show_metric(
                    "💨 Wind Speed",
                    f"{wind_speed} m/s",
                )

        # AIR QUALITY ANALYTICS

        st.markdown("---")

        section_heading(
            "📊 Air Quality Analytics",
            "Explore current air pollutant concentrations.",
        )

        chart_col, aqi_col = st.columns([2, 1])

        with chart_col:

            with st.container(border=True):

                st.markdown("### Pollutant Concentrations")

                st.caption(
                    "Current pollutant concentrations in μg/m³"
                )

                if pollutants:

                    pollutant_df = pd.DataFrame(
                        [
                            {
                                "Pollutant": key.upper(),
                                "Concentration": value,
                            }
                            for key, value in pollutants.items()
                        ]
                    )

                    fig = px.bar(
                        pollutant_df,
                        x="Pollutant",
                        y="Concentration",
                        color="Pollutant",
                        text_auto=".2f",
                        color_discrete_sequence=[
                            "#B8DCEB",
                            "#9BC4DA",
                            "#87AFC5",
                            "#C6B6E5",
                            "#9C8BCB",
                            "#8BB9A8",
                            "#D9C39B",
                            "#A5A5B5",
                        ],
                    )

                    fig.update_traces(
                        marker_line_width=0,
                        textposition="outside",
                        cliponaxis=False,
                    )

                    fig.update_layout(
                        template="plotly_dark",
                        paper_bgcolor="#151922",
                        plot_bgcolor="#151922",
                        font_color="#DCE3EE",
                        showlegend=False,
                        height=350,
                        margin=dict(
                            l=10,
                            r=10,
                            t=25,
                            b=10,
                        ),
                        xaxis_title="",
                        yaxis_title="μg/m³",
                    )

                    fig.update_yaxes(
                        gridcolor="#29303B",
                        rangemode="tozero",
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        config={
                            "displayModeBar": False,
                            "responsive": True,
                        },
                    )

                else:

                    st.warning(
                        "Pollutant data is unavailable."
                    )

        with aqi_col:

            with st.container(border=True):

                st.markdown("### Air Quality Index")

                st.caption("Current air quality observation")

                st.markdown(
                    f"""
                    <h1 style="
                        color:{aqi_color};
                        font-size:65px;
                    ">
                        {escape(str(aqi))}
                    </h1>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown(
                    f"""
                    <span style="color:{aqi_color};font-weight:bold">
                        {escape(aqi_label)}
                    </span>
                    """,
                    unsafe_allow_html=True,
                )

                progress_value = (
                    aqi / 5
                    if isinstance(aqi, int)
                    else 0
                )

                st.progress(progress_value)

                st.divider()

                for level, label in AQI_LABELS.items():

                    color = AQI_COLORS[level]

                    st.markdown(
                        f"""
                        <span style="color:{color}">●</span>
                        {escape(label)} — {level}
                        """,
                        unsafe_allow_html=True,
                    )

        st.info(
            "Displayed values are live observations, "
            "not ML predictions."
        )

    except Exception as error:

        st.session_state["live_api_status"] = "error"
        st.session_state["live_api_city"] = city.strip()

        st.error(
            "Unable to load live weather data. "
            "Please check your API key, internet connection, "
            "and city name."
        )

        with st.expander("Technical Error Details"):

            st.code(str(error))


# =========================================================
# PAGE 2: 24-HOUR FORECAST
# =========================================================

elif page == "24-Hour Forecast":

    st.title("🕒 24-Hour Weather Forecast")
    st.caption("Temperature and rainfall forecast for the next 24 hours.")

    try:
        with st.spinner("Fetching 24-hour weather forecast..."):

            forecast_data = get_weather_forecast(city)

        forecast_list = forecast_data.get("list", [])

        if not forecast_list:
            st.warning("No forecast data available.")

        else:
            df = pd.DataFrame([
                {
                    "Time": pd.to_datetime(item["dt"], unit="s", utc=True)
                                .tz_convert("Asia/Karachi"),
                    "Temperature (°C)": item["main"]["temp"],
                    "Rainfall (mm)": item.get("rain", {}).get("3h", 0),
                    "Rain Probability (%)": item.get("pop", 0) * 100
                }
                for item in forecast_list[:8]
            ])

            st.success("24-hour forecast loaded successfully.")

            st.caption(
                "Source: OpenWeather | Forecast interval: 3 hours"
            )

            # Temperature
            st.subheader("🌡️ Temperature Prediction")

            temp_fig = px.line(
                df,
                x="Time",
                y="Temperature (°C)",
                markers=True,
                title="Temperature — Next 24 Hours"
            )

            temp_fig.update_layout(
                template="plotly_dark",
                height=400
            )

            st.plotly_chart(
                temp_fig,
                use_container_width=True
            )

            # Rainfall
            st.subheader("🌧️ Rainfall Prediction")

            rain_fig = px.bar(
                df,
                x="Time",
                y="Rainfall (mm)",
                title="Expected Rainfall — Next 24 Hours"
            )

            rain_fig.update_layout(
                template="plotly_dark",
                height=350
            )

            st.plotly_chart(
                rain_fig,
                use_container_width=True
            )

            # Rain probability
            st.subheader("🌦️ Rain Probability")

            probability_fig = px.line(
                df,
                x="Time",
                y="Rain Probability (%)",
                markers=True,
                title="Probability of Rain"
            )

            probability_fig.update_layout(
                template="plotly_dark",
                height=350
            )

            st.plotly_chart(
                probability_fig,
                use_container_width=True
            )

            # Hourly forecast table (3-hour intervals)
            st.subheader("📋 Forecast Details")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

    except Exception as error:

        st.error("Unable to load weather forecast.")

        with st.expander("Technical Error"):
            st.code(str(error))
# =========================================================
# PAGE 3: AI WEATHER REPORT
# =========================================================

elif page == "AI Weather Report":

    section_heading(
        "✨ AI Weather Report",
        "AI-generated weather insights and recommendations.",
    )

    if st.button("Generate Weather Report"):

        st.info(
            "The AI report backend is not connected yet. "
            "We will connect your existing Ollama report module "
            "in a future integration step."
        )

    empty_state(
        "AI report integration is pending.",
        "This page will display the report generated by "
        "your local Ollama or LLM backend.",
        "✨",
    )


# =========================================================
# PAGE 4: AGENT ACTIVITY
# =========================================================

elif page == "Agent Activity":

    section_heading(
        "🤖 Agent Activity",
        "Monitor Forecast, Alert, Report and Drift Agents.",
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        show_metric("🌤️ Forecast Agent", "Pending")

    with col2:
        show_metric("🔔 Alert Agent", "Pending")

    with col3:
        show_metric("📝 Report Agent", "Pending")

    with col4:
        show_metric("🔍 Drift Agent", "Pending")

    empty_state(
        "LangGraph agent activity is not connected yet.",
        "Agent execution logs and decisions will be displayed "
        "after integration.",
        "🤖",
    )


# =========================================================
# PAGE 5: DATA ANALYTICS
# =========================================================

elif page == "Data Analytics":

    section_heading(
        "📊 Data Analytics",
        "Explore historical weather and AQI datasets.",
    )

    empty_state(
        "Historical analytics integration is pending.",
        "Historical dataset trends, distributions, and "
        "correlations will be displayed here.",
        "📊",
    )


# =========================================================
# PAGE 6: MODEL PERFORMANCE
# =========================================================

elif page == "Model Performance":

    section_heading(
        "📈 Model Performance",
        "Evaluate models using RMSE, MAE, and R².",
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        show_metric("RMSE", "—")

    with col2:
        show_metric("MAE", "—")

    with col3:
        show_metric("R² Score", "—")

    empty_state(
        "Model evaluation metrics are not connected yet.",
        "Actual model performance results will be displayed "
        "after evaluation integration.",
        "📈",
    )


# =========================================================
# PAGE 7: EXPLAINABLE AI
# =========================================================

elif page == "Explainable AI":

    section_heading(
        "🧠 Explainable AI",
        "Understand the features influencing predictions.",
    )

    empty_state(
        "SHAP and LIME integration is pending.",
        "Feature importance and model explanations "
        "will be displayed here.",
        "🧠",
    )


# =========================================================
# PAGE 8: DRIFT MONITORING
# =========================================================

elif page == "Drift Monitoring":

    section_heading(
        "🔍 Drift Monitoring",
        "Monitor data drift and model drift.",
    )

    col1, col2 = st.columns(2)

    with col1:
        show_metric("Data Drift", "—")

    with col2:
        show_metric("Model Drift", "—")

    empty_state(
        "Drift monitoring is not connected yet.",
        "Actual drift scores and monitoring events "
        "will be displayed here.",
        "🔍",
    )


# =========================================================
# PAGE 9: SYSTEM LOGS
# =========================================================

elif page == "System Logs":

    section_heading(
        "📜 System Logs",
        "Review forecast records and agent decisions.",
    )

    empty_state(
        "System logs backend is not connected yet.",
        "Actual system events and agent decisions "
        "will be displayed here.",
        "📜",
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

footer_col1, footer_col2 = st.columns(2)

with footer_col1:

    st.caption(
        "AtmosAI — Intelligent Weather & AQI Forecasting"
    )

with footer_col2:

    st.caption(
        "Powered by Python · Streamlit · OpenWeather"
    )