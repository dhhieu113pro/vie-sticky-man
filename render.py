"""Render a local Vietnamese stick-figure video from a JSON script."""

import argparse
import json
import math
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
import soundfile
from PIL import Image, ImageDraw, ImageFont

from characters import DESIGNS, find_font, sprite


WIDTH, HEIGHT, FPS = 720, 1280, 24
THEMES = {
    "rain": ("#15283b", "#304966", "#779abc", "#e2efff"),
    "warm": ("#44303d", "#634552", "#d8946d", "#fff0dc"),
    "day": ("#183d42", "#285b58", "#84b69e", "#effcf4"),
}
ACTOR_COLORS = ("#ffce72", "#91dccd")


@dataclass
class Beat:
    scene: int
    speaker: str
    text: str
    frames: int


def load_script(path):
    job = json.loads(path.read_text(encoding="utf-8-sig"))
    if not job["title"].strip() or not job["scenes"]:
        raise ValueError("A title and at least one scene are required.")
    for name, preset in job.get("designs", {}).items():
        if preset not in DESIGNS:
            raise ValueError(f"Unknown character design for {name}: {preset}")
    for scene in job["scenes"]:
        cast = scene["cast"]
        if scene["theme"] not in THEMES:
            raise ValueError("Choose rain, warm, or day for each theme.")
        if not 1 <= len(cast) <= 2 or len(set(cast)) != len(cast):
            raise ValueError("Each scene needs one or two distinct characters.")
        if not scene["setting"].strip() or not scene["lines"]:
            raise ValueError("Each scene needs a setting and at least one line.")
        for line in scene["lines"]:
            if not line["speaker"].strip() or not line["text"].strip():
                raise ValueError("Each line needs a speaker and text.")
    return job


def prepare_audio(job, work, silent):
    if not silent:
        from vieneu import Vieneu

        tts = Vieneu(precision="fp32")
        voices = dict(tts.list_preset_voices())
    beats = []
    rate = None
    frame_cursor = 0
    silence = bytes(2)
    with wave.open(str(work / "speech.wav"), "wb") as track:
        for scene_index, scene in enumerate(job["scenes"]):
            for line in scene["lines"]:
                speaker, text = line["speaker"], line["text"]
                if silent:
                    sample_rate = 24000
                    samples = round(sample_rate * max(1.2, len(text.split()) / 3.5))
                    pcm = silence * samples
                else:
                    voice = job.get("voices", {}).get(speaker, "Hải Đăng")
                    clip = work / "line.wav"
                    tts.save(tts.infer(text, voice=voices.get(voice, voice)), str(clip))
                    audio, sample_rate = soundfile.read(clip, dtype="int16")
                    if audio.ndim != 1 or not len(audio):
                        raise ValueError(f"Voice for {speaker} produced invalid audio.")
                    samples = len(audio)
                    pcm = audio.astype("<i2", copy=False).tobytes()
                if rate is None:
                    rate = sample_rate
                    track.setparams((1, 2, rate, 0, "NONE", "not compressed"))
                if sample_rate != rate:
                    raise ValueError("All voices must produce the same sample rate.")
                frames = math.ceil(FPS * (samples / rate + 0.34))
                target = round((frame_cursor + frames) * rate / FPS)
                start = round(frame_cursor * rate / FPS)
                track.writeframesraw(pcm + silence * (target - start - samples))
                beats.append(Beat(scene_index, speaker, text, frames))
                frame_cursor += frames
    return beats


def write_wrapped(draw, message, y, font, color, max_lines):
    lines = [""]
    for word in message.split():
        candidate = f"{lines[-1]} {word}".strip()
        if draw.textlength(candidate, font=font) <= WIDTH - 112:
            lines[-1] = candidate
        else:
            if not lines[-1] or draw.textlength(word, font=font) > WIDTH - 112:
                raise ValueError(f"Word is too wide for the frame: {word}")
            lines.append(word)
    if len(lines) > max_lines:
        raise ValueError(f"Split this text into shorter lines: {message}")
    for index, line in enumerate(lines):
        draw.text((WIDTH // 2, y + index * (font.size + 12)), line,
                  fill=color, font=font, anchor="mt")


def background(scene, title, fonts):
    sky, floor, accent, ink = THEMES[scene["theme"]]
    image = Image.new("RGB", (WIDTH, HEIGHT), sky)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 790, WIDTH, HEIGHT), fill=floor)
    draw.rounded_rectangle((48, 244, 672, 796), radius=48, fill=floor)
    if scene["theme"] == "rain":
        for index in range(56):
            x = 65 + (index * 71) % 596
            y = 270 + (index * 127) % 465
            draw.line((x, y, x - 8, y + 19), fill=accent, width=2)
    elif scene["theme"] == "warm":
        for x in (150, 360, 570):
            draw.line((x, 245, x, 340), fill=accent, width=4)
            draw.rounded_rectangle((x - 26, 328, x + 26, 362), 16, fill=accent)
    else:
        draw.ellipse((477, 296, 602, 421), fill=accent)
    draw.line((48, 823, 672, 823), fill=accent, width=2)
    write_wrapped(draw, title, 70, fonts[0], ink, 2)
    write_wrapped(draw, scene["setting"], 181, fonts[1], accent, 1)
    return image


def caption(beat, fonts):
    image = Image.new("RGB", (WIDTH, HEIGHT), "#111b29")
    draw = ImageDraw.Draw(image)
    write_wrapped(draw, beat.speaker, 952, fonts[1], "#91dccd", 1)
    write_wrapped(draw, beat.text, 1008, fonts[2], "#f7f5ee", 4)
    return image.crop((0, 908, WIDTH, HEIGHT))


def character(draw, x, frame, speaking, color):
    phase = frame / FPS * 12
    y = 578 + (round(math.sin(phase) * 5) if speaking else 0)
    ink = "#111b29"
    draw.ellipse((x - 60, 799, x + 60, 819), fill=ink)
    draw.line((x, y + 53, x, 724), fill=ink, width=15)
    draw.line((x, 719, x - 38, 805), fill=ink, width=13)
    draw.line((x, 719, x + 39, 805), fill=ink, width=13)
    draw.line((x, y + 80, x - 54, 696), fill=ink, width=13)
    hand_y = y + 83 + round(math.sin(phase) * 21) if speaking else 696
    draw.line((x, y + 80, x + 54, hand_y), fill=ink, width=13)
    draw.ellipse((x - 57, y - 57, x + 57, y + 57), fill=color,
                 outline=ink, width=8)
    for eye in (-19, 19):
        draw.ellipse((x + eye - 4, y - 10, x + eye + 4, y), fill=ink)
    if speaking and math.sin(phase * 1.7) > -0.3:
        draw.ellipse((x - 13, y + 14, x + 13, y + 30), fill=ink)
    else:
        draw.arc((x - 13, y + 7, x + 13, y + 26), 0, 180, fill=ink, width=4)


def encode(job, beats, work, output, fonts, width):
    backgrounds = [background(scene, job["title"], fonts) for scene in job["scenes"]]
    captions = [caption(beat, fonts) for beat in beats]
    designs = job.get("designs", {})
    height = width * 16 // 9
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", str(FPS), "-i", "pipe:0", "-i", str(work / "speech.wav"),
        "-map", "0:v:0", "-map", "1:a:0", "-vf", f"scale={width}:{height},setsar=1",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(output),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as ffmpeg:
        try:
            for beat, panel in zip(beats, captions, strict=True):
                scene = job["scenes"][beat.scene]
                cast = scene["cast"]
                xs = (360,) if len(cast) == 1 else (223, 497)
                for frame in range(beat.frames):
                    image = backgrounds[beat.scene].copy()
                    draw = ImageDraw.Draw(image)
                    for name, x, color in zip(cast, xs, ACTOR_COLORS):
                        speaking = name == beat.speaker
                        if name in designs:
                            phase = frame / FPS * 12
                            arm = round(math.sin(phase) * 3) * 5 if speaking else 0
                            mouth = speaking and math.sin(phase * 1.7) > -0.3
                            figure = sprite(designs[name], arm, mouth)
                            image.paste(figure, (x - figure.width // 2, 502), figure)
                        else:
                            character(draw, x, frame, speaking, color)
                    image.paste(panel, (0, 908))
                    ffmpeg.stdin.write(image.tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait():
                raise RuntimeError("FFmpeg could not encode the video.")
        except BaseException:
            ffmpeg.kill()
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--silent", action="store_true", help="Render a silent preview.")
    parser.add_argument("--width", type=int, choices=(720, 1080), default=720)
    parser.add_argument("--font", type=Path, help="TrueType font that supports Vietnamese.")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".mp4":
            raise ValueError("The output path must end in .mp4.")
        job = load_script(args.script)
        font_path = find_font(args.font)
        fonts = tuple(ImageFont.truetype(str(font_path), size) for size in (43, 23, 36))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
            work = Path(directory)
            beats = prepare_audio(job, work, args.silent)
            pending = work / "video.mp4"
            encode(job, beats, work, pending, fonts, args.width)
            pending.replace(args.output)
    except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.output} ({sum(beat.frames for beat in beats) / FPS:.1f} s)")


if __name__ == "__main__":
    main()
