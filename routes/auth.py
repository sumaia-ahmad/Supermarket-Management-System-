from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from config import Config
from database import Database
from utils.validation import ApiError

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    users = Database.execute_query(
        "SELECT id, username, full_name, password_hash FROM users WHERE username = %s", (username,)
    )
    if not users or not check_password_hash(users[0]['password_hash'], password):
        raise ApiError('Wrong username or password', 401)

    user = users[0]
    session.clear()
    session['user_id'] = user['id']
    session['full_name'] = user['full_name']
    return jsonify({
        'success': True,
        'data': {'id': user['id'], 'username': user['username'], 'full_name': user['full_name']}
    }), 200


@auth_bp.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True}), 200


@auth_bp.route('/api/auth/me', methods=['GET'])
def me():
    """The signed-in user, plus the settings the screens need (tax rate)."""
    return jsonify({
        'success': True,
        'data': {
            'id': session['user_id'],
            'full_name': session['full_name'],
            'tax_percentage': str(Config.TAX_PERCENTAGE)
        }
    }), 200
