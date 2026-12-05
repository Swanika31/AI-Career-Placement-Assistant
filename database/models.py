
from flask_login import UserMixin
from database.db import db


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    profile = db.relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    college = db.Column(db.String(150))
    degree = db.Column(db.String(100))
    branch = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)
    skills = db.Column(db.Text)
    target_role = db.Column(db.String(100))
    linkedin_url = db.Column(db.String(255))
    github_url = db.Column(db.String(255))

    user = db.relationship(
        "User",
        back_populates="profile"
    )


class ResumeAnalysis(db.Model):
    __tablename__ = "resume_analyses"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    target_role = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    resume_text = db.Column(db.Text, nullable=False)
    analysis = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class CareerRecommendation(db.Model):
    __tablename__ = "career_recommendations"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    education = db.Column(db.String(150))
    skills = db.Column(db.Text)
    interests = db.Column(db.Text)
    target_role = db.Column(db.String(150))

    recommendation = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class PlacementAttempt(db.Model):
    __tablename__ = "placement_attempts"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    category = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(150))
    difficulty = db.Column(db.String(50))

    score = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer, default=0)

    questions_data = db.Column(db.Text)
    answers_data = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class TechnicalInterviewAttempt(db.Model):
    __tablename__ = "technical_interview_attempts"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    subject = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(50))
    questions_data = db.Column(db.Text)
    answers_data = db.Column(db.Text)
    score = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer, default=0)
    feedback = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class MockInterviewAttempt(db.Model):
    __tablename__ = "mock_interview_attempts"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    role = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(50))

    questions_data = db.Column(db.Text)
    answers_data = db.Column(db.Text)

    score = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer, default=0)

    feedback = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

class CodingPracticeAttempt(db.Model):
    __tablename__ = "coding_practice_attempts"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    category = db.Column(db.String(100), nullable=False)
    topic = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(50))

    question_title = db.Column(db.String(200))
    submitted_code = db.Column(db.Text)

    score = db.Column(db.Integer, default=0)
    total_score = db.Column(db.Integer, default=100)

    feedback = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class CareerRoadmap(db.Model):
    __tablename__ = "career_roadmaps"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    career_goal = db.Column(db.String(150), nullable=False)
    current_skills = db.Column(db.Text)
    target_skills = db.Column(db.Text)
    roadmap_data = db.Column(db.Text)
    completed_milestones = db.Column(db.Text, default="[]")

    progress = db.Column(db.Integer, default=0)
    status = db.Column(db.String(50), default="In Progress")

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )