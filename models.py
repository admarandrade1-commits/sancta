from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Category(db.Model):
    __tablename__ = 'categories'
    id   = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    icon = db.Column(db.String(10), default='✝️')
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    __tablename__ = 'products'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    price       = db.Column(db.Float, nullable=False)
    old_price   = db.Column(db.Float, nullable=True)
    stock       = db.Column(db.Integer, default=0)
    emoji       = db.Column(db.String(10), default='✝️')
    featured    = db.Column(db.Boolean, default=False)
    image_url   = db.Column(db.String(500), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def discount_pct(self):
        if self.old_price and self.old_price > self.price:
            return int((1 - self.price / self.old_price) * 100)
        return 0

class Order(db.Model):
    __tablename__ = 'orders'
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(200))
    email      = db.Column(db.String(200))
    phone      = db.Column(db.String(30))
    address    = db.Column(db.Text)
    status     = db.Column(db.String(30), default='pendente')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items      = db.relationship('OrderItem', backref='order', lazy=True)

    @property
    def total(self):
        return sum(i.quantity * i.unit_price for i in self.items)

class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id'))
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'))
    quantity   = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float)
    product    = db.relationship('Product')

class User(db.Model):
    __tablename__ = 'users'
    id         = db.Column(db.Integer, primary_key=True)
    name       = db.Column(db.String(200), nullable=False)
    email      = db.Column(db.String(200), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
