from flask_login import current_user

from app.extensions import db
from app.models.medical import AuditLog


def log_event(event_type: str, resource_type: str = None, resource_id: str = None, details=None):
    doctor_id = current_user.id if getattr(current_user, "is_authenticated", False) else None
    entry = AuditLog(
        event_type=event_type,
        doctor_id=doctor_id,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details or {},
    )
    db.session.add(entry)
    db.session.commit()

