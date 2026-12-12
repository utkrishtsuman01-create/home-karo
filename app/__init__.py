import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def create_app(test_config: dict | None = None) -> Flask:
    """
    Initializes and configures the Flask application.
    Registers blueprints and initializes the database.
    """
    app = Flask(__name__)

    # Configuration
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY', 'dev_key_home_karo'),
        SQLALCHEMY_DATABASE_URI=os.environ.get('DATABASE_URL', 'sqlite:///home_karo.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.from_mapping(test_config)

    # Initialize extensions
    db.init_app(app)

    # Register blueprints
    from app.routes.admin import admin_bp
    from app.routes.owner import owner_bp
    from app.routes.technician import technician_bp
    from app.routes.booking import booking_bp

    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(owner_bp, url_prefix='/api/owner')
    app.register_blueprint(technician_bp, url_prefix='/api/technician')
    app.register_blueprint(booking_bp, url_prefix='/api')

    # Create database walls within app context
    with app.app_context():
        db.create_all()

    return app