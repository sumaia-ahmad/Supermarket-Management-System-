import os
from decimal import Decimal

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('FLASK_DEBUG', 'False') == 'True'
    PORT = int(os.getenv('FLASK_PORT', 8000))

    # Sales tax applied to every invoice, in percent.
    TAX_PERCENTAGE = Decimal(os.getenv('TAX_PERCENTAGE', '16'))

    # Login cookie: not readable from JavaScript, not sent with cross-site requests.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'supermarket_db'),
        'charset': 'utf8mb4',
        'autocommit': False
    }

    JSON_AS_ASCII = False
