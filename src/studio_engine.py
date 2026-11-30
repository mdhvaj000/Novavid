import os
import re
import json
import base64
import mimetypes
import subprocess
import urllib.request
import urllib.error

VIDEO_SIZES = {
    "16:9 (YouTube HD)": {"width": 1920, "height": 1080, "fps": 30},
    "9:16 (Reels / Shorts)": {"width": 1080, "height": 1920, "fps": 30},
    "1:1 (Square Post)": {"width": 1080, "height": 1080, "fps": 30},
    "4:5 (Instagram Portrait)": {"width": 1080, "height": 1350, "fps": 30},
    "21:9 (Cinema Wide)": {"width": 2560, "height": 1080, "fps": 24},
    "4K Ultra HD (16:9)": {"width": 3840, "height": 2160, "fps": 30},
}

MEMORY_FILE = "memory/learned_skills.json"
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

def load_learned_skills():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"learned_techniques": [], "best_prompts": []}

def load_master_training():
    if os.path.exists(MASTER_DB):
        with open(MASTER_DB, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_learned_skills(new_insights):
    data = load_learned_skills()
    data["learned_techniques"].extend(new_insights)
    data["learned_techniques"] = list(set(data["learned_techniques"]))[-50:]
    os.makedirs("memory", exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def research_and_plan_video(prompt: str, media_paths: list, size_key: str, composition_style: str, duration_min: int, language: str):
    size_cfg = VIDEO_SIZES.get(size_key, VIDEO_SIZES["16:9 (YouTube HD)"])
    past_skills = load_learned_skills()
    master_training = load_master_training()
    api_key = get_api_key()

    parts = []
    attached_names = []
    for path in media_paths:
        if os.path.exists(path) and os.path.getsize(path) < 15 * 1024 * 1024:
            mime_type, _ = mimetypes.guess_type(path)
            if mime_type:
                with open(path, "rb") as f:
                    b64_data = base64.b64encode(f.read()).decode("utf-8")
                parts.append({"inline_data": {"mime_type": mime_type, "data": b64_data}})
                attached_names.append(os.path.basename(path))

    system_prompt = f"""
    You are Novavid, trained on the world's best AI video tools, cinematic techniques, and continuity systems.
    MASTER GLOBAL AI KNOWLEDGE: {json.dumps(master_training)}
    PREVIOUSLY LEARNED SKILLS: {json.dumps(past_skills['learned_techniques'])}
    ATTACHED MEDIA FILENAMES: {json.dumps(attached_names)}

    USER PROMPT: {prompt}
    TARGET DURATION: {duration_min} minutes ({duration_min * 60} seconds total)
    VIDEO RESOLUTION: {size_cfg['width']}x{size_cfg['height']} ({size_key})
    COMPOSITION STYLE: {composition_style}
    NARRATION LANGUAGE: {language}

    TASKS:
    1. Provide deep technical, creative, and trending knowledge on the user's specific topic.
    2. Inspect all attached photos/videos. Maintain 100% character face, outfit, lighting, and environment continuity across every single scene.
    3. Build a complete scene-by-scene production timeline totaling {duration_min * 60} seconds.
    4. Write ultra-detailed, photorealistic AI visual prompts applying the cinematic prompt formulas from your training.
    5. Extract 3 new advanced filmmaking/AI prompting skills learned from this session.

    Return ONLY raw valid JSON (no markdown fences) with this exact schema:
    {{
      "title": "Video Title",
      "character_and_style_bible": "Strict description of subject appearance, lighting, and color palette to keep 100% continuity across all scenes",
      "new_learned_skills": ["skill 1", "skill 2", "skill 3"],
      "scenes": [
        {{
          "scene_number": 1,
          "duration_sec": 15,
          "narration": "Spoken voiceover text in {language}",
          "visual_type": "attached_media OR ai_generated",
          "media_filename": "exact filename from ATTACHED MEDIA FILENAMES if visual_type is attached_media, else null",
          "ai_visual_prompt": "Ultra-detailed prompt combining the scene action + character_and_style_bible",
          "composition_effect": "ken_burns_zoom | split_screen | full_screen | slow_pan | blur_background",
          "transition": "fade | wipeleft | zoomin | dissolve"
        }}
      ]
    }}
    """
    parts.append({"text": system_prompt})

    models_to_try = [
        ("gemini-2.5-flash", True),
        ("gemini-2.5-flash", False),
        ("gemini-2.5-pro", False),
    ]
    raw_text = None
    last_err = ""
    for model, search_flag in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {"contents": [{"parts": parts}]}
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
            raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
            break
        except urllib.error.HTTPError as e:
            last_err = f"{model} -> HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')[:150]}"
            continue

    if not raw_text:
        raise RuntimeError(f"Failed to generate video blueprint: {last_err}")

    plan = extract_json(raw_text)
    if "new_learned_skills" in plan:
        save_learned_skills(plan["new_learned_skills"])
    return plan

def create_voiceover(text: str, output_audio: str, language: str = "Gujarati"):
    voice_map = {
        "Gujarati": "gu-IN-DhwaniNeural",
        "Hindi": "hi-IN-MadhurNeural",
        "English": "en-US-ChristopherNeural"
    }
    voice = voice_map.get(language, "gu-IN-DhwaniNeural")
    subprocess.run(["edge-tts", "--voice", voice, "--text", text, "--write-media", output_audio], check=True)

def format_media_clip(input_path: str, output_path: str, duration: float, size_key: str, effect: str = "blur_background"):
    size_cfg = VIDEO_SIZES.get(size_key, VIDEO_SIZES["16:9 (YouTube HD)"])
    w, h, fps = size_cfg["width"], size_cfg["height"], size_cfg["fps"]
    is_image = input_path.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))

    if is_image:
        if effect == "ken_burns_zoom":
            vf = f"scale={w*2}:{h*2},zoompan=z='min(zoom+0.0015,1.5)':d={int(duration*fps)}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h},fps={fps}"
        else:
            vf = (
                f"split[orig][copy];"
                f"[copy]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:10[bg];"
                f"[orig]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={fps}"
            )
        cmd = ["ffmpeg", "-y", "-loop", "1", "-t", str(duration), "-i", input_path, "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", output_path]
    else:
        vf = (
            f"split[orig][copy];"
            f"[copy]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:10[bg];"
            f"[orig]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={fps}"
        )
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-t", str(duration), "-i", input_path, "-vf", vf, "-c:v", "libx264", "-an", "-pix_fmt", "yuv420p", output_path]

    subprocess.run(cmd, check=True)
