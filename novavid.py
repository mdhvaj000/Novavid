import os
import sys
import json
import glob
import time
import subprocess
from src.system_core import check_live_internet, load_unified_memory
from src.ai_trainer import train_novavid_on_internet
from src.studio_engine import VIDEO_SIZES, research_and_plan_video

def main():
    print("\n=== 🎬 NOVAVID - 100% INTERCONNECTED LIVE AI VIDEO SYSTEM ===")

    if not check_live_internet():
        print("❌ Error: Live internet connection is required.")
        sys.exit(1)
    print("🟢 Live Internet Connection: ACTIVE & VERIFIED")

    subprocess.run(["git", "pull", "--rebase", "origin", "main"], check=False)

    train_choice = input("\n🧠 Run Live Internet Self-Training on all AI Video Tools? (y/n) [default y]: ").strip().lower() or "y"
    if train_choice == "y":
        train_novavid_on_internet()

    mem = load_unified_memory()
    tools_count = len(mem['master'].get('global_ai_tools_studied', []))
    skills_count = len(mem['skills']['learned_techniques'])
    print(f"🔗 Unified Memory Synced: {tools_count} Global AI Tools | {skills_count} Learned Skills")

    prompt = input("\n✍️ Enter Video Topic / Detailed Prompt: ").strip()
    if not prompt:
        print("❌ Error: Prompt cannot be empty.")
        sys.exit(1)

    sizes = list(VIDEO_SIZES.keys())
    print("\n📐 Select Video Size / Aspect Ratio:")
    for i, s in enumerate(sizes, 1):
        print(f"  {i}. {s}")
    size_choice = input("Enter number (1-6) [default 1]: ").strip() or "1"
    size_key = sizes[int(size_choice) - 1] if size_choice.isdigit() and 1 <= int(size_choice) <= len(sizes) else sizes[0]

    styles = [
        "Cinematic Storytelling",
        "Technical & Educational Documentary",
        "High-Energy Montage & Reels",
        "Split-Screen & Picture-in-Picture",
        "News & Explainer Broadcast"
    ]
    print("\n🎨 Select Composition Style:")
    for i, st in enumerate(styles, 1):
        print(f"  {i}. {st}")
    style_choice = input("Enter number (1-5) [default 1]: ").strip() or "1"
    composition_style = styles[int(style_choice) - 1] if style_choice.isdigit() and 1 <= int(style_choice) <= len(styles) else styles[0]

    dur_input = input("\n⏱️ Enter Duration in Minutes (5 to 10) [default 6]: ").strip() or "6"
    duration_min = max(5, min(10, int(dur_input))) if dur_input.isdigit() else 6

    langs = ["Gujarati", "Hindi", "English"]
    print("\n🗣️ Select Voiceover Language:")
    for i, lg in enumerate(langs, 1):
        print(f"  {i}. {lg}")
    lang_choice = input("Enter number (1-3) [default 1]: ").strip() or "1"
    language = langs[int(lang_choice) - 1] if lang_choice.isdigit() and 1 <= int(lang_choice) <= len(langs) else "Gujarati"

    os.makedirs("inputs", exist_ok=True)
    media_paths = glob.glob("inputs/*")
    print(f"\n📁 Attached Media Files in 'inputs/': {len(media_paths)}")

    print("\n🌐 Step 1/3: Live Internet Research & Master Blueprint Synthesis...")
    blueprint = research_and_plan_video(
        prompt=prompt,
        media_paths=media_paths,
        size_key=size_key,
        composition_style=composition_style,
        duration_min=duration_min,
        language=language
    )
    blueprint["selected_size"] = size_key
    blueprint["selected_language"] = language

    os.makedirs("output", exist_ok=True)
    with open("output/current_blueprint.json", "w", encoding="utf-8") as f:
        json.dump(blueprint, f, indent=2, ensure_ascii=False)

    title = blueprint.get('title', 'Novavid Project')
    scene_count = len(blueprint.get('scenes', []))
    print(f"✅ Blueprint Ready: {title} ({scene_count} Scenes)")

    print("\n☁️ Step 2/3: Syncing All Modules, Memory & Blueprint to GitHub Cloud...")
    subprocess.run(["git", "add", "inputs/", "output/current_blueprint.json", "memory/", "src/", "novavid.py"], check=True)
    subprocess.run(["git", "commit", "-m", f"Live Cloud Render: {title}"], check=True)
    subprocess.run(["git", "push", "origin", "main"], check=True)

    print("\n⏳ Step 3/3: Watching Live GitHub Cloud Render & Auto-Downloading Video...")
    time.sleep(5)
    subprocess.run(["gh", "run", "watch"], check=False)

    os.makedirs("/sdcard/Download/Novavid", exist_ok=True)
    dl = subprocess.run(["gh", "run", "download", "-n", "Novavid-Final-Video", "-D", "/sdcard/Download/Novavid/"], check=False)
    if dl.returncode == 0:
        print("\n🎉 SUCCESS! Saved at: /sdcard/Download/Novavid/Novavid_Final_Video.mp4")
    else:
        print("\n👉 Run `gh run list` anytime to check or download.")

if __name__ == "__main__":
    main()
