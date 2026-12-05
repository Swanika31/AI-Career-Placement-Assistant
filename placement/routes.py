
import json

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from flask_login import login_required, current_user

from database.db import db

from database.models import (
    PlacementAttempt,
    TechnicalInterviewAttempt,
    MockInterviewAttempt,
    CodingPracticeAttempt,
    CareerRoadmap
)

from placement.aptitude import generate_aptitude_questions

from .technical_interview import (
    CATEGORIES,
    generate_technical_questions,
    evaluate_technical_answers
)

from .mock_interview import (
    MOCK_INTERVIEW_CATEGORIES,
    generate_mock_questions,
    evaluate_mock_answers
)

from .coding_practice import (
    CODING_CATEGORIES,
    generate_coding_question,
    evaluate_coding_solution
)

from .performance import (
    get_performance_data,
    generate_performance_insights,
    get_performance_history
)

from .career_roadmap import generate_career_roadmap


placement = Blueprint("placement", __name__, url_prefix="/placement")


# =====================================================
# 1. APTITUDE PRACTICE
# =====================================================

@placement.route("/aptitude", methods=["GET", "POST"])
@login_required
def aptitude():

    if request.method == "POST":

        category = request.form.get("category")
        difficulty = request.form.get("difficulty")
        count = request.form.get("count", type=int)

        allowed_categories = [
            "Quantitative Aptitude",
            "Logical Reasoning",
            "Verbal Ability"
        ]

        allowed_difficulties = ["Easy", "Medium", "Hard"]

        if category not in allowed_categories or difficulty not in allowed_difficulties:
            flash("Please select valid options.", "danger")
            return redirect(url_for("placement.aptitude"))

        if count not in [5, 10, 15]:
            flash("Please select a valid number of questions.", "danger")
            return redirect(url_for("placement.aptitude"))

        try:
            questions = generate_aptitude_questions(
                category, difficulty, count
            )

            session["active_aptitude_quiz"] = {
                "questions": questions,
                "category": category,
                "difficulty": difficulty
            }

            display_questions = [
                {
                    "question": q["question"],
                    "options": q["options"]
                }
                for q in questions
            ]

            return render_template(
                "aptitude.html",
                questions=display_questions,
                category=category,
                difficulty=difficulty
            )

        except Exception as e:
            print("Aptitude generation error:", e)
            flash(
                "Unable to generate questions. Please try again.",
                "danger"
            )

    return render_template("aptitude.html", questions=None)


@placement.route("/aptitude/submit", methods=["POST"])
@login_required
def submit_aptitude():

    quiz = session.pop("active_aptitude_quiz", None)

    if not quiz:
        flash("Quiz session expired. Please generate a new quiz.", "warning")
        return redirect(url_for("placement.aptitude"))

    questions = quiz["questions"]
    category = quiz["category"]
    difficulty = quiz["difficulty"]

    if not questions or len(questions) not in [5, 10, 15]:
        flash("Invalid quiz submission.", "danger")
        return redirect(url_for("placement.aptitude"))

    answers = []
    score = 0

    for i, question in enumerate(questions):

        selected = request.form.get(f"answer_{i}", "")

        if selected not in question["options"]:
            selected = ""

        correct = question["correct_answer"]

        if selected == correct:
            score += 1

        answers.append({
            "selected": selected,
            "correct": correct
        })

    attempt = PlacementAttempt(
        user_id=current_user.id,
        category=category,
        topic=category,
        difficulty=difficulty,
        score=score,
        total_questions=len(questions),
        questions_data=json.dumps(questions),
        answers_data=json.dumps(answers)
    )

    db.session.add(attempt)
    db.session.commit()

    return render_template(
        "aptitude_result.html",
        questions=questions,
        answers=answers,
        score=score,
        total=len(questions)
    )


@placement.route("/aptitude/history")
@login_required
def aptitude_history():

    attempts = PlacementAttempt.query.filter_by(
        user_id=current_user.id
    ).order_by(
        PlacementAttempt.created_at.desc()
    ).all()

    return render_template(
        "aptitude_history.html",
        attempts=attempts
    )


# =====================================================
# 2. TECHNICAL INTERVIEW
# =====================================================

@placement.route("/technical-interview", methods=["GET", "POST"])
@login_required
def technical_interview():

    if request.method == "POST":

        category = request.form.get("category")
        topic = request.form.get("topic")
        difficulty = request.form.get("difficulty")
        count = request.form.get("count", "5")

        if category not in CATEGORIES:
            flash("Please select a valid category.", "danger")
            return redirect(url_for("placement.technical_interview"))

        if topic not in CATEGORIES[category]:
            flash("Please select a valid topic.", "danger")
            return redirect(url_for("placement.technical_interview"))

        if difficulty not in ["Easy", "Medium", "Hard"]:
            flash("Please select a valid difficulty.", "danger")
            return redirect(url_for("placement.technical_interview"))

        if count not in ["5", "10"]:
            flash("Please select a valid question count.", "danger")
            return redirect(url_for("placement.technical_interview"))

        try:
            questions = generate_technical_questions(
                category,
                topic,
                difficulty,
                int(count)
            )

            session["technical_interview_quiz"] = {
                "category": category,
                "topic": topic,
                "difficulty": difficulty,
                "questions": questions
            }

            display_questions = [
                {"question": q["question"]}
                for q in questions
            ]

            return render_template(
                "technical_interview.html",
                categories=CATEGORIES,
                questions=display_questions,
                quiz_started=True,
                category=category,
                topic=topic,
                difficulty=difficulty
            )

        except Exception as e:
            print("Technical Interview Error:", e)
            flash(
                "Unable to generate questions. Please try again.",
                "danger"
            )

    return render_template(
        "technical_interview.html",
        categories=CATEGORIES,
        quiz_started=False
    )


@placement.route("/technical-interview/submit", methods=["POST"])
@login_required
def submit_technical_interview():

    quiz = session.pop("technical_interview_quiz", None)

    if not quiz:
        flash("Your interview session expired. Please try again.", "warning")
        return redirect(url_for("placement.technical_interview"))

    questions = quiz["questions"]

    answers = [
        request.form.get(f"answer_{i}", "").strip()
        for i in range(len(questions))
    ]

    if not any(answers):
        flash("Please answer at least one question.", "warning")
        return redirect(url_for("placement.technical_interview"))

    try:
        evaluation = evaluate_technical_answers(
            questions,
            answers,
            quiz["topic"],
            quiz["difficulty"]
        )

        evaluations = evaluation["evaluations"]

        scores = [item["score"] for item in evaluations]
        total_score = round(sum(scores))
        maximum_score = len(questions) * 10

        attempt = TechnicalInterviewAttempt(
            user_id=current_user.id,
            subject=quiz["topic"],
            difficulty=quiz["difficulty"],
            questions_data=json.dumps(questions),
            answers_data=json.dumps(answers),
            score=total_score,
            total_questions=len(questions),
            feedback=json.dumps(evaluation)
        )

        db.session.add(attempt)
        db.session.commit()

        percentage = round(
            (total_score / maximum_score) * 100, 2
        )

        return render_template(
            "technical_interview_result.html",
            evaluation=evaluation,
            questions=questions,
            answers=answers,
            topic=quiz["topic"],
            score=total_score,
            maximum_score=maximum_score,
            percentage=percentage
        )

    except Exception as e:
        db.session.rollback()
        print("Interview Evaluation Error:", e)
        flash(
            "Unable to evaluate answers. Please try again.",
            "danger"
        )
        return redirect(url_for("placement.technical_interview"))


@placement.route("/technical-interview/history")
@login_required
def technical_interview_history():

    attempts = TechnicalInterviewAttempt.query.filter_by(
        user_id=current_user.id
    ).order_by(
        TechnicalInterviewAttempt.created_at.desc()
    ).all()

    return render_template(
        "technical_interview_history.html",
        attempts=attempts
    )


# =====================================================
# 3. AI MOCK INTERVIEW
# =====================================================

@placement.route("/mock-interview", methods=["GET", "POST"])
@login_required
def mock_interview():

    if request.method == "POST":

        role = request.form.get("role")
        topic = request.form.get("topic")
        difficulty = request.form.get("difficulty")
        count = request.form.get("count", "5")

        if role not in MOCK_INTERVIEW_CATEGORIES:
            flash("Please select a valid interview role.", "warning")
            return redirect(url_for("placement.mock_interview"))

        if topic not in MOCK_INTERVIEW_CATEGORIES[role]:
            flash("Please select a valid interview topic.", "warning")
            return redirect(url_for("placement.mock_interview"))

        if difficulty not in ["Easy", "Medium", "Hard"]:
            flash("Please select a valid difficulty.", "warning")
            return redirect(url_for("placement.mock_interview"))

        if count not in ["5", "10"]:
            flash("Please select a valid question count.", "warning")
            return redirect(url_for("placement.mock_interview"))

        try:
            questions = generate_mock_questions(
                role, topic, difficulty, int(count)
            )

            session["mock_interview_quiz"] = {
                "role": role,
                "topic": topic,
                "difficulty": difficulty,
                "questions": questions
            }

            display_questions = [
                {"question": q["question"]}
                for q in questions
            ]

            return render_template(
                "mock_interview.html",
                categories=MOCK_INTERVIEW_CATEGORIES,
                questions=display_questions,
                quiz_started=True,
                role=role,
                topic=topic,
                difficulty=difficulty
            )

        except Exception as e:
            print("Mock Interview Generation Error:", e)
            flash(
                "Unable to generate questions. Please try again.",
                "danger"
            )

    return render_template(
        "mock_interview.html",
        categories=MOCK_INTERVIEW_CATEGORIES,
        quiz_started=False
    )


@placement.route("/mock-interview/submit", methods=["POST"])
@login_required
def submit_mock_interview():

    quiz = session.get("mock_interview_quiz")

    if not quiz:
        flash("Your interview session expired. Please try again.", "warning")
        return redirect(url_for("placement.mock_interview"))

    questions = quiz["questions"]

    answers = [
        request.form.get(f"answer_{i}", "").strip()
        for i in range(len(questions))
    ]

    if not any(answers):
        flash("Please answer at least one question.", "warning")
        return redirect(url_for("placement.mock_interview"))

    try:
        evaluation = evaluate_mock_answers(
            quiz["role"],
            quiz["topic"],
            questions,
            answers
        )

        evaluations = evaluation["evaluations"]

        total_score = round(
            sum(item["score"] for item in evaluations)
        )

        maximum_score = len(questions) * 10

        attempt = MockInterviewAttempt(
            user_id=current_user.id,
            role=quiz["role"],
            topic=quiz["topic"],
            difficulty=quiz["difficulty"],
            questions_data=json.dumps(questions),
            answers_data=json.dumps(answers),
            score=total_score,
            total_questions=len(questions),
            feedback=json.dumps(evaluation)
        )

        db.session.add(attempt)
        db.session.commit()

        session.pop("mock_interview_quiz", None)

        percentage = round(
            (total_score / maximum_score) * 100, 2
        )

        return render_template(
            "mock_interview_result.html",
            evaluation=evaluation,
            questions=questions,
            answers=answers,
            role=quiz["role"],
            topic=quiz["topic"],
            score=total_score,
            maximum_score=maximum_score,
            percentage=percentage
        )

    except Exception as e:
        db.session.rollback()
        print("Mock Interview Evaluation Error:", e)

        flash(
            "Unable to evaluate your answers. Please try again.",
            "danger"
        )
        return redirect(url_for("placement.mock_interview"))


@placement.route("/mock-interview/history")
@login_required
def mock_interview_history():

    attempts = MockInterviewAttempt.query.filter_by(
        user_id=current_user.id
    ).order_by(
        MockInterviewAttempt.created_at.desc()
    ).all()

    return render_template(
        "mock_interview_history.html",
        attempts=attempts
    )


# =====================================================
# 4. CODING PRACTICE
# =====================================================

@placement.route("/coding-practice", methods=["GET", "POST"])
@login_required
def coding_practice():

    if request.method == "POST":

        category = request.form.get("category")
        topic = request.form.get("topic")
        difficulty = request.form.get("difficulty")

        if category not in CODING_CATEGORIES:
            flash("Please select a valid category.", "warning")
            return redirect(url_for("placement.coding_practice"))

        if topic not in CODING_CATEGORIES[category]:
            flash("Please select a valid topic.", "warning")
            return redirect(url_for("placement.coding_practice"))

        if difficulty not in ["Easy", "Medium", "Hard"]:
            flash("Please select a valid difficulty.", "warning")
            return redirect(url_for("placement.coding_practice"))

        try:
            question = generate_coding_question(
                category, topic, difficulty
            )

            session["coding_practice_question"] = {
                "category": category,
                "topic": topic,
                "difficulty": difficulty,
                "question": question
            }

            return render_template(
                "coding_practice.html",
                categories=CODING_CATEGORIES,
                question=question,
                question_started=True,
                category=category,
                topic=topic,
                difficulty=difficulty
            )

        except Exception as e:
            print("Coding Question Generation Error:", e)
            flash(
                "Unable to generate a coding question. Please try again.",
                "danger"
            )

    return render_template(
        "coding_practice.html",
        categories=CODING_CATEGORIES,
        question_started=False
    )


@placement.route("/coding-practice/submit", methods=["POST"])
@login_required
def submit_coding_practice():

    coding_data = session.get("coding_practice_question")

    if not coding_data:
        flash("Please generate a coding question first.", "warning")
        return redirect(url_for("placement.coding_practice"))

    submitted_code = request.form.get("submitted_code", "").strip()

    if not submitted_code:
        flash("Please enter your Python code.", "warning")
        return redirect(url_for("placement.coding_practice"))

    category = coding_data["category"]
    topic = coding_data["topic"]
    difficulty = coding_data["difficulty"]
    question = coding_data["question"]

    try:
        evaluation = evaluate_coding_solution(
            category,
            topic,
            difficulty,
            question,
            submitted_code
        )

        attempt = CodingPracticeAttempt(
            user_id=current_user.id,
            category=category,
            topic=topic,
            difficulty=difficulty,
            question_title=question["title"],
            submitted_code=submitted_code,
            score=evaluation["score"],
            total_score=100,
            feedback=json.dumps(evaluation)
        )

        db.session.add(attempt)
        db.session.commit()

        session.pop("coding_practice_question", None)

        return render_template(
            "coding_practice_result.html",
            question=question,
            submitted_code=submitted_code,
            evaluation=evaluation
        )

    except Exception as e:
        db.session.rollback()
        print("Coding Evaluation Error:", e)

        flash(
            "Unable to evaluate your code. Please try again.",
            "danger"
        )

        return redirect(url_for("placement.coding_practice"))


# =====================================================
# 5. PERFORMANCE DASHBOARD
# =====================================================

@placement.route("/performance")
@login_required
def performance_dashboard():

    performance = get_performance_data(current_user.id)

    insights = None
    insight_error = None

    try:
        if performance["total_attempts"] > 0:
            insights = generate_performance_insights(performance)

    except Exception as e:
        print("Performance Insights Error:", e)
        insight_error = (
            "Unable to generate AI insights right now. Please try again later."
        )

    return render_template(
        "performance_dashboard.html",
        performance=performance,
        insights=insights,
        insight_error=insight_error
    )


@placement.route("/performance/history")
@login_required
def performance_history():

    history = get_performance_history(current_user.id)

    return render_template(
        "performance_history.html",
        history=history
    )


# =====================================================
# 6. AI CAREER ROADMAP
# =====================================================

@placement.route("/career-roadmap", methods=["GET", "POST"])
@login_required
def career_roadmap():

    if request.method == "POST":

        career_goal = request.form.get("career_goal", "").strip()
        current_skills = request.form.get("current_skills", "").strip()
        skill_level = request.form.get("skill_level", "").strip()

        if not career_goal or not current_skills or not skill_level:
            flash("Please fill in all the fields.", "warning")
            return redirect(url_for("placement.career_roadmap"))

        if len(career_goal) > 150 or len(current_skills) > 2000:
            flash("Please keep your input within the allowed length.", "warning")
            return redirect(url_for("placement.career_roadmap"))

        if skill_level not in ["Beginner", "Intermediate", "Advanced"]:
            flash("Please select a valid skill level.", "warning")
            return redirect(url_for("placement.career_roadmap"))

        try:
            roadmap = generate_career_roadmap(
                career_goal,
                current_skills,
                skill_level
            )

            saved_roadmap = CareerRoadmap(
                user_id=current_user.id,
                career_goal=career_goal,
                current_skills=current_skills,
                target_skills=json.dumps(roadmap["target_skills"]),
                roadmap_data=json.dumps(roadmap),
                completed_milestones="[]",
                progress=0,
                status="In Progress"
            )

            db.session.add(saved_roadmap)
            db.session.commit()

            return render_template(
                "career_roadmap.html",
                roadmap=roadmap,
                saved_roadmap=saved_roadmap
            )

        except Exception as e:
            db.session.rollback()
            print("Career Roadmap Error:", e)

            flash(
                "Unable to generate the roadmap. Please try again.",
                "danger"
            )

            return redirect(url_for("placement.career_roadmap"))

    # Load the latest saved roadmap for the current user
    saved_roadmap = CareerRoadmap.query.filter_by(
        user_id=current_user.id
    ).order_by(
        CareerRoadmap.created_at.desc()
    ).first()

    roadmap = None

    if saved_roadmap:
        try:
            roadmap = json.loads(saved_roadmap.roadmap_data or "{}")
        except (json.JSONDecodeError, TypeError):
            roadmap = None
            flash("Unable to read the saved roadmap data.", "danger")

    return render_template(
        "career_roadmap.html",
        roadmap=roadmap,
        saved_roadmap=saved_roadmap
    )


# =====================================================
# 7. CAREER ROADMAP PROGRESS TRACKING
# =====================================================

@placement.route(
    "/career-roadmap/<int:roadmap_id>/progress",
    methods=["POST"]
)
@login_required
def update_roadmap_progress(roadmap_id):

    roadmap_record = CareerRoadmap.query.filter_by(
        id=roadmap_id,
        user_id=current_user.id
    ).first_or_404()

    try:
        completed = request.form.getlist("completed_milestones")

        roadmap_data = json.loads(
            roadmap_record.roadmap_data or "{}"
        )

        milestones = roadmap_data.get("weekly_milestones", [])
        total = len(milestones)

        completed_numbers = []

        for value in completed:
            if value.isdigit():
                number = int(value)

                if 0 <= number < total:
                    completed_numbers.append(number)

        completed_numbers = list(set(completed_numbers))

        roadmap_record.completed_milestones = json.dumps(
            completed_numbers
        )

        roadmap_record.progress = (
            round(len(completed_numbers) / total * 100)
            if total > 0 else 0
        )

        roadmap_record.status = (
            "Completed"
            if total > 0 and roadmap_record.progress == 100
            else "In Progress"
        )

        db.session.commit()

        flash(
            "Roadmap progress updated successfully!",
            "success"
        )

    except Exception as e:
        db.session.rollback()
        print("Roadmap Progress Error:", e)

        flash(
            "Unable to update roadmap progress. Please try again.",
            "danger"
        )

    return redirect(url_for("placement.career_roadmap"))
