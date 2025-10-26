from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from . import MongoUser, get_db
from .forms import RegisterForm, LoginForm


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("jobs.dashboard"))
    form = RegisterForm()
    if form.validate_on_submit():
        db = get_db()
        existing = db.users.find_one({"email": form.email.data.lower()})
        if existing:
            flash("Email already registered. Please login.", "warning")
            return redirect(url_for("auth.login"))
        doc = {
            "name": form.name.data.strip(),
            "email": form.email.data.lower().strip(),
            "role": form.role.data,
            "password_hash": generate_password_hash(form.password.data),
        }
        res = db.users.insert_one(doc)
        created = db.users.find_one({"_id": res.inserted_id})
        login_user(MongoUser(created))
        flash("Welcome! Account created successfully.", "success")
        return redirect(url_for("jobs.dashboard"))
    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("jobs.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        db = get_db()
        doc = db.users.find_one({"email": form.email.data.lower()})
        if not doc or not check_password_hash(doc.get("password_hash", ""), form.password.data):
            flash("Invalid email or password", "danger")
        else:
            login_user(MongoUser(doc), remember=form.remember.data)
            flash("Logged in successfully", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("jobs.dashboard"))
    return render_template("login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
