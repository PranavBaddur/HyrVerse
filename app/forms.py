from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    SelectField,
    TextAreaField,
    BooleanField,
)
from wtforms.validators import DataRequired, Email, Length, EqualTo
from flask_wtf.file import FileField, FileAllowed, FileRequired


class RegisterForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField(
        "Password", validators=[DataRequired(), Length(min=6, max=128)]
    )
    confirm = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match")],
    )
    role = SelectField(
        "Account Type",
        choices=[("student", "Student"), ("recruiter", "Recruiter")],
        validators=[DataRequired()],
    )
    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Login")


class JobForm(FlaskForm):
    title = StringField("Job Title", validators=[DataRequired(), Length(max=200)])
    company_name = StringField(
        "Company Name", validators=[DataRequired(), Length(max=200)]
    )
    location = StringField("Location", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[DataRequired()])
    submit = SubmitField("Post Job")


class ApplicationForm(FlaskForm):
    cover_letter = TextAreaField("Cover Letter")
    resume = FileField(
        "Resume",
        validators=[
            FileRequired(),
            FileAllowed(["pdf", "doc", "docx"], "Documents only (pdf/doc/docx)"),
        ],
    )
    submit = SubmitField("Submit Application")


class ApplicationStatusForm(FlaskForm):
    status = SelectField(
        "Status",
        choices=[
            ("submitted", "Submitted"),
            ("accepted", "Accepted"),
            ("rejected", "Rejected"),
            ("ignored", "Ignored"),
        ],
        validators=[DataRequired()],
    )
    submit = SubmitField("Update")
