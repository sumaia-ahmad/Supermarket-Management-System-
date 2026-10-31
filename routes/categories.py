from flask import Blueprint, jsonify, request
from mysql.connector import IntegrityError

from database import Database
from utils.validation import ApiError, get_text

categories_bp = Blueprint('categories', __name__)


@categories_bp.route('/api/categories', methods=['GET'])
def get_all_categories():
    categories = Database.execute_query("SELECT * FROM categories ORDER BY id DESC")
    return jsonify({'success': True, 'data': categories, 'count': len(categories)}), 200


@categories_bp.route('/api/categories/<int:id>', methods=['GET'])
def get_category(id):
    categories = Database.execute_query("SELECT * FROM categories WHERE id = %s", (id,))
    if not categories:
        raise ApiError('Category not found', 404)
    return jsonify({'success': True, 'data': categories[0]}), 200


@categories_bp.route('/api/categories', methods=['POST'])
def create_category():
    data = request.get_json(silent=True) or {}
    name = get_text(data, 'name', 'Name', 100)
    description = get_text(data, 'description', 'Description', 1000, required=False)

    try:
        category_id = Database.execute_insert(
            "INSERT INTO categories (name, description) VALUES (%s, %s)", (name, description)
        )
    except IntegrityError:
        raise ApiError('A category with this name already exists', 409) from None

    return jsonify({'success': True, 'message': 'Category created successfully', 'id': category_id}), 201


@categories_bp.route('/api/categories/<int:id>', methods=['PUT'])
def update_category(id):
    data = request.get_json(silent=True) or {}
    updates = []
    params = []
    if 'name' in data:
        updates.append('name = %s')
        params.append(get_text(data, 'name', 'Name', 100))
    if 'description' in data:
        updates.append('description = %s')
        params.append(get_text(data, 'description', 'Description', 1000, required=False))
    if not updates:
        raise ApiError('No fields to update')

    params.append(id)
    try:
        Database.execute_update(f"UPDATE categories SET {', '.join(updates)} WHERE id = %s", tuple(params))
    except IntegrityError:
        raise ApiError('A category with this name already exists', 409) from None

    if not Database.execute_query("SELECT id FROM categories WHERE id = %s", (id,)):
        raise ApiError('Category not found', 404)
    return jsonify({'success': True, 'message': 'Category updated successfully'}), 200


@categories_bp.route('/api/categories/<int:id>', methods=['DELETE'])
def delete_category(id):
    # Products in this category are kept; their category becomes empty (ON DELETE SET NULL).
    affected = Database.execute_update("DELETE FROM categories WHERE id = %s", (id,))
    if affected == 0:
        raise ApiError('Category not found', 404)
    return jsonify({'success': True, 'message': 'Category deleted successfully'}), 200
