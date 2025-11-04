from flask import Blueprint , request , jsonify
from config import Config
from database import Database
from datetime import datetime
from decimal import Decimal

import mysql.connector 

invoices_bp = Blueprint ('invoices' , __name__)

# GET ALL INVOICES 
@invoices_bp.route('/api/invoices', methods=['GET'])
def get_all_invoices():
    try:
        query = """
             SELECT
                  i.id,
                  i.invoice_number ,
                  i.subtotal ,
                  i.tax_percentage,
                  i.tax_amount,
                  i.discount ,
                  i.total ,
                  i.payment_method ,
                  i.notes ,
                  i.created_by ,
                  u.full_name AS cashier_name,
                  i.created_at
                  FROM invoices i
                  LEFT JOIN users u ON i.created_by = u.id
                    ORDER BY i.id DESC
                 """
        invoices = Database.execute_query(query)
        return jsonify({
            'success' : True ,
              'data' : invoices ,
              'count' : len(invoices) 
        }),200
    except Exception as e :
           return jsonify({
                'success' : False ,
                'message' : f'Error:{str(e)}'
           }),500
    
    #GET SINGLE INVOICE
@invoices_bp.route('/api/invoices/<int:id>', methods=['GET'])
def get_invoice(id):
     try:
    # Get invoice header
         invoice_query = """
             SELECT
                 i.id,
                  i.invoice_number ,
                  i.subtotal ,
                  i.tax_percentage,
                  i.tax_amount,
                  i.discount ,
                  i.total ,
                  i.payment_method ,
                  i.notes ,
                  i.created_by ,
                  u.full_name AS cashier_name,
                  i.created_at
                  FROM invoices i
                  LEFT JOIN users u ON i.created_by = u.id
                  WHERE i.id= %s
           """
         invoices = Database.execute_query(invoice_query,(id,))
         if not invoices :
              return jsonify({
                   'success' : False ,
                   'message' : 'invoices not found'
              }),404 
         invoice = invoices[0]
    # Get invoice items
         items_query = """
              SELECT 
                  id,
                  product_id,
                  product_name,
                  quantity,
                  unit_price,
                  subtotal
              FROM invoice_items
              WHERE invoice_id = %s
         """
         items = Database.execute_query(items_query,(id,))
         invoice['items'] = items 
         return jsonify({
              'success' : True ,
              'data' : invoice
         }),200
     except Exception as e :
          return jsonify({
               'success' : False ,
               'message' : f'Error :{str(e)}'
          }),500 
     
    #CREATE INVOICES
@invoices_bp.route('/api/invoices', methods=['POST'])
def create_invoice():
    try:
    # 1. Get request data
          data = request.get_json()
    # 2. Validate required field
          if not data :
               return jsonify({
                    'success': False ,
                    'message' : 'No data provided'
               }),400
          if 'items' not in data or not data['items']:
               return jsonify({
                    'success': False ,
                    'message': 'Items are required'
               }),400
          if 'created_by' not in data :
               return jsonify({
                    'success': False ,
                    'message': 'created_by is required'
               }),400
     # 3. Extract data
          created_by = data.get('created_by')
          payment_method = data.get('payment_method', 'Cash')
          notes = data.get('notes', '')
          items = data['items']

     # Fetch product details and validate stock
          invoice_items = []
          for item in items:
            product_id = item.get('product_id')
            quantity = item.get('quantity') 
    # Get product details
            product_query = """
                    SELECT id, name, price, quantity 
                    FROM products
                    WHERE id = %s
                    """
            products = Database.execute_query(product_query ,(product_id,))

            if not products:
                    return jsonify({
                            'success': False ,
                            'message': f'product with id {product_id} not found'
                    }),404
            product = products[0]
        
     # Check stock
            if product['quantity'] < quantity:
                    return jsonify({
                            'success' : False ,
                            'message' : f'Insufficient stock for {product["name"]}. Available: {product["quantity"]}, Requested: {quantity}'
                    }),400
                
     # Calculate item subtotal
            item_subtotal = product['price']*quantity
     # Add to invoice items
            invoice_items.append({
                'product_id': product_id,
                'product_name': product['name'],
                'quantity': quantity,
                'unit_price': product['price'],
                'subtotal': item_subtotal
            })
     # Calculate totals
          subtotal = sum(item['subtotal'] for item in invoice_items)
          tax_percentage = Decimal('16')
          tax_amount = subtotal * (tax_percentage / Decimal('100'))
          discount = Decimal(str(data.get('discount', 0)))
          total = subtotal + tax_amount - discount

     # Generate invoice number
          current_year = datetime.now().year

     # Get last invoice number for current year
          last_invoice_query = """
                   SELECT invoice_number
                   FROM invoices
                   WHERE YEAR(created_at)=%s
                   ORDER BY id DESC
                   LIMIT 1
      """
          last_invoices = Database.execute_query(last_invoice_query ,(current_year,))

          if last_invoices:
              last_number = int(last_invoices[0]['invoice_number'].split('-')[2])
              new_number = last_number + 1
          else:
              new_number = 1
          invoice_number = f'INV-{current_year}-{new_number:03d}'

     # Insert invoice and items using Transaction
          conn = None
          cursor = None
          try:
    # Open new connection
             conn = mysql.connector.connect(
                  host=Config.DB_CONFIG['host'],
                  user=Config.DB_CONFIG['user'],
                  password=Config.DB_CONFIG['password'],
                  database=Config.DB_CONFIG['database']
              )
     # Start transaction
             conn.start_transaction()
             cursor = conn.cursor(dictionary=True)

    # Insert invoice
             invoice_query = """
                  INSERT INTO invoices
                  (invoice_number, subtotal, tax_percentage, tax_amount, discount, total, payment_method, notes, created_by)
                  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
              """
             invoice_params = (
                  invoice_number,
                  subtotal,
                  tax_percentage,
                  tax_amount,
                  discount,
                  total,
                  payment_method,
                  notes,
                  created_by
              )
             cursor.execute(invoice_query, invoice_params)
             invoice_id = cursor.lastrowid

    # Insert invoice items
             for item in invoice_items:
                  item_query = """
                      INSERT INTO invoice_items
                      (invoice_id, product_id, product_name, quantity, unit_price, subtotal)
                      VALUES (%s, %s, %s, %s, %s, %s)
                  """
                  item_params = (
                      invoice_id,
                      item['product_id'],
                      item['product_name'],
                      item['quantity'],
                      item['unit_price'],
                      item['subtotal']
                  )
                  cursor.execute(item_query, item_params)

     # Update product quantities
             for item in invoice_items:
                    update_query = """
                      UPDATE products
                      SET quantity = quantity - %s
                      WHERE id = %s
                  """
                    cursor.execute(update_query, (item['quantity'], item['product_id']))

             # Commit transaction
             conn.commit()

          except Exception as inner_e:
              if conn:
                  conn.rollback()
              raise inner_e

          finally:
              if cursor:
                  cursor.close()
              if conn:
                  conn.close()

          # Return success
          return jsonify({
                'success': True,
                'message': 'Invoice created successfully',
                'invoice_id': invoice_id,
                'invoice_number': invoice_number,
                'total': float(total)
          }), 201

    except Exception as e :
          return jsonify({
          'success': False,
          'message' : f'Error : {str(e)}' 
          }),500 

  # DELETE INVOICE
@invoices_bp.route('/api/invoices/<int:id>', methods=['DELETE'])
def delete_invoice(id):
      try:
          # 1. Delete invoice items first
          delete_items_query = "DELETE FROM invoice_items WHERE invoice_id = %s"
          Database.execute_update(delete_items_query, (id,))

          # 2. Delete invoice
          delete_invoice_query = "DELETE FROM invoices WHERE id = %s"
          affected_rows = Database.execute_update(delete_invoice_query, (id,))

          # 3. Check if invoice existed
          if affected_rows == 0:
              return jsonify({
                  'success': False,
                  'message': 'Invoice not found'
              }), 404

          return jsonify({
              'success': True,
              'message': 'Invoice deleted successfully'
          }), 200

      except Exception as e:
          return jsonify({
              'success': False,
              'message': f'Error: {str(e)}'
          }), 500
 
     