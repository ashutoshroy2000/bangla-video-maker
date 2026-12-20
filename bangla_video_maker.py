#!/usr/bin/env python3
"""Bangla Video Maker — limit-free stock story videos.

Turns a short Bangla story (text lines) + your own verified-free stock
clips into a vertical 1080x1920 video with:
  - Bangla narration (bring your own voice file, or any TTS command)
  - a big Bangla hook text overlay for the first 3 seconds
  - a subscribe text overlay for the last 3 seconds
  - an original synthesized music bed, ducked under the voice

No AI video generation is used, so there is no generation limit or cost.

Usage:
    python3 bangla_video_maker.py config.json
    python3 bangla_video_maker.py --help

Config (JSON):
    {
      "hook": "ডানা ঝাপটায় সেকেন্ডে ৮০ বার!",
      "lines": ["প্রথম লাইন...", "দ্বিতীয় লাইন..."],
      "clips": ["clips/a.mp4", "clips/b.mp4"],
      "voice_file": "voice.mp3",          // option A: your narration audio
      "tts_command": "my-tts --lang bn --script {script} --out {voice}",
                                           // option B: any TTS CLI; {script}
                                           // and {voice} are substituted
      "subscribe_text": "সাবস্ক্রাইব করুন",  // optional
      "font": "/path/to/NotoSansBengali-Bold.ttf",  // optional
      "output": "out.mp4",
      "workdir": "build"
    }

Exactly one of "voice_file" or "tts_command" is required. With
"tts_command", the story lines are written to <workdir>/script.txt
(one line per sentence) before the command runs.

IMPORTANT — stock licensing: only use clips you have verified are free
for your use (e.g. Pexels/Pixabay free license, Wikimedia Commons
CC0/CC BY/CC BY-SA/public domain). Check each clip's own license page;
some "free" sites also host restricted/personal-use-only clips. Record
your sources and give credit where the license requires it. This tool
does not check licenses for you.
"""
import argparse
import json
import os
import shlex
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, features

WIDTH, HEIGHT = 1080, 1920

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
    "/usr/share/fonts/NotoSansBengali-Bold.ttf",
]


def find_font(cfg):
    """Font from config, $BANGLA_VIDEO_FONT, or common system paths."""
    for path in (cfg.get("font"), os.environ.get("BANGLA_VIDEO_FONT"),
                 *FONT_CANDIDATES):
        if path and os.path.isfile(path):
            return path
    raise SystemExit(
        "No Bengali font found. Install Noto Sans Bengali "
        "(e.g. `sudo apt install fonts-noto-core`) or set \"font\" in "
        "the config / BANGLA_VIDEO_FONT to a Bengali .ttf path.")


def run(cmd):
    print("+", " ".join(cmd[:6]), "...")
    subprocess.run(cmd, check=True)


def text_png(text, path, font_path, size=92, color=(255, 230, 0)):
    """Render Bangla text to a transparent PNG with PIL + libraqm.

    Never use ffmpeg drawtext for Bangla: it garbles conjuncts and
    vowel signs. PIL with libraqm shapes the text correctly.
    """
    img = Image.new("RGBA", (WIDTH, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(font_path, size)
    # wrap by words to fit 980px
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) > 980 and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    y = 10
    for line in lines[:3]:
        w = draw.textlength(line, font=font)
        draw.text(((WIDTH - w) / 2, y), line, font=font,
                  fill=color + (255,), stroke_width=6,
                  stroke_fill=(0, 0, 0, 255))
        y += size + 18
    img.save(path)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path])
    return float(out)


def get_voice(cfg, workdir):
    """Return path to narration audio, generating it if configured."""
    if cfg.get("voice_file"):
        if not os.path.isfile(cfg["voice_file"]):
            raise SystemExit(f"voice_file not found: {cfg['voice_file']}")
        return cfg["voice_file"]
    if cfg.get("tts_command"):
        script = os.path.join(workdir, "script.txt")
        with open(script, "w", encoding="utf-8") as fh:
            fh.write("\n".join(cfg["lines"]))
        voice = os.path.join(workdir, "voice.mp3")
        cmd = cfg["tts_command"].format(
            script=os.path.abspath(script), voice=os.path.abspath(voice))
        run(shlex.split(cmd))
        if not os.path.isfile(voice):
            raise SystemExit("tts_command did not produce the voice file")
        return voice
    raise SystemExit(
        "Config needs either \"voice_file\" (your narration audio) or "
        "\"tts_command\" (a TTS command using {script} and {voice}).")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Make a vertical Bangla story video from stock clips "
                    "and narration. See README.md for the config format.")
    parser.add_argument("config", help="path to config JSON")
    args = parser.parse_args(argv)

    if not features.check("raqm"):
        raise SystemExit(
            "libraqm is required for correct Bengali text shaping. "
            "Install it (e.g. `sudo apt install libraqm-dev`) and "
            "reinstall Pillow, then check: "
            "python3 -c \"from PIL import features; "
            "print(features.check('raqm'))\"")

    with open(args.config, encoding="utf-8") as fh:
        cfg = json.load(fh)
    for key in ("hook", "lines", "clips", "output"):
        if not cfg.get(key):
            raise SystemExit(f"Config is missing required key: {key}")
    for clip in cfg["clips"]:
        if not os.path.isfile(clip):
            raise SystemExit(f"Clip not found: {clip}")

    font_path = find_font(cfg)
    workdir = cfg.get("workdir", "build")
    os.makedirs(workdir, exist_ok=True)

    # 1) narration (voice-first: its length drives the whole video)
    voice = get_voice(cfg, workdir)
    dur = probe_duration(voice)
    print(f"voice {dur:.1f}s")

    # 2) segments: each clip gets an equal slice, centre-cropped to
    #    1080x1920, with varied zoom so no shot repeats identically
    clips = cfg["clips"]
    seg = dur / len(clips)
    parts = []
    for i, clip in enumerate(clips):
        out = os.path.join(workdir, f"seg{i}.mp4")
        zoom = 1.0 + 0.06 * (i % 3)
        vf = (f"scale={int(WIDTH * zoom)}:{int(HEIGHT * zoom)}"
              ":force_original_aspect_ratio=increase,"
              f"crop={WIDTH}:{HEIGHT},fps=30,setsar=1")
        run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1",
             "-i", clip, "-t", f"{seg:.2f}", "-vf", vf, "-an",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", out])
        parts.append(out)
    list_path = os.path.join(workdir, "list.txt")
    with open(list_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(f"file '{os.path.abspath(p)}'" for p in parts))
    silent = os.path.join(workdir, "silent.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", list_path, "-c", "copy", silent])

    # 3) hook text (first 3s) + subscribe text (last 3s) overlays
    hook_png = os.path.join(workdir, "hook.png")
    sub_png = os.path.join(workdir, "sub.png")
    text_png(cfg["hook"], hook_png, font_path)
    text_png(cfg.get("subscribe_text", "সাবস্ক্রাইব করুন"), sub_png,
             font_path, size=110, color=(255, 255, 255))

    # 4) original synthesized music bed (soft chord), ducked under voice,
    #    final loudness normalized to -14 LUFS
    run(["ffmpeg", "-y", "-v", "error",
         "-i", silent, "-i", voice,
         "-loop", "1", "-t", f"{dur:.2f}", "-i", hook_png,
         "-loop", "1", "-t", f"{dur:.2f}", "-i", sub_png,
         "-f", "lavfi", "-i",
         "aevalsrc=0.05*sin(2*PI*220*t)+0.04*sin(2*PI*277*t)"
         "+0.04*sin(2*PI*330*t):s=48000",
         "-filter_complex",
         "[0:v][2:v]overlay=0:120:enable='between(t,0,3)'[v1];"
         f"[v1][3:v]overlay=0:1450:enable='between(t,{dur - 3:.2f},"
         f"{dur:.2f})'[v];"
         f"[4:a]atrim=0:{dur:.2f},lowpass=f=800,volume=0.5[m];"
         "[1:a][m]amix=inputs=2:duration=first:normalize=0,"
         "loudnorm=I=-14:TP=-1.5[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{dur:.2f}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         cfg["output"]])
    print("DONE", cfg["output"], f"{dur:.1f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
