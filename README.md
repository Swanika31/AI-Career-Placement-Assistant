AI-Powered Career & Placement Assistant
An AI-powered web application designed to help students prepare for placements, improve their technical skills, analyze resumes, and plan their careers using Artificial Intelligence.📌 Project Overview

The AI-Powered Career & Placement Assistant provides students with an integrated platform for career guidance and placement preparation.

It uses Flask, MySQL, and Google's Gemini AI to provide personalized career recommendations, resume analysis, interview preparation, coding practice, and career roadmaps.

Features

1. AI Resume Analyzer

Upload resumes in PDF and DOCX formats.

Analyze resumes based on the target job role.

Identify strengths and missing skills.

Get AI-powered suggestions for improvement.

View previous resume analyses.

2. AI Career Guidance

Get personalized career recommendations.

Explore suitable career paths.

Understand the skills required for target roles.

3. Aptitude Practice

Practice placement-oriented aptitude questions.

Evaluate answers and review performance.

4. Technical Interview Preparation

Prepare for technical interviews.

Practice role-specific technical questions.

5. AI Mock Interview

Practice interview questions.

Receive AI-generated feedback.

6. AI Coding Practice

Practice coding questions.

Get AI-powered code review and suggestions.

7. Performance Dashboard

Track placement preparation performance.

Review scores and learning progress.

View performance insights.

8. AI Career Roadmap

Generate personalized career roadmaps.

Identify skill gaps.

Follow structured learning phases and milestones.

Track roadmap completion.

Technologies Used

Category

Technologies

Frontend

HTML, CSS, JavaScript, Bootstrap

Backend

Python, Flask

Database

MySQL

AI Integration

Google Gemini API

Authentication

Flask-Login

ORM

Flask-SQLAlchemy

Development Tools

VS Code, Git, GitHub

Project Structure

AI_Career_Placement_Assistant/
│
├── auth/
├── career/
├── database/
├── placement/
├── resume/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
├── app.py
├── .gitignore
├── requirements.txt
└── README.md

Note: Update this structure if your actual project folders differ.

Installation and Setup

Prerequisites

Python 3.10 or higher

MySQL Server

Git

Google Gemini API key

1. Clone the repository

git clone https://github.com/Swanika31/AI-Career-Placement-Assistant.git

2. Navigate to the project directory

cd AI-Career-Placement-Assistant

3. Create a virtual environment

python -m venv venv

4. Activate the virtual environment

For Windows PowerShell:

venv\Scripts\Activate

5. Install dependencies

pip install -r requirements.txt

6. Configure environment variables

Create a .env file in the project root directory.

Add your own configuration:

SECRET_KEY=your_secret_key
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=ai_career_placement
GEMINI_API_KEY=your_gemini_api_key

Never upload your actual .env file or API keys to GitHub.

7. Set up the database

Create a MySQL database named:

CREATE DATABASE ai_career_placement;

Ensure your database tables are created using the project's database setup.

8. Run the application

python app.py

Open your browser and visit:

http://127.0.0.1:5000

Security

Environment variables are used for sensitive configuration.

Passwords are stored using password hashing.

User-specific data is protected through authentication.

API keys and database credentials should not be committed to GitHub.

Project Objective

The main objective is to provide students with an AI-powered platform that simplifies career planning and placement preparation through personalized guidance, skill development, and performance tracking.

Developed By

Swanika
B.Tech – Computer Science and Engineering
Hyderabad Institute of Technology and Management

 If you find this project useful, consider giving the repository a star!