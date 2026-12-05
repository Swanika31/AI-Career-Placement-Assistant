import os
import json
from google import genai

from database.models import (
    PlacementAttempt,
    TechnicalInterviewAttempt,
    MockInterviewAttempt,
    CodingPracticeAttempt
)


def calculate_average(attempts, score_field, total_field):

    total_score = 0
    total_possible = 0

    for attempt in attempts:
        score = getattr(attempt, score_field, 0) or 0
        total = getattr(attempt, total_field, 0) or 0

        if total > 0:
            total_score += score
            total_possible += total

    if total_possible == 0:
        return 0

    return round((total_score / total_possible) * 100, 2)


def get_performance_data(user_id):

    aptitude = PlacementAttempt.query.filter_by(
        user_id=user_id
    ).all()

    technical = TechnicalInterviewAttempt.query.filter_by(
        user_id=user_id
    ).all()

    mock = MockInterviewAttempt.query.filter_by(
        user_id=user_id
    ).all()

    coding = CodingPracticeAttempt.query.filter_by(
        user_id=user_id
    ).all()

    aptitude_score = calculate_average(
        aptitude, "score", "total_questions"
    )

    technical_score = calculate_average(
        technical, "score", "total_questions"
    )

    mock_score = calculate_average(
        mock, "score", "total_questions"
    )

    coding_score = calculate_average(
        coding, "score", "total_score"
    )

    scores = [
        aptitude_score,
        technical_score,
        mock_score,
        coding_score
    ]

    active_scores = [
        score for score in scores
        if score > 0
    ]

    overall_score = (
        round(sum(active_scores) / len(active_scores), 2)
        if active_scores else 0
    )

    total_attempts = (
        len(aptitude) +
        len(technical) +
        len(mock) +
        len(coding)
    )

    return {
        "aptitude_score": aptitude_score,
        "technical_score": technical_score,
        "mock_score": mock_score,
        "coding_score": coding_score,
        "overall_score": overall_score,
        "total_attempts": total_attempts
    }


def generate_performance_insights(performance):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an AI career and placement preparation mentor.

    Analyze the student's performance:

    Aptitude Score: {performance['aptitude_score']}%
    Technical Interview Score: {performance['technical_score']}%
    Mock Interview Score: {performance['mock_score']}%
    Coding Practice Score: {performance['coding_score']}%
    Overall Score: {performance['overall_score']}%
    Total Attempts: {performance['total_attempts']}

    Give personalized and practical suggestions.

    Return ONLY valid JSON in this format:

    {{
        "strengths": ["Strength 1", "Strength 2"],
        "weak_areas": ["Weak area 1", "Weak area 2"],
        "recommendations": ["Recommendation 1", "Recommendation 2"],
        "action_plan": [
            "Step 1",
            "Step 2",
            "Step 3"
        ]
    }}

    Keep suggestions simple, specific and suitable
    for a college student preparing for AI/ML Engineer roles.
    Do not assume that a low score means lack of ability.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    insights = json.loads(result)

    required_fields = [
        "strengths",
        "weak_areas",
        "recommendations",
        "action_plan"
    ]

    for field in required_fields:
        if field not in insights:
            raise ValueError(f"Missing field: {field}")

    return insights


def get_performance_history(user_id):

    history = []

    aptitude = PlacementAttempt.query.filter_by(
        user_id=user_id
    ).all()

    technical = TechnicalInterviewAttempt.query.filter_by(
        user_id=user_id
    ).all()

    mock = MockInterviewAttempt.query.filter_by(
        user_id=user_id
    ).all()

    coding = CodingPracticeAttempt.query.filter_by(
        user_id=user_id
    ).all()

    for attempt in aptitude:
        history.append({
            "module": "Aptitude Practice",
            "category": attempt.category,
            "topic": attempt.topic,
            "score": attempt.score or 0,
            "total": attempt.total_questions or 0,
            "date": attempt.created_at
        })

    for attempt in technical:
        history.append({
            "module": "Technical Interview",
            "category": attempt.subject,
            "topic": attempt.subject,
            "score": attempt.score or 0,
            "total": attempt.total_questions or 0,
            "date": attempt.created_at
        })

    for attempt in mock:
        history.append({
            "module": "AI Mock Interview",
            "category": attempt.role,
            "topic": attempt.topic,
            "score": attempt.score or 0,
            "total": attempt.total_questions or 0,
            "date": attempt.created_at
        })

    for attempt in coding:
        history.append({
            "module": "AI Coding Practice",
            "category": attempt.category,
            "topic": attempt.topic,
            "score": attempt.score or 0,
            "total": attempt.total_score or 100,
            "date": attempt.created_at
        })

    history.sort(
        key=lambda item: item["date"],
        reverse=True
    )

    return history
