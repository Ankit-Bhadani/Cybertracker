from flask import Flask
from models import db


def create_app():
    """Application factory - creates and configures the Flask app."""
    
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'cybertracker-dev-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cybertracker.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize database
    db.init_app(app)
    
    # Register routes
    from routes import main
    app.register_blueprint(main)
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
