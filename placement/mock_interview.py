
import os
import json
from google import genai


MOCK_INTERVIEW_CATEGORIES = {
    "AI/ML Engineer": [
        "Python Programming",
        "Machine Learning",
        "Deep Learning",
        "Generative AI and LLMs",
        "SQL and Data Handling",
        "AI/ML Project Discussion"
    ],

    "Software Engineer": [
        "Python Programming",
        "Data Structures and Algorithms",
        "Object-Oriented Programming",
        "SQL and DBMS",
        "Problem Solving"
    ],

    "HR Interview": [
        "Self Introduction",
        "Strengths and Weaknesses",
        "Career Goals",
        "Teamwork and Communication",
        "Situational Questions"
    ]
}

def generate_mock_questions(role, topic, difficulty, count=5):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an experienced technical and HR interviewer.

    Interview Role: {role}
    Topic: {topic}
    Difficulty: {difficulty}
    Number of Questions: {count}

    Generate realistic interview questions suitable for a student.

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "question": "What is Machine Learning?",
                "expected_points": [
                    "Definition",
                    "Types",
                    "Example"
                ],
                "sample_answer": "Machine Learning is..."
            }}
        ]
    }}

    Generate exactly {count} questions.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    data = json.loads(result)

    questions = data.get("questions", [])

    if len(questions) != count:
        raise ValueError("AI generated an incorrect number of questions.")

    return questions

def evaluate_mock_answers(role, topic, questions, answers):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    interview_data = []

    for question, answer in zip(questions, answers):
        interview_data.append({
            "question": question["question"],
            "expected_points": question["expected_points"],
            "sample_answer": question["sample_answer"],
            "student_answer": answer
        })

    prompt = f"""
    You are an experienced interviewer.

    Interview Role: {role}
    Topic: {topic}

    Evaluate the student's answers based on:
    1. Technical accuracy
    2. Conceptual understanding
    3. Clarity of explanation
    4. Communication quality

    Interview Data:
    {json.dumps(interview_data, indent=2)}

    Give each answer a score out of 10.

    Return ONLY valid JSON in this format:

    {{
        "evaluations": [
            {{
                "score": 8,
                "feedback": "Good explanation.",
                "correct_answer": "Expected explanation.",
                "suggestion": "Include a practical example."
            }}
        ],
        "total_score": 40,
        "maximum_score": 50,
        "overall_feedback": "Good performance.",
        "strengths": ["Good technical knowledge"],
        "areas_to_improve": ["Improve examples"]
    }}

    Make sure scores are between 0 and 10.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    data = json.loads(result)

    evaluations = data.get("evaluations", [])

    if len(evaluations) != len(questions):
        raise ValueError("Incorrect number of evaluations.")

    for item in evaluations:
        score = item.get("score")

        if not isinstance(score, (int, float)) or not 0 <= score <= 10:
            raise ValueError("Invalid evaluation score.")

    return data
