from datetime import date

from flask import Blueprint, jsonify, request
from mysql.connector import IntegrityError

from database import Database
from utils.validation import ApiError, get_text, to_money, to_whole_number

products_bp = Blueprint('products', __name__)

PRODUCT_COLUMNS = """
    p.id,
    p.name,
    p.barcode,
    p.price,
    p.cost_price,
    p.quantity,
    p.min_stock,
    p.quantity <= p.min_stock AS is_low_stock,
    p.category_id,
    c.name AS category_name,
    p.expiry_date,
    p.created_at,
    p.updated_at
"""


def to_date(value):
    if value in (None, ''):
        return None
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise ApiError('Expiry date must look like 2026-12-31') from None


# Each field the API accepts, and how to check it.
FIELD_RULES = {
    'name': lambda data: get_text(data, 'name', 'Product name', 200),
    'barcode': lambda data: get_text(data, 'barcode', 'Barcode', 50, required=False),
    'price': lambda data: to_money(data.get('price'), 'Price'),
    'cost_price': lambda data: to_money(data.get('cost_price'), 'Cost price', allow_empty=True),
    'quantity': lambda data: to_whole_number(data.get('quantity', 0), 'Quantity'),
    'min_stock': lambda data: to_whole_number(data.get('min_stock', 0), 'Minimum stock'),
    'category_id': lambda data: (
        None if data.get('category_id') in (None, '') else to_whole_number(data['category_id'], 'Category', 1)
    ),
    'expiry_date': lambda data: to_date(data.get('expiry_date')),
}


def explain_integrity_error(err):
    """Turn a database constraint error into a message for the user."""
    text = str(err)
    if 'barcode' in text:
        return ApiError('Another product already has this barcode', 409)
    if 'category' in text:
        return ApiError('Category not found')
    return ApiError('This change conflicts with existing data', 409)


# GET ALL PRODUCTS
@products_bp.route('/api/products', methods=['GET'])
def get_all_products():
    products = Database.execute_query(f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.id DESC
    """)
    return jsonify({'success': True, 'data': products, 'count': len(products)}), 200


# GET PRODUCTS RUNNING LOW (quantity at or below the minimum stock)
@products_bp.route('/api/products/low-stock', methods=['GET'])
def get_low_stock_products():
    products = Database.execute_query(f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.quantity <= p.min_stock
        ORDER BY p.quantity
    """)
    return jsonify({'success': True, 'data': products, 'count': len(products)}), 200


# GET SINGLE PRODUCT
@products_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    products = Database.execute_query(f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.id = %s
    """, (id,))
    if not products:
        raise ApiError('Product not found', 404)
    return jsonify({'success': True, 'data': products[0]}), 200


# CREATE PRODUCT
@products_bp.route('/api/products', methods=['POST'])
def create_product():
    data = request.get_json(silent=True) or {}
    values = {field: check(data) for field, check in FIELD_RULES.items()}

    columns = ', '.join(values)
    placeholders = ', '.join(['%s'] * len(values))
    try:
        product_id = Database.execute_insert(
            f"INSERT INTO products ({columns}) VALUES ({placeholders})", tuple(values.values())
        )
    except IntegrityError as err:
        raise explain_integrity_error(err) from None

    return jsonify({'success': True, 'message': 'Product created successfully', 'product_id': product_id}), 201


# UPDATE PRODUCT (only the fields that were sent)
@products_bp.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    data = request.get_json(silent=True) or {}
    values = {field: check(data) for field, check in FIELD_RULES.items() if field in data}
    if not values:
        raise ApiError('No valid fields to update')

    updates = ', '.join(f'{field} = %s' for field in values)
    try:
        Database.execute_update(
            f"UPDATE products SET {updates} WHERE id = %s", (*values.values(), id)
        )
    except IntegrityError as err:
        raise explain_integrity_error(err) from None

    if not Database.execute_query("SELECT id FROM products WHERE id = %s", (id,)):
        raise ApiError('Product not found', 404)
    return jsonify({'success': True, 'message': 'Product updated successfully'}), 200


# DELETE PRODUCT
@products_bp.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    try:
        affected_rows = Database.execute_update("DELETE FROM products WHERE id = %s", (id,))
    except IntegrityError:
        raise ApiError('This product appears on invoices and cannot be deleted', 409) from None

    if affected_rows == 0:
        raise ApiError('Product not found', 404)
    return jsonify({'success': True, 'message': 'Product deleted successfully'}), 200
