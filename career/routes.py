
from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user

from database.db import db
from database.models import CareerRecommendation
from career.recommender import generate_career_recommendation

career = Blueprint("career", __name__)


@career.route("/career", methods=["GET", "POST"])
@login_required
def recommend():

    if request.method == "POST":

        education = request.form.get("education", "").strip()
        skills = request.form.get("skills", "").strip()
        interests = request.form.get("interests", "").strip()
        target_role = request.form.get("target_role", "").strip()

        if not all([education, skills, interests, target_role]):
            flash("Please fill in all fields.", "warning")
            return redirect(url_for("career.recommend"))

        try:
            result = generate_career_recommendation(
                education,
                skills,
                interests,
                target_role
            )

            recommendation = CareerRecommendation(
                user_id=current_user.id,
                education=education,
                skills=skills,
                interests=interests,
                target_role=target_role,
                recommendation=result
            )

            db.session.add(recommendation)
            db.session.commit()

            return render_template(
                "career.html",
                recommendation=result
            )

        except Exception as e:
            db.session.rollback()
            flash(f"Career recommendation failed: {str(e)}", "danger")

    return render_template("career.html")
    

@career.route("/career/history")
@login_required
def history():

    recommendations = CareerRecommendation.query.filter_by(
        user_id=current_user.id
    ).order_by(
        CareerRecommendation.created_at.desc()
    ).all()

    return render_template(
        "career_history.html",
        recommendations=recommendations
    )


@career.route("/career/history/<int:recommendation_id>")
@login_required
def view_recommendation(recommendation_id):

    recommendation = CareerRecommendation.query.filter_by(
        id=recommendation_id,
        user_id=current_user.id
    ).first_or_404()

    return render_template(
        "career.html",
        recommendation=recommendation.recommendation,
        saved_recommendation=recommendation
    )
