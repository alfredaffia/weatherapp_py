"""User registration, login and logout."""
import re
from functools import wraps

from flask import Blueprint, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import db

auth = Blueprint("auth", __name__)

# A basic email shape: something@something.something
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def login_required(view):
    """Send visitors to the login page if they aren't signed in."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


@auth.route("/register", methods=["GET", "POST"])
def register():
    # Already signed in? No need for the sign up page.
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if not EMAIL_RE.match(email):
            return render_template("register.html", error="Please enter a valid email address.")
        if db.query("SELECT id FROM users WHERE email = ?", (email,), one=True):
            return render_template("register.html", error="Email already registered.")
        user_id = db.execute(
            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
            (email, generate_password_hash(password)),
        )
        session["user_id"] = user_id
        return redirect(url_for("dashboard"))
    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    # Already signed in? Send them to the dashboard.
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        user = db.query("SELECT * FROM users WHERE email = ?", (email,), one=True)
        if not user or not check_password_hash(user["password_hash"], request.form["password"]):
            return render_template("login.html", error="Wrong email or password."), 401
        session["user_id"] = user["id"]
        return redirect(url_for("dashboard"))
    return render_template("login.html")


@auth.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))
