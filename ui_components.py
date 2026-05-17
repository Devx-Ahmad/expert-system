"""
ui_components.py — All rendering functions + injected CSS/JS for Atmosfera.
"""

import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime
import base64
from pathlib import Path


def _get_bg_image_base64(theme_key: str) -> str:
    """Return base64-encoded background image based on weather condition."""
    IMAGE_MAP = {
        "sunny": "sun.jpg",
        "partly_cloudy": "partial_cloudy.jpg",
        "cloudy": "cloudy.jpg",
        "rain": "rain.jpg",
        "heavy_rain": "rain.jpg",
        "storm": "storm.jpg",
        "snow": "snow.jpg",
        "fog": "fog.jpg",
        "default": "cold.jpg",
    }
    filename = IMAGE_MAP.get(theme_key, "sun.jpg")
    img_path = Path(__file__).parent / "Images" / filename
    if img_path.exists():
        data = img_path.read_bytes()
        return base64.b64encode(data).decode()
    return ""


# ══════════════════════════════════════════════════════════════
#  BASE CSS — Injected once on every load
# ══════════════════════════════════════════════════════════════

def inject_base_css(theme: dict):
    accent        = theme["accent"]
    accent2       = theme["accent2"]
    accent_rgb    = theme["accent_rgb"]
    bg_gradient   = theme["bg_gradient"]
    card_bg       = theme["card_bg"]
    card_border   = theme["card_border"]
    text_primary  = theme["text_primary"]
    text_secondary= theme["text_secondary"]
    text_muted    = theme["text_muted"]
    glow_color    = theme["glow_color"]
    btn_bg        = theme["btn_bg"]
    btn_text      = theme["btn_text"]
    font_display  = theme["font_display"]
    font_body     = theme["font_body"]
    anim_bg       = theme["animated_bg"]

    # Animated background art per condition
    animated_bg_css = _get_animated_bg_css(theme)
    bg_image_b64 = _get_bg_image_base64(theme["key"])

    # Background image CSS
    bg_image_css = ""
    if bg_image_b64:
        bg_image_css = f"""
/* ── Weather Background Image ── */
.weather-bg-image {{
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image: url('data:image/jpeg;base64,{bg_image_b64}');
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  opacity: 0.2;
  filter: blur(2px) saturate(1.4);
  animation: bgZoom 30s ease-in-out infinite alternate;
}}
@keyframes bgZoom {{
  0%   {{ transform: scale(1); }}
  100% {{ transform: scale(1.08); }}
}}
"""

    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Syne:wght@400;500;600;700;800&family=DM+Sans:wght@200;300;400;500;600&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

:root {{
  --accent:        {accent};
  --accent2:       {accent2};
  --accent-rgb:    {accent_rgb};
  --bg:            {bg_gradient};
  --card-bg:       {card_bg};
  --card-border:   {card_border};
  --text:          {text_primary};
  --text-sub:      {text_secondary};
  --text-muted:    {text_muted};
  --glow:          {glow_color};
  --btn-bg:        {btn_bg};
  --btn-text:      {btn_text};
}}

/* ── Reset & Base ── */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ scroll-behavior: smooth; }}

#MainMenu, footer, header, [data-testid="stToolbar"],
[data-testid="collapsedControl"] {{ display: none !important; }}

.stApp {{
  font-family: 'DM Sans', sans-serif;
  background: {bg_gradient};
  background-attachment: fixed;
  color: var(--text);
  min-height: 100vh;
  overflow-x: hidden;
  position: relative;
}}

{bg_image_css}

/* ── Aurora glow layer ── */
.stApp::before {{
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  {animated_bg_css}
}}

/* ── Floating particle dots ── */
.stApp::after {{
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  background-image:
    radial-gradient(1.5px 1.5px at 10% 20%, rgba(var(--accent-rgb), 0.15) 50%, transparent 50%),
    radial-gradient(1px 1px at 30% 60%, rgba(var(--accent-rgb), 0.1) 50%, transparent 50%),
    radial-gradient(2px 2px at 55% 15%, rgba(var(--accent-rgb), 0.12) 50%, transparent 50%),
    radial-gradient(1px 1px at 70% 75%, rgba(var(--accent-rgb), 0.08) 50%, transparent 50%),
    radial-gradient(1.5px 1.5px at 85% 35%, rgba(var(--accent-rgb), 0.1) 50%, transparent 50%),
    radial-gradient(1px 1px at 45% 85%, rgba(var(--accent-rgb), 0.06) 50%, transparent 50%),
    radial-gradient(2px 2px at 20% 45%, rgba(var(--accent-rgb), 0.08) 50%, transparent 50%),
    radial-gradient(1px 1px at 90% 55%, rgba(var(--accent-rgb), 0.1) 50%, transparent 50%);
  animation: particleDrift 20s ease-in-out infinite alternate;
}}

@keyframes particleDrift {{
  0%   {{ transform: translateY(0) translateX(0); }}
  25%  {{ transform: translateY(-8px) translateX(5px); }}
  50%  {{ transform: translateY(-3px) translateX(-3px); }}
  75%  {{ transform: translateY(-12px) translateX(8px); }}
  100% {{ transform: translateY(-5px) translateX(-5px); }}
}}

.block-container {{
  position: relative;
  z-index: 1;
  max-width: 900px;
  margin: 0 auto;
  padding: 3rem 2rem 8rem;
}}

/* ── Input ── */
div[data-testid="stTextInput"] > div {{
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}}
div[data-testid="stTextInput"] > div > div {{
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}}
div[data-testid="stTextInput"] input {{
  background: rgba(255,255,255,0.04) !important;
  border: 1.5px solid rgba(var(--accent-rgb), 0.15) !important;
  border-radius: 14px !important;
  color: var(--text) !important;
  font-size: 1.05rem !important;
  font-family: 'DM Sans', sans-serif !important;
  padding: 1.1rem 1.6rem !important;
  transition: border-color 0.3s ease, box-shadow 0.3s ease, background 0.3s ease !important;
  caret-color: var(--accent) !important;
  backdrop-filter: blur(20px) !important;
  -webkit-backdrop-filter: blur(20px) !important;
  outline: none !important;
}}
div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextInput"] input:focus-visible,
div[data-testid="stTextInput"] input:active {{
  border-color: rgba(var(--accent-rgb), 0.4) !important;
  box-shadow: 0 0 0 2px rgba(var(--accent-rgb), 0.1) !important;
  outline: none !important;
  background: rgba(255,255,255,0.06) !important;
}}
div[data-testid="stTextInput"] input:hover {{
  border-color: rgba(var(--accent-rgb), 0.25) !important;
}}
div[data-testid="stTextInput"] input::placeholder {{ color: var(--text-muted) !important; }}
div[data-testid="stTextInput"] label {{ display: none !important; }}
div[data-testid="stTextInput"] * {{ outline: none !important; }}

/* ── Button ── */
.stButton > button {{
  background: var(--btn-bg) !important;
  color: var(--btn-text) !important;
  border: none !important;
  border-radius: 16px !important;
  font-family: 'DM Sans', sans-serif !important;
  font-size: 0.95rem !important;
  font-weight: 600 !important;
  letter-spacing: 0.5px !important;
  padding: 1.1rem 1.6rem !important;
  width: 100% !important;
  transition: all 0.35s cubic-bezier(.16,1,.3,1) !important;
  position: relative !important;
  overflow: hidden !important;
  box-shadow: 0 4px 15px rgba(var(--accent-rgb), 0.2) !important;
}}
.stButton > button::before {{
  content: '' !important;
  position: absolute !important;
  top: 50% !important;
  left: 50% !important;
  width: 0 !important;
  height: 0 !important;
  background: rgba(255,255,255,0.2) !important;
  border-radius: 50% !important;
  transform: translate(-50%, -50%) !important;
  transition: width 0.6s, height 0.6s !important;
}}
.stButton > button:hover::before {{
  width: 300px !important;
  height: 300px !important;
}}
.stButton > button::after {{
  content: '' !important;
  position: absolute !important;
  inset: 0 !important;
  background: linear-gradient(135deg, rgba(255,255,255,0.15) 0%, transparent 50%) !important;
  opacity: 0 !important;
  transition: opacity 0.3s !important;
}}
.stButton > button:hover {{
  transform: translateY(-2px) scale(1.02) !important;
  box-shadow: 0 12px 35px rgba(var(--accent-rgb), 0.4), 0 0 20px rgba(var(--accent-rgb), 0.15) !important;
}}
.stButton > button:hover::after {{ opacity: 1 !important; }}
.stButton > button:active {{ transform: translateY(0) scale(0.98) !important; }}

/* ── Scrollbar ── */
::-webkit-scrollbar {{ width: 4px; height: 4px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: rgba(var(--accent-rgb),0.3); border-radius: 4px; }}

/* ── Spinner ── */
[data-testid="stSpinner"] {{ color: var(--accent) !important; }}

/* ── Shimmer effect ── */
@keyframes shimmer {{
  0%   {{ background-position: -200% 0; }}
  100% {{ background-position: 200% 0; }}
}}

/* ── Staggered fade-up animation ── */
@keyframes fadeUp {{
  from {{ opacity: 0; transform: translateY(30px) scale(0.97); }}
  to   {{ opacity: 1; transform: translateY(0) scale(1); }}
}}
.fade-up {{ animation: fadeUp 0.7s cubic-bezier(.16,1,.3,1) both; }}
.delay-1 {{ animation-delay: 0.08s; }}
.delay-2 {{ animation-delay: 0.16s; }}
.delay-3 {{ animation-delay: 0.24s; }}
.delay-4 {{ animation-delay: 0.32s; }}
.delay-5 {{ animation-delay: 0.4s; }}
.delay-6 {{ animation-delay: 0.48s; }}

/* ── Scale-in animation ── */
@keyframes scaleIn {{
  from {{ opacity: 0; transform: scale(0.85); }}
  to   {{ opacity: 1; transform: scale(1); }}
}}

/* ── Glow pulse animation ── */
@keyframes glowPulse {{
  0%, 100% {{ box-shadow: 0 0 20px rgba(var(--accent-rgb), 0.05); }}
  50%       {{ box-shadow: 0 0 40px rgba(var(--accent-rgb), 0.12); }}
}}

/* ── Rain animation ── */
@keyframes rainFall {{
  from {{ transform: translateY(-100px); opacity: 0.6; }}
  to   {{ transform: translateY(110vh); opacity: 0; }}
}}
/* ── Snow animation ── */
@keyframes snowFall {{
  0%   {{ transform: translateY(-20px) translateX(0); opacity: 0.8; }}
  50%  {{ transform: translateY(50vh) translateX(30px); opacity: 0.5; }}
  100% {{ transform: translateY(110vh) translateX(-20px); opacity: 0; }}
}}
/* ── Lightning animation ── */
@keyframes lightningFlash {{
  0%, 92%, 94%, 100% {{ opacity: 0; }}
  93% {{ opacity: 0.08; }}
}}
/* ── Sun pulse ── */
@keyframes sunPulse {{
  0%, 100% {{ opacity: 0.04; transform: scale(1); }}
  50%       {{ opacity: 0.08; transform: scale(1.1); }}
}}
/* ── Fog drift ── */
@keyframes fogDrift {{
  0%   {{ transform: translateX(0) scale(1); opacity: 0.06; }}
  50%  {{ transform: translateX(40px) scale(1.05); opacity: 0.09; }}
  100% {{ transform: translateX(0) scale(1); opacity: 0.06; }}
}}

/* ── Gradient border rotation ── */
@keyframes borderGlow {{
  0%   {{ border-color: rgba(var(--accent-rgb), 0.12); }}
  50%  {{ border-color: rgba(var(--accent-rgb), 0.25); }}
  100% {{ border-color: rgba(var(--accent-rgb), 0.12); }}
}}

/* ── Card base — Glassmorphism ── */
.atm-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 22px;
  padding: 2rem 2.2rem;
  margin-bottom: 1rem;
  transition: all 0.4s cubic-bezier(.16,1,.3,1);
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(16px) saturate(1.2);
  -webkit-backdrop-filter: blur(16px) saturate(1.2);
  animation: borderGlow 6s ease-in-out infinite;
}}
.atm-card::before {{
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(circle at 50% 0%, rgba(var(--accent-rgb), 0.07) 0%, transparent 60%),
    radial-gradient(circle at 0% 100%, rgba(var(--accent-rgb), 0.03) 0%, transparent 50%);
  pointer-events: none;
}}
.atm-card::after {{
  content: '';
  position: absolute;
  top: 0; left: -100%;
  width: 60%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(var(--accent-rgb), 0.03), transparent);
  pointer-events: none;
  transition: left 0.8s ease;
}}
.atm-card:hover::after {{
  left: 150%;
}}
.atm-card:hover {{
  border-color: rgba(var(--accent-rgb), 0.25);
  box-shadow: 0 20px 60px rgba(var(--accent-rgb), 0.08), 0 0 40px rgba(var(--accent-rgb), 0.04);
}}

/* ── Section label ── */
.sec-label {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.62rem;
  font-weight: 600;
  letter-spacing: 3.5px;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 1.3rem;
  position: relative;
  display: inline-block;
  padding-bottom: 0.5rem;
}}
.sec-label::after {{
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  width: 30px;
  height: 2px;
  background: linear-gradient(90deg, var(--accent), transparent);
  border-radius: 1px;
}}

/* ── Tip list ── */
.tip-list {{ list-style: none; padding: 0; margin: 0; }}
.tip-list li {{
  font-size: 0.82rem;
  color: var(--text-sub);
  padding: 0.65rem 0.8rem;
  border-bottom: 1px solid rgba(var(--accent-rgb), 0.05);
  line-height: 1.6;
  font-weight: 300;
  border-radius: 8px;
  transition: all 0.25s ease;
}}
.tip-list li:last-child {{ border-bottom: none; }}
.tip-list li:hover {{
  background: rgba(var(--accent-rgb), 0.04);
  padding-left: 1.2rem;
}}
.tip-list li::before {{
  content: '→';
  color: var(--accent);
  margin-right: 0.6rem;
  font-size: 0.75rem;
  transition: margin-right 0.2s;
}}
.tip-list li:hover::before {{
  margin-right: 0.9rem;
}}

/* ── Outfit tags ── */
.outfit-wrap {{ display: flex; flex-wrap: wrap; gap: 0.7rem; margin-top: 0.3rem; }}
.outfit-chip {{
  display: flex;
  flex-direction: column;
  background: rgba(var(--accent-rgb), 0.05);
  border: 1px solid rgba(var(--accent-rgb), 0.1);
  border-radius: 14px;
  padding: 0.9rem 1.1rem;
  min-width: 130px;
  flex: 1;
  transition: all 0.35s cubic-bezier(.16,1,.3,1);
  position: relative;
  overflow: hidden;
}}
.outfit-chip::before {{
  content: '';
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 3px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  opacity: 0;
  transition: opacity 0.3s;
}}
.outfit-chip:hover::before {{ opacity: 1; }}
.outfit-chip:hover {{
  background: rgba(var(--accent-rgb), 0.1);
  border-color: rgba(var(--accent-rgb), 0.25);
  transform: translateY(-4px) scale(1.02);
  box-shadow: 0 12px 30px rgba(var(--accent-rgb), 0.12), 0 0 15px rgba(var(--accent-rgb), 0.05);
}}
.chip-label {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.55rem;
  font-weight: 600;
  letter-spacing: 2.5px;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 0.45rem;
}}
.chip-val {{
  font-size: 0.82rem;
  color: var(--text);
  font-weight: 400;
  line-height: 1.4;
}}

/* ── Alert ── */
.alert-card {{
  display: flex;
  align-items: flex-start;
  gap: 0.9rem;
  background: {theme["alert_bg"]};
  border: 1px solid {theme["alert_border"]};
  border-radius: 14px;
  padding: 1rem 1.3rem;
  margin-bottom: 0.6rem;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}}
.alert-card::before {{
  content: '';
  position: absolute;
  left: 0; top: 0; bottom: 0;
  width: 3px;
  background: {theme["alert_text"]};
  border-radius: 3px;
}}
.alert-card:hover {{
  transform: translateX(4px);
  background: rgba(var(--accent-rgb), 0.08);
}}
.alert-icon {{ font-size: 1.2rem; flex-shrink: 0; margin-top: 0.05rem; }}
.alert-title {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.8rem;
  font-weight: 600;
  color: {theme["alert_text"]};
  margin-bottom: 0.2rem;
  letter-spacing: 0.3px;
}}
.alert-body {{ font-size: 0.76rem; color: var(--text-sub); line-height: 1.6; font-weight: 300; }}

/* ── Stats ── */
.stat-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0.7rem;
  margin-bottom: 1rem;
}}
.stat-item {{
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  padding: 1.2rem 0.9rem;
  text-align: center;
  transition: all 0.35s cubic-bezier(.16,1,.3,1);
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(10px);
}}
.stat-item::before {{
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 50% 0%, rgba(var(--accent-rgb), 0.06) 0%, transparent 70%);
  opacity: 0;
  transition: opacity 0.3s;
}}
.stat-item:hover::before {{ opacity: 1; }}
.stat-item:hover {{
  background: rgba(var(--accent-rgb), 0.08);
  transform: translateY(-4px) scale(1.03);
  box-shadow: 0 12px 30px rgba(var(--accent-rgb), 0.1);
  border-color: rgba(var(--accent-rgb), 0.2);
}}
.stat-val {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.6rem;
  font-weight: 600;
  color: var(--text);
  line-height: 1;
}}
.stat-unit {{ font-size: 0.75rem; color: var(--text-sub); font-weight: 300; }}
.stat-label {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.52rem;
  letter-spacing: 2.5px;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-top: 0.5rem;
}}

/* ── Forecast ── */
.forecast-row {{
  display: flex;
  gap: 0.7rem;
  overflow-x: auto;
  padding-bottom: 0.5rem;
  scrollbar-width: thin;
}}
.forecast-row::-webkit-scrollbar {{ height: 3px; }}
.forecast-row::-webkit-scrollbar-thumb {{ background: rgba(var(--accent-rgb),0.25); border-radius: 3px; }}
.fc-card {{
  flex: 0 0 auto;
  width: 105px;
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 16px;
  padding: 1.1rem 0.7rem;
  text-align: center;
  transition: all 0.35s cubic-bezier(.16,1,.3,1);
  cursor: default;
  position: relative;
  overflow: hidden;
}}
.fc-card::before {{
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0;
  height: 3px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
  opacity: 0;
  transition: opacity 0.3s;
}}
.fc-card:hover::before {{ opacity: 1; }}
.fc-card:hover {{
  background: rgba(var(--accent-rgb), 0.1);
  border-color: rgba(var(--accent-rgb), 0.25);
  transform: translateY(-5px) scale(1.04);
  box-shadow: 0 12px 30px rgba(var(--accent-rgb), 0.1);
}}
.fc-day {{ font-family: 'Space Grotesk', sans-serif; font-size: 0.58rem; letter-spacing: 2px; text-transform: uppercase; color: var(--text-muted); margin-bottom: 0.5rem; }}
.fc-emoji {{ font-size: 1.7rem; margin: 0.3rem 0; filter: drop-shadow(0 0 8px rgba(var(--accent-rgb), 0.2)); }}
.fc-high {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.05rem; font-weight: 600; color: var(--text); }}
.fc-low {{ font-size: 0.78rem; color: var(--text-sub); margin-top: 0.2rem; }}

/* ── Hero ── */
.hero-card {{
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: 28px;
  padding: 3.5rem 3rem;
  margin: 2rem 0 0.7rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 2rem;
  position: relative;
  overflow: hidden;
  backdrop-filter: blur(24px) saturate(1.3);
  -webkit-backdrop-filter: blur(24px) saturate(1.3);
  animation: glowPulse 4s ease-in-out infinite;
}}
.hero-card::before {{
  content: '';
  position: absolute;
  inset: -2px;
  border-radius: 30px;
  background: linear-gradient(135deg, rgba(var(--accent-rgb), 0.2), transparent 40%, transparent 60%, rgba(var(--accent-rgb), 0.1));
  z-index: -1;
  opacity: 0;
  transition: opacity 0.5s;
}}
.hero-card:hover::before {{ opacity: 1; }}
.hero-card::after {{
  content: '';
  position: absolute;
  top: -60%;
  right: -20%;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(var(--accent-rgb), 0.12) 0%, transparent 70%);
  pointer-events: none;
  animation: sunPulse 6s ease-in-out infinite;
}}
.hero-left {{ flex: 1; min-width: 0; }}
.hero-temp {{
  font-family: '{font_display}', sans-serif;
  font-size: clamp(5rem, 12vw, 8rem);
  line-height: 0.85;
  color: var(--text);
  letter-spacing: -4px;
  text-shadow: 0 0 60px rgba(var(--accent-rgb), 0.15);
}}
.hero-city {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.05rem;
  color: var(--text-sub);
  margin-top: 0.9rem;
  font-weight: 500;
  letter-spacing: 0.5px;
}}
.hero-cond {{
  font-size: 0.72rem;
  color: var(--text-muted);
  text-transform: capitalize;
  letter-spacing: 2px;
  margin-top: 0.4rem;
  display: inline-block;
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 500;
}}
.hero-emoji {{
  font-size: clamp(3.5rem, 8vw, 6.5rem);
  filter: drop-shadow(0 0 40px rgba(var(--accent-rgb), 0.5));
  flex-shrink: 0;
  animation: floatEmoji 4s ease-in-out infinite;
}}
@keyframes floatEmoji {{
  0%, 100% {{ transform: translateY(0) rotate(-3deg) scale(1); }}
  50%       {{ transform: translateY(-14px) rotate(3deg) scale(1.05); }}
}}

/* ── Vibe quote ── */
.vibe-quote {{
  font-style: italic;
  font-weight: 300;
  font-size: 0.9rem;
  color: var(--text-sub);
  line-height: 1.9;
  border-left: 3px solid;
  border-image: linear-gradient(180deg, var(--accent), transparent) 1;
  padding-left: 1.4rem;
  opacity: 0.85;
  transition: opacity 0.3s;
}}
.vibe-quote:hover {{ opacity: 1; }}

/* ── Header ── */
.atm-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 3.5rem;
  padding-top: 1.5rem;
}}
.atm-logo {{
  font-family: '{font_display}', sans-serif;
  font-size: 2rem;
  letter-spacing: 4px;
  background: linear-gradient(135deg, var(--text), var(--accent));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  position: relative;
}}
.atm-logo span {{
  background: linear-gradient(135deg, var(--accent), var(--accent2));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}}
.atm-logo::after {{
  content: '';
  position: absolute;
  bottom: -4px;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, var(--accent), transparent);
  border-radius: 1px;
}}
.atm-time {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.72rem;
  color: var(--text-muted);
  letter-spacing: 2px;
  text-align: right;
  line-height: 1.6;
}}

/* ── Search section ── */
.search-label {{
  font-family: '{font_display}', sans-serif;
  font-size: clamp(2.5rem, 6vw, 4.5rem);
  color: var(--text);
  line-height: 1.05;
  letter-spacing: -1px;
  margin-bottom: 0.5rem;
  text-shadow: 0 0 80px rgba(var(--accent-rgb), 0.1);
}}
.search-sub {{
  font-size: 0.85rem;
  color: var(--text-muted);
  font-weight: 300;
  margin-bottom: 2rem;
  letter-spacing: 0.4px;
  line-height: 1.6;
}}

/* ── City Suggestions ── */
.city-suggestions {{
  margin-top: 1rem;
  margin-bottom: 0.5rem;
}}
.city-sug-label {{
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.55rem;
  font-weight: 600;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--text-muted);
  margin-bottom: 0.7rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}}
.city-sug-label::before {{
  content: '📍';
  font-size: 0.7rem;
}}
.city-pills {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}}
.city-pill {{
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  font-family: 'DM Sans', sans-serif;
  font-size: 0.75rem;
  font-weight: 400;
  color: var(--text-sub);
  background: rgba(var(--accent-rgb), 0.05);
  border: 1px solid rgba(var(--accent-rgb), 0.1);
  border-radius: 20px;
  padding: 0.4rem 0.85rem;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(.16,1,.3,1);
  position: relative;
  overflow: hidden;
  text-decoration: none;
}}
.city-pill::before {{
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(var(--accent-rgb), 0.1), rgba(var(--accent-rgb), 0.02));
  opacity: 0;
  transition: opacity 0.3s;
}}
.city-pill:hover::before {{ opacity: 1; }}
.city-pill:hover {{
  border-color: rgba(var(--accent-rgb), 0.3);
  color: var(--accent);
  transform: translateY(-2px) scale(1.04);
  box-shadow: 0 6px 20px rgba(var(--accent-rgb), 0.12), 0 0 10px rgba(var(--accent-rgb), 0.05);
}}
.city-pill:active {{
  transform: translateY(0) scale(0.97);
}}
.city-pill-icon {{
  font-size: 0.85rem;
  filter: drop-shadow(0 0 4px rgba(var(--accent-rgb), 0.3));
}}

/* ── Style note ── */
.style-note {{
  margin-top: 1.3rem;
  padding: 0.9rem 1.1rem;
  background: rgba(var(--accent-rgb), 0.04);
  border-left: 3px solid;
  border-image: linear-gradient(180deg, var(--accent), rgba(var(--accent-rgb), 0.2)) 1;
  border-radius: 0 10px 10px 0;
  font-size: 0.8rem;
  color: var(--text-sub);
  font-style: italic;
  font-weight: 300;
  transition: all 0.3s ease;
}}
.style-note:hover {{
  background: rgba(var(--accent-rgb), 0.06);
  padding-left: 1.4rem;
}}

/* ── Warning ── */
.warning-bar {{
  background: rgba(239,68,68,0.06);
  border: 1px solid rgba(239,68,68,0.15);
  border-left: 3px solid rgba(239,68,68,0.5);
  border-radius: 0 14px 14px 0;
  padding: 1.1rem 1.6rem;
  color: #f87171;
  font-size: 0.82rem;
  margin-top: 0.5rem;
  display: flex;
  align-items: center;
  gap: 0.8rem;
  backdrop-filter: blur(10px);
  transition: all 0.3s;
}}
.warning-bar:hover {{
  background: rgba(239,68,68,0.08);
}}

/* ── Score badge ── */
.score-badge {{
  display: inline-block;
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.55rem;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--accent);
  background: rgba(var(--accent-rgb), 0.1);
  border: 1px solid rgba(var(--accent-rgb), 0.2);
  border-radius: 20px;
  padding: 0.25rem 0.8rem;
  margin-left: 0.6rem;
  vertical-align: middle;
}}

/* ── Footer ── */
.atm-footer {{
  margin-top: 5rem;
  padding-top: 2.5rem;
  border-top: 1px solid rgba(var(--accent-rgb), 0.06);
  text-align: center;
  font-family: 'Space Grotesk', sans-serif;
  font-size: 0.6rem;
  color: var(--text-muted);
  letter-spacing: 2px;
  position: relative;
}}
.atm-footer::before {{
  content: '';
  position: absolute;
  top: -1px;
  left: 50%;
  transform: translateX(-50%);
  width: 60px;
  height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
}}

/* ── Column alignment fix ── */
div[data-testid="stHorizontalBlock"] {{
  align-items: flex-start !important;
}}
div[data-testid="stColumn"] > div {{
  height: auto !important;
}}

/* ── Tips grid — 2 columns, masonry-like ── */
.tips-grid {{
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-bottom: 1rem;
}}
.tips-grid .atm-card {{
  margin-bottom: 0;
}}

/* ── Mobile ── */
@media (max-width: 640px) {{
  .block-container {{ padding: 2rem 0.8rem 6rem; }}
  .hero-card {{ padding: 2.2rem 1.5rem; flex-direction: column-reverse; gap: 1rem; text-align: center; }}
  .stat-grid {{ grid-template-columns: repeat(2, 1fr); }}
  .hero-card::after {{ display: none; }}
  .outfit-chip {{ min-width: 100px; }}
  .search-label {{ font-size: 2.2rem; }}
  .city-pills {{ gap: 0.35rem; }}
  .city-pill {{ font-size: 0.7rem; padding: 0.35rem 0.7rem; }}
  .tips-grid {{ grid-template-columns: 1fr; }}

}}
</style>
""", unsafe_allow_html=True)

    # Inject background image div
    if bg_image_b64:
        st.markdown('<div class="weather-bg-image"></div>', unsafe_allow_html=True)


def _get_animated_bg_css(theme: dict) -> str:
    key = theme["key"]
    accent_rgb = theme["accent_rgb"]

    if key == "sunny":
        return f"""
        background:
          radial-gradient(circle at 80% 20%, rgba(245,166,35,0.08) 0%, transparent 55%),
          radial-gradient(circle at 20% 80%, rgba(255,180,0,0.05) 0%, transparent 45%),
          radial-gradient(circle at 50% 50%, rgba(245,166,35,0.03) 0%, transparent 70%);
        animation: sunPulse 6s ease-in-out infinite;
        """
    elif key in ("rain", "heavy_rain"):
        return f"""
        background: repeating-linear-gradient(
          105deg,
          transparent 0px, transparent 2px,
          rgba({accent_rgb},0.025) 2px, rgba({accent_rgb},0.025) 3px,
          transparent 3px, transparent 40px
        );
        animation: rainFall 1.5s linear infinite;
        """
    elif key == "storm":
        return f"""
        background:
          radial-gradient(ellipse at 30% 30%, rgba(168,85,247,0.06) 0%, transparent 60%),
          radial-gradient(ellipse at 70% 70%, rgba(99,102,241,0.04) 0%, transparent 50%);
        animation: lightningFlash 4s ease-in-out infinite;
        """
    elif key == "snow":
        return f"""
        background: radial-gradient(ellipse at 50% 20%, rgba(186,230,253,0.06) 0%, transparent 60%);
        animation: snowFall 8s linear infinite;
        """
    elif key == "fog":
        return f"""
        background:
          radial-gradient(ellipse at 20% 50%, rgba(148,163,184,0.07) 0%, transparent 60%),
          radial-gradient(ellipse at 80% 50%, rgba(148,163,184,0.05) 0%, transparent 55%);
        animation: fogDrift 12s ease-in-out infinite;
        """
    elif key == "partly_cloudy":
        return f"""
        background: radial-gradient(ellipse at 60% 20%, rgba(126,184,247,0.07) 0%, transparent 55%);
        animation: sunPulse 8s ease-in-out infinite;
        """
    else:
        return f"background: radial-gradient(ellipse at 50% 30%, rgba({accent_rgb},0.04) 0%, transparent 60%);"


# ══════════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════════

def render_header(theme: dict):
    now = datetime.now()
    time_str = now.strftime("%H:%M")
    date_str = now.strftime("%A, %d %b %Y")
    font = theme["font_display"]

    st.markdown(f"""
<div class="atm-header fade-up">
  <div class="atm-logo">ATMOS<span>FERA</span></div>
  <div class="atm-time">{time_str}<br>{date_str}</div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  SEARCH
# ══════════════════════════════════════════════════════════════

def render_search():
    PAKISTAN_CITIES = [
        ("🏙️", "Karachi"),
        ("🕌", "Lahore"),
        ("🏛️", "Islamabad"),
        ("🌸", "Rawalpindi"),
        ("🏔️", "Peshawar"),
        ("⭐", "Faisalabad"),
        ("🌾", "Multan"),
        ("🏭", "Sialkot"),
        ("🌊", "Gwadar"),
        ("🏔️", "Quetta"),
        ("🌲", "Abbottabad"),
        ("🏔️", "Murree"),
        ("🌿", "Hyderabad"),
        ("🌄", "Gilgit"),
        ("🏔️", "Skardu"),
        ("🕌", "Bahawalpur"),
    ]

    st.markdown("""
<div class="fade-up delay-1">
  <div class="search-label">What's the<br>weather like?</div>
  <div class="search-sub">Get live outfit &amp; travel advice for any city in the world</div>
</div>
""", unsafe_allow_html=True)

    city = st.text_input(
        "City",
        placeholder="Lahore, London, Tokyo, New York…",
        label_visibility="collapsed",
        key="city_input"
    )
    searched = st.button("→ Go", use_container_width=True)

    # ── Pakistani City Suggestions ──
    st.markdown("""
<div class="city-suggestions fade-up delay-2">
  <div class="city-sug-label">Popular Cities in Pakistan</div>
</div>
""", unsafe_allow_html=True)

    # Render city pills as styled Streamlit buttons in rows
    suggestion_clicked = None
    row_size = 4
    for row_start in range(0, len(PAKISTAN_CITIES), row_size):
        row_cities = PAKISTAN_CITIES[row_start:row_start + row_size]
        cols = st.columns(len(row_cities))
        for i, (icon, name) in enumerate(row_cities):
            with cols[i]:
                if st.button(f"{icon} {name}", key=f"sug_{name}"):
                    suggestion_clicked = name

    # Style the suggestion buttons as pills
    st.markdown("""
<style>
/* Style suggestion buttons as pills — prevent text truncation */
[data-testid="stButton"] button[kind="secondary"] {
    background: rgba(var(--accent-rgb), 0.05) !important;
    border: 1px solid rgba(var(--accent-rgb), 0.1) !important;
    border-radius: 22px !important;
    padding: 0.45rem 0.9rem !important;
    font-size: 0.74rem !important;
    font-weight: 400 !important;
    color: var(--text-sub) !important;
    letter-spacing: 0.2px !important;
    min-height: 0 !important;
    height: auto !important;
    line-height: 1.4 !important;
    box-shadow: none !important;
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: unset !important;
    min-width: fit-content !important;
    width: auto !important;
    transition: background 0.2s ease, border-color 0.2s ease !important;
}
[data-testid="stButton"] button[kind="secondary"] p {
    white-space: nowrap !important;
    overflow: visible !important;
    text-overflow: unset !important;
    font-size: 0.74rem !important;
}
[data-testid="stButton"] button[kind="secondary"]::before {
    display: none !important;
}
[data-testid="stButton"] button[kind="secondary"]::after {
    display: none !important;
}
[data-testid="stButton"] button[kind="secondary"]:hover {
    background: rgba(var(--accent-rgb), 0.1) !important;
    border-color: rgba(var(--accent-rgb), 0.2) !important;
    transform: none !important;
    box-shadow: none !important;
}
[data-testid="stButton"] button[kind="secondary"]:active {
    transform: none !important;
}

/* Mobile: 2 pills per row */
@media (max-width: 640px) {
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
        flex-wrap: wrap !important;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div[data-testid="stColumn"] {
        flex: 0 0 48% !important;
        max-width: 48% !important;
        min-width: 48% !important;
    }
}
</style>
""", unsafe_allow_html=True)

    if suggestion_clicked:
        return suggestion_clicked, True

    return city, searched


# ══════════════════════════════════════════════════════════════
#  WEATHER HERO
# ══════════════════════════════════════════════════════════════

def render_weather_hero(w: dict, location: str, theme: dict):
    from knowledge_base import load_data, enrich_query
    import pandas as pd

    # pick emoji from matched profile or fallback
    COND_EMOJI = {
        "sunny": "☀️", "clear": "🌤️", "cloud": "☁️",
        "rain": "🌧️", "drizzle": "🌦️", "thunder": "⛈️",
        "storm": "⛈️", "snow": "❄️", "fog": "🌫️",
        "mist": "🌫️", "haze": "🌫️", "wind": "💨",
    }
    emoji = theme["emoji"]
    for k, v in COND_EMOJI.items():
        if k in w["condition"].lower():
            emoji = v
            break

    st.markdown(f"""
<div class="hero-card fade-up delay-2">
  <div class="hero-left">
    <div class="hero-temp">{w['temp']}°</div>
    <div class="hero-city">{location}</div>
    <div class="hero-cond">{w['condition']}</div>
  </div>
  <div class="hero-emoji">{emoji}</div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  STATS BAR
# ══════════════════════════════════════════════════════════════

def render_stats(w: dict, theme: dict):
    st.markdown(f"""
<div class="stat-grid fade-up delay-3">
  <div class="stat-item">
    <div class="stat-val">{w['feels_like']}<span class="stat-unit">°</span></div>
    <div class="stat-label">Feels Like</div>
  </div>
  <div class="stat-item">
    <div class="stat-val">{w['humidity']}<span class="stat-unit">%</span></div>
    <div class="stat-label">Humidity</div>
  </div>
  <div class="stat-item">
    <div class="stat-val">{w['wind_kmh']}<span class="stat-unit">km/h</span></div>
    <div class="stat-label">Wind</div>
  </div>
  <div class="stat-item">
    <div class="stat-val">{w['visibility']}<span class="stat-unit">km</span></div>
    <div class="stat-label">Visibility</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  ALERTS
# ══════════════════════════════════════════════════════════════

def render_alerts(alerts: list, theme: dict):
    html = '<div class="atm-card fade-up delay-3"><div class="sec-label">Expert Alerts</div>'
    for icon_title, body in alerts:
        parts = icon_title.split(" ", 1)
        icon  = parts[0]
        title = parts[1] if len(parts) > 1 else icon_title
        html += f"""
<div class="alert-card">
  <div class="alert-icon">{icon}</div>
  <div>
    <div class="alert-title">{title}</div>
    <div class="alert-body">{body}</div>
  </div>
</div>"""
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  OUTFIT
# ══════════════════════════════════════════════════════════════

def render_outfit_section(profile, theme: dict):
    fields = [
        ("outfit_top",      "Top"),
        ("outfit_bottom",   "Bottom"),
        ("outfit_footwear", "Footwear"),
        ("outfit_layer",    "Layer"),
        ("accessories",     "Accessories"),
    ]
    chips = ""
    for key, label in fields:
        val = str(profile.get(key, "")).strip()
        if val and val.lower() != "nan":
            chips += f'<div class="outfit-chip"><div class="chip-label">{label}</div><div class="chip-val">{val}</div></div>'

    style = str(profile.get("outfit_style_note", "")).strip()
    style_html = f'<div class="style-note">💡 {style}</div>' if style and style.lower() != "nan" else ""

    vibe = str(profile.get("place_vibe", "")).strip()
    vibe_html = f'<div class="vibe-quote">"{vibe}"</div>' if vibe and vibe.lower() != "nan" else ""

    st.markdown(f"""
<div class="atm-card fade-up delay-4">
  <div class="sec-label">What to Wear</div>
  <div class="outfit-wrap">{chips}</div>
  {style_html}
</div>
""", unsafe_allow_html=True)

    if vibe_html:
        st.markdown(f"""
<div class="atm-card fade-up delay-4">
  <div class="sec-label">Atmosphere</div>
  {vibe_html}
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  FORECAST STRIP
# ══════════════════════════════════════════════════════════════

def render_forecast_strip(days: list, theme: dict):
    COND_EMOJI = {
        "clear": "☀️", "sunny": "☀️", "cloud": "☁️",
        "rain": "🌧️", "drizzle": "🌦️", "thunder": "⛈️",
        "storm": "⛈️", "snow": "❄️", "fog": "🌫️", "mist": "🌫️",
    }
    cards = ""
    for day in days:
        try:
            from datetime import datetime
            d = datetime.strptime(day["date"], "%Y-%m-%d")
            day_name = d.strftime("%a")
        except Exception:
            day_name = day["date"][-5:]

        emoji = "🌤️"
        for k, v in COND_EMOJI.items():
            if k in day["condition"].lower():
                emoji = v
                break

        cards += f"""
<div class="fc-card">
  <div class="fc-day">{day_name}</div>
  <div class="fc-emoji">{emoji}</div>
  <div class="fc-high">{day['temp_max']}°</div>
  <div class="fc-low">{day['temp_min']}°</div>
</div>"""

    st.markdown(f"""
<div class="atm-card fade-up delay-4">
  <div class="sec-label">7-Day Forecast</div>
  <div class="forecast-row">{cards}</div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  TIPS GRID
# ══════════════════════════════════════════════════════════════

def render_tips_grid(profile, theme: dict):
    def parse(field, sep=";"):
        raw = str(profile.get(field, "")).strip()
        if not raw or raw.lower() == "nan":
            return []
        return [x.strip() for x in raw.split(sep) if len(x.strip()) > 4]

    def parse_dot(field):
        raw = str(profile.get(field, "")).strip()
        if not raw or raw.lower() == "nan":
            return []
        return [x.strip() for x in raw.split(".") if len(x.strip()) > 5]

    travel     = parse("travel_tips")
    # If travel tips came as one long sentence, split by period instead
    if len(travel) < 2:
        travel = parse_dot("travel_tips")
    activities = parse("best_activities")
    avoid      = parse("avoid_activities")
    food       = parse_dot("food_drink_tips")
    health     = parse_dot("health_tips")
    warning    = str(profile.get("warning", "")).strip()

    # Build all tip cards as HTML strings
    all_cards = []
    if travel:
        items = "".join(f"<li>{t}</li>" for t in travel)
        all_cards.append(f'<div class="atm-card fade-up delay-5"><div class="sec-label">Travel Tips</div><ul class="tip-list">{items}</ul></div>')
    if activities:
        items = "".join(f"<li>{b}</li>" for b in activities)
        all_cards.append(f'<div class="atm-card fade-up delay-5"><div class="sec-label">Best Activities</div><ul class="tip-list">{items}</ul></div>')
    if food:
        items = "".join(f"<li>{f}.</li>" for f in food)
        all_cards.append(f'<div class="atm-card fade-up delay-5"><div class="sec-label">Food &amp; Drink</div><ul class="tip-list">{items}</ul></div>')
    if health:
        items = "".join(f"<li>{h}.</li>" for h in health)
        all_cards.append(f'<div class="atm-card fade-up delay-5"><div class="sec-label">Health Tips</div><ul class="tip-list">{items}</ul></div>')

    # Render as a CSS grid (2 columns, auto rows) so cards fill without gaps
    if all_cards:
        grid_html = '<div class="tips-grid">' + ''.join(all_cards) + '</div>'
        st.markdown(grid_html, unsafe_allow_html=True)

    if avoid:
        items = "".join(f"<li>{a}</li>" for a in avoid)
        st.markdown(f'<div class="atm-card fade-up"><div class="sec-label">Avoid Today</div><ul class="tip-list">{items}</ul></div>', unsafe_allow_html=True)

    if warning and warning not in ("nan", "No warnings — enjoy the day!", "No warnings — comfortable conditions.", ""):
        st.markdown(f'<div class="warning-bar">🚨 <span>{warning}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
#  FOOTER
# ══════════════════════════════════════════════════════════════

def render_footer(theme: dict):
    st.markdown("""
<div class="atm-footer">
  ATMOSFERA · Weather data via OpenWeatherMap · Built with Streamlit
</div>
""", unsafe_allow_html=True)

    # 3D card tilt + cursor glow via JS
    components.html("""
<script>
(function() {
  const parent = window.parent.document;

  function applyTilt() {
    parent.querySelectorAll('.hero-card, .outfit-chip, .fc-card, .stat-item').forEach(card => {
      if (card.dataset.tilt) return;
      card.dataset.tilt = '1';
      card.addEventListener('mousemove', e => {
        const r = card.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width  - 0.5;
        const y = (e.clientY - r.top)  / r.height - 0.5;
        card.style.transform = `perspective(800px) rotateY(${x * 6}deg) rotateX(${-y * 6}deg) translateZ(6px)`;
      });
      card.addEventListener('mouseleave', () => {
        card.style.transform = 'perspective(800px) rotateY(0) rotateX(0) translateZ(0)';
        card.style.transition = 'transform 0.5s cubic-bezier(.16,1,.3,1)';
      });
      card.addEventListener('mouseenter', () => {
        card.style.transition = 'transform 0.1s ease';
      });
    });
  }

  // Cursor glow effect on hero card
  function applyCursorGlow() {
    parent.querySelectorAll('.hero-card').forEach(card => {
      if (card.dataset.glow) return;
      card.dataset.glow = '1';
      card.addEventListener('mousemove', e => {
        const r = card.getBoundingClientRect();
        const x = e.clientX - r.left;
        const y = e.clientY - r.top;
        card.style.background = `radial-gradient(circle 200px at ${x}px ${y}px, rgba(var(--accent-rgb), 0.08), var(--card-bg))`;
      });
      card.addEventListener('mouseleave', () => {
        card.style.background = 'var(--card-bg)';
      });
    });
  }

  // Run after DOM settles
  setTimeout(() => { applyTilt(); applyCursorGlow(); }, 800);
  setInterval(() => { applyTilt(); applyCursorGlow(); }, 3000);
})();
</script>
""", height=0)
