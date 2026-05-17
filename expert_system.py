import collections, collections.abc
collections.Mapping = collections.abc.Mapping
collections.Callable = collections.abc.Callable
collections.MutableMapping = collections.abc.MutableMapping

from experta import *


class WeatherFact(Fact):
    temp      = Field(float, mandatory=True)
    humidity  = Field(float, mandatory=True)
    wind      = Field(float, mandatory=True)
    condition = Field(str,   mandatory=True)


class WeatherExpert(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.alerts = []

    @Rule(WeatherFact(temp=P(lambda t: t >= 42)))
    def extreme_heat(self):
        self.alerts.append(("🔥 Extreme Heat", "Stay indoors between 11am–4pm. Risk of heatstroke is very high."))

    @Rule(WeatherFact(temp=P(lambda t: 38 <= t < 42)))
    def severe_heat(self):
        self.alerts.append(("☀️ Severe Heat", "Limit outdoor exposure. Drink at least 3L of water today."))

    @Rule(WeatherFact(temp=P(lambda t: t <= 0)))
    def freezing(self):
        self.alerts.append(("🥶 Freezing", "Wear thermal layers and cover all exposed skin. Black ice risk on roads."))

    @Rule(WeatherFact(temp=P(lambda t: 0 < t <= 8)))
    def very_cold(self):
        self.alerts.append(("❄️ Very Cold", "Double-layer insulation recommended. Windchill may make it feel colder."))

    @Rule(WeatherFact(humidity=P(lambda h: h >= 80), temp=P(lambda t: t >= 26)))
    def humid_heat(self):
        self.alerts.append(("💧 High Humidity", "Moisture-wicking or linen fabrics recommended. Dehydration risk elevated."))

    @Rule(WeatherFact(wind=P(lambda w: w >= 60)))
    def gale_wind(self):
        self.alerts.append(("🌀 Gale Force Winds", "Dangerous winds. Avoid driving high-sided vehicles. Stay clear of trees."))

    @Rule(WeatherFact(wind=P(lambda w: 40 <= w < 60)))
    def strong_wind(self):
        self.alerts.append(("💨 Strong Winds", "Secure loose outdoor items. Umbrellas will turn inside out."))

    @Rule(WeatherFact(condition=P(lambda c: any(x in c.lower() for x in ["storm", "thunder", "lightning"]))))
    def storm(self):
        self.alerts.append(("⚡ Thunderstorm", "Stay indoors. Unplug electronics. Avoid open water and high ground."))

    @Rule(WeatherFact(condition=P(lambda c: "snow" in c.lower() or "blizzard" in c.lower())))
    def snow(self):
        self.alerts.append(("🌨️ Snowfall", "Waterproof boots essential. Drive slowly and allow extra stopping distance."))

    @Rule(WeatherFact(condition=P(lambda c: "fog" in c.lower() or "mist" in c.lower())))
    def fog(self):
        self.alerts.append(("🌫️ Low Visibility", "Use fog lights when driving. Reduce speed. Allow longer journey times."))

    @Rule(WeatherFact(condition=P(lambda c: "heavy rain" in c.lower() or "extreme" in c.lower())))
    def heavy_rain(self):
        self.alerts.append(("🌊 Heavy Rainfall", "Flash flood risk in low-lying areas. Avoid crossing flooded roads."))


def get_alerts(temp, humidity, wind, condition):
    engine = WeatherExpert()
    engine.reset()
    engine.declare(WeatherFact(
        temp=float(temp),
        humidity=float(humidity),
        wind=float(wind),
        condition=str(condition),
    ))
    engine.run()
    return engine.alerts
