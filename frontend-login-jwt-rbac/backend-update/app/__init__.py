import os
import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.models.product_model import db, Product
from app.models.category_product_models import Category, ProductItem
from app.models.user_model import User
from app.routes.product_routes import product_bp
from app.routes.product_db_routes import product_db_bp
from app.routes.advanced_routes import advanced_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.validation_routes import val_bp
from app.routes.v1.user_routes import user_bp_v1
from app.routes.auth_jwt_routes import auth_bp
from app.utils.error_handlers import register_error_handlers

jwt = JWTManager()


def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def register_jwt_callbacks(jwt_manager):
    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)

    # Mengizinkan request HTTP lintas-port dari Frontend Live Server (Authorization header didukung)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db.init_app(app)
    jwt.init_app(app)
    register_jwt_callbacks(jwt)

    app.register_blueprint(product_bp)
    app.register_blueprint(product_db_bp)
    app.register_blueprint(advanced_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)
    app.register_blueprint(user_bp_v1)
    app.register_blueprint(auth_bp)

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
