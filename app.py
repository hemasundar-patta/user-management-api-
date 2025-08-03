import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

# Load environment variables from a .env file
load_dotenv()

# Global database and bcrypt objects
db = SQLAlchemy()
bcrypt = Bcrypt()

def create_app():
    """Application factory function to create and configure the Flask app."""
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv('SECRET_KEY', 'default_secret_key_insecure'),
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{os.getenv("DATABASE_PATH", "instance/users.db")}',
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    # Initialize extensions with the app
    db.init_app(app)
    bcrypt.init_app(app)

    # Import and register blueprints inside the factory
    from api.routes import api_bp
    app.register_blueprint(api_bp, url_prefix='/')

    # Centralized error handler for 404 Not Found
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"message": "Endpoint not found"}), 404

    # Centralized error handler for 405 Method Not Allowed
    @app.errorhandler(405)
    def method_not_allowed_error(error):
        return jsonify({"message": "Method not allowed for this endpoint"}), 405

    return app

if __name__ == '__main__':
    from init_db import init_db
    init_db()

    app = create_app()
    app.run(host='0.0.0.0', port=5009, debug=True)