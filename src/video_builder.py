from src.character_swapper import swap_character_preserve_voice
import os
import time
import json
import base64
import urllib.parse
import urllib.request
import subprocess
from src.system_core import get_api_key, load_unified_memory
from src.studio_engine import create_voiceover, format_media_clip

def generate_veo_or_motion_video(prompt: str, output_mp4: str, duration: float, w: int, h: int) -> bool:
    """Kling / Gemini Veo Style: Real AI Text-to-Video generation."""
    api_key = get_api_key()
    for veo_model in ["veo-2.0-generate-001", "veo-3.0-generate-preview"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{veo_model}:predictLongRunning"
            payload = {
                "instances": [{"prompt": f"Cinematic 8K fluid motion video: {prompt}"}],
                "parameters": {"aspectRatio": "16:9" if w >= h else "9:16"}
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                op = json.loads(resp.read().decode("utf-8"))
            op_name = op.get("name")
            if op_name:
                for _ in range(18):
                    time.sleep(5)
                    poll_url = f"https://generativelanguage.googleapis.com/v1beta/{op_name}"
                    poll_req = urllib.request.Request(poll_url, headers={"x-goog-api-key": api_key})
                    with urllib.request.urlopen(poll_req, timeout=20) as p_resp:
                        status = json.loads(p_resp.read().decode("utf-8"))
                    if status.get("done"):
                        vid_uri = status["response"]["generateVideoResponse"]["generatedSamples"][0]["video"]["uri"]
                        dl_req = urllib.request.Request(vid_uri, headers={"x-goog-api-key": api_key})
                        with urllib.request.urlopen(dl_req, timeout=60) as v_resp:
                            with open(output_mp4, "wb") as f:
                                f.write(v_resp.read())
                        print("  🎥 Generated True AI Video via Google Veo!")
                        return True
        except Exception:
            continue
    return False

def generate_leonardo_style_image(prompt: str, output_path: str, w: int, h: int, fallback_label: str = ""):
    """Leonardo AI Style: High-contrast cinematic keyframes with multi-engine fallback."""
    api_key = get_api_key()
    enhanced_prompt = (
        f"{prompt}, photorealistic 8k cinema still, volumetric lighting, "
        "anamorphic lens flare, ultra-detailed textures, color graded, Arri Alexa"
    )
    for model in ["gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {
                "contents": [{"parts": [{"text": enhanced_prompt}]}],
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
                    print("  🎨 Generated Leonardo-grade visual via Gemini Image")
                    return
        except Exception:
            continue

    encoded = urllib.parse.quote(enhanced_prompt[:380])
    seed = abs(hash(prompt)) % 100000
    for p_model in ["flux", "turbo"]:
        for attempt in range(2):
            try:
                f_url = f"https://image.pollinations.ai/prompt/{encoded}?width={w}&height={h}&seed={seed+attempt}&nologo=true&model={p_model}"
                req = urllib.request.Request(f_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=35) as resp:
                    data = resp.read()
                if len(data) > 5000:
                    with open(output_path, "wb") as f:
                        f.write(data)
                    print(f"  🎨 Generated cinematic visual via {p_model.upper()}")
                    return
            except Exception:
                time.sleep(2)

    safe_title = "".join(c for c in (fallback_label or prompt) if c.isalnum() or c in " .,!?-")[:55] or "NOVAVID STUDIO"
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0b1120:s={w}x{h}:d=1",
        "-vf", f"drawtext=text='{safe_title}':fontcolor=white:fontsize={max(28, w//32)}:x=(w-text_w)/2:y=(h-text_h)/2",
        "-frames:v", "1", output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def animate_heygen_talking_avatar(photo_path: str, audio_path: str, output_mp4: str, duration: float, w: int, h: int):
    """HeyGen Style: Animates user portrait with natural head/breathing motion & audio sync."""
    vf = (
        f"scale={int(w*1.12)}:{int(h*1.12)}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h}:x='(iw-{w})/2 + 12*sin(t*1.2)':y='(ih-{h})/2 + 8*cos(t*0.9)',"
        "eq=contrast=1.06:saturation=1.12,format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", photo_path, "-i", audio_path,
        "-vf", vf, "-t", str(duration), "-r", "30",
        "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-shortest", output_mp4
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("  🗣️ Rendered HeyGen-style Talking Presenter Scene!")

def apply_leonardo_motion_physics(image_path: str, output_mp4: str, duration: float, w: int, h: int, scene_idx: int):
    """Leonardo AI Motion Style: Dynamic multi-directional camera drift + filmic color grading."""
    if scene_idx % 2 == 0:
        crop_expr = f"x='(iw-{w})*(t/{duration})':y='(ih-{h})/2'"
    else:
        crop_expr = f"x='(iw-{w})*(1 - t/{duration})':y='(ih-{h})/2'"

    vf = (
        f"scale={int(w*1.18)}:{int(h*1.18)}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h}:{crop_expr},"
        "eq=contrast=1.08:brightness=0.02:saturation=1.15,format=yuv420p"
    )
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", image_path,
        "-vf", vf, "-t", str(duration), "-r", "30",
        "-c:v", "libx264", "-preset", "ultrafast", output_mp4
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def get_audio_duration(audio_path: str) -> float:
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", audio_path]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return float(res.stdout.strip())

def build_full_video(blueprint_path="output/current_blueprint.json"):
    # Priority Mode: Video Character Replacement with Original Voiceover Intact
    if swap_character_preserve_voice("inputs/source_video.mp4", "inputs/character.jpg", "output/Novavid_Final_Video.mp4"):
        return
    with open(blueprint_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    unified_mem = load_unified_memory()
    size_key = plan.get("selected_size", "16:9 (YouTube HD)")
    language = plan.get("selected_language", "Gujarati")
    style_bible = plan.get("character_and_style_bible", "")
    video_title = plan.get("title", "Novavid AI Cinema")

    ratio_clean = size_key.split(" ")[0] if " " in size_key else "16:9"
    dim_map = {
        "16:9": (1280, 720), "9:16": (720, 1280), "1:1": (1024, 1024),
        "4:5": (864, 1080), "21:9": (1344, 576), "4K": (1920, 1080)
    }
    w, h = dim_map.get(ratio_clean, (1280, 720))

    os.makedirs("temp_scenes", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    scene_files = []

    for scene in plan["scenes"]:
        idx = scene["scene_number"]
        narration = scene["narration"]
        audio_file = f"temp_scenes/audio_{idx:03d}.mp3"
        raw_visual = f"temp_scenes/raw_{idx:03d}.jpg"
        raw_veo_mp4 = f"temp_scenes/veo_{idx:03d}.mp4"
        formatted_video = f"temp_scenes/vid_{idx:03d}.mp4"
        final_scene = f"temp_scenes/final_{idx:03d}.mp4"

        print(f"🎬 Producing Scene {idx}/{len(plan['scenes'])} [Veo + Kling + HeyGen + Leonardo Engine]...")
        create_voiceover(narration, audio_file, language=language)
        exact_duration = get_audio_duration(audio_file) + 0.4

        user_media = scene.get("media_filename")
        user_media_path = os.path.join("inputs", user_media) if user_media else ""

        char_ref = os.path.join("inputs", "character.jpg")
        if (scene["visual_type"] == "attached_media" and os.path.exists(user_media_path)) or os.path.exists(char_ref):
            active_photo = user_media_path if os.path.exists(user_media_path) else char_ref
            bg_prompt = f"{scene.get('ai_visual_prompt', 'Vibrant Indian village and colorful comedy set')}, empty background scene without people, 8k cinema"
            generate_leonardo_style_image(bg_prompt, raw_visual, w, h)
            vf_chroma = (
                f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}[bg];"
                f"[1:v]scale=-1:{int(h*0.88)},colorkey=0x00FF00:0.28:0.12[fg];"
                f"[bg][fg]overlay=(W-w)/2:H-h:format=auto,eq=contrast=1.06:saturation=1.12"
            )
            cmd_ck = [
                "ffmpeg", "-y", "-loop", "1", "-i", raw_visual, "-loop", "1", "-i", active_photo,
                "-filter_complex", vf_chroma, "-t", str(exact_duration), "-r", "30",
                "-c:v", "libx264", "-preset", "ultrafast", formatted_video
            ]
            subprocess.run(cmd_ck, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        else:
            full_prompt = f"{scene.get('ai_visual_prompt', '')}. Style bible: {style_bible}"
            if generate_veo_or_motion_video(full_prompt, raw_veo_mp4, exact_duration, w, h):
                format_media_clip(raw_veo_mp4, formatted_video, exact_duration, size_key)
            else:
                generate_leonardo_style_image(full_prompt, raw_visual, w, h, fallback_label=f"Scene {idx} - {video_title}")
                apply_leonardo_motion_physics(raw_visual, formatted_video, exact_duration, w, h, idx)

        cmd_merge = [
            "ffmpeg", "-y", "-i", formatted_video, "-i", audio_file,
            "-c:v", "copy", "-c:a", "aac", "-shortest", final_scene
        ]
        subprocess.run(cmd_merge, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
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
    subprocess.run(cmd_concat, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"✅ SUCCESS: Cinema-grade AI video rendered at {final_output}!")

if __name__ == "__main__":
    build_full_video()
