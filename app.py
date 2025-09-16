from flask import Flask, request, jsonify

app = Flask(__name__)
users = []          
products = []    
carts = {}          
orders = {}         

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    for user in users:
        if user['email'] == data['email']:
            return jsonify({'error': 'User already exists'}), 409
    new_user = {
        'id': len(users) + 1,  
        'email': data['email'],
        'password': data['password']  
    }
    users.append(new_user)
    return jsonify({
        'message': 'User created successfully',
        'user_id': new_user['id']
    }), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    for user in users:
        if user['email'] == data['email'] and user['password'] == data['password']:
            return jsonify({
                'message': 'Login successful',
                'user_id': user['id']
            }), 200
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/products', methods=['GET'])
def get_products():
    return jsonify({'products': products}), 200

@app.route('/products', methods=['POST'])
def create_product():
    data = request.get_json()
    if not data or not data.get('name') or not data.get('price') or not data.get('type'):
        return jsonify({'error': 'Name, price and type are required'}), 400
    new_product = {
        'id': len(products) + 1,
        'name': data['name'],
        'price': data['price'],
        'type': data['type'],
        'description': data.get('description', '') 
    }
    products.append(new_product)
    return jsonify({
        'message': 'Product created successfully',
        'product': new_product
    }), 201

@app.route('/cart', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    if not data or not data.get('user_id') or not data.get('product_id'):
        return jsonify({'error': 'User ID and product ID are required'}), 400
    user_id = data['user_id']
    product_id = data['product_id']
    user_exists = any(user['id'] == user_id for user in users)
    if not user_exists:
        return jsonify({'error': 'User not found'}), 404
    product = next((p for p in products if p['id'] == product_id), None)
    if not product:
        return jsonify({'error': 'Product not found'}), 404
    if user_id not in carts:
        carts[user_id] = []
    carts[user_id].append(product)
    return jsonify({'message': 'Product added to cart'}), 200

@app.route('/cart/<int:user_id>', methods=['GET'])
def get_cart(user_id):
    user_exists = any(user['id'] == user_id for user in users)
    if not user_exists:
        return jsonify({'error': 'User not found'}), 404
    return jsonify({'cart': carts.get(user_id, [])}), 200

@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    if not data or not data.get('user_id'):
        return jsonify({'error': 'User ID is required'}), 400
    user_id = data['user_id']
    user_exists = any(user['id'] == user_id for user in users)
    if not user_exists:
        return jsonify({'error': 'User not found'}), 404
    if user_id not in carts or not carts[user_id]:
        return jsonify({'error': 'Cart is empty'}), 400
    order_id = len(orders) + 1
    new_order = {
        'id': order_id,
        'user_id': user_id,
        'products': carts[user_id].copy(),
        'total': sum(product['price'] for product in carts[user_id])
    }
    orders[order_id] = new_order
    carts[user_id] = []
    return jsonify({
        'message': 'Order created successfully',
        'order': new_order
    }), 201

@app.route('/orders/<int:user_id>', methods=['GET'])
def get_user_orders(user_id):
    user_exists = any(user['id'] == user_id for user in users)
    if not user_exists:
        return jsonify({'error': 'User not found'}), 404
    user_orders = [order for order in orders.values() if order['user_id'] == user_id]
    return jsonify({'orders': user_orders}), 200

if __name__ == '__main__':
    app.run(debug=True)