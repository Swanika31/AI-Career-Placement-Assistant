
from flask import Flask, render_template, jsonify
from flask_login import LoginManager

from config import Config
from database.db import db
from database.models import (
    User,
    StudentProfile,
    ResumeAnalysis,
    CareerRecommendation,
    PlacementAttempt,
    TechnicalInterviewAttempt,
    MockInterviewAttempt,
    CodingPracticeAttempt,
    CareerRoadmap
)
from auth.routes import auth
from resume.routes import resume
from career.routes import career
from placement.routes import placement


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    # Initialize database
    db.init_app(app)

    # Initialize Login Manager
    login_manager = LoginManager()
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register Blueprints
    app.register_blueprint(auth)
    app.register_blueprint(resume)
    app.register_blueprint(career)
    app.register_blueprint(placement)
    # Home page
    @app.route("/")
    def home():
     return render_template("landing.html")

    # Database connection test
    @app.route("/health")
    def health():

        try:
            db.session.execute(db.text("SELECT 1"))

            return jsonify({
                "status": "success",
                "message": "Flask and MySQL are connected!"
            })

        except Exception as e:
            db.session.rollback()

            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500

    # Create database tables
    with app.app_context():
        db.create_all()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
