"""
VAJRA INFOTECH AND MOBILES - Online Store
------------------------------------------
A beginner-friendly Flask website with:
- Product catalog (Mobiles, Laptops, Accessories, Repair Services)
- Shopping cart (stored in the browser session)
- Checkout with Cash on Delivery (works immediately)
- A ready slot to plug in Razorpay for real online payments later

HOW TO RUN (see README.md for full details):
    1. pip install -r requirements.txt
    2. python app.py
    3. Open http://127.0.0.1:5000 in your browser
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key-to-something-random"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "vajra.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ---------------------------------------------------------------------------
# SHOP SETTINGS - edit these anytime, no coding knowledge needed
# ---------------------------------------------------------------------------
SHOP_NAME = "VAJRA INFOTECH AND MOBILES"
SHOP_PHONE = "7702950285"
SHOP_EMAIL = "wingsrajpootana95@gmail.com"
SHOP_TAGLINE = "Your trusted store for mobiles, computers, sales & service"

# ---------------------------------------------------------------------------
# DATABASE MODELS
# ---------------------------------------------------------------------------
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category = db.Column(db.String(50), nullable=False)  # Mobiles / Laptops / Accessories / Services
    price = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(400), nullable=False)
    image_emoji = db.Column(db.String(10), default="📦")
    stock = db.Column(db.Integer, default=10)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120))
    address = db.Column(db.String(400), nullable=False)
    payment_method = db.Column(db.String(20), nullable=False)  # COD / ONLINE
    total = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default="Placed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship("OrderItem", backref="order", cascade="all, delete-orphan")


class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    product_name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)


# ---------------------------------------------------------------------------
# SAMPLE PRODUCTS (seeded once when the database is empty)
# Edit / add your real products here, or later through the database.
# ---------------------------------------------------------------------------
SAMPLE_PRODUCTS = [
    dict(name="Galaxy Style Smartphone 128GB", category="Mobiles", price=14999,
         description="6.5-inch display, 5000mAh battery, 128GB storage, dual camera.",
         image_emoji="📱", stock=15),
    dict(name="Budget 4G Smartphone 64GB", category="Mobiles", price=7499,
         description="Reliable everyday phone with 64GB storage and long battery life.",
         image_emoji="📱", stock=20),
    dict(name="Flagship Smartphone 256GB", category="Mobiles", price=39999,
         description="Top-tier processor, 256GB storage, high refresh rate display.",
         image_emoji="📱", stock=8),
    dict(name="15.6-inch Laptop i5, 8GB RAM", category="Laptops", price=42999,
         description="Everyday laptop for study and office work, 512GB SSD.",
         image_emoji="💻", stock=10),
    dict(name="Business Laptop i7, 16GB RAM", category="Laptops", price=68999,
         description="Fast multitasking laptop with 16GB RAM and 1TB SSD.",
         image_emoji="💻", stock=6),
    dict(name="Budget Laptop Celeron, 4GB RAM", category="Laptops", price=21999,
         description="Light and affordable laptop for basic browsing and study.",
         image_emoji="💻", stock=12),
    dict(name="Wireless Bluetooth Earbuds", category="Accessories", price=1299,
         description="Comfortable fit, 20 hours battery backup with charging case.",
         image_emoji="🎧", stock=30),
    dict(name="65W Fast Charger + Cable", category="Accessories", price=799,
         description="Fast charging adapter compatible with most phones and laptops.",
         image_emoji="🔌", stock=40),
    dict(name="Laptop Bag - Water Resistant", category="Accessories", price=999,
         description="Padded laptop bag, fits up to 15.6-inch laptops.",
         image_emoji="🎒", stock=25),
    dict(name="Mobile Screen Repair Service", category="Services", price=1499,
         description="Screen replacement service for most smartphone models.",
         image_emoji="🛠️", stock=999),
    dict(name="Laptop Software & Virus Cleanup", category="Services", price=499,
         description="Full software checkup, virus removal, and speed optimization.",
         image_emoji="🛠️", stock=999),
    dict(name="Laptop Hardware Diagnosis", category="Services", price=299,
         description="Complete hardware health check with detailed report.",
         image_emoji="🛠️", stock=999),
]


def seed_products_if_needed():
    if Product.query.count() == 0:
        for p in SAMPLE_PRODUCTS:
            db.session.add(Product(**p))
        db.session.commit()


# ---------------------------------------------------------------------------
# CART HELPERS  (cart is stored in the browser session as {product_id: qty})
# ---------------------------------------------------------------------------
def get_cart():
    return session.get("cart", {})


def save_cart(cart):
    session["cart"] = cart
    session.modified = True


def cart_details():
    """Returns (items list, total) built from the session cart + current products."""
    cart = get_cart()
    items = []
    total = 0
    for pid_str, qty in cart.items():
        product = Product.query.get(int(pid_str))
        if not product:
            continue
        subtotal = product.price * qty
        total += subtotal
        items.append({"product": product, "quantity": qty, "subtotal": subtotal})
    return items, total


def cart_count():
    return sum(get_cart().values())


@app.context_processor
def inject_globals():
    return dict(
        shop_name=SHOP_NAME,
        shop_phone=SHOP_PHONE,
        shop_email=SHOP_EMAIL,
        shop_tagline=SHOP_TAGLINE,
        cart_count=cart_count(),
    )


# ---------------------------------------------------------------------------
# ROUTES
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    categories = ["Mobiles", "Laptops", "Accessories", "Services"]
    featured = Product.query.limit(6).all()
    return render_template("index.html", categories=categories, featured=featured)


@app.route("/products")
def products():
    category = request.args.get("category")
    if category:
        items = Product.query.filter_by(category=category).all()
    else:
        items = Product.query.all()
    categories = ["Mobiles", "Laptops", "Accessories", "Services"]
    return render_template("products.html", products=items, categories=categories,
                            active_category=category)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template("product_detail.html", product=product)


@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    qty = int(request.form.get("quantity", 1))
    cart = get_cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + qty
    save_cart(cart)
    flash(f"Added {product.name} to your cart.")
    return redirect(request.referrer or url_for("home"))


@app.route("/update_cart/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    qty = int(request.form.get("quantity", 1))
    cart = get_cart()
    key = str(product_id)
    if qty <= 0:
        cart.pop(key, None)
    else:
        cart[key] = qty
    save_cart(cart)
    return redirect(url_for("view_cart"))


@app.route("/remove_from_cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = get_cart()
    cart.pop(str(product_id), None)
    save_cart(cart)
    return redirect(url_for("view_cart"))


@app.route("/cart")
def view_cart():
    items, total = cart_details()
    return render_template("cart.html", items=items, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = cart_details()
    if not items:
        flash("Your cart is empty. Add some products before checking out.")
        return redirect(url_for("products"))

    if request.method == "POST":
        name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "COD")

        if not name or not phone or not address:
            flash("Please fill in your name, phone, and address.")
            return render_template("checkout.html", items=items, total=total)

        order = Order(customer_name=name, phone=phone, email=email, address=address,
                       payment_method=payment_method, total=total)
        for entry in items:
            order.items.append(OrderItem(
                product_name=entry["product"].name,
                price=entry["product"].price,
                quantity=entry["quantity"],
            ))
        db.session.add(order)
        db.session.commit()

        save_cart({})  # empty the cart

        if payment_method == "ONLINE":
            # -----------------------------------------------------------
            # RAZORPAY SLOT: this is where real online payment goes.
            # For now we mark it "Placed" like COD. To go live:
            #   1. Create a free Razorpay account (or PayU/Paytm/Cashfree)
            #   2. pip install razorpay
            #   3. Create an order via their API here using order.total
            #   4. Redirect the customer to their payment checkout page
            #   5. Verify payment in a callback route, then update order.status
            # See README.md for a detailed walkthrough.
            # -----------------------------------------------------------
            pass

        return redirect(url_for("order_success", order_id=order.id))

    return render_template("checkout.html", items=items, total=total)


@app.route("/order_success/<int:order_id>")
def order_success(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template("order_success.html", order=order)


@app.route("/contact")
def contact():
    return render_template("contact.html")


# ---------------------------------------------------------------------------
# APP STARTUP
# ---------------------------------------------------------------------------
with app.app_context():
    db.create_all()
    seed_products_if_needed()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
