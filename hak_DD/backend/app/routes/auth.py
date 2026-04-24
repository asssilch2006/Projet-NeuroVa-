from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.extensions import db
from app.models.doctor import Doctor
from app.services.audit_service import log_event

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("site.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        doctor = Doctor.query.filter_by(email=email).first()
        if doctor and doctor.check_password(password):
            login_user(doctor)
            log_event("doctor_login", "doctor", str(doctor.id), {"email": doctor.email})
            return redirect(url_for("site.dashboard"))
        flash("Invalid credentials", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        specialty = request.form.get("specialty", "").strip()

        if not full_name or not email or len(password) < 6:
            flash("Please provide valid form data", "warning")
            return render_template("auth/register.html")

        exists = Doctor.query.filter_by(email=email).first()
        if exists:
            flash("Email already in use", "warning")
            return render_template("auth/register.html")

        doctor = Doctor(full_name=full_name, email=email, specialty=specialty)
        doctor.set_password(password)
        db.session.add(doctor)
        db.session.commit()
        flash("Account created. Please login.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    log_event("doctor_logout", "doctor", str(current_user.id))
    logout_user()
    return redirect(url_for("auth.login"))

