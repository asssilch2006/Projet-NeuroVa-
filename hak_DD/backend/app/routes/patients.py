from datetime import datetime

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models.medical import MedicalFolder, Patient
from app.services.audit_service import log_event

patients_bp = Blueprint("patients", __name__, url_prefix="/patients")


@patients_bp.route("/", methods=["GET"])
@login_required
def list_patients():
    query = Patient.query.order_by(Patient.created_at.desc())
    patients = query.all()
    return render_template("patients/list.html", patients=patients)


@patients_bp.route("/create", methods=["POST"])
@login_required
def create_patient():
    first_name = request.form.get("first_name", "").strip()
    last_name = request.form.get("last_name", "").strip()
    birth_date = request.form.get("birth_date")
    sex = request.form.get("sex", "").strip()
    phone = request.form.get("phone", "").strip()

    if not first_name or not last_name:
        flash("Patient first and last names are required", "warning")
        return redirect(url_for("patients.list_patients"))

    parsed_birth = None
    if birth_date:
        try:
            parsed_birth = datetime.strptime(birth_date, "%Y-%m-%d").date()
        except ValueError:
            flash("Birth date format must be YYYY-MM-DD", "warning")
            return redirect(url_for("patients.list_patients"))

    patient = Patient(
        first_name=first_name, last_name=last_name, birth_date=parsed_birth, sex=sex, phone=phone
    )
    db.session.add(patient)
    db.session.commit()
    log_event("patient_created", "patient", str(patient.id))
    return redirect(url_for("patients.view_patient", patient_id=patient.id))


@patients_bp.route("/<int:patient_id>", methods=["GET"])
@login_required
def view_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    folders = (
        MedicalFolder.query.filter_by(patient_id=patient.id, doctor_id=current_user.id)
        .order_by(MedicalFolder.updated_at.desc())
        .all()
    )
    return render_template("patients/detail.html", patient=patient, folders=folders)


@patients_bp.route("/<int:patient_id>/folders", methods=["POST"])
@login_required
def create_folder(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    title = request.form.get("title", "").strip()
    diagnosis_context = request.form.get("diagnosis_context", "").strip()
    status = request.form.get("status", "new")
    if status not in {"new", "in_progress", "follow_up", "closed"}:
        status = "new"
    if not title:
        flash("Folder title is required", "warning")
        return redirect(url_for("patients.view_patient", patient_id=patient.id))

    folder = MedicalFolder(
        patient_id=patient.id,
        doctor_id=current_user.id,
        title=title,
        diagnosis_context=diagnosis_context,
        status=status,
    )
    db.session.add(folder)
    db.session.commit()
    log_event("folder_created", "medical_folder", str(folder.id), {"status": status})
    return redirect(url_for("patients.view_patient", patient_id=patient.id))


@patients_bp.route("/folders/<int:folder_id>/status", methods=["PATCH"])
@login_required
def update_folder_status(folder_id):
    folder = MedicalFolder.query.get_or_404(folder_id)
    if folder.doctor_id != current_user.id:
        return jsonify({"error": "Forbidden"}), 403

    payload = request.get_json(silent=True) or {}
    status = payload.get("status")
    if status not in {"new", "in_progress", "follow_up", "closed"}:
        return jsonify({"error": "Invalid status"}), 400

    folder.status = status
    db.session.commit()
    log_event("folder_status_updated", "medical_folder", str(folder.id), {"status": status})
    return jsonify({"ok": True, "folder_id": folder.id, "status": folder.status})

