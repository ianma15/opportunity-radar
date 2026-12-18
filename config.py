import os
from dotenv import load_dotenv

load_dotenv()

SMTP_USER = os.getenv("SMTP_USER")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD")
SMTP_RECIPIENT = os.getenv("SMTP_RECIPIENT")
SMTP_FROM = os.getenv("SMTP_FROM")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
DB_PATH = os.getenv("DB_PATH", "opportunity_radar.db")
MIN_RELEVANCE_SCORE = float(os.getenv("MIN_RELEVANCE_SCORE", 30))