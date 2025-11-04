from flask import Blueprint, jsonify
from database import Database

users_bp = Blueprint('users', __name__)

# GET ALL USERS (for cashier dropdown)
@users_bp.route('/api/users', methods=['GET'])
def get_all_users():
    try:
        query = """
            SELECT
                id,
                username,
                full_name,
                email
            FROM users
            ORDER BY full_name
        """
        users = Database.execute_query(query)
        return jsonify({
            'success': True,
            'data': users,
            'count': len(users)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500
