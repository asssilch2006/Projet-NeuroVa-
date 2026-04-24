from pathlib import Path

from flask import Blueprint, current_app, redirect, render_template, send_from_directory, url_for
from flask_login import current_user, login_required

from app.extensions import db
from app.models.medical import Exam, InferenceJob, MedicalFolder
from app.specialty import normalize_doctor_specialty

site_bp = Blueprint("site", __name__)


@site_bp.route("/logo/logo.mp4")
def logo_video():
    """Serve `templates/logo/logo.mp4` (not under /static by default)."""
    directory = Path(current_app.root_path).parent / "templates" / "logo"
    return send_from_directory(str(directory), "logo.mp4", mimetype="video/mp4")


def _doctor_jobs_query():
    return (
        InferenceJob.query.join(Exam, InferenceJob.exam_id == Exam.id)
        .join(MedicalFolder, Exam.folder_id == MedicalFolder.id)
        .filter(MedicalFolder.doctor_id == current_user.id)
    )


@site_bp.route("/dashboard")
@login_required
def dashboard():
    folder_rows = db.session.query(MedicalFolder.id).filter_by(doctor_id=current_user.id).all()
    folder_ids_list = [r[0] for r in folder_rows]
    if folder_ids_list:
        total_scans = Exam.query.filter(Exam.folder_id.in_(folder_ids_list)).count()
    else:
        total_scans = 0

    jq = _doctor_jobs_query()
    completed_cases = jq.filter(InferenceJob.status == "done").count()
    pending_cases = jq.filter(InferenceJob.status.in_(("queued", "running"))).count()

    recent_jobs = (
        _doctor_jobs_query()
        .order_by(InferenceJob.created_at.desc())
        .limit(12)
        .all()
    )

    workflow = normalize_doctor_specialty(current_user.specialty)

    return render_template(
        "dashboard.html",
        total_scans=total_scans,
        completed_cases=completed_cases,
        pending_cases=pending_cases,
        recent_jobs=recent_jobs,
        doctor_workflow=workflow,
    )


@site_bp.route("/settings")
@login_required
def settings():
    return render_template(
        "settings.html",
        doctor_workflow=normalize_doctor_specialty(current_user.specialty),
    )


@site_bp.route("/landing")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("site.dashboard"))
    return render_template("landing.html")
