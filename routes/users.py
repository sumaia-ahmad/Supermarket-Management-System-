from flask import Blueprint, jsonify

from database import Database

users_bp = Blueprint('users', __name__)


@users_bp.route('/api/users', methods=['GET'])
def get_all_users():
    users = Database.execute_query("SELECT id, username, full_name, email FROM users ORDER BY full_name")
    return jsonify({'success': True, 'data': users, 'count': len(users)}), 200
