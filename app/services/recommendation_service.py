def get_recommendations(weather_data):
    """Return activity/clothing recommendations based on current weather."""
    if not weather_data:
        return []

    recommendations = []
    condition = weather_data.get('weather', [{}])[0].get('main', '').lower()
    temp = weather_data.get('main', {}).get('temp', 20)
    wind_speed = weather_data.get('wind', {}).get('speed', 0)
    humidity = weather_data.get('main', {}).get('humidity', 50)

    # Temperature based
    if temp >= 30:
        recommendations.append({'icon': '🌡️', 'text': 'Very hot — stay hydrated and avoid direct sun.'})
        recommendations.append({'icon': '👕', 'text': 'Wear light, breathable clothing.'})
    elif temp >= 20:
        recommendations.append({'icon': '😎', 'text': 'Pleasant weather — great for outdoor activities.'})
        recommendations.append({'icon': '👕', 'text': 'Light clothing is ideal.'})
    elif temp >= 10:
        recommendations.append({'icon': '🧥', 'text': 'Cool weather — a light jacket would help.'})
    else:
        recommendations.append({'icon': '🧤', 'text': 'Cold weather — dress in warm layers.'})

    # Condition based
    if 'rain' in condition or 'drizzle' in condition:
        recommendations.append({'icon': '☂️', 'text': 'Carry an umbrella — rain expected.'})
        recommendations.append({'icon': '🚗', 'text': 'Drive carefully on wet roads.'})
    elif 'thunderstorm' in condition:
        recommendations.append({'icon': '⚡', 'text': 'Thunderstorm — stay indoors if possible.'})
    elif 'snow' in condition:
        recommendations.append({'icon': '❄️', 'text': 'Snow expected — wear waterproof boots.'})
    elif 'clear' in condition:
        recommendations.append({'icon': '🌞', 'text': 'Clear skies — perfect for a walk or outdoor plans.'})
        recommendations.append({'icon': '🕶️', 'text': 'Don\'t forget sunglasses.'})
    elif 'cloud' in condition:
        recommendations.append({'icon': '☁️', 'text': 'Cloudy — light jacket may be useful.'})
    elif 'mist' in condition or 'fog' in condition:
        recommendations.append({'icon': '🌫️', 'text': 'Low visibility — drive slowly and use headlights.'})

    # Wind
    if wind_speed > 10:
        recommendations.append({'icon': '💨', 'text': 'Strong winds — secure loose outdoor items.'})

    # Humidity
    if humidity > 80:
        recommendations.append({'icon': '💧', 'text': 'High humidity — it may feel hotter than it is.'})

    return recommendations
