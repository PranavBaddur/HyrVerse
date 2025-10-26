import os
from flask import Flask, current_app
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_pymongo import PyMongo
from bson import ObjectId
from flask_login import UserMixin
from datetime import datetime

login_manager = LoginManager()
csrf = CSRFProtect()
mongo = PyMongo()


def get_db():
    db = mongo.db
    if db is None:
        name = current_app.config.get("MONGO_DBNAME") or "jobportal"
        return mongo.cx[name]
    return db


class MongoUser(UserMixin):
    def __init__(self, doc: dict):
        self.doc = doc

    def get_id(self):
        return str(self.doc.get("_id"))

    @property
    def name(self):
        return self.doc.get("name")

    @property
    def email(self):
        return self.doc.get("email")

    @property
    def role(self):
        return self.doc.get("role")


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object("config.Config")

    # Ensure folders exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    mongo.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        try:
            doc = get_db().users.find_one({"_id": ObjectId(user_id)})
        except Exception:
            doc = None
        return MongoUser(doc) if doc else None

    # Register blueprints
    from .auth import auth_bp
    from .jobs import jobs_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(jobs_bp)

    @app.context_processor
    def inject_globals():
        return {"current_year": datetime.utcnow().year}

    return app
