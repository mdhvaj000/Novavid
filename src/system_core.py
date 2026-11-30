import os
import re
import json
import urllib.request
import urllib.error
from datetime import datetime

MASTER_DB = "memory/master_knowledge.json"
MEMORY_FILE = "memory/learned_skills.json"

def get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if not key and os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("GEMINI_API_KEY="):
                    key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key

def check_live_internet():
    try:
        urllib.request.urlopen("https://www.google.com", timeout=5)
        return True
    except urllib.error.HTTPError:
        return True
    except Exception:
        return False

def extract_json(text):
    match = re.search(r'\{.*\}', text, re.DOTALL)
    raw = match.group(0) if match else text
    cleaned = re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', raw)
    return json.loads(cleaned, strict=False)

def get_active_models(api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            data = json.loads(r.read().decode())
        models = [
            m["name"].replace("models/", "")
            for m in data.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])
            and "tts" not in m["name"] and "embedding" not in m["name"]
        ]
        gemini_models = [m for m in models if "gemini" in m]
        other_models = [m for m in models if "gemini" not in m]
        return gemini_models + other_models
    except Exception:
        return ["gemini-flash-latest", "gemini-flash-lite-latest", "gemma-4-31b-it"]

def call_live_gemini(parts, use_search=True, expect_json=True):
    if not check_live_internet():
        raise ConnectionError("❌ No live internet connection detected. Novavid requires real-time internet access.")
    api_key = get_api_key()
    available = get_active_models(api_key)
    last_err = ""

    for model in available:
        for search_flag in ([True, False] if (use_search and "gemini" in model) else [False]):
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {"contents": [{"parts": parts}]}
            if search_flag:
                payload["tools"] = [{"google_search": {}}]
            elif expect_json:
                payload["generationConfig"] = {"responseMimeType": "application/json"}

            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
            )
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    result = json.loads(resp.read().decode("utf-8"))
                raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
                if expect_json:
                    parsed = extract_json(raw_text)
                    return parsed, model, search_flag
                return raw_text, model, search_flag
            except Exception as e:
                last_err = f"{model} (search={search_flag}) -> {str(e)[:150]}"
                continue
    raise RuntimeError(f"All live AI endpoints failed: {last_err}")

def load_unified_memory():
    os.makedirs("memory", exist_ok=True)
    master = {}
    skills = {"learned_techniques": [], "best_prompts": []}
    if os.path.exists(MASTER_DB):
        with open(MASTER_DB, "r", encoding="utf-8") as f:
            master = json.load(f)
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            skills = json.load(f)
    return {"master": master, "skills": skills}

def save_unified_memory(master_update=None, new_skills=None):
    mem = load_unified_memory()
    if master_update:
        master_update["last_trained"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(MASTER_DB, "w", encoding="utf-8") as f:
            json.dump(master_update, f, indent=2, ensure_ascii=False)
    if new_skills:
        data = mem["skills"]
        data["learned_techniques"].extend(new_skills)
        data["learned_techniques"] = list(set(data["learned_techniques"]))[-60:]
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
