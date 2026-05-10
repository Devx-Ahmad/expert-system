import requests
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

API_KEY = "ba714050d5c18c830342be2add513d04"
df = pd.read_csv("weather_dataset_new.csv")

# Cities chosen to cover all 29 scenarios
CITIES = [
    # Scorching Hot / Desert Heat
    "Riyadh",
    "Kuwait City",
    "Phoenix",
    "Karachi",
    "Khartoum",

    # Heatwave & Humid / Hot & Humid
    "Lahore",
    "Bangkok",
    "Jakarta",
    "Ho Chi Minh City",
    "Chennai",

    # Monsoon / Tropical Rain
    "Mumbai",
    "Dhaka",
    "Colombo",

    # Warm & Sunny / Beach / Partly Cloudy Warm
    "Dubai",
    "Barcelona",
    "Lisbon",
    "Athens",
    "Cancun",
    "Sydney",

    # Warm & Humid Cloudy / Singapore-type
    "Singapore",
    "Kuala Lumpur",
    "Manila",

    # Warm Evening / Mild Overcast
    "Rome",
    "Madrid",
    "Brussels",
    "Milan",

    # Spring / Fresh
    "Paris",
    "Tokyo",
    "Amsterdam",
    "Prague",

    # Cloudy & Breezy / Light Rain
    "Dublin",
    "London",
    "Copenhagen",
    "Stockholm",

    # Heavy Rain / Cold Rainy & Windy
    "Bergen",
    "Glasgow",
    "Vancouver",

    # Cool Autumn / Autumn Rain
    "Vienna",
    "Edinburgh",
    "Budapest",
    "Zurich",

    # Cold Winter / Cold Clear Night
    "Moscow",
    "Warsaw",
    "Oslo",
    "Reykjavik",

    # Freezing / Snowy
    "Helsinki",
    "Yakutsk",
    "Murmansk",
    "Almaty",

    # Polar
    "Longyearbyen",

    # Windy / Foggy
    "Wellington",
    "San Francisco",
    "Chicago",

    # Dust Storm / Hot Dry
    "Doha",
    "Riyadh",
]

def enrich_query(condition, temp, wind, humidity):
    c = condition.lower()
    tags = [condition]
    if temp >= 40:
        t = ["blazing","scorching","hot","intense heat","desert","sunny"]; tags += t*3
    elif temp >= 35:
        t = ["scorching","hot","sunny","blazing","clear sky"]; tags += t*3
    elif temp >= 28:
        t = ["humid","tropical","hot","sticky","muggy"] if humidity>=70 else ["warm","pleasant","sunny","mild","comfortable"]; tags += t*3
    elif temp >= 22:
        t = ["warm","pleasant","sunny","comfortable","mild"]; tags += t*3
    elif temp >= 14:
        t = ["cloudy","breezy","cool","mild"]; tags += t*2
    elif temp >= 8:
        t = ["cool","chilly","autumn","crisp","cold"]; tags += t*3
    elif temp >= 1:
        t = ["cold","winter","frost","chilly","below 10"]; tags += t*3
    elif temp > -10:
        t = ["freezing","arctic","bitter cold","ice","frost","below zero"]; tags += t*3
    else:
        t = ["polar","arctic","extreme cold","tundra","sub-zero","blizzard"]; tags += t*3
    if any(x in c for x in ["thunderstorm","lightning","storm"]): tags += ["thunderstorm","lightning","storm"]
    elif any(x in c for x in ["snow","blizzard","sleet"]): tags += ["snowy","snowfall","snow","winter"]
    elif any(x in c for x in ["fog","mist","haze"]): tags += ["foggy","misty","haze"]
    elif any(x in c for x in ["heavy rain","heavy intensity"]): tags += ["heavy rain","pouring","downpour"]
    elif any(x in c for x in ["rain","drizzle"]): tags += ["light rain","drizzle","wet"]
    elif any(x in c for x in ["cloud","overcast","broken"]) and temp>=14: tags += ["cloudy","overcast","breezy"]
    elif any(x in c for x in ["clear","sunny","sun"]) and temp>=14: tags += ["sunny","clear sky"]
    if wind >= 50: tags += ["windy","gusty","gale force","strong wind"]*2
    if humidity >= 80 and temp >= 26: tags += ["humid","tropical","muggy","sticky","monsoon"]*2
    return " ".join(tags)

def fetch_weather(city):
    try:
        r = requests.get(f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric", timeout=10)
        if r.status_code == 200:
            d = r.json()
            return {
                "ok": True,
                "city": d["name"], "country": d["sys"]["country"],
                "temp": round(d["main"]["temp"], 1),
                "feels_like": round(d["main"]["feels_like"], 1),
                "humidity": d["main"]["humidity"],
                "wind_kmh": round(d["wind"]["speed"] * 3.6, 1),
                "condition": d["weather"][0]["description"],
            }
        return {"ok": False, "error": f"HTTP {r.status_code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def match_profile(condition, temp, wind, humidity):
    query  = enrich_query(condition, temp, wind, humidity)
    corpus = df["keywords"].tolist()
    vec    = TfidfVectorizer()
    matrix = vec.fit_transform([query] + corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    idx    = scores.argmax()
    return df.iloc[idx], round(float(scores[idx]), 2)

SEP = "=" * 80

print(SEP)
print(f"  WEATHER ADVISOR — FULL VALIDATION REPORT ({len(CITIES)} cities)")
print(SEP)

for city in CITIES:
    w = fetch_weather(city)
    if not w["ok"]:
        print(f"\n❌  {city}: {w['error']}")
        continue

    profile, score = match_profile(w["condition"], w["temp"], w["wind_kmh"], w["humidity"])

    print(f"\n{'─'*80}")
    print(f"  📍 {w['city']}, {w['country']}")
    print(f"  🌡  {w['temp']}°C  |  Feels {w['feels_like']}°C  |  💧{w['humidity']}%  |  💨{w['wind_kmh']} km/h")
    print(f"  ☁  Condition : {w['condition']}")
    print(f"  ✅ Matched   : {profile['label']} {profile['emoji']}  (score: {score})")
    print()
    print(f"  👕 WHAT TO WEAR")
    print(f"     Top      : {profile['outfit_top']}")
    print(f"     Bottom   : {profile['outfit_bottom']}")
    print(f"     Shoes    : {profile['outfit_footwear']}")
    print(f"     Layer    : {profile['outfit_layer']}")
    print(f"     Acc      : {profile['accessories']}")
    print()
    print(f"  🚫 AVOID     : {profile['avoid_activities']}")
    print()
    print(f"  🏃 BEST ACTS : {profile['best_activities']}")
    print()
    print(f"  🍽  FOOD     : {profile['food_drink_tips']}")
    print()
    print(f"  💊 HEALTH    : {profile['health_tips']}")
    print()
    print(f"  ⚠️  WARNING  : {profile['warning']}")

print(f"\n{SEP}")
print("  VALIDATION COMPLETE")
print(SEP)
