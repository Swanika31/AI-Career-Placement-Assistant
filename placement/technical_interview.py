
import os
import json
from google import genai


CATEGORIES = {
    "Foundations & Software": [
        "Python",
        "SQL",
        "Pandas",
        "NumPy",
        "Git and GitHub",
        "Linux and Bash",
        "REST APIs and FastAPI",
        "Networking and HTTP"
    ],

    "Math & Machine Learning": [
        "Linear Algebra",
        "Calculus",
        "Probability and Statistics",
        "Classical Machine Learning",
        "Feature Engineering",
        "Model Evaluation"
    ],

    "Deep Learning & Generative AI": [
        "Neural Networks",
        "PyTorch",
        "CNN and RNN",
        "Transformers and Attention",
        "LLMs and Prompt Engineering",
        "RAG and Vector Databases",
        "AI Agents and Tool Calling"
    ],

    "Evaluation, Deployment & Soft Skills": [
        "Model Testing and Evaluation",
        "LLM Evaluation",
        "MLOps",
        "Docker and Deployment",
        "Problem Solving",
        "Technical Communication"
    ]
}


def generate_technical_questions(category, topic, difficulty, count=5):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Generate {count} technical interview questions.

    Category: {category}
    Topic: {topic}
    Difficulty: {difficulty}

    Return ONLY valid JSON in this format:

    {{
        "questions": [
            {{
                "question": "Interview question",
                "expected_points": [
                    "Important point 1",
                    "Important point 2"
                ],
                "sample_answer": "A clear sample answer"
            }}
        ]
    }}

    Generate relevant questions with accurate answers.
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
        raise ValueError("AI generated an unexpected number of questions.")

    return questions

def evaluate_technical_answers(questions, answers, topic, difficulty):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    evaluation_data = []

    for question, answer in zip(questions, answers):

        evaluation_data.append({
            "question": question["question"],
            "expected_points": question["expected_points"],
            "sample_answer": question["sample_answer"],
            "student_answer": answer
        })

    prompt = f"""
    You are an experienced technical interviewer.

    Topic: {topic}
    Difficulty: {difficulty}

    Evaluate the student's answers based on technical accuracy,
    clarity and understanding.

    Questions and answers:
    {json.dumps(evaluation_data, indent=2)}

    Give each answer a score out of 10.

    Return ONLY valid JSON in this format:

    {{
        "evaluations": [
            {{
                "score": 8,
                "feedback": "Good explanation.",
                "correct_answer": "Expected correct explanation.",
                "suggestion": "Improve your explanation with an example."
            }}
        ],
        "total_score": 40,
        "maximum_score": 50,
        "overall_feedback": "Good performance."
    }}

    Make sure the scores are between 0 and 10.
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
        raise ValueError("AI returned an incorrect number of evaluations.")

    for evaluation in evaluations:
        score = evaluation.get("score")

        if not isinstance(score, (int, float)) or not 0 <= score <= 10:
            raise ValueError("AI returned an invalid score.")

    return data
