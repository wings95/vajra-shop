# VAJRA INFOTECH AND MOBILES — Online Store

A ready-to-run website built with Python (Flask) for your mobile & computer sales
and service shop. It includes a product catalog, shopping cart, and checkout with
Cash on Delivery.

## 1. What you need installed first

- **Python 3.9 or newer**. Check by opening a terminal/command prompt and typing:
  ```
  python --version
  ```
  If that fails, try `python3 --version`. If neither works, download Python from
  https://www.python.org/downloads/ (tick "Add Python to PATH" during install on Windows).

## 2. How to run the website

Open a terminal in this folder (`vajra_shop`) and run:

```
pip install -r requirements.txt
python app.py
```

(If `python` doesn't work, try `python3` and `pip3` instead.)

You'll see a message like `Running on http://127.0.0.1:5000`. Open that address
in your web browser — your shop is live on your computer!

Press `CTRL + C` in the terminal to stop the server.

## 3. Folder structure (what everything is)

```
vajra_shop/
├── app.py                 <- The whole website logic (routes, cart, checkout)
├── requirements.txt        <- List of Python packages needed
├── vajra.db                <- Created automatically (your database of products/orders)
├── templates/               <- The HTML pages
│   ├── base.html            <- Shared header/footer for every page
│   ├── index.html           <- Home page
│   ├── products.html        <- Product listing / category filter
│   ├── product_detail.html  <- Single product page
│   ├── cart.html            <- Shopping cart
│   ├── checkout.html        <- Checkout form
│   ├── order_success.html   <- "Thank you" page after ordering
│   └── contact.html         <- Contact page
└── static/css/style.css     <- All the styling/colors
```

## 4. How to edit your products

Open `app.py` and find the section called `SAMPLE_PRODUCTS` near the top. Each
product looks like this:

```python
dict(name="Budget 4G Smartphone 64GB", category="Mobiles", price=7499,
     description="Reliable everyday phone with 64GB storage and long battery life.",
     image_emoji="📱", stock=20),
```

- Change `name`, `price`, `description`, `stock` (how many in stock) as you like.
- `category` must be one of: `Mobiles`, `Laptops`, `Accessories`, `Services`.
- `image_emoji` is a placeholder icon since we don't have real product photos yet
  (see "Adding real photos" below).

**Important:** the sample products are only added automatically the *first* time
you run the app (when `vajra.db` doesn't exist yet). If you already ran the app
once and want to reset all products, stop the server and delete the `vajra.db`
file, then run `python app.py` again.

## 5. Adding real product photos (optional upgrade)

Right now products show emoji icons to keep things simple for a first version.
To use real photos later:
1. Put your image files in `static/img/` (e.g. `phone1.jpg`).
2. Add an `image_url` field to the product and update `product-image` in the
   templates to use an `<img>` tag instead of the emoji. Feel free to come back
   and ask for help with this step — it's a quick addition.

## 6. Turning on real online payments (Razorpay, PayU, etc.)

The checkout currently offers **Cash on Delivery**, which works immediately with
no setup. The "Pay Online" option is visible but marked "coming soon" because
real online payments require you to:
1. Register a merchant account with a payment gateway (Razorpay is a popular,
   beginner-friendly choice in India: https://razorpay.com).
2. Complete their KYC/business verification (they'll ask for basic shop details).
3. Get an API Key + Secret from their dashboard.

Once you have those, there's a clearly marked spot inside the `checkout()`
function in `app.py` (search for "RAZORPAY SLOT") with step-by-step comments
for what code to add. Send me your Razorpay keys situation whenever you're
ready and I can write that integration for you.

## 7. Changing your shop details

Near the top of `app.py`:

```python
SHOP_NAME = "VAJRA INFOTECH AND MOBILES"
SHOP_PHONE = "7702950285"
SHOP_EMAIL = "wingsrajpootana95@gmail.com"
SHOP_TAGLINE = "Your trusted store for mobiles, computers, sales & service"
```

Edit these anytime — they update everywhere on the site automatically (header,
footer, contact page).

## 8. Putting this on the internet (so customers outside your computer can see it)

Running `python app.py` only works on your own computer. To make it a real
public website, you'll need to deploy it to a hosting service such as
PythonAnywhere, Render, or Railway (all have free tiers to start). Ask me when
you're ready and I'll walk you through deploying to whichever one you pick.

## 9. Viewing orders that come in

Every order placed gets saved in the `vajra.db` database file (in the `Order`
and `OrderItem` tables). For now there's no admin page to view them in the
browser — if you'd like, I can build you a simple `/admin/orders` page next so
you can see incoming orders without needing any database tools.
