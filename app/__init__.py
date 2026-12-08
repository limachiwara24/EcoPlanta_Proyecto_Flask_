from flask import Flask
from config import Config
from .extensions import db, migrate, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from . import models
    from .auth import auth_bp
    from .main import main_bp
    from .crud import crud_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(crud_bp, url_prefix="/gestion")

    with app.app_context():
        db.create_all()

    return app
