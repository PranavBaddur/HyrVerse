from datetime import datetime
from flask_login import UserMixin
from . import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'student' or 'recruiter'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    jobs = db.relationship("Job", backref="recruiter", lazy=True)
    applications = db.relationship("Application", backref="student", lazy=True)

    def __repr__(self) -> str:
        return f"<User {self.email} ({self.role})>"


class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company_name = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    recruiter_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    applications = db.relationship("Application", backref="job", lazy=True)

    def __repr__(self) -> str:
        return f"<Job {self.title} @ {self.company_name}>"


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cover_letter = db.Column(db.Text, nullable=True)
    resume_filename = db.Column(db.String(300), nullable=True)
    status = db.Column(db.String(50), default="submitted")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    job_id = db.Column(db.Integer, db.ForeignKey("job.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def __repr__(self) -> str:
        return f"<Application job={self.job_id} student={self.student_id}>"

