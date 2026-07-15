from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app import mongo
from app.services.weather_service import get_current_weather, get_forecast, get_weather_icon_url
from app.services.recommendation_service import get_recommendations
from app.models import make_search_entry

weather_bp = Blueprint('weather', __name__, url_prefix='/weather')


def get_user_unit():
    settings = mongo.db.settings.find_one({'user_id': current_user._id})
    return settings.get('unit', 'metric') if settings else 'metric'


@weather_bp.route('/', methods=['GET', 'POST'])
@login_required
def weather():
    weather_data = None
    forecast_data = None
    recommendations = []
    city = ''
    error = None
    icon_url = None
    unit = get_user_unit()
    unit_symbol = '°C' if unit == 'metric' else '°F'

    # Search via POST form, GET query param, or default city from settings
    city = request.form.get('city') or request.args.get('city', '')
    if not city:
        settings = mongo.db.settings.find_one({'user_id': current_user._id})
        city = (settings or {}).get('default_city', '')

    if city:
        weather_data, error = get_current_weather(city, unit)
        if weather_data:
            forecast_data, _ = get_forecast(city, unit)
            recommendations = get_recommendations(weather_data)
            icon_code = weather_data['weather'][0].get('icon', '01d')
            icon_url = get_weather_icon_url(icon_code)

            # Save to search history
            country = weather_data.get('sys', {}).get('country', '')
            entry = make_search_entry(current_user._id, weather_data['name'], country)
            mongo.db.search_history.insert_one(entry)
        else:
            flash(error, 'error')

    return render_template('dashboard/weather.html',
                           weather=weather_data,
                           forecast=forecast_data,
                           recommendations=recommendations,
                           city=city,
                           icon_url=icon_url,
                           unit_symbol=unit_symbol)
