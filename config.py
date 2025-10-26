import os


class Config:
    BASEDIR = os.path.abspath(os.path.dirname(__file__))
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    # MongoDB
    # Do NOT hardcode credentials. Expect env vars only.
    MONGO_URI = os.environ.get("MONGO_URI") or os.environ.get("DATABASE_URL")
    if not MONGO_URI:
        raise RuntimeError(
            "Missing MONGO_URI/DATABASE_URL environment variable. Set it before running."
        )
    # Fallback DB name if URI has no path component
    MONGO_DBNAME = os.environ.get("MONGO_DBNAME", "jobportal")
    # In Vercel serverless, filesystem is read-only except /tmp
    # Use a temp location when running on Vercel to avoid write errors
    if os.environ.get("VERCEL"):
        UPLOAD_FOLDER = "/tmp/uploads"
    else:
        UPLOAD_FOLDER = os.path.join(BASEDIR, "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}
