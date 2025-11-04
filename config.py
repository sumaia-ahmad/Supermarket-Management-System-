import os
from dotenv import load_dotenv
load_dotenv()


class Config:
      SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
      DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
      PORT = int(os.getenv('FLASK_PORT', 8000))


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



