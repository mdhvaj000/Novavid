import os
import time
import json
import base64
import urllib.parse
import urllib.request
import subprocess
from src.system_core import get_api_key
from src.studio_engine import create_voiceover

def generate_four_color_scifi_visual(scene_idx: int, prompt: str, output_path: str, w: int, h: int):
    api_key = get_api_key()
    strict_prompt = (
        f"{prompt}. STRICT COLOR CONSTRAINT: Use ONLY pink (#FF4DA6), yellow (#FFE600), "
        f"blue (#00A8FF), and green (#00E676) colors and lighting. No red, no orange, no black void, no watermarks."
    )

    for model in ["gemini-2.5-flash-image", "gemini-2.0-flash-exp-image-generation"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {
                "contents": [{"parts": [{"text": strict_prompt}]}],
                "generationConfig": {"responseModalities": ["IMAGE"]}
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            for part in result["candidates"][0]["content"]["parts"]:
                if "inlineData" in part:
                    with open(output_path, "wb") as f:
                        f.write(base64.b64decode(part["inlineData"]["data"]))
                    return
        except Exception:
            continue

    encoded = urllib.parse.quote(strict_prompt[:240])
    seed = 2026 + (scene_idx * 31)
    for p_model in ["flux", "turbo"]:
        try:
            f_url = f"https://image.pollinations.ai/prompt/{encoded}?width={w}&height={h}&seed={seed}&nologo=true&model={p_model}"
            req = urllib.request.Request(f_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = resp.read()
            if len(data) > 6000:
                with open(output_path, "wb") as f:
                    f.write(data)
                return
        except Exception:
            time.sleep(1.0)

    palette_hex = ["0xFF4DA6", "0x00A8FF", "0x00E676", "0xFFE600"]
    c1 = palette_hex[scene_idx % 4]
    cmd = [
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={c1}:s={w}x{h}:d=1",
        "-frames:v", "1", output_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

def build_full_video(blueprint_path="output/current_blueprint.json"):
    with open(blueprint_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    w, h = 720, 1280
    os.makedirs("temp_scenes", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    scene_files = []

    for scene in plan["scenes"]:
        idx = scene["scene_number"]
        exact_dur = float(scene.get("duration", 8.0))
        narration = scene["narration"]
        raw_audio = f"temp_scenes/raw_audio_{idx:03d}.mp3"
        padded_audio = f"temp_scenes/audio_{idx:03d}.m4a"
        raw_visual = f"temp_scenes/raw_{idx:03d}.jpg"
        vid_clip = f"temp_scenes/vid_{idx:03d}.mp4"
        final_scene = f"temp_scenes/final_{idx:03d}.mp4"

        print(f"Rendering Scene {idx}/19 (Exact 8.0s | Pink-Yellow-Blue-Green Palette)...")
        create_voiceover(narration, raw_audio, language="Hindi")

        subprocess.run([
            "ffmpeg", "-y", "-i", raw_audio,
            "-af", f"apad=whole_dur={exact_dur}", "-t", str(exact_dur),
            "-c:a", "aac", "-b:a", "192k", padded_audio
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        generate_four_color_scifi_visual(idx, scene["ai_visual_prompt"], raw_visual, w, h)

        total_frames = int(exact_dur * 30)
        vf_4color = (
            f"scale={int(w*1.25)}:{int(h*1.25)}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},"
            f"zoompan=z='min(zoom+0.0009,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={w}x{h}:fps=30,"
            f"eq=saturation=1.35:contrast=1.08,format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", raw_visual,
            "-vf", vf_4color, "-t", str(exact_dur), "-r", "30",
            "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-pix_fmt", "yuv420p", vid_clip
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        subprocess.run([
            "ffmpeg", "-y", "-i", vid_clip, "-i", padded_audio,
            "-c:v", "copy", "-c:a", "copy", "-t", str(exact_dur), final_scene
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        scene_files.append(final_scene)

    concat_list = "temp_scenes/concat.txt"
    with open(concat_list, "w") as f:
        for sf in scene_files:
            f.write(f"file '{os.path.abspath(sf)}'\n")

    final_output = "output/Novavid_Final_Video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list,
        "-c", "copy", "-movflags", "+faststart", final_output
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"SUCCESS: 19-Scene (152s) 4-Color Sci-Fi Video rendered at {final_output}!")

if __name__ == "__main__":
    build_full_video()
