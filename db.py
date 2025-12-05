import mysql.connector
from mysql.connector import Error
from config import Config
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


def get_connection():
    try:
        conn = mysql.connector.connect(
            host=Config.MYSQL_HOST,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            database=Config.MYSQL_DATABASE,
            autocommit=False,
        )
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None


def execute_query(query, params=None, fetch=False, fetch_one=False):
    conn = get_connection()
    if not conn:
        return None
    cursor = conn.cursor()
    try:
        cursor.execute(query, params or ())
        if fetch:
            result = cursor.fetchone() if fetch_one else cursor.fetchall()
            return result
        conn.commit()
        return True
    except Error as e:
        print(f"Query error: {e}")
        try:
            conn.rollback()
        except Exception:
            pass
        return None
    finally:
        try:
            cursor.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


# User helper functions
def get_user(username):
    query = "SELECT id, username, password_hash, role, balance FROM users WHERE username = %s"
    res = execute_query(query, (username,), fetch=True, fetch_one=True)
    if res:
        user_id, username, password_hash, role, balance = res
        return {
            'id': user_id,
            'username': username,
            'password_hash': password_hash,
            'role': role or 'user',
            'balance': float(balance or 0.0)
        }
    return None


def create_user(username, password, role='user'):
    password_hash = generate_password_hash(password)
    query = "INSERT INTO users (username, password_hash, role, balance, created_at) VALUES (%s, %s, %s, %s, %s)"
    params = (username, password_hash, role, 0.0, datetime.utcnow())
    return execute_query(query, params)


def check_user_password(user, password):
    return check_password_hash(user['password_hash'], password)


# Transaction helpers
def add_transaction(user_id, trans_type, amount, description, category=None):
    # Store deposits as positive, others as negative
    signed_amount = amount if trans_type == 'deposit' else -abs(amount)
    query = "INSERT INTO transactions (user_id, type, amount, description, category, date) VALUES (%s, %s, %s, %s, %s, %s)"
    params = (user_id, trans_type, signed_amount, description, category, datetime.utcnow())
    return execute_query(query, params)


def get_user_transactions(user_id, limit=10):
    query = "SELECT date, type, amount, description FROM transactions WHERE user_id = %s ORDER BY date DESC LIMIT %s"
    return execute_query(query, (user_id, limit), fetch=True)


def get_all_users():
    query = "SELECT id, username, role, balance FROM users"
    results = execute_query(query, fetch=True)
    if not results:
        return []
    return [{'id': r[0], 'username': r[1], 'role': r[2], 'balance': float(r[3] or 0.0)} for r in results]


def get_all_transactions():
    query = "SELECT user_id, type, amount, description, category, date FROM transactions ORDER BY date DESC"
    results = execute_query(query, fetch=True)
    if not results:
        return []
    return [{'user_id': r[0], 'type': r[1], 'amount': float(r[2]), 'description': r[3], 'category': r[4], 'date': r[5]} for r in results]


def get_room_balance():
    # Sum all transaction amounts (deposits positive, withdrawals/expenses negative)
    query = "SELECT SUM(amount) FROM transactions"
    res = execute_query(query, fetch=True, fetch_one=True)
    total = res[0] if res and res[0] is not None else 0.0
    return float(total)


def create_tables():
    # Run two separate CREATE TABLE statements
    users_sql = """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(80) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL,
        role VARCHAR(20) DEFAULT 'user',
        balance FLOAT DEFAULT 0.0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB;
    """

    transactions_sql = """
    CREATE TABLE IF NOT EXISTS transactions (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        type VARCHAR(20) NOT NULL,
        amount FLOAT NOT NULL,
        description VARCHAR(200) NOT NULL,
        category VARCHAR(50),
        date DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB;
    """

    execute_query(users_sql)
    execute_query(transactions_sql)
