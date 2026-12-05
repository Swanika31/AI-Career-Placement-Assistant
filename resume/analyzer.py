
import os
from google import genai


def analyze_resume(resume_text, target_role):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
        )

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an expert resume reviewer.

    Analyze the following resume for the target role: {target_role}

    Resume:
    {resume_text[:20000]}

    Give the analysis under these headings:

    1. Resume Summary
    2. Technical Skills Identified
    3. Strengths
    4. Weaknesses
    5. Missing Skills for the Target Role
    6. Project and Experience Feedback
    7. Suggestions for Improvement
    8. Overall Resume Rating out of 10

    Give clear, practical suggestions.
    Do not invent qualifications or experience.
    """

    response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
   )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    return response.text
