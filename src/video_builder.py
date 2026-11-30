import os
import time
import json
import base64
import urllib.parse
import urllib.request
import subprocess
from src.system_core import get_api_key, load_unified_memory
from src.studio_engine import create_voiceover, format_media_clip

def create_fallback_cinematic_frame(text: str, output_path: str, w: int, h: int):
    # Guaranteed 100% offline-safe cinematic visual frame via FFmpeg
    safe_title = "".join(c for c in text if c.isalnum() or c in " .,!?-")[:60] or "NOVAVID AI PRODUCTION"
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"color=c=0x0f172a:s={w}x{h}:d=1",
        "-vf", f"drawtext=text='{safe_title}':fontcolor=white:fontsize={max(28, w//32)}:x=(w-text_w)/2:y=(h-text_h)/2",
        "-frames:v", "1", output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def generate_ai_image(prompt: str, output_path: str, aspect_ratio: str = "16:9", fallback_label: str = ""):
    api_key = get_api_key()
    ratio_clean = aspect_ratio.split(" ")[0] if " " in aspect_ratio else "16:9"
    dim_map = {
        "16:9": (1280, 720),
        "9:16": (720, 1280),
        "1:1": (1024, 1024),
        "4:5": (864, 1080),
        "21:9": (1344, 576),
        "4K": (1920, 1080)
    }
    w, h = dim_map.get(ratio_clean, (1280, 720))

    # Layer 1: Try Gemini Native Image Generation
    for model in ["gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {
                "contents": [{"parts": [{"text": f"Generate a photorealistic 8K cinematic image: {prompt}"}]}],
                "generationConfig": {"responseModalities": ["IMAGE"]}
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            for part in result["candidates"][0]["content"]["parts"]:
                if "inlineData" in part:
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(part["inlineData"]["data"]))
                    print("  ✨ Generated via Gemini Native Image")
                    return
        except Exception:
            continue

    # Layer 2: Pollinations Flux & Turbo with Smart Retry (handles 503/502 automatically)
    encoded_prompt = urllib.parse.quote(prompt[:350])
    seed = abs(hash(prompt)) % 100000
    for p_model in ["flux", "turbo"]:
        for attempt in range(2):
            try:
                fallback_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={w}&height={h}&seed={seed + attempt}&nologo=true&model={p_model}"
                req = urllib.request.Request(fallback_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=35) as resp:
                    img_bytes = resp.read()
                if len(img_bytes) > 5000:
                    with open(output_path, "wb") as f:
                        f.write(img_bytes)
                    print(f"  ✨ Generated via Pollinations ({p_model})")
                    return
            except Exception:
                time.sleep(2)
                continue

    # Layer 3: Unstoppable Cinematic Card Fallback (Never crashes on external 503 errors)
    print("  ⚡ External image servers busy (503) -> Using Cinematic Title Card fallback")
    create_fallback_cinematic_frame(fallback_label or prompt[:50], output_path, w, h)

def get_audio_duration(audio_path: str) -> float:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_path
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return float(res.stdout.strip())

def build_full_video(blueprint_path="output/current_blueprint.json"):
    with open(blueprint_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    unified_mem = load_unified_memory()
    size_key = plan.get("selected_size", "16:9 (YouTube HD)")
    language = plan.get("selected_language", "Gujarati")
    style_bible = plan.get("character_and_style_bible", "")
    video_title = plan.get("title", "Novavid Production")

    os.makedirs("temp_scenes", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    scene_files = []

    for scene in plan["scenes"]:
        idx = scene["scene_number"]
        narration = scene["narration"]
        effect = scene.get("composition_effect", "ken_burns_zoom")

        audio_file = f"temp_scenes/audio_{idx:03d}.mp3"
        raw_visual = f"temp_scenes/raw_{idx:03d}.jpg"
        formatted_video = f"temp_scenes/vid_{idx:03d}.mp4"
        final_scene = f"temp_scenes/final_{idx:03d}.mp4"

        print(f"🎬 Rendering Scene {idx}/{len(plan['scenes'])}...")
        create_voiceover(narration, audio_file, language=language)
        exact_duration = get_audio_duration(audio_file) + 0.5

        user_media = scene.get("media_filename")
        user_media_path = os.path.join("inputs", user_media) if user_media else ""

        if scene["visual_type"] == "attached_media" and os.path.exists(user_media_path):
            source_media = user_media_path
        else:
            full_prompt = f"{scene.get('ai_visual_prompt', '')}. Style continuity: {style_bible}"
            generate_ai_image(full_prompt, raw_visual, aspect_ratio=size_key, fallback_label=f"Scene {idx} - {video_title}")
            source_media = raw_visual

        format_media_clip(source_media, formatted_video, exact_duration, size_key, effect=effect)

        cmd_merge = [
            "ffmpeg", "-y", "-i", formatted_video, "-i", audio_file,
            "-c:v", "copy", "-c:a", "aac", "-shortest", final_scene
        ]
        subprocess.run(cmd_merge, check=True)
        scene_files.append(final_scene)

    concat_list = "temp_scenes/concat.txt"
    with open(concat_list, "w") as f:
        for sf in scene_files:
            f.write(f"file '{os.path.abspath(sf)}'\n")

    final_output = "output/Novavid_Final_Video.mp4"
    cmd_concat = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-c", "copy", final_output
    ]
    subprocess.run(cmd_concat, check=True)
    print(f"✅ SUCCESS: Video rendered at {final_output} ({len(scene_files)} scenes).")

if __name__ == "__main__":
    build_full_video()
