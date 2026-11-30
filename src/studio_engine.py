import os
import json
import base64
import mimetypes
import subprocess
from src.system_core import call_live_gemini, load_unified_memory, save_unified_memory

VIDEO_SIZES = {
    "16:9 (YouTube HD)": {"width": 1920, "height": 1080, "fps": 30},
    "9:16 (Reels / Shorts)": {"width": 1080, "height": 1920, "fps": 30},
    "1:1 (Square Post)": {"width": 1080, "height": 1080, "fps": 30},
    "4:5 (Instagram Portrait)": {"width": 1080, "height": 1350, "fps": 30},
    "21:9 (Cinema Wide)": {"width": 2560, "height": 1080, "fps": 24},
    "4K Ultra HD (16:9)": {"width": 3840, "height": 2160, "fps": 30},
}

def research_and_plan_video(prompt: str, media_paths: list, size_key: str, composition_style: str, duration_min: int, language: str):
    size_cfg = VIDEO_SIZES.get(size_key, VIDEO_SIZES["16:9 (YouTube HD)"])
    unified_mem = load_unified_memory()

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
    You are Novavid, a fully interconnected autonomous AI video engine with live internet access.
    UNIFIED AI KNOWLEDGE & LEARNED SKILLS: {json.dumps(unified_mem)}
    ATTACHED MEDIA FILENAMES: {json.dumps(attached_names)}

    USER PROMPT: {prompt}
    TARGET DURATION: {duration_min} minutes ({duration_min * 60} seconds total)
    VIDEO RESOLUTION: {size_cfg['width']}x{size_cfg['height']} ({size_key})
    COMPOSITION STYLE: {composition_style}
    NARRATION LANGUAGE: {language}

    TASKS:
    1. Search the live internet for real-time facts, trends, and visual details about the user's topic.
    2. Analyze all attached photos/videos and enforce 100% character face, clothing, lighting, and background continuity across all scenes.
    3. Build a complete scene-by-scene timeline totaling {duration_min * 60} seconds.
    4. Write ultra-detailed AI visual prompts incorporating the character_and_style_bible and learned cinematic formulas.
    5. Extract 3 new advanced filmmaking/AI prompting skills learned from this session.

    Return ONLY valid JSON with this exact schema:
    {{
      "title": "Video Title",
      "character_and_style_bible": "Strict description of subject appearance, lighting, and color palette for 100% continuity",
      "new_learned_skills": ["skill 1", "skill 2", "skill 3"],
      "scenes": [
        {{
          "scene_number": 1,
          "duration_sec": 15,
          "narration": "Spoken voiceover text in {language}",
          "visual_type": "attached_media OR ai_generated",
          "media_filename": "exact filename from ATTACHED MEDIA FILENAMES if visual_type is attached_media, else null",
          "ai_visual_prompt": "Ultra-detailed prompt combining scene action + character_and_style_bible",
          "composition_effect": "ken_burns_zoom | split_screen | full_screen | slow_pan | blur_background",
          "transition": "fade | wipeleft | zoomin | dissolve"
        }}
      ]
    }}
    """
    parts.append({"text": system_prompt})

    plan, model, searched = call_live_gemini(parts, use_search=True, expect_json=True)
    print(f"✨ Master Blueprint synthesized by {model} (Live Web Search: {searched})")
    if "new_learned_skills" in plan:
        save_unified_memory(new_skills=plan["new_learned_skills"])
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
        cmd = ["ffmpeg", "-y", "-loop", "1", "-t", str(duration), "-i", input_path, "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", output_path]
    else:
        vf = (
            f"split[orig][copy];"
            f"[copy]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:10[bg];"
            f"[orig]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={fps}"
        )
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-t", str(duration), "-i", input_path, "-vf", vf, "-c:v", "libx264", "-an", "-pix_fmt", "yuv420p", output_path]

    subprocess.run(cmd, check=True)
