
import os
import json
from google import genai


def generate_career_roadmap(career_goal, current_skills, skill_level):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing.")

    client = genai.Client(api_key=api_key)

    prompt = f"""
    You are an expert AI career mentor.

    Create a personalized career roadmap for a student.

    Career Goal: {career_goal}
    Current Skills: {current_skills}
    Current Skill Level: {skill_level}

    Generate a practical roadmap with these sections:

    1. Skill gap analysis
    2. Skills to learn
    3. Learning phases
    4. Projects to build
    5. Recommended courses and certifications
    6. Weekly learning milestones

    Return ONLY valid JSON in this format:

    {{
        "skill_gaps": [
            "Skill gap 1",
            "Skill gap 2"
        ],
        "target_skills": [
            "Python",
            "Machine Learning"
        ],
        "learning_phases": [
            {{
                "phase": "Phase 1",
                "duration": "4 weeks",
                "topics": ["Python Basics", "NumPy"],
                "description": "Build programming foundations."
            }}
        ],
        "projects": [
            {{
                "name": "Project Name",
                "description": "Project description",
                "skills": ["Python", "Machine Learning"]
            }}
        ],
        "courses": [
            {{
                "name": "Course Name",
                "platform": "Platform Name",
                "purpose": "What the course teaches"
            }}
        ],
        "weekly_milestones": [
            {{
                "week": 1,
                "goal": "Learn Python fundamentals",
                "tasks": ["Study variables", "Practice loops"]
            }}
        ]
    }}

    Make the roadmap beginner-friendly, realistic and specific
    to the selected career goal.

    Do not invent official certifications or guarantee job placement.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    result = response.text.strip()
    result = result.replace("```json", "").replace("```", "").strip()

    roadmap = json.loads(result)

    required_fields = [
        "skill_gaps",
        "target_skills",
        "learning_phases",
        "projects",
        "courses",
        "weekly_milestones"
    ]

    for field in required_fields:
        if field not in roadmap:
            raise ValueError(f"Missing roadmap field: {field}")

    return roadmap
