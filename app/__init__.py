import os
from flask import Flask
from flask_login import LoginManager  # Import LoginManager
from .models import db  # Import db instance

def create_app():
    app = Flask(__name__, static_folder='../static', template_folder='../templates')



    # App Configuration     
    app.config['SECRET_KEY'] = 'your-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'uploads'
    app.config['FORECAST_FOLDER'] = 'forecasts'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

    # Create necessary folders if they don't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['FORECAST_FOLDER'], exist_ok=True)

    # Initialize database
    db.init_app(app)

    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)

    # Set the login view (redirect to login page if not authenticated)
    login_manager.login_view = 'auth.login'  # Replace with your login route if different

    # Register Blueprints
    from .routes import main as main_blueprint
    app.register_blueprint(main_blueprint)

    from .auth import auth_bp
    app.register_blueprint(auth_bp)

    # Add custom Jinja filter
    from .utils import datetimeformat
    app.jinja_env.filters['datetimeformat'] = datetimeformat

    # Define user_loader function (necessary for Flask-Login to work)
    from .models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app
