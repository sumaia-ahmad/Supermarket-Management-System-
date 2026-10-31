from datetime import date
from decimal import Decimal
from uuid import uuid4

from flask import Blueprint, jsonify, request, session

from config import Config
from database import Database
from utils.validation import ApiError, get_text, to_percent, to_whole_number

invoices_bp = Blueprint('invoices', __name__)

CENT = Decimal('0.01')
PAYMENT_METHODS = ('Cash', 'Card')

INVOICE_COLUMNS = """
    i.id,
    i.invoice_number,
    i.subtotal,
    i.tax_percentage,
    i.tax_amount,
    i.discount,
    i.total,
    i.payment_method,
    i.notes,
    i.created_by,
    u.full_name AS cashier_name,
    i.created_at
"""


# GET ALL INVOICES
@invoices_bp.route('/api/invoices', methods=['GET'])
def get_all_invoices():
    invoices = Database.execute_query(f"""
        SELECT {INVOICE_COLUMNS}
        FROM invoices i
        LEFT JOIN users u ON i.created_by = u.id
        ORDER BY i.id DESC
    """)
    return jsonify({'success': True, 'data': invoices, 'count': len(invoices)}), 200


# GET SINGLE INVOICE
@invoices_bp.route('/api/invoices/<int:id>', methods=['GET'])
def get_invoice(id):
    invoices = Database.execute_query(f"""
        SELECT {INVOICE_COLUMNS}
        FROM invoices i
        LEFT JOIN users u ON i.created_by = u.id
        WHERE i.id = %s
    """, (id,))
    if not invoices:
        raise ApiError('Invoice not found', 404)

    invoice = invoices[0]
    invoice['items'] = Database.execute_query("""
        SELECT id, product_id, product_name, quantity, unit_price, subtotal
        FROM invoice_items
        WHERE invoice_id = %s
    """, (id,))
    return jsonify({'success': True, 'data': invoice}), 200


# CREATE INVOICE
@invoices_bp.route('/api/invoices', methods=['POST'])
def create_invoice():
    data = request.get_json(silent=True) or {}

    items = data.get('items')
    if not isinstance(items, list) or not items:
        raise ApiError('Items are required')

    # Add up lines for the same product, so stock is checked against the total quantity.
    quantities = {}
    for item in items:
        if not isinstance(item, dict):
            raise ApiError('Each item needs a product and a quantity')
        product_id = to_whole_number(item.get('product_id'), 'Product', minimum=1)
        quantity = to_whole_number(item.get('quantity'), 'Quantity', minimum=1)
        quantities[product_id] = quantities.get(product_id, 0) + quantity

    discount_percent = to_percent(data.get('discount_percent'), 'Discount')
    payment_method = data.get('payment_method') or 'Cash'
    if payment_method not in PAYMENT_METHODS:
        raise ApiError('Payment method must be Cash or Card')
    notes = get_text(data, 'notes', 'Notes', 500, required=False)

    with Database.transaction() as cursor:
        # FOR UPDATE locks these products until the invoice is saved,
        # so two cashiers can never sell the same last piece.
        placeholders = ', '.join(['%s'] * len(quantities))
        cursor.execute(
            f"SELECT id, name, price, quantity FROM products WHERE id IN ({placeholders}) FOR UPDATE",
            tuple(quantities)
        )
        products = {product['id']: product for product in cursor.fetchall()}

        invoice_items = []
        for product_id, quantity in quantities.items():
            product = products.get(product_id)
            if product is None:
                raise ApiError(f'Product with id {product_id} not found', 404)
            if product['quantity'] < quantity:
                raise ApiError(
                    f'Insufficient stock for {product["name"]}. '
                    f'Available: {product["quantity"]}, Requested: {quantity}'
                )
            invoice_items.append({
                'product_id': product_id,
                'product_name': product['name'],
                'quantity': quantity,
                'unit_price': product['price'],
                'subtotal': product['price'] * quantity
            })

        subtotal = sum(item['subtotal'] for item in invoice_items)
        tax_percentage = Config.TAX_PERCENTAGE
        tax_amount = (subtotal * tax_percentage / 100).quantize(CENT)
        discount = (subtotal * discount_percent / 100).quantize(CENT)
        total = subtotal + tax_amount - discount

        # Save with a temporary number, then build the real one from the invoice id,
        # which the database guarantees is unique (no two invoices share a number).
        cursor.execute("""
            INSERT INTO invoices
            (invoice_number, subtotal, tax_percentage, tax_amount, discount, total, payment_method, notes, created_by)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (f'TMP-{uuid4().hex}', subtotal, tax_percentage, tax_amount, discount, total,
              payment_method, notes, session['user_id']))
        invoice_id = cursor.lastrowid
        invoice_number = f'INV-{date.today().year}-{invoice_id:05d}'
        cursor.execute("UPDATE invoices SET invoice_number = %s WHERE id = %s", (invoice_number, invoice_id))

        for item in invoice_items:
            cursor.execute("""
                INSERT INTO invoice_items
                (invoice_id, product_id, product_name, quantity, unit_price, subtotal)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (invoice_id, item['product_id'], item['product_name'], item['quantity'],
                  item['unit_price'], item['subtotal']))
            cursor.execute(
                "UPDATE products SET quantity = quantity - %s WHERE id = %s",
                (item['quantity'], item['product_id'])
            )

    return jsonify({
        'success': True,
        'message': 'Invoice created successfully',
        'invoice_id': invoice_id,
        'invoice_number': invoice_number,
        'total': str(total)
    }), 201


# DELETE INVOICE (puts its quantities back in stock)
@invoices_bp.route('/api/invoices/<int:id>', methods=['DELETE'])
def delete_invoice(id):
    with Database.transaction() as cursor:
        cursor.execute("SELECT id FROM invoices WHERE id = %s FOR UPDATE", (id,))
        if cursor.fetchone() is None:
            raise ApiError('Invoice not found', 404)

        cursor.execute("SELECT product_id, quantity FROM invoice_items WHERE invoice_id = %s", (id,))
        for item in cursor.fetchall():
            cursor.execute(
                "UPDATE products SET quantity = quantity + %s WHERE id = %s",
                (item['quantity'], item['product_id'])
            )

        cursor.execute("DELETE FROM invoice_items WHERE invoice_id = %s", (id,))
        cursor.execute("DELETE FROM invoices WHERE id = %s", (id,))

    return jsonify({'success': True, 'message': 'Invoice deleted and stock restored'}), 200
