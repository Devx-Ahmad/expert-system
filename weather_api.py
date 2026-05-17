import requests

API_KEY = "ba714050d5c18c830342be2add513d04"
BASE    = "https://api.openweathermap.org/data/2.5"

def fetch_weather(city: str) -> dict:
    try:
        r = requests.get(
            f"{BASE}/weather",
            params={"q": city, "appid": API_KEY, "units": "metric"},
            timeout=10,
        )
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
                "icon_code":  d["weather"][0]["icon"],
                "pressure":   d["main"]["pressure"],
                "visibility": round(d.get("visibility", 10000) / 1000, 1),
                "uv_index":   None,  # requires separate call
            }
        errors = {
            401: "Invalid API key.",
            404: f"City '{city}' not found — try another spelling.",
            429: "Too many requests — wait a moment.",
        }
        return {"ok": False, "error": errors.get(r.status_code, f"API error {r.status_code}")}
    except requests.exceptions.Timeout:
        return {"ok": False, "error": "Request timed out — check your connection."}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def fetch_forecast(city: str) -> dict:
    try:
        r = requests.get(
            f"{BASE}/forecast",
            params={"q": city, "appid": API_KEY, "units": "metric", "cnt": 40},
            timeout=10,
        )
        if r.status_code != 200:
            return {"ok": False}

        data = r.json()
        seen, days = set(), []

        for item in data["list"]:
            date = item["dt_txt"].split(" ")[0]
            if date in seen:
                continue
            seen.add(date)
            days.append({
                "date":      date,
                "temp_max":  round(item["main"]["temp_max"], 1),
                "temp_min":  round(item["main"]["temp_min"], 1),
                "condition": item["weather"][0]["description"],
                "icon":      item["weather"][0]["icon"],
            })
            if len(days) == 7:
                break

        return {"ok": True, "days": days}
    except Exception:
        return {"ok": False}
