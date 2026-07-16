import requests
from flask import current_app


def get_current_weather(city, unit='metric'):
    api_key = current_app.config['OPENWEATHER_API_KEY']
    base_url = current_app.config['OPENWEATHER_BASE_URL']
    url = f"{base_url}/weather"
    params = {'q': city, 'appid': api_key, 'units': unit}

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            return resp.json(), None
        elif resp.status_code == 404:
            return None, 'City not found.'
        else:
            return None, 'Weather service unavailable.'
    except requests.exceptions.Timeout:
        return None, 'Request timed out.'
    except requests.exceptions.ConnectionError:
        return None, 'Network error. Check your connection.'


def get_forecast(city, unit='metric'):
    api_key = current_app.config['OPENWEATHER_API_KEY']
    base_url = current_app.config['OPENWEATHER_BASE_URL']
    url = f"{base_url}/forecast"
    params = {'q': city, 'appid': api_key, 'units': unit, 'cnt': 40}

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            # Group forecasts by day (one entry per day at noon)
            daily = {}
            for item in data.get('list', []):
                date = item['dt_txt'].split(' ')[0]
                hour = item['dt_txt'].split(' ')[1]
                if date not in daily and hour == '12:00:00':
                    daily[date] = item
            # Fallback: if noon not available, take first entry of the day
            if len(daily) < 5:
                for item in data.get('list', []):
                    date = item['dt_txt'].split(' ')[0]
                    if date not in daily:
                        daily[date] = item
            return list(daily.values())[:5], None
        elif resp.status_code == 404:
            return None, 'City not found.'
        else:
            return None, 'Forecast service unavailable.'
    except requests.exceptions.RequestException:
        return None, 'Failed to fetch forecast.'


def get_weather_by_coords(lat, lon, unit='metric'):
    api_key = current_app.config['OPENWEATHER_API_KEY']
    base_url = current_app.config['OPENWEATHER_BASE_URL']
    url = f"{base_url}/weather"
    params = {'lat': lat, 'lon': lon, 'appid': api_key, 'units': unit}

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            return resp.json(), None
        else:
            return None, 'Weather service unavailable.'
    except requests.exceptions.Timeout:
        return None, 'Request timed out.'
    except requests.exceptions.ConnectionError:
        return None, 'Network error. Check your connection.'


def get_forecast_by_coords(lat, lon, unit='metric'):
    api_key = current_app.config['OPENWEATHER_API_KEY']
    base_url = current_app.config['OPENWEATHER_BASE_URL']
    url = f"{base_url}/forecast"
    params = {'lat': lat, 'lon': lon, 'appid': api_key, 'units': unit, 'cnt': 40}

    try:
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            daily = {}
            for item in data.get('list', []):
                date = item['dt_txt'].split(' ')[0]
                hour = item['dt_txt'].split(' ')[1]
                if date not in daily and hour == '12:00:00':
                    daily[date] = item
            if len(daily) < 5:
                for item in data.get('list', []):
                    date = item['dt_txt'].split(' ')[0]
                    if date not in daily:
                        daily[date] = item
            return list(daily.values())[:5], None
        else:
            return None, 'Forecast service unavailable.'
    except requests.exceptions.RequestException:
        return None, 'Failed to fetch forecast.'


def get_weather_icon_url(icon_code):
    return f"https://openweathermap.org/img/wn/{icon_code}@2x.png"
