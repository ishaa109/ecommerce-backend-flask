from flask import Flask, request, jsonify
from datetime import timedelta
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required
)

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'mysecretkey123'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# --------------------
# Models
# --------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)

class Cart(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

with app.app_context():
    db.create_all()

# --------------------
# Home
# --------------------

@app.route('/')
def home():
    return "JWT E-Commerce Backend Running"

# --------------------
# Register
# --------------------

@app.route('/register', methods=['POST'])
def register():

    data = request.get_json()

    user_exists = User.query.filter_by(
        username=data['username']
    ).first()

    if user_exists:
        return jsonify({
            "message": "Username already exists"
        })

    hashed_password = bcrypt.generate_password_hash(
        data['password']
    ).decode('utf-8')

    new_user = User(
        username=data['username'],
        password=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User Registered Successfully"
    })

# --------------------
# Login
# --------------------

@app.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    user = User.query.filter_by(
        username=data['username']
    ).first()

    if user and bcrypt.check_password_hash(
        user.password,
        data['password']
    ):

        token = create_access_token(
            identity=user.username
        )

        return jsonify({
            "message": "Login Successful",
            "token": token
        })

    return jsonify({
        "message": "Invalid Username or Password"
    })

# --------------------
# View Products
# --------------------

@app.route('/products', methods=['GET'])
def get_products():

    products = Product.query.all()

    result = []

    for product in products:
        result.append({
            "id": product.id,
            "name": product.name,
            "price": product.price
        })

    return jsonify(result)

# --------------------
# Add Product
# --------------------

@app.route('/products', methods=['POST'])
@jwt_required()
def add_product():

    data = request.get_json()

    product = Product(
        name=data['name'],
        price=data['price']
    )

    db.session.add(product)
    db.session.commit()

    return jsonify({
        "message": "Product Added Successfully"
    })

# --------------------
# Update Product
# --------------------

@app.route('/products/<int:id>', methods=['PUT'])
@jwt_required()
def update_product(id):

    product = Product.query.get(id)

    if not product:
        return jsonify({
            "message": "Product Not Found"
        })

    data = request.get_json()

    product.name = data['name']
    product.price = data['price']

    db.session.commit()

    return jsonify({
        "message": "Product Updated Successfully"
    })

# --------------------
# Delete Product
# --------------------

@app.route('/products/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_product(id):

    product = Product.query.get(id)

    if not product:
        return jsonify({
            "message": "Product Not Found"
        })

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "message": "Product Deleted Successfully"
    })

# --------------------
# Run
# --------------------
@app.route('/cart', methods=['POST'])
@jwt_required()
def add_to_cart():

    data = request.get_json()

    item = Cart(
        product_id=data['product_id'],
        quantity=data['quantity']
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({
        "message": "Added To Cart"
    })

@app.route('/cart', methods=['GET'])
@jwt_required()
def get_cart():

    items = Cart.query.all()

    result = []

    for item in items:
        result.append({
            "id": item.id,
            "product_id": item.product_id,
            "quantity": item.quantity
        })

    return jsonify(result)
@app.route('/order', methods=['POST'])
@jwt_required()
def place_order():

    data = request.get_json()

    order = Order(
        product_id=data['product_id'],
        quantity=data['quantity']
    )

    db.session.add(order)
    db.session.commit()

    return jsonify({
        "message": "Order Placed Successfully"
    })

@app.route('/order', methods=['GET'])
@jwt_required()
def view_orders():

    orders = Order.query.all()

    result = []

    for order in orders:
        result.append({
            "id": order.id,
            "product_id": order.product_id,
            "quantity": order.quantity
        })

    return jsonify(result)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=False, use_reloader=False)