
import os
import redis
import json
import boto3
from datetime import datetime, timezone

from flask import Flask, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Flask application
app = Flask(__name__)

# Redis Configuration
cache = redis.Redis(
    host="master.shopsphere-redis.sl04hj.use1.cache.amazonaws.com",
    port=6582,
    ssl=True,
    decode_responses=True,
    socket_connect_timeout=5
)

# Session configuration
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("FLASK_SECRET_KEY is missing")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = 1800


# AWS Secrets Manager configuration
AWS_REGION = "us-east-1"

SECRET_ARN = "arn:aws:secretsmanager:us-east-1:095192198680:secret:shopsphere/rds/credentials-bKM47s"

# Retrieve database credentials from Secrets Manager
secrets_client = boto3.client(
    "secretsmanager",
    region_name=AWS_REGION
)

secret_response = secrets_client.get_secret_value(
    SecretId=SECRET_ARN
)

db_credentials = json.loads(secret_response["SecretString"])

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = URL.create(
    drivername="mysql+pymysql",
    username=db_credentials["username"],
    password=db_credentials["password"],
    host=db_credentials["host"],
    port=int(db_credentials.get("port", 3306)),
    database=db_credentials["dbname"]
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize database
db = SQLAlchemy(app)

# DATABASE MODELS

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500))
    stock = db.Column(db.Integer, default=0)


class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customer.id"))
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"))
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"))
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)


# PRODUCT DATA

sample_products = [
    {
        "name": "Wireless Headphones",
        "category": "Electronics",
        "description": "Premium wireless headphones with clear sound.",
        "price": 2499,
        "stock": 25,
        "image": "https://placehold.co/600x400?text=Headphones"
    },
    {
        "name": "Smart Watch",
        "category": "Electronics",
        "description": "Modern smartwatch with fitness tracking.",
        "price": 3999,
        "stock": 18,
        "image": "https://placehold.co/600x400?text=Smart+Watch"
    },
    {
        "name": "Running Shoes",
        "category": "Fashion",
        "description": "Comfortable everyday running shoes.",
        "price": 1999,
        "stock": 30,
        "image": "https://placehold.co/600x400?text=Shoes"
    },
    {
        "name": "Backpack",
        "category": "Accessories",
        "description": "Stylish backpack for everyday use.",
        "price": 1499,
        "stock": 15,
        "image": "https://placehold.co/600x400?text=Backpack"
    }
]


def seed_products():
    if Product.query.count() == 0:
        for item in sample_products:
            db.session.add(Product(**item))
        db.session.commit()


def product_json(product):
    return {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "description": product.description,
        "price": product.price,
        "stock": product.stock,
        "image": product.image
    }


# HOME API

@app.route("/")
def home():
    return jsonify({
        "application": "ShopSphere E-Commerce API",
        "status": "Running",
        "version": "1.0",
        "message": "Welcome to ShopSphere!"
    })


# HEALTH API

@app.route("/health")
def health():
    try:
        db.session.execute(db.text("SELECT 1"))
        return jsonify({
            "status": "Healthy",
            "database": "Connected"
        }), 200
    except Exception:
        db.session.rollback()
        return jsonify({
            "status": "Unhealthy",
            "database": "Disconnected"
        }), 503


# PRODUCTS API

@app.route("/api/products", methods=["GET"])
def get_products():
    try:
        # Check Redis cache first
        cached_products = cache.get("products")

        if cached_products:
            print("Redis Cache HIT")
            return jsonify(json.loads(cached_products)), 200

        print("Redis Cache MISS")

        # Fetch products from MySQL
        products = Product.query.all()

        product_list = []

        for product in products:
            product_list.append({
                "id": product.id,
                "name": product.name,
                "category": product.category,
                "description": product.description,
                "price": float(product.price),
                "image": product.image,
                "stock": product.stock
            })

        # Store products in Redis for 300 seconds
        cache.setex(
            "products",
            300,
            json.dumps(product_list)
        )

        return jsonify(product_list), 200

    except Exception as e:
        print("Products API Error:", str(e))
        return jsonify({"error": "Unable to fetch products"}), 500


# CATEGORIES API

@app.route("/api/categories", methods=["GET"])
def get_categories():
    categories = db.session.query(Product.category).distinct().all()
    return jsonify([category[0] for category in categories])


# CUSTOMER API


@app.route("/api/customers", methods=["POST"])
def create_customer():
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or not email or not password:
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must be at least 8 characters"
        }), 400

    if Customer.query.filter_by(email=email).first():
        return jsonify({
            "error": "Email already registered"
        }), 409

    customer = Customer(
        name=name,
        email=email,
        password_hash=generate_password_hash(password)
    )

    try:
        db.session.add(customer)
        db.session.commit()

        return jsonify({
            "message": "Customer registered successfully",
            "customer_id": customer.id
        }), 201

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to register customer"
        }), 500


# CUSTOMER LOGIN

@app.route("/api/login", methods=["POST"])
def customer_login():
    data = request.get_json(silent=True) or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    customer = Customer.query.filter_by(email=email).first()

    if not customer or not customer.password_hash:
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    if not check_password_hash(customer.password_hash, password):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    session.clear()
    session.permanent = True
    session["customer_id"] = customer.id

    return jsonify({
        "message": "Login successful",
        "customer": {
            "id": customer.id,
            "name": customer.name,
            "email": customer.email
        }
    }), 200


# CUSTOMER LOGOUT

@app.route("/api/logout", methods=["POST"])
def customer_logout():
    session.clear()

    return jsonify({
        "message": "Logout successful"
    }), 200


# CURRENT CUSTOMER

@app.route("/api/me", methods=["GET"])
def current_customer():
    customer_id = session.get("customer_id")

    if not customer_id:
        return jsonify({"error": "Not logged in"}), 401

    customer = db.session.get(Customer, customer_id)

    if not customer:
        session.clear()
        return jsonify({"error": "Customer not found"}), 404

    return jsonify({
        "id": customer.id,
        "name": customer.name,
        "email": customer.email
    }), 200


# ORDER API

@app.route("/api/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}

    customer = db.session.get(Customer, data.get("customer_id"))

    if not customer:
        return jsonify({"error": "Customer not found"}), 404

    items = data.get("items", [])

    if not isinstance(items, list) or not items:
        return jsonify({"error": "Order items required"}), 400

    total = 0
    order_items = []

    try:
        for item in items:
            product = db.session.get(Product, item.get("product_id"))
            quantity = item.get("quantity")

            if not product or not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
                raise ValueError("Invalid product or quantity")

            if product.stock < quantity:
                raise ValueError(f"Insufficient stock for {product.name}")

            total += product.price * quantity
            order_items.append((product, quantity))

        order = Order(
            customer_id=customer.id,
            total_amount=total
        )

        db.session.add(order)
        db.session.flush()

        for product, quantity in order_items:
            product.stock -= quantity

            db.session.add(OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                price=product.price
            ))

        db.session.commit()

        return jsonify({
            "message": "Order placed successfully",
            "order_id": order.id,
            "total_amount": total,
            "status": order.status
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to place order"}), 500


# VIEW ORDERS

@app.route("/api/orders", methods=["GET"])
def get_orders():
    orders = Order.query.order_by(Order.id.desc()).all()

    return jsonify([
        {
            "order_id": order.id,
            "customer_id": order.customer_id,
            "total_amount": order.total_amount,
            "status": order.status,
            "created_at": order.created_at.isoformat()
        }
        for order in orders
    ])


# INITIALIZE DATABASE

with app.app_context():
    db.create_all()
    seed_products()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

