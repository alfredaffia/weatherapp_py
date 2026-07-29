"""Talks to the OpenWeatherMap API and shapes the data for the frontend."""
from datetime import datetime

import requests

import config


class WeatherError(Exception):
    """Raised when the weather data can't be retrieved."""


def locate_by_ip(ip):
    """Return (lat, lon) for a client IP, or None if it can't be resolved.

    Private/loopback addresses (e.g. local development) have no public
    location, so we let the service fall back to the caller's own IP.
    """
    if not ip or ip == "::1" or ip.startswith(("127.", "10.", "192.168.", "172.")):
        ip = ""
    data = requests.get(f"http://ip-api.com/json/{ip}", timeout=10).json()
    if data.get("status") != "success":
        return None
    return data["lat"], data["lon"]


def _get(endpoint, query):
    """Call an OWM endpoint with a location query (city or coords)."""
    resp = requests.get(
        f"{config.BASE_URL}/{endpoint}",
        params={**query, "units": config.UNITS, "appid": config.API_KEY},
        timeout=10,
    )
    if resp.status_code == 404:
        raise WeatherError("Location not found.")
    if resp.status_code != 200:
        raise WeatherError(resp.json().get("message", "Weather service error."))
    return resp.json()


def _condition(entry):
    """Pull the shared weather fields out of a current/forecast entry."""
    w = entry["weather"][0]
    return {
        "temp": round(entry["main"]["temp"]),
        "feels_like": round(entry["main"]["feels_like"]),
        "humidity": entry["main"]["humidity"],
        "pressure": entry["main"]["pressure"],
        "wind": round(entry["wind"]["speed"], 1),
        "description": w["description"].title(),
        "icon": w["icon"],
    }


def advice(current):
    """Turn the raw numbers into one plain recommendation."""
    text = current["description"].lower()
    if "rain" in text or "drizzle" in text or "thunder" in text:
        return "Rain likely - carry an umbrella and keep your laundry inside."
    if "snow" in text:
        return "Snow expected - dress warm and keep laundry indoors."
    if current["wind"] >= 10:
        return "Very windy - secure light items and pegs if you hang clothes out."
    if "clear" in text and current["humidity"] < 70:
        return "Great drying weather - a good day to wash and hang clothes outside."
    if current["humidity"] >= 85:
        return "Very humid - washing will dry slowly outside today."
    return "Mild and calm - nothing to worry about today."

def _day_score(day):
    """Rate a forecast day for drying clothes or outdoor plans. Higher is better."""
    text = day["description"].lower()
    score = 100
    if any(k in text for k in ("rain", "drizzle", "thunder", "snow")):
        score -= 60
    elif "cloud" in text:
        score -= 15
    if day["humidity"] >= 85:
        score -= 25
    elif day["humidity"] >= 70:
        score -= 10
    if day["wind"] >= 10:
        score -= 15
    return score


def plan_week(forecast):
    """Pick the best upcoming day, and list the good and bad ones."""
    best = max(forecast, key=_day_score)
    good = [d["day"] for d in forecast if _day_score(d) >= 80]
    avoid = [d["day"] for d in forecast if _day_score(d) < 50 and d["day"] != best["day"]]
    return {"best": best, "score": _day_score(best), "good": good, "avoid": avoid}


def get_weather(city=None, lat=None, lon=None):
    """Return current conditions plus a 5-day forecast for a location.

    Accepts either a city name or lat/lon coordinates.
    """
    query = {"q": city} if city else {"lat": lat, "lon": lon}
    current = _get("weather", query)
    forecast = _get("forecast", query)

    # OWM forecast is in 3-hour UTC steps; keep the midday reading for each day.
    days = {}
    for entry in forecast["list"]:
        date = datetime.utcfromtimestamp(entry["dt"])
        if date.hour == 12 and date.date() not in days:
            days[date.date()] = {"day": date.strftime("%a"), **_condition(entry)}

    conditions = _condition(current)
    forecast_days = list(days.values())
    return {
        "city": f"{current['name']}, {current['sys']['country']}",
        "current": conditions,
        "advice": advice(conditions),
        "forecast": forecast_days,
        "plan": plan_week(forecast_days) if forecast_days else None,
    }
