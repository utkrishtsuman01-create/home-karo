from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """Data model for User accounts."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False)  # admin, owner, technician, customer

    properties = db.relationship('Property', backref='owner', lazy='dynamic')
    bookings = db.relationship('Booking', backref='customer', lazy='dynamic')
    reported_damages = db.relationship('DamageReport', backref='reporter', lazy='dynamic')

    def set_password(self, password: str) -> None:
        """Hash and set the user's password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Check the user's password against the hash."""
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f'<User {self.username}, Role {self.role}>'

class Property(db.Model):
    """Data model for properties managed."""
    __tablename__ = 'properties'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    bookings = db.relationship('Booking', backref='property', lazy='dynamic')
    damage_reports = db.relationship('DamageReport', backref='property', lazy='dynamic')

    def __repr__(self) -> str:
        return f'<Property {self.name}, Owner ID {self.owner_id}>'

class Booking(db.Model):
    """Data model for property bookings."""
    __tablename__ = 'bookings'

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled

    def __repr__(self) -> str:
        return f'<Booking ID {self.id}, Property {self.property_id}, Customer {self.customer_id}>'

class DamageReport(db.Model):
    """Data model for damage reports."""
    __tablename__ = 'damage_reports'

    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    reported_by_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    description = db.Column(db.Text, nullable=False)
    reported_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='reported')  # reported, in_progress, resolved

    def __repr__(self) -> str:
        return f'<DamageReport ID {self.id}, Property {self.property_id}, Status {self.status}>'