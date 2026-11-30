
from flask import Flask, render_template, redirect, url_for, session, request
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "foodie_secret_key"

# Food details
foods = [
    {"id": 1, "name": "Pizza 🍕", "price": 199},
    {"id": 2, "name": "Burger 🍔", "price": 99},
    {"id": 3, "name": "Biryani 🍛", "price": 149}
]

# Temporary user storage
users = {}


# Home Page
@app.route('/')
def home():
    return render_template('index.html', foods=foods)


# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        if email in users:
            return "Email already registered!"

        users[email] = {
            'name': name,
            'password': generate_password_hash(password)
        }

        return redirect(url_for('login'))

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email in users and check_password_hash(
            users[email]['password'], password
        ):
            session['user'] = email
            return redirect(url_for('home'))

        return "Invalid email or password!"

    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


# Add to Cart
@app.route('/add_to_cart/<int:food_id>')
def add_to_cart(food_id):
    cart = session.get('cart', {})
    food_id = str(food_id)

    cart[food_id] = cart.get(food_id, 0) + 1
    session['cart'] = cart

    return redirect(url_for('home'))


# Remove from Cart
@app.route('/remove_from_cart/<int:food_id>')
def remove_from_cart(food_id):
    cart = session.get('cart', {})
    cart.pop(str(food_id), None)
    session['cart'] = cart

    return redirect(url_for('cart'))


# Update Quantity
@app.route('/update_quantity/<int:food_id>/<action>')
def update_quantity(food_id, action):
    cart = session.get('cart', {})
    food_id = str(food_id)

    if food_id in cart:
        if action == 'increase':
            cart[food_id] += 1

        elif action == 'decrease':
            cart[food_id] -= 1

            if cart[food_id] <= 0:
                cart.pop(food_id)

    session['cart'] = cart

    return redirect(url_for('cart'))


# Shopping Cart
@app.route('/cart')
def cart():
    cart_items = session.get('cart', {})
    items = []
    total = 0

    for food in foods:
        quantity = cart_items.get(str(food['id']), 0)

        if quantity > 0:
            subtotal = food['price'] * quantity
            total += subtotal

            items.append({
                "id": food['id'],
                "name": food['name'],
                "price": food['price'],
                "quantity": quantity,
                "subtotal": subtotal
            })

    return render_template(
        'cart.html',
        items=items,
        total=total
    )


# Run Application
if __name__ == '__main__':
    app.run(debug=True)
