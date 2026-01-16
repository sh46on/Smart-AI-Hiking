import json
from django.conf import settings
from openai import OpenAI
from HikingApp.models import Trail, UserProfile
import os
from dotenv import load_dotenv
load_dotenv()

 

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))



def generate_ai_suggestions(user):

    trails = Trail.objects.filter(is_public=True)
    profile = UserProfile.objects.filter(user=user).first()

    trail_data = []
    for trail in trails:
        trail_data.append({
            "name": trail.name,
            "difficulty": trail.difficulty,
            "length_km": trail.length_km,
            "hazards": list(trail.hazards.values("severity", "is_resolved")),
            "reviews": list(trail.reviews.values("rating")),
            "wildlife": list(trail.wildlife_risks.values("species", "level")),
        })

    user_context = {
        "username": user.username,
        "preferences": {"difficulty_preference": "moderate"},
        "location": {
            "lat": profile.latitude if profile else None,
            "lng": profile.longitude if profile else None,
        }
    }

    prompt = f"""
    You are a hiking suggestion AI.
    Suggest the best 5 public trails.

    Output ONLY valid JSON list. NO text.

    Example:
    [
      {{"name": "Trail A", "reason": "Short description"}}
    ]

    USER DATA:
    {json.dumps(user_context)}

    TRAIL DATA:
    {json.dumps(trail_data)}
    """

    # ✔ New OpenAI API for chat-style responses
    response = client.responses.create(
        model="gpt-4o-mini",
        temperature=0.4,
        input=prompt
    )

    # ✔ Correct extraction of text
    content = response.output_text.strip()

    if content.startswith("```"):
        content = content.strip("`").strip()
        content = content.replace("json", "", 1).strip()

    try:
        return json.loads(content)
    except:
        print("INVALID JSON FROM AI:", content)
        return []
