# Medical Imaging Backend (Flask + MySQL)

Backend for doctors/radiologists to manage patient folders, upload imaging exams, run AI inference, and view results.

## Features
- Doctor auth (register/login/logout)
- Patient record + medical folder workflow (`new`, `in_progress`, `follow_up`, `closed`)
- Exam upload with modality + model selection
- Async inference jobs (Celery + Redis)
- Results API + minimal pages
- 3D brain model page with a 2x2 grid: axial, coronal, sagittal, and 3D HTML view

## Tech Stack
- Flask, Flask-SQLAlchemy, Flask-Login, Flask-Migrate
- MySQL (`hackathon`, user `root`, password empty)
- Celery + Redis for background jobs

## Model Storage
Place models outside git in:
- `storage/models/brain/model_phase_1.keras`
- `storage/models/retina/best_pytorch_h100_aptos.pth`
- `storage/models/retina/best_thresholds.csv`

Runtime folders:
- `storage/uploads/` for uploaded files
- `storage/results/` for generated overlays/reports/html

## Quick Start (Local)
1. Create virtualenv and install deps:
   - `pip install -r requirements.txt`
2. Create DB schema:
   - Import `scripts/init_db.sql` in MySQL
3. Run Flask app:
   - `python run.py`
4. Run worker:
   - `celery -A app.extensions.celery worker --loglevel=info`

## Routes
- `GET/POST /auth/login`
- `GET/POST /auth/register`
- `GET /patients/`
- `POST /patients/create`
- `GET /patients/<patient_id>`
- `POST /patients/<patient_id>/folders`
- `GET /exams/new/<folder_id>`
- `POST /exams/create/<folder_id>`
- `GET /exams/jobs/<job_id>/status`
- `GET /results/jobs/<job_id>`
- `GET /results/api/jobs/<job_id>`

## Integrating Your Real Models
- Replace placeholder implementation in:
  - `app/services/inference/brain_tumor_service.py`
  - `app/services/inference/retina_dr_service.py`
- Keep function output schema unchanged to preserve route/UI contracts.

