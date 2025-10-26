import os
import uuid
from datetime import datetime
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    current_app,
    abort,
    send_from_directory,
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from bson import ObjectId

from . import get_db
from .forms import JobForm, ApplicationForm, ApplicationStatusForm
from .utils import normalize_ids


jobs_bp = Blueprint("jobs", __name__)


def role_required(role: str):
    def decorator(view_func):
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                abort(403)
            return view_func(*args, **kwargs)

        wrapper.__name__ = view_func.__name__
        return wrapper

    return decorator


@jobs_bp.route("/")
def index():
    db = get_db()
    jobs = [normalize_ids(j, ["recruiter_id"]) for j in db.jobs.find().sort("created_at", -1)]
    return render_template("index.html", jobs=jobs)


@jobs_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "recruiter":
        db = get_db()
        jobs = [
            normalize_ids(j, ["recruiter_id"]) for j in db.jobs.find({"recruiter_id": ObjectId(current_user.get_id())}).sort("created_at", -1)
        ]
        return render_template("dashboard.html", jobs=jobs, role="recruiter")
    # student
    db = get_db()
    apps = list(db.applications.find({"student_id": ObjectId(current_user.get_id())}).sort("created_at", -1))
    # Attach job info
    job_ids = list({a["job_id"] for a in apps})
    jobs_map = {j["_id"]: j for j in db.jobs.find({"_id": {"$in": job_ids}})}
    prepared = []
    for a in apps:
        j = jobs_map.get(a["job_id"]) or {}
        item = {
            "_id": str(a["_id"]),
            "status": a.get("status", "submitted"),
            "created_at": a.get("created_at"),
            "job": normalize_ids(j, ["recruiter_id"]),
        }
        prepared.append(item)
    return render_template("dashboard.html", applications=prepared, role="student")


@jobs_bp.route("/jobs")
def list_jobs():
    db = get_db()
    jobs = [normalize_ids(j, ["recruiter_id"]) for j in db.jobs.find().sort("created_at", -1)]
    return render_template("jobs/list.html", jobs=jobs)


@jobs_bp.route("/jobs/<job_id>")
def job_detail(job_id):
    try:
        oid = ObjectId(job_id)
    except Exception:
        abort(404)
    db = get_db()
    job = db.jobs.find_one({"_id": oid})
    if not job:
        abort(404)
    job = normalize_ids(job, ["recruiter_id"])
    return render_template("jobs/detail.html", job=job)


@jobs_bp.route("/jobs/new", methods=["GET", "POST"])
@login_required
@role_required("recruiter")
def new_job():
    form = JobForm()
    if form.validate_on_submit():
        doc = {
            "title": form.title.data.strip(),
            "company_name": form.company_name.data.strip(),
            "location": form.location.data.strip(),
            "description": form.description.data.strip(),
            "recruiter_id": ObjectId(current_user.get_id()),
            "created_at": datetime.utcnow(),
        }
        db = get_db()
        res = db.jobs.insert_one(doc)
        flash("Job posted successfully", "success")
        return redirect(url_for("jobs.job_detail", job_id=str(res.inserted_id)))
    return render_template("jobs/new.html", form=form)


@jobs_bp.route("/jobs/<job_id>/apply", methods=["GET", "POST"])
@login_required
@role_required("student")
def apply_to_job(job_id):
    try:
        oid = ObjectId(job_id)
    except Exception:
        abort(404)
    db = get_db()
    job = db.jobs.find_one({"_id": oid})
    if not job:
        abort(404)

    # Prevent duplicate applications
    existing = db.applications.find_one(
        {"job_id": job["_id"], "student_id": ObjectId(current_user.get_id())}
    )
    if existing:
        flash("You have already applied to this job.", "warning")
        return redirect(url_for("jobs.job_detail", job_id=str(job["_id"])) )

    form = ApplicationForm()
    if form.validate_on_submit():
        resume = form.resume.data
        filename = secure_filename(resume.filename)
        unique_name = f"{uuid.uuid4().hex}_{filename}"
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
        resume.save(save_path)

        doc = {
            "job_id": job["_id"],
            "student_id": ObjectId(current_user.get_id()),
            "cover_letter": form.cover_letter.data,
            "resume_filename": unique_name,
            "status": "submitted",
            "created_at": datetime.utcnow(),
        }
        db.applications.insert_one(doc)
        flash("Application submitted!", "success")
        return redirect(url_for("jobs.job_detail", job_id=str(job["_id"])) )
    job_norm = normalize_ids(job, ["recruiter_id"])
    return render_template("applications/my_applications.html", form=form, job=job_norm, apply_mode=True)


@jobs_bp.route("/recruiter/jobs")
@login_required
@role_required("recruiter")
def recruiter_jobs():
    db = get_db()
    jobs = [
        normalize_ids(j, ["recruiter_id"]) for j in db.jobs.find({"recruiter_id": ObjectId(current_user.get_id())}).sort("created_at", -1)
    ]
    return render_template("jobs/list.html", jobs=jobs, recruiter_view=True)


@jobs_bp.route("/recruiter/jobs/<job_id>/applications")
@login_required
@role_required("recruiter")
def job_applications(job_id):
    try:
        oid = ObjectId(job_id)
    except Exception:
        abort(404)
    db = get_db()
    job = db.jobs.find_one({"_id": oid})
    if not job:
        abort(404)
    if str(job.get("recruiter_id")) != current_user.get_id():
        abort(403)
    apps = list(db.applications.find({"job_id": job["_id"]}).sort("created_at", -1))

    # Attach student info
    student_ids = list({a["student_id"] for a in apps})
    students_map = {u["_id"]: u for u in db.users.find({"_id": {"$in": student_ids}})}
    prepared = []
    for a in apps:
        student = students_map.get(a["student_id"], {})
        prepared.append(
            {
                "_id": str(a["_id"]),
                "cover_letter": a.get("cover_letter"),
                "resume_filename": a.get("resume_filename"),
                "status": a.get("status", "submitted"),
                "created_at": a.get("created_at"),
                "student": {"name": student.get("name"), "_id": str(student.get("_id", ""))},
            }
        )
    status_form = ApplicationStatusForm()
    return render_template("jobs/applications.html", job=normalize_ids(job, ["recruiter_id"]), applications=prepared, status_form=status_form)


@jobs_bp.route("/recruiter/applications/<application_id>/status", methods=["POST"])
@login_required
@role_required("recruiter")
def update_application_status(application_id):
    db = get_db()
    try:
        aid = ObjectId(application_id)
    except Exception:
        abort(404)

    app_doc = db.applications.find_one({"_id": aid})
    if not app_doc:
        abort(404)
    job = db.jobs.find_one({"_id": app_doc["job_id"]})
    if not job or str(job.get("recruiter_id")) != current_user.get_id():
        abort(403)

    form = ApplicationStatusForm()
    if form.validate_on_submit():
        new_status = form.status.data
        if new_status not in {"submitted", "accepted", "rejected", "ignored"}:
            abort(400)
        db.applications.update_one({"_id": aid}, {"$set": {"status": new_status, "updated_at": datetime.utcnow()}})
        flash("Application status updated", "success")
    else:
        flash("Invalid submission", "danger")
    return redirect(url_for("jobs.job_applications", job_id=str(job["_id"])) )


@jobs_bp.route("/applications/mine")
@login_required
@role_required("student")
def my_applications():
    db = get_db()
    apps = list(db.applications.find({"student_id": ObjectId(current_user.get_id())}).sort("created_at", -1))
    job_ids = list({a["job_id"] for a in apps})
    jobs_map = {j["_id"]: j for j in db.jobs.find({"_id": {"$in": job_ids}})}
    prepared = []
    for a in apps:
        j = jobs_map.get(a["job_id"], {})
        prepared.append(
            {
                "_id": str(a["_id"]),
                "status": a.get("status", "submitted"),
                "created_at": a.get("created_at"),
                "resume_filename": a.get("resume_filename"),
                "job": normalize_ids(j, ["recruiter_id"]),
            }
        )
    return render_template("applications/my_applications.html", applications=prepared)


@jobs_bp.route("/applications/<application_id>/resume")
@login_required
def download_resume(application_id):
    try:
        aid = ObjectId(application_id)
    except Exception:
        abort(404)
    db = get_db()
    a = db.applications.find_one({"_id": aid})
    if not a:
        abort(404)
    # Allow recruiter who owns the job or the student applicant
    if current_user.role == "recruiter":
        job = db.jobs.find_one({"_id": a["job_id"]})
        if not job or str(job.get("recruiter_id")) != current_user.get_id():
            abort(403)
    elif current_user.role == "student":
        if str(a.get("student_id")) != current_user.get_id():
            abort(403)
    else:
        abort(403)
    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"], a.get("resume_filename"), as_attachment=True
    )
