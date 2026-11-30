import os
import sys
import json
import glob
import subprocess
from src.ai_trainer import train_novavid_on_internet
from src.studio_engine import VIDEO_SIZES, research_and_plan_video, load_learned_skills

def main():
    print("\n=== 🎬 NOVAVID CLI - WORLD-CLASS AUTONOMOUS AI VIDEO ENGINE ===")
    
    train_choice = input("\n🧠 Run Live Internet Self-Training on all AI Video Tools first? (y/n) [default y]: ").strip().lower() or "y"
    if train_choice == "y":
        train_novavid_on_internet()

    skills = load_learned_skills()
    print(f"📚 Active Learned Techniques in Memory: {len(skills['learned_techniques'])}")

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
    print(f"\n📁 Found {len(media_paths)} attached media files in 'inputs/' folder.")

    print("\n🌐 Step 1/2: AI is researching the topic & designing your 5-10 min master blueprint...")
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

    print(f"✅ Master Blueprint Created: {blueprint.get('title', 'Novavid Video')}")

    print("\n☁️ Step 2/2: Pushing trained memory & blueprint to GitHub Cloud...")
    subprocess.run(["git", "add", "inputs/", "output/current_blueprint.json", "memory/"], check=True)
    subprocess.run(["git", "commit", "-m", f"Render: {blueprint.get('title', 'Novavid Video')}"], check=True)
    subprocess.run(["git", "push", "origin", "main"], check=True)
    print("\n🚀 DONE! Your 5-10 minute video is now rendering on GitHub Actions.")
    print("👉 Check progress: gh run list")
    print("👉 Download video when ready: gh run download -n Novavid-Final-Video -D /sdcard/Download/")

if __name__ == "__main__":
    main()
