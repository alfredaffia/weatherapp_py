# 4cast

A small weather web app that tells you what the weather means for your day, not just the numbers.

You make an account, save the towns you care about, and 4cast gives you one clear line of advice like *"Rain likely. Carry an umbrella and keep your laundry inside."* Under that you get the current weather and a five day forecast, plus the best day this week to plan an outdoor task around.

![The 4cast dashboard](docs/dashboard.png)

## The problem it solves

Most weather apps show you numbers. Humidity 78%, wind 4 m/s, pressure 1011 hPa. Those are facts, not answers. You still have to work out what they mean. So people hang clothes out and it rains, or leave home with no umbrella.

4cast reads the same data and finishes the job. It solves two problems:

- **Today:** what should I do right now? A plain tip based on the current weather.
- **The week ahead:** which day is best to plan around? A planner that scores the five day forecast and picks the best day.

## Features

- One line weather tip for right now
- Best day this week planner
- Search any town, even before you sign up
- Save your towns to your account for one tap access
- Accounts with sign up, log in, and safe password storage
- Five day forecast
- Works on phone and desktop

## Built with

- **Python** and **Flask** for the server and the web addresses
- **Jinja** to build the HTML pages
- **SQLite** for the database, one file, built into Python
- **Werkzeug** to scramble passwords before saving them
- **Requests** to call the weather service
- **OpenWeatherMap API** for the weather
- **HTML and CSS**, written by hand

## Project structure

```
4cast/
├── backend/
│   ├── app.py              the web addresses
│   ├── auth.py             sign up, log in, log out
│   ├── weather_service.py  gets weather, makes the tip and the plan
│   ├── db.py               talks to the database
│   ├── config.py           reads settings from .env
│   └── requirements.txt
├── database/
│   ├── schema.sql          the two tables
│   └── 4cast.db            the database file, made on first run
├── frontend/
│   ├── templates/          the page files
│   └── static/style.css    all the styling
├── wsgi.py                 entry point for hosting
└── .env                    secrets, never shared
```

The `templates` folder holds the pages. Files whose names start with an underscore, like `_form.html`, `_search.html`, and `_weather.html`, are shared pieces pulled into other pages so we do not repeat code.

## Getting started

You need Python 3 and a free OpenWeatherMap API key from [openweathermap.org](https://openweathermap.org).

**1. Get the code**

```bash
git clone <your-repo-url>
cd 4cast
```

**2. Add your secrets**

Make a file called `.env` in the project root:

```
OWM_API_KEY=your_key_here
SECRET_KEY=any-long-random-string
```

The `.env` file is ignored by Git, so your key stays on your machine.

**3. Install the packages**

```bash
pip install -r backend/requirements.txt
```

**4. Run it**

```bash
cd backend
python app.py
```

Open `http://127.0.0.1:5000` in your browser. The database is created for you on the first run.

## How it works

The browser asks for a page. Flask matches the address to a function, checks if you are logged in, reads the database and the weather service, works out the tip and the plan, fills the page template, and sends it back. Every page is built fresh, so the site is dynamic, not static.

The database has two tables. `users` holds one row per person with their email and scrambled password. `saved_places` holds one row per saved town with the id of the user who owns it. This is a one to many link, one user to many places. Every query uses `?` placeholders so user input can never run as a command.

## Deploying

The project includes a `wsgi.py` entry point and `gunicorn` in the requirements, so it can run on a host like Render.

- **Build command:** `pip install -r backend/requirements.txt`
- **Start command:** `gunicorn wsgi:app`
- Add `OWM_API_KEY` and `SECRET_KEY` as environment variables on the host, since `.env` is not shared.

Note that a free host may wipe the database file on restart, so saved accounts can reset. That is fine for a demo.

## Learn more

For a full walk through of the code, the folders, the database, and how to build one like it, see **[4cast-Project-Guide.pdf](4cast-Project-Guide.pdf)** in this folder.

## Credits

Built by Group 4 for COS121.
