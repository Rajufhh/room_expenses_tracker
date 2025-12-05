from flask import Flask, render_template, request, redirect, url_for, flash, session
from db import create_tables, get_user, create_user, check_user_password, add_transaction, get_user_transactions, get_all_users, get_all_transactions, get_room_balance
from config import Config
from functools import wraps
from werkzeug.security import generate_password_hash  # Moved here for setup()

app = Flask(__name__)
app.config.from_object(Config)

# Add abs to Jinja2 globals so templates can use it
app.jinja_env.globals.update(abs=abs)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Admin required
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        # Fetch user to check role
        user = get_user(session['username'])
        if not user or user['role'] != 'admin':
            flash('Admin access required!')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def setup():
    create_tables()
    # Create default admin if not exists
    admin_user = get_user('admin')
    if not admin_user:
        create_user('admin', 'adminpass', 'admin')  # Change password in production!

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = get_user(username)
        if user and check_user_password(user, password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Logged in successfully!')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials!')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if get_user(username):
            flash('Username taken!')
        elif create_user(username, password):
            flash('Registered! Please login.')
            return redirect(url_for('login'))
        else:
            flash('Registration failed!')
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    user = get_user(session['username'])
    room_balance = get_room_balance()
    user_transactions = get_user_transactions(user['id'])
    # Format transactions for template (list of dicts)
    formatted_transactions = []
    for trans in user_transactions or []:
        formatted_transactions.append({
            'date': trans[0].strftime('%Y-%m-%d'),
            'type': trans[1],
            'amount': trans[2],
            'description': trans[3]
        })
    return render_template('dashboard.html', user=user, room_balance=room_balance, transactions=formatted_transactions)

@app.route('/add_transaction', methods=['POST'])
@login_required
def add_transaction_route():
    user = get_user(session['username'])
    trans_type = request.form['type']
    amount = float(request.form['amount'])
    description = request.form['description']
    category = request.form.get('category', None)

    # Validate: Can't withdraw/expense more than balance
    current_balance = get_room_balance()
    if trans_type in ['withdrawal', 'expense'] and amount > current_balance:
        flash('Insufficient room funds!')
        return redirect(url_for('dashboard'))

    if add_transaction(user['id'], trans_type, amount, description, category):
        flash(f'{trans_type.capitalize()} added: ${amount}')
    else:
        flash('Failed to add transaction!')
    return redirect(url_for('dashboard'))

@app.route('/admin')
@admin_required
def admin_panel():
    users = get_all_users()
    all_transactions_raw = get_all_transactions()
    # Format transactions
    formatted_transactions = []
    for trans in all_transactions_raw:
        formatted_transactions.append({
            'user_id': trans['user_id'],
            'type': trans['type'],
            'amount': trans['amount'],
            'description': trans['description'],
            'category': trans['category'],
            'date': trans['date'].strftime('%Y-%m-%d')
        })
    room_balance = get_room_balance()
    return render_template('admin.html', users=users, transactions=formatted_transactions, room_balance=room_balance)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    setup()  # Run setup here instead of before_first_request
    app.run(debug=True)