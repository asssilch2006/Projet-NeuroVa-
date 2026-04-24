from datetime import datetime

from app.extensions import celery, db
from app.models.medical import InferenceJob, InferenceResult
from app.services.inference.brain_tumor_service import run_brain_inference
from app.services.inference.retina_dr_service import run_retina_inference
from app.services.storage_service import create_result_dir


def process_inference_job(job_id: int, *, task_id: str | None = None):
    def _update(progress: int | None = None, *, status: str | None = None):
        """Persist lightweight progress updates for the polling UI."""
        nonlocal job
        if status is not None:
            job.status = status
        if progress is not None:
            job.progress = max(0, min(100, int(progress)))
        db.session.commit()

    job = InferenceJob.query.get(job_id)
    if not job:
        return {"error": "Job not found"}

    job.task_id = task_id
    job.started_at = datetime.utcnow()
    _update(5, status="running")

    exam = job.exam
    result_payload = {}
    try:
        if job.model_type == "brain_3d":
            result_dir = create_result_dir(job.id)
            _update(15)
            result_payload = run_brain_inference(
                input_paths=exam.uploaded_files or [exam.uploaded_file_path],
                model_path=celery.conf.get("BRAIN_MODEL_PATH", ""),
                output_dir=result_dir,
                progress_callback=lambda p: _update(p),
            )
        else:
            _update(25)
            retina_output = run_retina_inference(
                image_path=exam.uploaded_file_path,
                model_path=celery.conf.get("RETINA_MODEL_PATH", ""),
                thresholds_path=celery.conf.get("RETINA_THRESHOLDS_PATH", ""),
                progress_callback=lambda p: _update(p),
            )
            result_payload = {
                "report_json": retina_output,
                "report_path": None,
                "mask_path": None,
                "axial_overlay_path": None,
                "coronal_overlay_path": None,
                "sagittal_overlay_path": None,
                "html_3d_path": None,
                "diagnosis_label": retina_output["diagnosis"],
                "confidence": retina_output["confidence"],
            }
    except Exception as exc:
        job.status = "failed"
        job.progress = 100
        job.error_message = str(exc)
        job.finished_at = datetime.utcnow()
        db.session.commit()
        raise

    _update(95)
    if job.result:
        result = job.result
    else:
        result = InferenceResult(job_id=job.id)
        db.session.add(result)

    for key, value in result_payload.items():
        setattr(result, key, value)

    job.status = "done"
    job.progress = 100
    job.finished_at = datetime.utcnow()
    db.session.commit()

    return {"job_id": job.id, "status": job.status}


@celery.task(bind=True, name="run_inference_job")
def run_inference_job(self, job_id: int):
    return process_inference_job(job_id, task_id=getattr(self.request, "id", None))

