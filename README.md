# 🌤️ Atmosfera — Weather-Based Outfit & Travel Advisor

A production-grade Streamlit app with dynamic themes, expert system alerts,
TF-IDF knowledge base matching, and a fully custom CSS UI.

---

## 📁 File Structure

```
weather_advisor/
├── app.py              ← Main Streamlit entry point
├── weather_api.py      ← OpenWeatherMap API calls (current + 7-day forecast)
├── expert_system.py    ← Experta rule-based alert engine
├── knowledge_base.py   ← TF-IDF outfit/travel profile matcher
├── theme_engine.py     ← Dynamic CSS theme per weather condition
├── ui_components.py    ← All CSS injection + HTML rendering functions
├── requirements.txt    ← Python dependencies
└── weather_dataset_new.csv  ← Your knowledge base CSV (drop it here)
```

---

## 🚀 Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Drop your CSV file in the same folder
#    (must be named weather_dataset_new.csv)
#    Required columns: keywords, emoji, outfit_top, outfit_bottom,
#    outfit_footwear, outfit_layer, accessories, outfit_style_note,
#    place_vibe, travel_tips, food_drink_tips, best_activities,
#    avoid_activities, health_tips, warning

# 3. Run
streamlit run app.py
```

---

## 🎨 Dynamic Themes

Each weather condition triggers a completely different visual identity:

| Condition     | Theme                         | Accent        |
|---------------|-------------------------------|---------------|
| ☀️ Sunny      | Deep amber/gold, warm glows   | #f5a623       |
| 🌧️ Rainy      | Deep navy, rain streaks       | #4a9eff       |
| ⛈️ Storm      | Dark charcoal, purple/violet  | #a855f7       |
| ❄️ Snow       | Near-black, icy pale blue     | #bae6fd       |
| 🌫️ Fog        | Pure muted grey               | #94a3b8       |
| ☁️ Cloudy     | Dark slate, soft grey         | #9b9bb8       |
| 🌤️ Partly     | Deep navy, sky blue           | #7eb8f7       |

---

## 📊 CSV Knowledge Base Format

Your CSV should have these columns (add more as needed):

```
keywords, emoji, outfit_top, outfit_bottom, outfit_footwear,
outfit_layer, accessories, outfit_style_note, place_vibe,
travel_tips, food_drink_tips, best_activities, avoid_activities,
health_tips, warning
```

- **keywords**: space-separated words describing the weather scenario
- **travel_tips / best_activities / avoid_activities**: semicolon-separated items
- **food_drink_tips / health_tips**: period-separated sentences

---

## 🔑 API Key

The OpenWeatherMap key is in `weather_api.py`. Replace with your own key:
```python
API_KEY = "your_key_here"
```
Get a free key at: https://openweathermap.org/api
