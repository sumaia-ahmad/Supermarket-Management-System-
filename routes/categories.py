from flask import Blueprint, request, jsonify
from database import Database

categories_bp = Blueprint('categories', __name__)


@categories_bp.route('/api/categories', methods=['GET'])
def get_all_categories():
    try:
        query= "SELECT * FROM categories ORDER BY id DESC"
        categories = Database.execute_query(query)
        return jsonify({
            'success' : True ,
            'data' : categories,
            'count' :len(categories)
        }) , 200
    
    except Exception as e:
          return jsonify({
              'success': False,
              'message': f'Error: {str(e)}'
          }), 500 

@categories_bp.route('/api/categories/<int:id>', methods=['GET'])
def get_category(id):
    try:
         query = "SELECT * FROM categories WHERE id = %s"
         categories = Database.execute_query(query , (id,))
         if not categories :
            return jsonify ({
                'success':False,
                'message': 'category not found'
            }),404
         
         return jsonify ({
               'success':True,
               'data': categories[0] 
         }),200
    
    except Exception as e:
        return jsonify({
            'success' : False ,
            'message': f'Error: {str(e)}'
        }),500
    

@categories_bp.route('/api/categories' , methods=['POST'])
def create_category():
    try:
       data = request.get_json()
       #التحقق من البيانات 
       if not data or 'name' not in data:
           return jsonify({
             'success' : False ,
             'message' : 'Name is required'  
           }),400
       name = data['name']
       description = data.get('description' , '')
       #insert data
       query = "INSERT INTO categories (name , description ) VALUES (%s,%s)"
       category_id = Database.execute_insert(query,(name,description)) 
       return jsonify({
           'success':True ,
           'message' : 'Category created successfully',
           'id' : category_id
       }), 201
    except Exception as e:
        return jsonify({
            'success': False ,
            'message' : f'Error : {str(e)}'
        }),500
    
@categories_bp.route('/api/categories/<int:id>' , methods = ['PUT'])
def update_category(id):
    try:
        data = request.get_json()
        if not data :
            return jsonify({
                'success' : False ,
                'message' : 'No data provided'
            }), 400
        name = data.get ('name')
        description= data.get('description') 
        
        #   ديناميكياquery بناء ال 
        updates = []
        params =[]
        if name :
            updates.append("name = %s")
            params.append(name)

        if description is not None :
            updates.append("description= %s ")
            params.append(description)
            
        if not updates :
            return jsonify({
                'success' : False ,
                'message': 'No fiels to update'
            }),400
        params.append(id)
        query = f"UPDATE categories SET {', '.join(updates)} WHERE id = %s"
        affected = Database.execute_update(query , tuple(params))
        if affected == 0 :
            return jsonify({
                'success':False ,
                'message': 'category not found' 
            }),404
        return jsonify({
            'success' : True ,
            'message' : 'category updated successfuly'
        }),200
    except Exception as e :
        return jsonify({
            'success':False ,
            'message' : f'Error{str(e)}'
        }), 500
    
@categories_bp.route('/api/categories/<int:id>',methods=['DELETE'])
def delete_category(id):
    try:
        query = "DELETE FROM categories WHERE id = %s "
        affected = Database.execute_update(query,(id,))
        if affected == 0 :
            return jsonify({
                'success':False,
                'message': 'category not found'

            }),404
        return jsonify({
            'success':True ,
            'message' : 'category deleted successfuly'
        }),200
    except Exception as e :
        return jsonify({
            'success' : False ,
            'message' : f'Error:{str(e)}'
        }),500