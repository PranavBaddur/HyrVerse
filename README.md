Job Portal (Flask + MongoDB)
============================

An end-to-end job portal built with Flask where recruiters can post jobs and students can apply. Includes role-based auth (student/recruiter), job posting, applications with resume upload, and basic dashboards.

Features
- Role-based accounts: student and recruiter
- Recruiters: post jobs, list jobs, view applications
- Students: browse jobs, apply with cover letter and resume, view applications
- Auth via Flask-Login; CSRF via Flask-WTF; MongoDB via Flask-PyMongo

Project Structure
- `run.py` – App entry point
- `config.py` – Configuration (Mongo URI, uploads, secret key)
- `app/` – Flask package
  - `__init__.py` – App factory, extensions (Flask-Login, Flask-PyMongo), blueprints
  - `forms.py` – WTForms for register, login, jobs, applications
  - `auth.py` – Register/Login/Logout routes
  - `jobs.py` – Jobs listing, details, post job, apply, dashboards
  - `utils.py` – Helpers for ObjectId/ID normalization
  - `templates/` – Jinja templates
  - `static/` – CSS

Getting Started
1) Create and activate a virtual environment
   - Windows (PowerShell):
     - `python -m venv .venv`
     - `.venv\\Scripts\\Activate.ps1`
   - macOS/Linux:
     - `python3 -m venv .venv`
     - `source .venv/bin/activate`

2) Install dependencies
   - `pip install -r requirements.txt`

3) Configure MongoDB (optional)
   - Set `MONGO_URI` (defaults to `mongodb://localhost:27017/jobportal`)

4) Run the app
   - `python run.py`
   - App runs at http://127.0.0.1:5000

5) Configuration (optional)
   - Set `SECRET_KEY` env var for production
   - Set `MONGO_URI` for a different DB/cluster (e.g., MongoDB Atlas)

Notes
- File uploads: resumes are stored in `uploads/` at the project root; the app auto-creates the folder.
- Default DB is MongoDB database `jobportal` (from the URI path).
- Resume download links are protected so only the owning student or the recruiter of that job can access them.

Common Commands
- Create an admin recruiter quickly: register via UI and choose "Recruiter".
- Post a job: Recruiter → "Post a Job".
- Apply: Student → open a job → "Apply now".
