from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'user' or 'admin'
    balance = db.Column(db.Float, default=0.0)  # Personal balance (optional)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        from werkzeug.security import generate_password_hash

        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        from werkzeug.security import check_password_hash

        return check_password_hash(self.password_hash, password)


class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'deposit', 'withdrawal', 'expense'
    amount = db.Column(db.Float, nullable=False)  # store positive amounts
    description = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50))  # e.g., 'groceries', 'utilities'
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('transactions', lazy=True))


def get_room_balance():
    deposits = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.type == 'deposit').scalar() or 0
    withdrawals = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.type == 'withdrawal').scalar() or 0
    expenses = db.session.query(db.func.sum(Transaction.amount)).filter(Transaction.type == 'expense').scalar() or 0
    return float(deposits) - (float(withdrawals) + float(expenses))
