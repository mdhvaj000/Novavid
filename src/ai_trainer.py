import os
import re
import json
import urllib.request
import urllib.error
from datetime import datetime

MASTER_DB = "memory/master_knowledge.json"

def get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if not key and os.path.exists(".env"):
        with open(".env", "r") as f:
            for line in f:
                if line.startswith("GEMINI_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key

def extract_json(text):
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group(0))
    return json.loads(text)

def get_active_models(api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        with urllib.request.urlopen(url) as r:
            data = json.loads(r.read().decode())
        models = [
            m["name"].replace("models/", "")
            for m in data.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])
            and "tts" not in m["name"] and "embedding" not in m["name"]
        ]
        # Prefer newest Gemini models first, then Gemma
        gemini_models = [m for m in models if "gemini" in m]
        other_models = [m for m in models if "gemini" not in m]
        return gemini_models + other_models
    except Exception:
        return ["gemini-3.1-pro-preview", "gemini-3-flash-preview", "gemma-4-31b-it"]

def call_gemini_smart(prompt_text, use_search=True):
    api_key = get_api_key()
    available = get_active_models(api_key)
    last_err = ""

    for model in available:
        for search_flag in ([True, False] if (use_search and "gemini" in model) else [False]):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {"contents": [{"parts": [{"text": prompt_text}]}]}
            if search_flag:
                payload["tools"] = [{"google_search": {}}]
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
            )
            try:
                with urllib.request.urlopen(req) as resp:
                    result = json.loads(resp.read().decode("utf-8"))
                print(f"✨ Connected using active model: {model} (Web Search: {search_flag})")
                return result["candidates"][0]["content"]["parts"][0]["text"]
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                last_err = f"{model} -> HTTP {e.code}: {err_body[:150]}"
                continue
    raise RuntimeError(f"All models failed. Last error: {last_err}")

def train_novavid_on_internet():
    print("🌐 Novavid AI Trainer: Scanning all latest AI Video Tools, Features & Master Techniques...")

    training_prompt = """
    You are the Chief AI Architect & Master Film Director training 'Novavid' to become the world's best 5-10 minute AI video generator.
    Analyze and compile comprehensive knowledge on:
    1. All top AI video generation models, tools, services, and APIs (e.g., Google Veo, Sora, Runway, Kling, LTX-Video, Wan 2.1, HeyGen, ElevenLabs, FFmpeg advanced filters).
    2. Best techniques to maintain 100% character face, voice, lighting, and background continuity across multi-scene 5-10 minute videos.
    3. Advanced camera movements, color grading LUTs, pacing, sound design (audio ducking), and dynamic retention hooks.
    4. Exact FFmpeg filter chains for professional transitions, zoompan, Ken Burns, split-screen, and crisp typography.

    Return ONLY raw valid JSON (no markdown fences) with this exact schema:
    {
      "last_trained": "YYYY-MM-DD",
      "global_ai_tools_studied": ["tool 1", "tool 2"],
      "continuity_master_rules": ["rule 1", "rule 2"],
      "cinematic_prompt_formulas": ["formula 1", "formula 2"],
      "editing_and_pacing_secrets": ["secret 1", "secret 2"],
      "ffmpeg_pro_techniques": ["technique 1", "technique 2"]
    }
    """

    raw_text = call_gemini_smart(training_prompt, use_search=True)
    knowledge = extract_json(raw_text)
    knowledge["last_trained"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    os.makedirs("memory", exist_ok=True)
    with open(MASTER_DB, "w", encoding="utf-8") as f:
        json.dump(knowledge, f, indent=2, ensure_ascii=False)

    print(f"✅ Training Complete! Studied {len(knowledge.get('global_ai_tools_studied', []))} AI tools & saved master skills to {MASTER_DB}.")
    return knowledge

if __name__ == "__main__":
    train_novavid_on_internet()
