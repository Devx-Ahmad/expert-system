import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@st.cache_data
def load_data():
    try:
        return pd.read_csv("weather_dataset_new.csv")
    except FileNotFoundError:
        # Fallback minimal dataset if CSV not present
        return pd.DataFrame([
            {
                "keywords": "sunny hot clear warm bright",
                "emoji": "☀️", "outfit_top": "Light linen shirt", "outfit_bottom": "Shorts",
                "outfit_footwear": "Sandals", "outfit_layer": "None", "accessories": "Sunglasses, sunscreen SPF50",
                "outfit_style_note": "Opt for loose, breathable fabrics in light colours.",
                "place_vibe": "Golden hour stretches long, the air shimmers with heat and possibility.",
                "travel_tips": "Book early morning activities; avoid midday; carry a refillable water bottle",
                "food_drink_tips": "Fresh juices, iced coffee, light salads, cold gazpacho. Stay hydrated.",
                "best_activities": "Morning hike; outdoor breakfast; swimming; rooftop bars at sunset",
                "avoid_activities": "Strenuous midday exercise; dark clothing; heavy meals",
                "health_tips": "SPF 50+ mandatory. Reapply every 2 hours. Wear a hat outdoors.",
                "warning": "No warnings — enjoy the day!",
            },
            {
                "keywords": "rain rainy drizzle wet shower umbrella",
                "emoji": "🌧️", "outfit_top": "Waterproof jacket", "outfit_bottom": "Dark jeans",
                "outfit_footwear": "Waterproof boots", "outfit_layer": "Hoodie", "accessories": "Compact umbrella",
                "outfit_style_note": "Layer smartly — waterproof outer, cosy inner.",
                "place_vibe": "The city glistens under a pewter sky, puddles reflecting neon signs.",
                "travel_tips": "Check for service disruptions; keep phone in waterproof case",
                "food_drink_tips": "Hot ramen, spiced chai, warm soups. Perfect café weather.",
                "best_activities": "Museum visits; indoor markets; café hopping; cosy bookshops",
                "avoid_activities": "Outdoor concerts; cycling; suede or leather shoes",
                "health_tips": "Change out of wet clothes promptly to avoid chills.",
                "warning": "No warnings — comfortable conditions.",
            },
            {
                "keywords": "cold freezing winter frost snow chilly arctic",
                "emoji": "❄️", "outfit_top": "Thermal base layer + fleece", "outfit_bottom": "Insulated trousers",
                "outfit_footwear": "Insulated waterproof boots", "outfit_layer": "Heavy down coat",
                "accessories": "Beanie, gloves, scarf",
                "outfit_style_note": "Layer: thermal → mid-fleece → windproof shell.",
                "place_vibe": "Breath clouds in the crisp air, the world hushed under a frost blanket.",
                "travel_tips": "Allow extra travel time; check road conditions; carry hand warmers",
                "food_drink_tips": "Hearty stews, mulled wine, hot chocolate, spiced porridge.",
                "best_activities": "Ice skating; winter markets; cosy restaurant dinners; hot spring visits",
                "avoid_activities": "Prolonged outdoor exposure; cotton base layers; wet surfaces without grip",
                "health_tips": "Cover extremities — frostbite can occur in minutes at sub-zero temps.",
                "warning": "No warnings — comfortable conditions.",
            },
            {
                "keywords": "storm thunder lightning extreme dangerous",
                "emoji": "⛈️", "outfit_top": "Heavy waterproof jacket", "outfit_bottom": "Waterproof trousers",
                "outfit_footwear": "Rubber-soled boots", "outfit_layer": "Fleece inner",
                "accessories": "None — avoid umbrellas in lightning",
                "outfit_style_note": "If you must go out, rubber soles are essential for lightning safety.",
                "place_vibe": "The sky tears open with electric fury — nature at its most dramatic.",
                "travel_tips": "Postpone all non-essential travel; charge devices now; know evacuation routes",
                "food_drink_tips": "Stock up before the storm: non-perishables, bottled water.",
                "best_activities": "Stay home; work remotely; board games; film marathon",
                "avoid_activities": "All outdoor activities; driving if avoidable; open water; hilltops",
                "health_tips": "Unplug sensitive electronics. Avoid plumbing during active lightning.",
                "warning": "Thunderstorm warning — stay indoors wherever possible.",
            },
            {
                "keywords": "fog mist haze low visibility grey",
                "emoji": "🌫️", "outfit_top": "Light reflective jacket", "outfit_bottom": "Dark trousers",
                "outfit_footwear": "Comfortable walking shoes", "outfit_layer": "Light cardigan",
                "accessories": "Reflective armband for walking, scarf",
                "outfit_style_note": "Wear visible colours — fog reduces driver visibility significantly.",
                "place_vibe": "The world dissolves at the edges, mysterious and cinematic.",
                "travel_tips": "Use fog lights; reduce speed; increase following distance",
                "food_drink_tips": "Warm broth, espresso, ginger tea — something to cut through the grey.",
                "best_activities": "Photography (fog creates atmosphere); cosy café work; indoor yoga",
                "avoid_activities": "Fast driving; cycling on busy roads; anything requiring clear sightlines",
                "health_tips": "Fog can worsen respiratory conditions. Wear a light mask if sensitive.",
                "warning": "Low visibility — drive with extra caution.",
            },
        ])


def enrich_query(condition: str, temp: float, wind: float, humidity: float) -> str:
    c = condition.lower()
    tags = [condition]

    # Temperature — primary signal, weighted heavily
    if temp >= 40:
        tags += ["blazing", "scorching", "hot", "intense heat", "desert", "sunny"] * 3
    elif temp >= 35:
        tags += ["scorching", "hot", "sunny", "blazing", "clear sky"] * 3
    elif temp >= 28:
        if humidity >= 70:
            tags += ["humid", "tropical", "hot", "sticky", "muggy"] * 3
        else:
            tags += ["warm", "pleasant", "sunny", "mild", "comfortable"] * 3
    elif temp >= 22:
        tags += ["warm", "pleasant", "sunny", "comfortable", "mild"] * 3
    elif temp >= 14:
        tags += ["cloudy", "breezy", "cool", "mild"] * 2
    elif temp >= 8:
        tags += ["cool", "chilly", "autumn", "crisp", "cold"] * 3
    elif temp >= 1:
        tags += ["cold", "winter", "frost", "chilly", "below 10"] * 3
    elif temp > -10:
        tags += ["freezing", "arctic", "bitter cold", "ice", "frost", "below zero"] * 3
    else:
        tags += ["polar", "arctic", "extreme cold", "tundra", "sub-zero", "blizzard"] * 3

    # Condition keywords — secondary
    if any(x in c for x in ["thunderstorm", "lightning", "storm"]):
        tags += ["thunderstorm", "lightning", "storm", "dangerous", "extreme weather", "strong winds"]
    elif any(x in c for x in ["snow", "blizzard", "sleet"]):
        tags += ["snowy", "snowfall", "snow", "white", "winter"]
    elif any(x in c for x in ["fog", "mist", "haze"]):
        tags += ["foggy", "misty", "haze", "low visibility"]
    elif any(x in c for x in ["heavy rain", "extreme rain", "torrential"]):
        tags += ["heavy rain", "pouring", "downpour", "monsoon"]
    elif any(x in c for x in ["rain", "drizzle", "light rain"]):
        tags += ["light rain", "drizzle", "wet", "shower"]
    elif any(x in c for x in ["cloud", "overcast"]) and temp >= 14:
        tags += ["cloudy", "overcast", "grey", "breezy"]
    elif any(x in c for x in ["clear", "sunny"]) and temp >= 14:
        tags += ["sunny", "clear sky"]

    if wind >= 30:
        tags += ["windy", "gusty", "gale", "strong wind"] * 2
    if humidity >= 80 and temp >= 26:
        tags += ["humid", "tropical", "muggy", "sticky"] * 2

    return " ".join(tags)


def match_profile(condition: str, temp: float, wind: float, humidity: float):
    df = load_data()
    query = enrich_query(condition, temp, wind, humidity)
    corpus = df["keywords"].fillna("").tolist()
    vec = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vec.fit_transform([query] + corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    idx = scores.argmax()
    return df.iloc[idx], round(float(scores[idx]), 2)
