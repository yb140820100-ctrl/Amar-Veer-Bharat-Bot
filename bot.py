import asyncio
import json
import os
import random
import subprocess
from datetime import date
from pathlib import Path

import edge_tts

# 🇮🇳 AMAR VEER BHARAT BOT

CHANNEL_NAME = "Amar Veer Bharat"
VIDEO_LENGTH = 60
VOICE = "hi-IN-MadhurNeural"

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)


def choose_hero():
    with open("heroes.json", "r", encoding="utf-8") as file:
        heroes = json.load(file)

    if len(heroes) < 60:
        raise ValueError(
            "60 दिनों के लिए 60 कहानियाँ चाहिए।"
        )

    start_date = date.fromisoformat(
        os.environ["START_DATE"]
    )

    day = (date.today() - start_date).days

    if day < 0 or day >= 60:
        raise ValueError(
            "60 दिनों की अवधि अभी शुरू नहीं हुई या पूरी हो गई।"
        )

    return heroes[day]


async def create_voice(script):
    audio = OUTPUT / "voice.mp3"

    communicate = edge_tts.Communicate(
        script,
        VOICE,
        rate="-5%"
    )

    await communicate.save(str(audio))

    return audio


def create_video(audio):
    video = OUTPUT / "short.mp4"

    command = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", "color=c=0x14263d:s=720x1280:r=25",
        "-i", str(audio),
        "-t", str(VIDEO_LENGTH),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        str(video)
    ]

    subprocess.run(command, check=True)

    return video


async def main():
    hero = choose_hero()

    print("🇮🇳 AMAR VEER BHARAT")
    print("आज के वीर:", hero["name"])

    audio = await create_voice(hero["script"])

    video = create_video(audio)

    print("✅ Video तैयार:", video)


if __name__ == "__main__":
    asyncio.run(main())
