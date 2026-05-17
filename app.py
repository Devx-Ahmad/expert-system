import collections, collections.abc
collections.Mapping = collections.abc.Mapping
collections.Callable = collections.abc.Callable
collections.MutableMapping = collections.abc.MutableMapping

import streamlit as st
import streamlit.components.v1 as components
from weather_api import fetch_weather, fetch_forecast
from knowledge_base import match_profile
from expert_system import get_alerts
from ui_components import (
    inject_base_css, render_header, render_search,
    render_weather_hero, render_stats, render_alerts,
    render_outfit_section, render_forecast_strip,
    render_tips_grid, render_footer
)
from theme_engine import get_theme

st.set_page_config(
    page_title="Atmosfera — Weather Advisor",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── Session State ─────────────────────────────
if "weather" not in st.session_state:
    st.session_state.weather = None
if "forecast" not in st.session_state:
    st.session_state.forecast = None
if "search_done" not in st.session_state:
    st.session_state.search_done = False

# ── Base CSS + Dynamic Theme ──────────────────
condition = st.session_state.weather["condition"] if st.session_state.weather else "clear sky"
theme = get_theme(condition)
inject_base_css(theme)

# ── Header ────────────────────────────────────
render_header(theme)

# ── Search ────────────────────────────────────
city, searched = render_search()

if searched:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner(""):
            w = fetch_weather(city.strip())
            f = fetch_forecast(city.strip())
        if w["ok"]:
            st.session_state.weather = w
            st.session_state.forecast = f
            st.session_state.search_done = True
            st.rerun()
        else:
            st.error(w["error"])

# ── Results ───────────────────────────────────
w = st.session_state.weather
f = st.session_state.forecast

if w:
    profile, score = match_profile(w["condition"], w["temp"], w["wind_kmh"], w["humidity"])
    alerts = get_alerts(w["temp"], w["humidity"], w["wind_kmh"], w["condition"])
    location = f"{w['city']}, {w['country']}" if w.get("country") else w["city"]

    render_weather_hero(w, location, theme)
    render_stats(w, theme)

    if alerts:
        render_alerts(alerts, theme)

    render_outfit_section(profile, theme)

    if f and f.get("ok"):
        render_forecast_strip(f["days"], theme)

    render_tips_grid(profile, theme)

render_footer(theme)
