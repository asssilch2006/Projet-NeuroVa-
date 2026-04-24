import mimetypes
import os
from datetime import datetime

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import current_user, login_required

from app.extensions import db
from app.models.medical import Exam, InferenceJob, MedicalFolder
from app.services.audit_service import log_event
from app.services.storage_service import save_upload

from app.specialty import normalize_doctor_specialty
from app.tasks.enqueue import enqueue_inference_job

exams_bp = Blueprint("exams", __name__, url_prefix="/exams")


@exams_bp.route("/new/<int:folder_id>", methods=["GET"])
@login_required
def new_exam(folder_id):
    folder = MedicalFolder.query.get_or_404(folder_id)
    if folder.doctor_id != current_user.id:
        abort(403)
    return render_template(
        "exams/new.html",
        folder=folder,
        doctor_workflow=normalize_doctor_specialty(current_user.specialty),
    )


@exams_bp.route("/create/<int:folder_id>", methods=["POST"])
@login_required
def create_exam(folder_id):
    folder = MedicalFolder.query.get_or_404(folder_id)
    if folder.doctor_id != current_user.id:
        abort(403)

    modality = request.form.get("modality")
    model_type = request.form.get("model_type")
    approach = request.form.get("approach", "").strip()
    notes = request.form.get("notes", "").strip()
    files = request.files.getlist("files")
    single_file = request.files.get("file")

    if modality not in {"mri", "ultrasound", "retina_fundus"}:
        flash("Invalid modality selected", "warning")
        return redirect(url_for("exams.new_exam", folder_id=folder.id))
    if model_type not in {"brain_3d", "diabetic_retinopathy"}:
        flash("Invalid model selected", "warning")
        return redirect(url_for("exams.new_exam", folder_id=folder.id))
    if not files and single_file:
        files = [single_file]
    if not files:
        flash("Please upload file(s)", "warning")
        return redirect(url_for("exams.new_exam", folder_id=folder.id))
    if model_type == "brain_3d" and len(files) != 4:
        flash("3D brain tumor requires exactly 4 files.", "warning")
        return redirect(url_for("exams.new_exam", folder_id=folder.id))
    if model_type != "brain_3d" and len(files) != 1:
        flash("Please upload exactly 1 file.", "warning")
        return redirect(url_for("exams.new_exam", folder_id=folder.id))

    stored_paths = [save_upload(f, subfolder=f"folder_{folder.id}") for f in files]
    stored_path = stored_paths[0]
    exam = Exam(
        folder_id=folder.id,
        modality=modality,
        uploaded_file_path=stored_path,
        uploaded_files=stored_paths,
        exam_date=datetime.utcnow(),
        notes=notes,
    )
    db.session.add(exam)
    db.session.flush()

    job = InferenceJob(
        exam_id=exam.id,
        model_type=model_type,
        approach=approach,
        status="queued",
        progress=0,
    )
    db.session.add(job)
    db.session.commit()

    enqueue_meta = enqueue_inference_job(current_app._get_current_object(), job.id)
    job.task_id = enqueue_meta.get("task_id")
    db.session.commit()

    log_event(
        "exam_uploaded",
        "exam",
        str(exam.id),
        {"folder_id": folder.id, "modality": modality, "model_type": model_type},
    )
    return redirect(url_for("results.view_result", job_id=job.id))


@exams_bp.route("/jobs/<int:job_id>/status", methods=["GET"])
@login_required
def get_job_status(job_id):
    job = InferenceJob.query.get_or_404(job_id)
    if job.exam.folder.doctor_id != current_user.id:
        abort(403)
    result_id = job.result.id if job.result else None
    return jsonify(
        {
            "job_id": job.id,
            "status": job.status,
            "progress": job.progress,
            "error_message": job.error_message,
            "result_id": result_id,
        }
    )


@exams_bp.route("/exams/<int:exam_id>/source", methods=["GET"])
@login_required
def exam_source_file(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.folder.doctor_id != current_user.id:
        abort(403)
    path = exam.uploaded_file_path
    if not path or not os.path.isfile(path):
        abort(404)
    root = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    abs_path = os.path.abspath(path)
    if not abs_path.startswith(root):
        abort(403)
    mtype, _ = mimetypes.guess_type(abs_path)
    return send_file(abs_path, mimetype=mtype or "application/octet-stream")

