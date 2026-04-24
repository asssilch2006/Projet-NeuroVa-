import os

from flask import Blueprint, Response, abort, current_app, jsonify, render_template, send_file
from flask_login import current_user, login_required

from app.models.medical import InferenceJob
from app.services.audit_service import log_event
from app.services.storage_service import to_public_path

results_bp = Blueprint("results", __name__, url_prefix="/results")


@results_bp.route("/jobs/<int:job_id>", methods=["GET"])
@login_required
def view_result(job_id):
    job = InferenceJob.query.get_or_404(job_id)
    if job.exam.folder.doctor_id != current_user.id:
        abort(403)

    if job.status != "done":
        return render_template("results/pending.html", job=job)

    result = job.result
    assets = {}
    for key in ("axial_overlay_path", "coronal_overlay_path", "sagittal_overlay_path", "html_3d_path"):
        file_path = getattr(result, key, None)
        if file_path:
            assets[key] = to_public_path(file_path)

    log_event("result_viewed", "inference_job", str(job.id))
    return render_template("results/view.html", job=job, result=result, assets=assets)


@results_bp.route("/api/jobs/<int:job_id>", methods=["GET"])
@login_required
def job_result_payload(job_id):
    job = InferenceJob.query.get_or_404(job_id)
    if job.exam.folder.doctor_id != current_user.id:
        abort(403)
    result = job.result
    if not result:
        return jsonify({"error": "No result yet"}), 404
    return jsonify(
        {
            "job_id": job.id,
            "status": job.status,
            "report": result.report_json,
            "diagnosis_label": result.diagnosis_label,
            "confidence": result.confidence,
            "assets": {
                "axial": to_public_path(result.axial_overlay_path) if result.axial_overlay_path else None,
                "coronal": to_public_path(result.coronal_overlay_path) if result.coronal_overlay_path else None,
                "sagittal": to_public_path(result.sagittal_overlay_path) if result.sagittal_overlay_path else None,
                "view3d": to_public_path(result.html_3d_path) if result.html_3d_path else None,
            },
        }
    )


@results_bp.route("/files/<path:relative_path>", methods=["GET"])
@login_required
def serve_result_file(relative_path):
    root = os.path.abspath(current_app.config["RESULTS_FOLDER"])
    abs_path = os.path.abspath(os.path.join(root, relative_path))
    if not abs_path.startswith(root):
        abort(403)
    if not os.path.exists(abs_path):
        abort(404)
    return send_file(abs_path)

