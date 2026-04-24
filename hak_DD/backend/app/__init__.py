from pathlib import Path

from flask import Flask, redirect, render_template, url_for
from flask_login import current_user

from app.config import Config
from app.extensions import celery, db, login_manager, migrate


def make_celery(app: Flask):
    celery.conf.update(
        broker_url=app.config["CELERY_BROKER_URL"],
        result_backend=app.config["CELERY_RESULT_BACKEND"],
        BRAIN_MODEL_PATH=app.config["BRAIN_MODEL_PATH"],
        RETINA_MODEL_PATH=app.config["RETINA_MODEL_PATH"],
        RETINA_THRESHOLDS_PATH=app.config["RETINA_THRESHOLDS_PATH"],
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


def create_app(config_class=Config):
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        template_folder=str(base_dir / "templates"),
    )
    app.config.from_object(config_class)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.config["RESULTS_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from app.models import doctor, medical
    from app.routes.auth import auth_bp
    from app.routes.exams import exams_bp
    from app.routes.patients import patients_bp
    from app.routes.results import results_bp
    from app.routes.site import site_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(results_bp)
    app.register_blueprint(site_bp)

    @app.context_processor
    def inject_nav():
        from app.specialty import normalize_doctor_specialty

        wf = None
        if current_user.is_authenticated:
            wf = normalize_doctor_specialty(getattr(current_user, "specialty", None))
        return dict(doctor_workflow=wf)

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("site.dashboard"))
        return redirect(url_for("site.landing"))

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return render_template("errors/500.html"), 500

    make_celery(app)
    return app

