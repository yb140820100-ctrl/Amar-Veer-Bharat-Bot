import asyncio
import json
import os
import subprocess
from datetime import date
from pathlib import Path

import edge_tts

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

VOICE = "hi-IN-MadhurNeural"


def get_hero():
    with open("heroes.json", encoding="utf-8") as f:
        heroes = json.load(f)

    start = date.fromisoformat(
        os.environ.get("START_DATE", "2026-12-27")
    )

    day = (date.today() - start).days

    if day < 0 or day >= len(heroes):
        raise ValueError("इस दिन की कहानी उपलब्ध नहीं है")

    return heroes[day]


async def make_voice(script):
    audio = OUTPUT / "voice.mp3"

    await edge_tts.Communicate(
        script,
        VOICE,
        rate="-5%"
    ).save(str(audio))

    return audio


def make_video(hero, audio):
    video = OUTPUT / "short.mp4"

    # स्क्रीन पर दिखने वाला टेक्स्ट
    title = OUTPUT / "title.txt"
    title.write_text(
        "अमर वीर भारत\n\n"
        + hero["name"]
        + "\n\nवीरों की गाथा\nभारत का गौरव",
        encoding="utf-8"
    )

    font = (
        "/usr/share/fonts/truetype/noto/"
        "NotoSansDevanagari-Regular.ttf"
    )

    text_filter = (
        f"drawtext=fontfile={font}:"
        f"textfile={title}:"
        "fontcolor=white:"
        "fontsize=48:"
        "line_spacing=20:"
        "x=(w-text_w)/2:"
        "y=(h-text_h)/2:"
        "box=1:"
        "boxcolor=black@0.5:"
        "boxborderw=20"
    )

    command = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "color=c=0x163b35:s=720x1280:r=25",
        "-i", str(audio),
        "-vf", text_filter,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        str(video)
    ]

    subprocess.run(command, check=True)

    print("Video ready:", video)


async def main():
    hero = get_hero()

    print("आज के वीर:", hero["name"])

    audio = await make_voice(hero["script"])

    make_video(hero, audio)


if __name__ == "__main__":
    asyncio.run(main())
