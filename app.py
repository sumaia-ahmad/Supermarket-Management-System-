from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from database import Database
from routes.categories import categories_bp
from routes.products import products_bp
from routes.invoices import invoices_bp
from routes.users import users_bp

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)
app.register_blueprint(categories_bp)
app.register_blueprint(products_bp)
app.register_blueprint(invoices_bp)
app.register_blueprint(users_bp)


@app.route('/')
def home():
      return jsonify({
          'success': True,
          'message': 'Welcome to Supermarket API! 🛒',
          'version': '1.0.0',
          'endpoints': {
              '/': 'API Documentation',
              '/test-db': 'Test database connection'
          }
      })

@app.route('/test-db')
def test_database():
      try:
          if Database.test_connection():
              return jsonify({
                  'success': True,
                  'message': 'Database connection successful! ✅'
              })
          else:
              return jsonify({
                  'success': False,
                  'message': 'Database connection failed! ❌'
              }), 500
      except Exception as e:
          return jsonify({
              'success': False,
              'message': f'Error: {str(e)}'
          }), 500


if __name__ == '__main__':
      print("="*50)
      print("🚀 Starting Supermarket API Server...")
      print(f"🌐 Server running on: http://127.0.0.1:{Config.PORT}")
      print("="*50)

      Database.initialize_pool()

      app.run(
          host='0.0.0.0',
          port=Config.PORT,
          debug=Config.DEBUG
      )
