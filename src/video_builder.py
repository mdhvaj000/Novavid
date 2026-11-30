import os
import json
import base64
import urllib.parse
import urllib.request
import subprocess
from src.system_core import get_api_key, load_unified_memory
from src.studio_engine import create_voiceover, format_media_clip

def generate_ai_image(prompt: str, output_path: str, aspect_ratio: str = "16:9"):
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

    # 1. Try Gemini Native Image Generation first
    gemini_img_models = ["gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"]
    for model in gemini_img_models:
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
            with urllib.request.urlopen(req, timeout=45) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            for part in result["candidates"][0]["content"]["parts"]:
                if "inlineData" in part:
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(part["inlineData"]["data"]))
                    return
        except Exception:
            continue

    # 2. Live Fallback: Free Real-Time AI Image Generation (Zero 403 Guarantee)
    encoded_prompt = urllib.parse.quote(prompt[:450])
    seed = abs(hash(prompt)) % 100000
    fallback_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={w}&height={h}&seed={seed}&nologo=true&model=flux"
    req = urllib.request.Request(fallback_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        with open(output_path, "wb") as f:
            f.write(resp.read())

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
            generate_ai_image(full_prompt, raw_visual, aspect_ratio=size_key)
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
    print(f"✅ SUCCESS: Interconnected video rendered at {final_output} using {len(unified_mem['skills']['learned_techniques'])} learned techniques.")

if __name__ == "__main__":
    build_full_video()
