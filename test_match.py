import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv("weather_dataset_new.csv")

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
    if wind >= 30: tags += ["windy","gusty","gale force","strong wind"]*2
    return " ".join(tags)

tests = [
    ("overcast clouds",  1.6,  7.5,  60),   # Yakutsk
    ("broken clouds",   40.8,  2.6,  16),   # Lahore
    ("light rain",      14.0, 15.0,  70),   # Light rain
    ("clear sky",       36.0,  5.0,  20),   # Hot sunny
    ("snow",            -5.0, 10.0,  30),   # Snowy
    ("overcast clouds", -20.0,10.0,  15),   # Polar
    ("clear sky",        6.0,  5.0,  25),   # Cold winter sunny
    ("overcast clouds",  9.5, 34.3,  77),   # Wellington — should be Windy
    ("clear sky",       18.7, 28.0,  58),   # Tokyo — mild+windy
]

for cond, temp, wind, hum in tests:
    query  = enrich_query(cond, temp, wind, hum)
    corpus = df["keywords"].tolist()
    vec    = TfidfVectorizer()
    matrix = vec.fit_transform([query] + corpus)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    idx    = scores.argmax()
    label  = df.iloc[idx]["label"]
    print(f"  {cond:25s} {temp}C  ->  {label}")
