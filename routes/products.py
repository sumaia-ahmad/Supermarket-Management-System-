from flask import Blueprint, request, jsonify
from database import Database

products_bp = Blueprint('products', __name__)


# GET ALL PRODUCTS

@products_bp.route('/api/products', methods=['GET'])
def get_all_products():
    try:
        # Query with JOIN to get category name
        query = """
            SELECT
                p.id,
                p.name,
                p.barcode,
                p.price,
                p.cost_price,
                p.quantity,
                p.min_stock,
                p.category_id,
                c.name AS category_name,
                p.expiry_date,
                p.created_at,
                p.updated_at
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.id DESC
        """
        products = Database.execute_query(query)

        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500



# GET SINGLE PRODUCT BY ID

@products_bp.route('/api/products/<int:id>', methods=['GET'])
def get_product(id):
    try:
        query = """
            SELECT
                p.id,
                p.name,
                p.barcode,
                p.price,
                p.cost_price,
                p.quantity,
                p.min_stock,
                p.category_id,
                c.name AS category_name,
                p.expiry_date,
                p.created_at,
                p.updated_at
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.id = %s
        """
        products = Database.execute_query(query, (id,))

        if not products:
            return jsonify({
                'success': False,
                'message': 'Product not found'
            }), 404

        return jsonify({
            'success': True,
            'data': products[0]
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500



# CREATE NEW PRODUCT

@products_bp.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()

        # Validate required fields
        if not data or 'name' not in data:
            return jsonify({
                'success': False,
                'message': 'Product name is required'
            }), 400

        # Prepare query
        query = """
            INSERT INTO products
            (name, barcode, price, cost_price, quantity, min_stock, category_id, expiry_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        params = (
            data.get('name'),
            data.get('barcode'),
            data.get('price', 0),
            data.get('cost_price', 0),
            data.get('quantity', 0),
            data.get('min_stock', 0),
            data.get('category_id'),
            data.get('expiry_date')
        )

        product_id = Database.execute_insert(query, params)

        return jsonify({
            'success': True,
            'message': 'Product created successfully',
            'product_id': product_id
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500


# UPDATE PRODUCT

@products_bp.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'message': 'No data provided'
            }), 400

        # Build dynamic update query
        updates = []
        params = []

        if 'name' in data:
            updates.append('name = %s')
            params.append(data['name'])
        if 'barcode' in data:
            updates.append('barcode = %s')
            params.append(data['barcode'])
        if 'price' in data:
            updates.append('price = %s')
            params.append(data['price'])
        if 'cost_price' in data:
            updates.append('cost_price = %s')
            params.append(data['cost_price'])
        if 'quantity' in data:
            updates.append('quantity = %s')
            params.append(data['quantity'])
        if 'min_stock' in data:
            updates.append('min_stock = %s')
            params.append(data['min_stock'])
        if 'category_id' in data:
            updates.append('category_id = %s')
            params.append(data['category_id'])
        if 'expiry_date' in data:
            updates.append('expiry_date = %s')
            params.append(data['expiry_date'])

        if not updates:
            return jsonify({
                'success': False,
                'message': 'No valid fields to update'
            }), 400

        # Add id to params
        params.append(id)

        # Build and execute query
        query = f"UPDATE products SET {', '.join(updates)} WHERE id = %s"
        affected_rows = Database.execute_update(query, tuple(params))

        if affected_rows == 0:
            return jsonify({
                'success': False,
                'message': 'Product not found'
            }), 404

        return jsonify({
            'success': True,
            'message': 'Product updated successfully'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

# DELETE PRODUCT

@products_bp.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    try:
        query = "DELETE FROM products WHERE id = %s"
        affected_rows = Database.execute_update(query, (id,))

        if affected_rows == 0:
            return jsonify({
                'success': False,
                'message': 'Product not found'
            }), 404

        return jsonify({
            'success': True,
            'message': 'Product deleted successfully'
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500
