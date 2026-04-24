import os
from pathlib import Path


class Config:
    BASE_DIR = Path(__file__).resolve().parent.parent
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root:@localhost/hackathon"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "storage" / "uploads"))
    RESULTS_FOLDER = os.getenv("RESULTS_FOLDER", str(BASE_DIR / "storage" / "results"))

    BRAIN_MODEL_PATH = os.getenv(
        "BRAIN_MODEL_PATH", str(BASE_DIR / "storage" / "models" / "brain" / "model_phase_1.keras")
    )
    RETINA_MODEL_PATH = os.getenv(
        "RETINA_MODEL_PATH",
        str(BASE_DIR / "storage" / "models" / "retina" / "best_pytorch_h100_aptos.pth"),
    )
    RETINA_THRESHOLDS_PATH = os.getenv(
        "RETINA_THRESHOLDS_PATH",
        str(BASE_DIR / "storage" / "models" / "retina" / "best_thresholds.csv"),
    )

    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
    MAX_CONTENT_LENGTH = 1_000 * 1024 * 1024


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False

