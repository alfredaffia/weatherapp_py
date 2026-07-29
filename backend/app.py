"""4cast - a personal weather advisor. Flask app and routes."""
from flask import Flask, redirect, render_template, request, session, url_for

import auth
import config
import db
import weather_service

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend/static",
)
app.secret_key = config.SECRET_KEY
app.register_blueprint(auth.auth)

db.init()


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    city = request.args.get("city", "").strip()
    weather, error = None, None
    if city:
        try:
            weather = weather_service.get_weather(city=city)
        except weather_service.WeatherError as exc:
            error = str(exc)
    return render_template("home.html", weather=weather, city=city, error=error)


@app.route("/dashboard")
@auth.login_required
def dashboard():
    city = request.args.get("city", "").strip()
    places = db.query(
        "SELECT * FROM saved_places WHERE user_id = ? ORDER BY id", (session["user_id"],)
    )
    # No search yet? Fall back to the first saved place.
    if not city and places:
        city = places[0]["city"]

    weather, error = None, None
    try:
        if city:
            weather = weather_service.get_weather(city=city)
        else:
            # Brand new user: approximate their location by IP.
            ip = request.headers.get("X-Forwarded-For", request.remote_addr)
            coords = weather_service.locate_by_ip(ip.split(",")[0].strip())
            if coords:
                weather = weather_service.get_weather(lat=coords[0], lon=coords[1])
            else:
                error = "Search a city to get started."
    except weather_service.WeatherError as exc:
        error = str(exc)

    return render_template(
        "dashboard.html", weather=weather, city=city, places=places, error=error
    )


@app.route("/save", methods=["POST"])
@auth.login_required
def save():
    city = request.form["city"].strip()
    if city:
        db.execute(
            "INSERT INTO saved_places (user_id, city) VALUES (?, ?)",
            (session["user_id"], city),
        )
    return redirect(url_for("dashboard", city=city))


@app.route("/delete/<int:place_id>", methods=["POST"])
@auth.login_required
def delete(place_id):
    db.execute(
        "DELETE FROM saved_places WHERE id = ? AND user_id = ?",
        (place_id, session["user_id"]),
    )
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
