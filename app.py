from datetime import date, datetime

from flask import Flask, jsonify, request, session
from flask.json.provider import DefaultJSONProvider
from werkzeug.exceptions import HTTPException

from config import Config
from database import Database
from routes.auth import auth_bp
from routes.categories import categories_bp
from routes.invoices import invoices_bp
from routes.products import products_bp
from routes.users import users_bp
from utils.validation import ApiError

# The frontend is served by Flask too, so the pages and the API share one address
# and the login cookie works without cross-origin settings.
app = Flask(__name__, static_folder='frontend', static_url_path='')
app.config.from_object(Config)


class JSONProvider(DefaultJSONProvider):
    @staticmethod
    def default(o):
        # Dates as ISO text ("2026-10-31T13:59:50"), which browsers read as local time.
        if isinstance(o, (date, datetime)):
            return o.isoformat()
        return DefaultJSONProvider.default(o)


app.json = JSONProvider(app)

app.register_blueprint(auth_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(products_bp)
app.register_blueprint(invoices_bp)
app.register_blueprint(users_bp)

# API addresses that work without signing in.
PUBLIC_API_PATHS = ('/api/auth/login', '/api/health')


@app.before_request
def require_login():
    if request.path.startswith('/api/') and request.path not in PUBLIC_API_PATHS and 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please log in first'}), 401


@app.errorhandler(ApiError)
def handle_api_error(error):
    return jsonify({'success': False, 'message': error.message}), error.status


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    if isinstance(error, HTTPException):
        return jsonify({'success': False, 'message': error.description}), error.code
    # Full details go to the server log; the user only sees a general message.
    app.logger.exception(error)
    return jsonify({'success': False, 'message': 'Something went wrong. Please try again.'}), 500


@app.route('/')
def home():
    return app.send_static_file('index.html')


@app.route('/api/health')
def health():
    if Database.test_connection():
        return jsonify({'success': True, 'message': 'Database connection successful'}), 200
    return jsonify({'success': False, 'message': 'Database connection failed'}), 500


if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Starting Supermarket Management System...")
    print(f"🌐 Open http://127.0.0.1:{Config.PORT}")
    print("=" * 50)

    Database.initialize_pool()
    app.run(host='127.0.0.1', port=Config.PORT, debug=Config.DEBUG)
