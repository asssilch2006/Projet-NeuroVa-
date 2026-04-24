from datetime import datetime
import uuid

from sqlalchemy import Enum

from app.extensions import db


folder_status_enum = Enum(
    "new", "in_progress", "follow_up", "closed", name="folder_status_enum"
)
modality_enum = Enum("mri", "ultrasound", "retina_fundus", name="modality_enum")
model_type_enum = Enum("brain_3d", "diabetic_retinopathy", name="model_type_enum")
job_status_enum = Enum("queued", "running", "done", "failed", name="job_status_enum")


class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(120), nullable=False)
    last_name = db.Column(db.String(120), nullable=False)
    birth_date = db.Column(db.Date, nullable=True)
    sex = db.Column(db.String(20), nullable=True)
    phone = db.Column(db.String(40), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    folders = db.relationship("MedicalFolder", back_populates="patient", lazy="dynamic")


class MedicalFolder(db.Model):
    __tablename__ = "medical_folders"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    diagnosis_context = db.Column(db.Text, nullable=True)
    status = db.Column(folder_status_enum, nullable=False, default="new")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    patient = db.relationship("Patient", back_populates="folders")
    doctor = db.relationship("Doctor", back_populates="folders")
    exams = db.relationship("Exam", back_populates="folder", lazy="dynamic")


class Exam(db.Model):
    __tablename__ = "exams"

    id = db.Column(db.Integer, primary_key=True)
    folder_id = db.Column(db.Integer, db.ForeignKey("medical_folders.id"), nullable=False, index=True)
    modality = db.Column(modality_enum, nullable=False)
    uploaded_file_path = db.Column(db.String(500), nullable=False)
    uploaded_files = db.Column(db.JSON, nullable=True)
    exam_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    folder = db.relationship("MedicalFolder", back_populates="exams")
    jobs = db.relationship("InferenceJob", back_populates="exam", lazy="dynamic")


class InferenceJob(db.Model):
    __tablename__ = "inference_jobs"

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("exams.id"), nullable=False, index=True)
    model_type = db.Column(model_type_enum, nullable=False)
    approach = db.Column(db.String(120), nullable=True)
    task_id = db.Column(db.String(120), nullable=True, index=True)
    status = db.Column(job_status_enum, nullable=False, default="queued")
    progress = db.Column(db.Integer, nullable=False, default=0)
    error_message = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    started_at = db.Column(db.DateTime, nullable=True)
    finished_at = db.Column(db.DateTime, nullable=True)

    exam = db.relationship("Exam", back_populates="jobs")
    result = db.relationship("InferenceResult", back_populates="job", uselist=False)


class InferenceResult(db.Model):
    __tablename__ = "inference_results"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("inference_jobs.id"), nullable=False, unique=True)
    report_json = db.Column(db.JSON, nullable=True)
    report_path = db.Column(db.String(500), nullable=True)
    mask_path = db.Column(db.String(500), nullable=True)
    axial_overlay_path = db.Column(db.String(500), nullable=True)
    coronal_overlay_path = db.Column(db.String(500), nullable=True)
    sagittal_overlay_path = db.Column(db.String(500), nullable=True)
    html_3d_path = db.Column(db.String(500), nullable=True)
    diagnosis_label = db.Column(db.String(200), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    job = db.relationship("InferenceJob", back_populates="result")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(100), nullable=False, index=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=True)
    resource_type = db.Column(db.String(100), nullable=True)
    resource_id = db.Column(db.String(120), nullable=True)
    details = db.Column(db.JSON, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    doctor = db.relationship("Doctor", back_populates="audit_logs")


def unique_output_dir_name() -> str:
    return str(uuid.uuid4())

