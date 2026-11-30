import os
import json
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MASTER_DB = "memory/master_knowledge.json"

def train_novavid_on_internet():
    print("🌐 Novavid AI Trainer: Scanning the internet for all latest AI Video Tools, Features & Master Techniques...")

    training_prompt = """
    You are the Chief AI Architect & Master Film Director training 'Novavid' to become the world's best 5-10 minute AI video generator.
    Search the live internet right now (2026) for:
    1. All top AI video generation models, tools, services, and APIs (e.g., Google Veo, Sora, Runway, Kling, LTX-Video, Wan 2.1, HeyGen, ElevenLabs, FFmpeg advanced filters).
    2. Best techniques to maintain 100% character face, voice, lighting, and background continuity across multi-scene 5-10 minute videos.
    3. Advanced camera movements, color grading LUTs, pacing, sound design (audio ducking), and dynamic retention hooks.
    4. Exact FFmpeg filter chains for professional transitions, zoompan, Ken Burns, split-screen, and crisp typography.

    Synthesize this global knowledge into a structured training manual so Novavid can apply it automatically when creating videos.
    Return ONLY valid JSON with this exact schema:
    {
      "last_trained": "YYYY-MM-DD",
      "global_ai_tools_studied": ["tool 1", "tool 2", "..."],
      "continuity_master_rules": ["rule 1", "rule 2", "..."],
      "cinematic_prompt_formulas": ["formula 1", "formula 2", "..."],
      "editing_and_pacing_secrets": ["secret 1", "secret 2", "..."],
      "ffmpeg_pro_techniques": ["technique 1", "technique 2", "..."]
    }
    """

    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=training_prompt,
        config=types.GenerateContentConfig(
            tools=[{"google_search": {}}],
            response_mime_type="application/json"
        )
    )

    knowledge = json.loads(response.text)
    knowledge["last_trained"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    os.makedirs("memory", exist_ok=True)
    with open(MASTER_DB, "w", encoding="utf-8") as f:
        json.dump(knowledge, f, indent=2, ensure_ascii=False)

    print(f"✅ Training Complete! Studied {len(knowledge.get('global_ai_tools_studied', []))} AI tools & saved master skills to {MASTER_DB}.")
    return knowledge

if __name__ == "__main__":
    train_novavid_on_internet()
