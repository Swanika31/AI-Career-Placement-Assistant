
import os
from google import genai


def generate_career_recommendation(
    education,
    skills,
    interests,
    target_role
):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an expert AI career advisor.

    Analyze the student's information.

    Education: {education}
    Current Skills: {skills}
    Interests: {interests}
    Target Career Role: {target_role}

    Prepare a personalized career recommendation.

    Include these sections:

    1. Student Profile Summary
    2. Three Suitable Career Roles
    3. Best Recommended Career Path
    4. Skills the Student Already Has
    5. Missing Technical Skills
    6. Recommended Programming Languages
    7. Recommended Tools and Technologies
    8. Suggested Projects
    9. Six-Month Learning Roadmap
    10. Final Career Advice

    Give beginner-friendly and practical suggestions.
    Do not assume the student has skills that were not provided.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    if not response.text:
        raise ValueError("AI returned an empty response.")

    return response.text
