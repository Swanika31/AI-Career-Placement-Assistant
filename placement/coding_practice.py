
import os
import json
from google import genai


CODING_CATEGORIES = {
    "Python Programming": [
        "Basic Python",
        "Strings",
        "Lists and Arrays",
        "Dictionaries and Sets",
        "Functions and Recursion",
        "Object-Oriented Programming"
    ],

    "Data Structures and Algorithms": [
        "Searching and Sorting",
        "Linked Lists",
        "Stacks and Queues",
        "Trees and Graphs",
        "Hashing",
        "Dynamic Programming"
    ],

    "AI/ML Problem Solving": [
        "NumPy Problems",
        "Pandas Problems",
        "Data Preprocessing",
        "Statistics and Probability",
        "Machine Learning Basics"
    ]
}

def generate_coding_question(category, topic, difficulty):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an experienced coding interviewer.

    Category: {category}
    Topic: {topic}
    Difficulty: {difficulty}
    Programming Language: Python 3

    Generate ONE original coding interview problem.

    Return ONLY valid JSON in this format:

    {{
        "title": "Two Sum",
        "description": "Given an array of integers...",
        "input_format": "An integer array and a target value.",
        "output_format": "Return the indices of two numbers.",
        "constraints": [
            "2 <= array length <= 1000"
        ],
        "sample_input": "[2, 7, 11, 15], 9",
        "sample_output": "[0, 1]",
        "explanation": "2 + 7 = 9",
        "hints": [
            "Think about using a dictionary."
        ],
        "test_cases": [
            {{
                "input": "[2, 7, 11, 15], 9",
                "expected_output": "[0, 1]"
            }}
        ],
        "starter_code": "def solution(nums, target):\\n    pass"
    }}

    Make the problem suitable for the selected difficulty.
    Include at least 3 test cases.
    Do not include the complete solution.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    data = json.loads(result)

    required_fields = [
        "title",
        "description",
        "input_format",
        "output_format",
        "constraints",
        "sample_input",
        "sample_output",
        "explanation",
        "hints",
        "test_cases",
        "starter_code"
    ]

    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing field: {field}")

    if len(data["test_cases"]) < 3:
        raise ValueError("At least 3 test cases are required.")

    return data

def evaluate_coding_solution(category, topic, difficulty, question, submitted_code):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an experienced Python coding interviewer.

    Evaluate the student's submitted solution.

    Category: {category}
    Topic: {topic}
    Difficulty: {difficulty}

    Problem:
    {question["description"]}

    Expected Output:
    {question["sample_output"]}

    Student Code:
    {submitted_code}

    Evaluate the code based on:
    1. Correctness and logic
    2. Problem-solving approach
    3. Code readability
    4. Time and space complexity

    Return ONLY valid JSON in this format:
    {{
        "score": 75,
        "correctness": "Good",
        "approach": "Explanation of the approach",
        "time_complexity": "O(n)",
        "space_complexity": "O(n)",
        "feedback": "Detailed feedback",
        "improvements": ["Improvement 1", "Improvement 2"]
    }}

    Give a score between 0 and 100.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    evaluation = json.loads(result)

    required_fields = [
        "score",
        "correctness",
        "approach",
        "time_complexity",
        "space_complexity",
        "feedback",
        "improvements"
    ]

    for field in required_fields:
        if field not in evaluation:
            raise ValueError(f"Missing evaluation field: {field}")

    evaluation["score"] = max(0, min(100, int(evaluation["score"])))

    return evaluation
