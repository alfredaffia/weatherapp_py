# """Configuration loaded from the project .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

API_KEY = os.getenv("OWM_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")  # signs the login session
BASE_URL = "https://api.openweathermap.org/data/2.5"
UNITS = "metric"  # Celsius, metre/sec
ALLOWED_EMAIL_DOMAIN = "gmail.com"
