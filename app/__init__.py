from flask import Flask, render_template
from flask_pymongo import PyMongo
from flask_login import LoginManager
from app.config import Config

mongo = PyMongo()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Init extensions
    mongo.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    # User loader
    from app.models import User
    from app.services.auth_service import get_user_by_id

    @login_manager.user_loader
    def load_user(user_id):
        user_doc = get_user_by_id(mongo, user_id)
        return User.from_db(user_doc)

    # Register blueprints
    from app.routes import (main_bp, auth_bp, dashboard_bp, weather_bp,
                             favorites_bp, history_bp, profile_bp, settings_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(favorites_bp)
    app.register_blueprint(history_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(settings_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    # Jinja2 custom filter: format unix timestamp
    from datetime import datetime as dt
    @app.template_filter('datetimeformat')
    def datetimeformat(value, fmt='%H:%M'):
        try:
            return dt.utcfromtimestamp(int(value)).strftime(fmt)
        except Exception:
            return value

    # Inject settings into all templates
    @app.context_processor
    def inject_settings():
        from flask_login import current_user
        if current_user.is_authenticated:
            settings = mongo.db.settings.find_one({'user_id': current_user._id})
            return {'user_settings': settings or {}}
        return {'user_settings': {}}

    return app
