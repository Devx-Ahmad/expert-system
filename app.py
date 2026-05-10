import collections
import collections.abc
collections.Mapping = collections.abc.Mapping
collections.Callable = collections.abc.Callable
collections.MutableMapping = collections.abc.MutableMapping

import streamlit as st
import requests
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from experta import *

# ── Page Setup ────────────────────────────────────────────────
st.set_page_config(page_title="Weather Advisor", page_icon="🌤️", layout="centered")


# ═══════════════════════════════════════════════
#  EXPERT SYSTEM (Experta)
# ═══════════════════════════════════════════════
class WeatherFact(Fact):
    temp      = Field(float, mandatory=True)
    humidity  = Field(float, mandatory=True)
    wind      = Field(float, mandatory=True)
    condition = Field(str,   mandatory=True)

class WeatherExpert(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.alerts = []

    @Rule(WeatherFact(temp=P(lambda t: t >= 38)))
    def extreme_heat(self):
        self.alerts.append("Extreme heat — avoid outdoors between 11am and 4pm")

    @Rule(WeatherFact(temp=P(lambda t: t <= 0)))
    def freezing(self):
        self.alerts.append("Freezing — wear thermal layers and cover all exposed skin")

    @Rule(WeatherFact(temp=P(lambda t: 0 < t <= 8)))
    def very_cold(self):
        self.alerts.append("Very cold — double-layer insulation recommended")

    @Rule(WeatherFact(humidity=P(lambda h: h >= 80), temp=P(lambda t: t >= 26)))
    def humid_heat(self):
        self.alerts.append("High humidity — choose moisture-wicking or linen fabrics")

    @Rule(WeatherFact(wind=P(lambda w: w >= 50)))
    def strong_wind(self):
        self.alerts.append("Strong winds — secure loose items, avoid umbrellas")

    @Rule(WeatherFact(condition=P(lambda c: any(x in c.lower() for x in ["storm", "thunder"]))))
    def storm(self):
        self.alerts.append("Thunderstorm — stay indoors, unplug electronics")

    @Rule(WeatherFact(condition=P(lambda c: "snow" in c.lower())))
    def snow(self):
        self.alerts.append("Snowfall — wear waterproof boots, drive carefully")

    @Rule(WeatherFact(condition=P(lambda c: "fog" in c.lower())))
    def fog(self):
        self.alerts.append("Fog — use headlights, reduce driving speed")

def get_alerts(temp, humidity, wind, condition):
    engine = WeatherExpert()
    engine.reset()
    engine.declare(WeatherFact(
        temp=float(temp), humidity=float(humidity),
        wind=float(wind), condition=str(condition)
    ))
    engine.run()
    return engine.alerts


# ═══════════════════════════════════════════════
#  KNOWLEDGE BASE — TF-IDF MATCHING
# ═══════════════════════════════════════════════
@st.cache_data
def load_data():
    return pd.read_csv("weather_dataset_new.csv")

df = load_data()

def enrich_query(condition, temp, wind, humidity):
    c = condition.lower()
    tags = [condition]

    # Temperature is the primary signal — repeated 3x to dominate TF-IDF scoring
    if temp >= 40:
        t = ["blazing", "scorching", "hot", "intense heat", "desert", "sunny"]
        tags += t * 3
    elif temp >= 35:
        t = ["scorching", "hot", "sunny", "blazing", "clear sky"]
        tags += t * 3
    elif temp >= 28:
        if humidity >= 70:
            t = ["humid", "tropical", "hot", "sticky", "muggy"]
        else:
            t = ["warm", "pleasant", "sunny", "mild", "comfortable"]
        tags += t * 3
    elif temp >= 22:
        t = ["warm", "pleasant", "sunny", "comfortable", "mild"]
        tags += t * 3
    elif temp >= 14:
        t = ["cloudy", "breezy", "cool", "mild"]
        tags += t * 2
    elif temp >= 8:
        t = ["cool", "chilly", "autumn", "crisp", "cold"]
        tags += t * 3
    elif temp >= 1:
        t = ["cold", "winter", "frost", "chilly", "below 10"]
        tags += t * 3
    elif temp > -10:
        t = ["freezing", "arctic", "bitter cold", "ice", "frost", "below zero"]
        tags += t * 3
    else:
        t = ["polar", "arctic", "extreme cold", "tundra", "sub-zero", "blizzard"]
        tags += t * 3

    # Condition keywords — added once, secondary to temperature
    if any(x in c for x in ["thunderstorm", "lightning", "storm"]):
        tags += ["thunderstorm", "lightning", "storm", "dangerous", "extreme weather", "strong winds"]
    elif any(x in c for x in ["snow", "blizzard", "sleet"]):
        tags += ["snowy", "snowfall", "snow", "white", "winter"]
    elif any(x in c for x in ["fog", "mist", "haze"]):
        tags += ["foggy", "misty", "haze", "low visibility"]
    elif any(x in c for x in ["heavy rain", "heavy intensity", "extreme rain", "shower rain", "torrential"]):
        tags += ["heavy rain", "pouring", "downpour", "monsoon"]
    elif any(x in c for x in ["rain", "drizzle", "light rain", "moderate rain"]):
        tags += ["light rain", "drizzle", "wet", "shower"]
    elif any(x in c for x in ["cloud", "overcast", "broken"]) and temp >= 14:
        tags += ["cloudy", "overcast", "grey", "breezy"]
    elif any(x in c for x in ["clear", "sunny", "sun"]) and temp >= 14:
        tags += ["sunny", "clear sky"]

    # Wind boost
    if wind >= 30:
        tags += ["windy", "gusty", "gale force", "strong wind"] * 2

    # Humidity boost for tropical
    if humidity >= 80 and temp >= 26:
        tags += ["humid", "tropical", "muggy", "sticky", "monsoon"] * 2

    return " ".join(tags)

def match_profile(condition, temp, wind, humidity):
    query  = enrich_query(condition, temp, wind, humidity)
    corpus = df["keywords"].tolist()
    vec    = TfidfVectorizer()
    matrix = vec.fit_transform([query] + corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    idx    = scores.argmax()
    return df.iloc[idx], round(float(scores[idx]), 2)


# ═══════════════════════════════════════════════
#  WEATHER API
# ═══════════════════════════════════════════════
API_KEY = "ba714050d5c18c830342be2add513d04"

def fetch_weather(city):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        r   = requests.get(url, timeout=10)
        if r.status_code == 200:
            d = r.json()
            return {
                "ok":         True,
                "city":       d["name"],
                "country":    d["sys"]["country"],
                "temp":       round(d["main"]["temp"], 1),
                "feels_like": round(d["main"]["feels_like"], 1),
                "humidity":   d["main"]["humidity"],
                "wind_kmh":   round(d["wind"]["speed"] * 3.6, 1),
                "condition":  d["weather"][0]["description"],
            }
        errors = {401: "API key not active yet (takes ~2 hours after creation).", 404: f"City '{city}' not found."}
        return {"ok": False, "error": errors.get(r.status_code, f"Error {r.status_code}")}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ═══════════════════════════════════════════════
#  SESSION STATE
# ═══════════════════════════════════════════════
if "weather" not in st.session_state:
    st.session_state.weather = None


# ═══════════════════════════════════════════════
#  CSS — Sleek Weather UI
# ═══════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Serif+Display&display=swap');

html, body { margin: 0; padding: 0; }

.stApp {
    font-family: 'DM Sans', sans-serif;
    background-image:
        linear-gradient(to bottom, rgba(5,8,15,0.72) 0%, rgba(5,8,15,0.88) 100%),
        url('https://images.unsplash.com/photo-1504608524841-42584120d693?w=1600&q=80');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: #e8eaf0;
    min-height: 100vh;
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 4rem 2rem 6rem; max-width: 660px; margin: auto; }

/* ── Header ── */
.header { margin-bottom: 3rem; }
.header-label {
    font-size: 0.65rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.5rem;
}
.header h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 2.8rem;
    font-weight: 400;
    color: #fff;
    margin: 0;
    line-height: 1.1;
}
.header p {
    color: rgba(255,255,255,0.3);
    font-size: 0.82rem;
    margin-top: 0.6rem;
    font-weight: 300;
}

/* ── Search ── */
div[data-testid="stTextInput"] input {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 8px !important;
    color: #fff !important;
    font-size: 0.95rem !important;
    padding: 0.85rem 1.2rem !important;
    font-family: 'DM Sans', sans-serif !important;
    transition: border-color 0.2s !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: rgba(255,255,255,0.3) !important;
    outline: none !important;
    box-shadow: none !important;
}
div[data-testid="stTextInput"] input::placeholder { color: rgba(255,255,255,0.2) !important; }

/* ── Button ── */
.stButton > button {
    background: #fff !important;
    color: #0a0e18 !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    padding: 0.85rem 1rem !important;
    width: 100% !important;
    white-space: nowrap !important;
    transition: opacity 0.2s !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
label { display: none !important; }

/* ── Hero Card ── */
.weather-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 2.5rem 2rem;
    margin: 2.5rem 0 1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
}
.weather-left { flex: 1; }
.weather-emoji { font-size: 4.5rem; line-height: 1; }
.weather-temp {
    font-family: 'DM Serif Display', serif;
    font-size: 5.5rem;
    font-weight: 400;
    color: #fff;
    line-height: 1;
    letter-spacing: -2px;
}
.weather-city {
    font-size: 1rem;
    color: rgba(255,255,255,0.5);
    font-weight: 400;
    margin-top: 0.5rem;
}
.weather-cond {
    font-size: 0.78rem;
    color: rgba(255,255,255,0.3);
    text-transform: capitalize;
    margin-top: 0.2rem;
    letter-spacing: 0.5px;
}

/* ── Stats ── */
.stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.6rem;
    margin-bottom: 1.2rem;
}
.stat {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 1rem 0.8rem;
    text-align: center;
}
.stat-val { font-size: 1.3rem; font-weight: 500; color: #fff; }
.stat-label { font-size: 0.6rem; color: rgba(255,255,255,0.3); text-transform: uppercase; letter-spacing: 1.5px; margin-top: 0.3rem; }

/* ── Section ── */
.section {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 0.6rem;
}
.section-title {
    font-size: 0.6rem;
    font-weight: 600;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.85rem;
}

/* ── Alert ── */
.alert {
    background: rgba(234,179,8,0.1);
    border: 1px solid rgba(234,179,8,0.2);
    border-radius: 8px;
    padding: 0.6rem 1rem;
    color: #fbbf24;
    font-size: 0.82rem;
    margin-bottom: 0.4rem;
}

/* ── Outfit Tags ── */
.outfit-grid { display: flex; flex-wrap: wrap; gap: 0.5rem; }
.outfit-tag {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 6px;
    padding: 0.45rem 0.85rem;
    font-size: 0.78rem;
    color: rgba(255,255,255,0.7);
}
.outfit-tag b {
    color: rgba(255,255,255,0.3);
    font-weight: 500;
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-right: 0.3rem;
}

/* ── Tip List ── */
.tip-list { list-style: none; padding: 0; margin: 0; }
.tip-list li {
    font-size: 0.82rem;
    color: rgba(255,255,255,0.45);
    padding: 0.4rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    line-height: 1.55;
    font-weight: 300;
}
.tip-list li:last-child { border-bottom: none; }

/* ── Vibe ── */
.vibe-text {
    font-style: italic;
    color: rgba(255,255,255,0.35);
    font-size: 0.88rem;
    line-height: 1.8;
    border-left: 1px solid rgba(255,255,255,0.15);
    padding-left: 1rem;
    font-weight: 300;
}

/* Style Note */
.style-note {
    font-size: 0.75rem;
    color: rgba(255,255,255,0.25);
    margin-top: 0.8rem;
    font-style: italic;
    font-weight: 300;
}

/* Warning */
.warning-box {
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.18);
    border-radius: 8px;
    padding: 0.65rem 1rem;
    color: #f87171;
    font-size: 0.82rem;
    margin-top: 0.5rem;
}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
#  UI — HEADER
# ═══════════════════════════════════════════════
st.markdown("""
<div class="header">
    <div class="header-label">Weather Advisor</div>
    <h1>What should you<br>wear today?</h1>
    <p>Search any city for live outfit & travel recommendations</p>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════
#  UI — SEARCH INPUT (City Only)
# ═══════════════════════════════════════════════
col1, col2 = st.columns([4, 1])
with col1:
    city = st.text_input("City", placeholder="Enter city — Lahore, London, Tokyo…", label_visibility="collapsed")
with col2:
    search = st.button("Search", use_container_width=True)

if search:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner("Fetching weather…"):
            result = fetch_weather(city.strip())
        if result["ok"]:
            st.session_state.weather = result
        else:
            st.error(result["error"])


# ═══════════════════════════════════════════════
#  UI — RESULTS
# ═══════════════════════════════════════════════
w = st.session_state.weather

if w:
    profile, score = match_profile(w["condition"], w["temp"], w["wind_kmh"], w["humidity"])
    alerts         = get_alerts(w["temp"], w["humidity"], w["wind_kmh"], w["condition"])
    location       = f"{w['city']}, {w['country']}" if w.get("country") else w["city"]
    emoji          = str(profile.get("emoji", "🌤️"))

    # Weather hero
    st.markdown(f"""
    <div class="weather-card">
        <div class="weather-left">
            <div class="weather-temp">{w['temp']}°</div>
            <div class="weather-city">{location}</div>
            <div class="weather-cond">{w['condition']}</div>
        </div>
        <div class="weather-emoji">{emoji}</div>
    </div>
    """, unsafe_allow_html=True)

    # Stats
    st.markdown(f"""
    <div class="stats">
        <div class="stat"><div class="stat-val">{w['feels_like']}°</div><div class="stat-label">Feels Like</div></div>
        <div class="stat"><div class="stat-val">{w['humidity']}%</div><div class="stat-label">Humidity</div></div>
        <div class="stat"><div class="stat-val">{w['wind_kmh']}</div><div class="stat-label">Wind km/h</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Expert alerts
    if alerts:
        st.markdown('<div class="section"><div class="section-title">Expert Alerts</div>', unsafe_allow_html=True)
        for a in alerts:
            st.markdown(f'<div class="alert"><span>⚠️</span>{a}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Outfit
    outfit_fields = [
        ("outfit_top", "Top"), ("outfit_bottom", "Bottom"),
        ("outfit_footwear", "Shoes"), ("outfit_layer", "Layer"),
        ("accessories", "Acc"),
    ]
    tags = ""
    for key, label in outfit_fields:
        val = str(profile.get(key, "")).strip()
        if val and val != "nan":
            tags += f'<div class="outfit-tag"><b>{label}</b> {val}</div>'

    style = str(profile.get("outfit_style_note", "")).strip()
    style_html = f'<div class="style-note">💡 {style}</div>' if style and style != "nan" else ""

    st.markdown(f"""
    <div class="section">
        <div class="section-title">What to Wear</div>
        <div class="outfit-grid">{tags}</div>
        {style_html}
    </div>
    """, unsafe_allow_html=True)

    # Vibe
    vibe = str(profile.get("place_vibe", "")).strip()
    if vibe and vibe != "nan":
        st.markdown(f"""
        <div class="section">
            <div class="section-title">Atmosphere</div>
            <div class="vibe-text">"{vibe}"</div>
        </div>
        """, unsafe_allow_html=True)

    # Tips
    col1, col2 = st.columns(2)

    with col1:
        travel = [t.strip() for t in str(profile.get("travel_tips","")).split(";") if t.strip() and t.strip() != "nan"]
        if travel:
            items = "".join(f"<li>{t}</li>" for t in travel)
            st.markdown(f'<div class="section"><div class="section-title">Travel Tips</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

        food = [f.strip() for f in str(profile.get("food_drink_tips","")).split(".") if len(f.strip()) > 5]
        if food:
            items = "".join(f"<li>{f}.</li>" for f in food)
            st.markdown(f'<div class="section"><div class="section-title">Food & Drink</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

    with col2:
        activities = [b.strip() for b in str(profile.get("best_activities","")).split(";") if b.strip() and b.strip() != "nan"]
        if activities:
            items = "".join(f"<li>{b}</li>" for b in activities)
            st.markdown(f'<div class="section"><div class="section-title">Best Activities</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

        health = [h.strip() for h in str(profile.get("health_tips","")).split(".") if len(h.strip()) > 5]
        if health:
            items = "".join(f"<li>{h}.</li>" for h in health)
            st.markdown(f'<div class="section"><div class="section-title">Health Tips</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

    # Avoid
    avoid = [a.strip() for a in str(profile.get("avoid_activities","")).split(";") if a.strip() and a.strip() != "nan"]
    if avoid:
        items = "".join(f"<li>{a}</li>" for a in avoid)
        st.markdown(f'<div class="section"><div class="section-title">Avoid Today</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

    # Warning
    warning = str(profile.get("warning","")).strip()
    if warning and warning not in ("nan","No warnings — enjoy the day!","No warnings — comfortable conditions."):
        st.markdown(f'<div class="warning-box">🚨 {warning}</div>', unsafe_allow_html=True)
