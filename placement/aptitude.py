
import os
import json
from google import genai


def generate_aptitude_questions(category, difficulty, count):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    Generate {count} multiple-choice aptitude questions.

    Category: {category}
    Difficulty: {difficulty}

    Return ONLY valid JSON in this format:
    {{
        "questions": [
            {{
                "question": "Question text",
                "options": {{
                    "A": "Option 1",
                    "B": "Option 2",
                    "C": "Option 3",
                    "D": "Option 4"
                }},
                "correct_answer": "A",
                "explanation": "Explanation of the answer"
            }}
        ]
    }}

    Make sure each question has exactly four options.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    data = json.loads(result)

    if len(data.get("questions", [])) != count:
        raise ValueError("AI generated an unexpected number of questions.")

    return data["questions"]
