from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import mongo
from app.services.weather_service import (get_current_weather, get_forecast,
                                           get_weather_icon_url,
                                           get_weather_by_coords, get_forecast_by_coords)
from app.services.recommendation_service import get_recommendations
from app.models import make_search_entry

weather_bp = Blueprint('weather', __name__, url_prefix='/weather')


def get_user_unit():
    settings = mongo.db.settings.find_one({'user_id': current_user._id})
    return settings.get('unit', 'metric') if settings else 'metric'


@weather_bp.route('/quick-coords')
def quick_coords():
    """Public endpoint — returns minimal weather data for the navbar widget."""
    from app.services.weather_service import get_weather_by_coords, get_weather_icon_url
    try:
        lat = float(request.args.get('lat'))
        lon = float(request.args.get('lon'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid coordinates'}), 400

    from flask_login import current_user as cu
    unit = 'metric'
    if cu.is_authenticated:
        s = mongo.db.settings.find_one({'user_id': cu._id})
        unit = (s or {}).get('unit', 'metric')

    data, error = get_weather_by_coords(lat, lon, unit)
    if not data:
        return jsonify({'error': error}), 500

    icon_code = data['weather'][0].get('icon', '01d')
    unit_symbol = '°C' if unit == 'metric' else '°F'
    return jsonify({
        'city': data['name'],
        'country': data['sys']['country'],
        'temp': round(data['main']['temp']),
        'description': data['weather'][0]['description'],
        'icon': f"https://openweathermap.org/img/wn/{icon_code}.png",
        'unit_symbol': unit_symbol
    })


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


@weather_bp.route('/by-coords')
@login_required
def weather_by_coords():
    try:
        lat = float(request.args.get('lat'))
        lon = float(request.args.get('lon'))
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid coordinates'}), 400

    unit = get_user_unit()
    unit_symbol = '°C' if unit == 'metric' else '°F'

    weather_data, error = get_weather_by_coords(lat, lon, unit)
    if not weather_data:
        return jsonify({'error': error}), 500

    forecast_data, _ = get_forecast_by_coords(lat, lon, unit)
    recommendations = get_recommendations(weather_data)
    icon_code = weather_data['weather'][0].get('icon', '01d')
    icon_url = get_weather_icon_url(icon_code)

    # Save to search history
    country = weather_data.get('sys', {}).get('country', '')
    entry = make_search_entry(current_user._id, weather_data['name'], country)
    mongo.db.search_history.insert_one(entry)

    return jsonify({
        'weather': weather_data,
        'forecast': forecast_data,
        'recommendations': recommendations,
        'icon_url': icon_url,
        'unit_symbol': unit_symbol,
        'city': weather_data['name']
    })
