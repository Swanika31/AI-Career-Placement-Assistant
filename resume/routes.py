
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from database.db import db
from database.models import ResumeAnalysis

from resume.parser import extract_resume_text
from resume.analyzer import analyze_resume


resume = Blueprint("resume", __name__)

ALLOWED_EXTENSIONS = {"pdf", "docx"}


@resume.route("/resume", methods=["GET", "POST"])
@login_required
def upload():

    if request.method == "POST":

        target_role = request.form.get(
            "target_role", ""
        ).strip()

        uploaded_file = request.files.get("resume")

        # Validate target role
        if not target_role:
            flash(
                "Please enter your target career role.",
                "danger"
            )
            return redirect(url_for("resume.upload"))

        # Validate uploaded file
        if not uploaded_file or not uploaded_file.filename:
            flash(
                "Please select a resume.",
                "danger"
            )
            return redirect(url_for("resume.upload"))

        filename = secure_filename(uploaded_file.filename)

        if "." not in filename:
            flash("Invalid filename.", "danger")
            return redirect(url_for("resume.upload"))

        extension = filename.rsplit(".", 1)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            flash(
                "Only PDF and DOCX files are supported.",
                "danger"
            )
            return redirect(url_for("resume.upload"))

        try:
            # Read uploaded file
            file_bytes = uploaded_file.read()

            if not file_bytes:
                raise ValueError("The uploaded file is empty.")

            # Extract resume text
            resume_text = extract_resume_text(
                file_bytes,
                filename
            )

            if not resume_text or not resume_text.strip():
                raise ValueError(
                    "Unable to extract text from the uploaded resume."
                )

            # Analyze resume using AI
            analysis_result = analyze_resume(
                resume_text,
                target_role
            )

            # Save analysis in database
            new_analysis = ResumeAnalysis(
                user_id=current_user.id,
                target_role=target_role,
                filename=filename,
                resume_text=resume_text,
                analysis=analysis_result
            )

            db.session.add(new_analysis)
            db.session.commit()

            flash(
                "Resume analyzed successfully!",
                "success"
            )

            return render_template(
                "resume.html",
                analysis=new_analysis
            )

        except Exception as e:

            db.session.rollback()

            print("Resume Analysis Error:", e)

            flash(
                f"Resume analysis failed: {str(e)}",
                "danger"
            )

            return redirect(url_for("resume.upload"))

    return render_template(
        "resume.html",
        analysis=None
    )


@resume.route("/resume/history")
@login_required
def history():

    analyses = ResumeAnalysis.query.filter_by(
        user_id=current_user.id
    ).order_by(
        ResumeAnalysis.created_at.desc()
    ).all()

    return render_template(
        "resume_history.html",
        analyses=analyses
    )


@resume.route("/resume/history/<int:analysis_id>")
@login_required
def view_analysis(analysis_id):

    analysis = ResumeAnalysis.query.filter_by(
        id=analysis_id,
        user_id=current_user.id
    ).first_or_404()

    return render_template(
        "resume.html",
        analysis=analysis
    )
