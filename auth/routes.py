from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from database.models import User, StudentProfile
from database.db import db

auth = Blueprint("auth", __name__)


# Registration
@auth.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password:
            flash("Please fill in all required fields.", "danger")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")

        elif password != confirm_password:
            flash("Passwords do not match.", "danger")

        elif User.query.filter_by(email=email).first():
            flash("Email is already registered.", "danger")

        else:

            hashed_password = generate_password_hash(password)

            new_user = User(
                full_name=full_name,
                email=email,
                password_hash=hashed_password
            )

            db.session.add(new_user)
            db.session.commit()

            flash("Registration successful! Please log in.", "success")

            return redirect(url_for("auth.login"))

    return render_template("register.html")


# Login
@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            login_user(user)

            flash("Welcome back!", "success")

            return redirect(url_for("auth.dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# Logout
@auth.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "info")

    return redirect(url_for("auth.login"))


# Student Profile
@auth.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    profile = current_user.profile

    if profile is None:
        profile = StudentProfile(user=current_user)
        db.session.add(profile)
        db.session.commit()

    if request.method == "POST":

        profile.college = request.form.get("college", "").strip()
        profile.degree = request.form.get("degree", "").strip()
        profile.branch = request.form.get("branch", "").strip()
        profile.skills = request.form.get("skills", "").strip()
        profile.target_role = request.form.get("target_role", "").strip()
        profile.linkedin_url = request.form.get("linkedin_url", "").strip()
        profile.github_url = request.form.get("github_url", "").strip()

        year = request.form.get("graduation_year", "").strip()

        try:
            profile.graduation_year = int(year) if year else None
        except ValueError:
            flash("Please enter a valid graduation year.", "danger")
            return render_template("profile.html", profile=profile)

        db.session.commit()

        flash("Profile updated successfully!", "success")

        return redirect(url_for("auth.profile"))

    return render_template("profile.html", profile=profile)


# Dashboard
@auth.route("/dashboard")
@login_required
def dashboard():

    return render_template("dashboard.html")