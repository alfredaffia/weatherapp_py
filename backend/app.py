"""Flask app: renders the weather page entirely server-side."""
from flask import Flask, render_template, request

import weather_service

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static",
)


@app.route("/")
def index():
    city = request.args.get("city", "").strip()
    lat, lon = request.args.get("lat"), request.args.get("lon")
    weather, error, ip_based = None, None, False
    try:
        if city:
            weather = weather_service.get_weather(city=city)
        elif lat and lon:
            # Precise location shared by the browser.
            weather = weather_service.get_weather(lat=lat, lon=lon)
        else:
            # No search yet: approximate the visitor by IP as a fallback.
            ip = request.headers.get("X-Forwarded-For", request.remote_addr)
            coords = weather_service.locate_by_ip(ip.split(",")[0].strip())
            if coords:
                weather = weather_service.get_weather(lat=coords[0], lon=coords[1])
                ip_based = True
            else:
                error = "Search a city to see its weather."
    except weather_service.WeatherError as exc:
        error = str(exc)
    return render_template(
        "index.html", weather=weather, city=city, error=error, ip_based=ip_based
    )


if __name__ == "__main__":
    app.run(debug=True)
