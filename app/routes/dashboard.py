from flask import Blueprint, render_template
from flask_login import login_required, current_user
from datetime import datetime
from app import mongo
from app.services.weather_service import get_current_weather, get_forecast, get_weather_icon_url

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def dashboard():
    recent = list(mongo.db.search_history.find(
        {'user_id': current_user._id}
    ).sort('searched_at', -1).limit(5))

    favorites = list(mongo.db.favorites.find({'user_id': current_user._id}))

    # Get user unit preference
    settings = mongo.db.settings.find_one({'user_id': current_user._id})
    unit = (settings or {}).get('unit', 'metric')
    unit_symbol = '°C' if unit == 'metric' else '°F'

    # Fetch current weather for each favorite (silently skip failures)
    favs_weather = {}
    for fav in favorites:
        data, _ = get_current_weather(fav['city'], unit)
        if data:
            favs_weather[fav['city']] = {
                'temp': round(data['main']['temp']),
                'icon': f"https://openweathermap.org/img/wn/{data['weather'][0]['icon']}.png",
                'desc': data['weather'][0]['description']
            }

    # Fetch 5-day forecast for the last searched city
    mini_forecast = []
    forecast_city = None
    if recent:
        forecast_city = recent[0]['city']
        forecast_data, _ = get_forecast(forecast_city, unit)
        if forecast_data:
            mini_forecast = forecast_data[:5]

    return render_template('dashboard/dashboard.html',
                           recent=recent,
                           favorites=favorites,
                           favs_weather=favs_weather,
                           mini_forecast=mini_forecast,
                           forecast_city=forecast_city,
                           unit_symbol=unit_symbol,
                           now=datetime.now())
