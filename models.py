from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id           = db.Column(db.Integer, primary_key=True)
    username     = db.Column(db.String(80), unique=True, nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    password_hash= db.Column(db.String(256), nullable=False)
    full_name    = db.Column(db.String(120), default='')
    phone        = db.Column(db.String(20), default='')
    avatar_color = db.Column(db.String(20), default='#FC8019')  # random color for avatar initials
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    favourites   = db.relationship('Favourite', backref='user', lazy=True, cascade='all, delete-orphan')
    orders       = db.relationship('Order', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Favourite(db.Model):
    __tablename__ = 'favourites'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    food_id    = db.Column(db.Integer, nullable=False)
    food_name  = db.Column(db.String(120), nullable=False)
    food_image = db.Column(db.String(500), default='')
    food_price = db.Column(db.Float, default=0)
    food_rating= db.Column(db.Float, default=0)
    cuisine    = db.Column(db.String(80), default='')
    restaurant = db.Column(db.String(120), default='')
    added_at   = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'food_id', name='unique_user_food'),)


class Order(db.Model):
    __tablename__ = 'orders'

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    food_id      = db.Column(db.Integer, nullable=False)
    food_name    = db.Column(db.String(120), nullable=False)
    food_image   = db.Column(db.String(500), default='')
    food_price   = db.Column(db.Float, default=0)
    cuisine      = db.Column(db.String(80), default='')
    restaurant   = db.Column(db.String(120), default='')
    quantity     = db.Column(db.Integer, default=1)
    total_amount = db.Column(db.Float, default=0)
    status       = db.Column(db.String(40), default='Delivered')  # Delivered, Processing, Cancelled
    ordered_at   = db.Column(db.DateTime, default=datetime.utcnow)