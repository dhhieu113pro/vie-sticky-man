"""Run the original story renderer locally with the project branding policy."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import imageio_ffmpeg

from branding import VIE_BRAND, prepare_storyboard


DEFAULT_ENGINE = Path(__file__).resolve().parent.parent / "video"
ENGINE_FILES = (
    "ke_chuyen/dung_phim.py",
    "ke_chuyen/dung.html",
    "ke_chuyen/chu",
    "ke_chuyen/nen",
    "engine/phat_am.json",
    "engine/assets/fonts/Montserrat.ttf",
    "engine/assets/PatrickHand-Regular.ttf",
)


def load_job(path):
    job = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(job, dict) or not isinstance(job.get("script"), str) or not job["script"].strip():
        raise ValueError("The job needs a nonempty Vietnamese script in the 'script' field.")
    job["kenh"] = VIE_BRAND
    return job


def stage_engine(source, work):
    storyboard = Path("ke_chuyen/may_dien.js")
    missing = [path for path in (*ENGINE_FILES, str(storyboard)) if not (source / path).exists()]
    if missing:
        raise ValueError(f"Invalid original engine at {source}: missing {', '.join(missing)}.")
    for relative in ENGINE_FILES:
        original, target = source / relative, work / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.symlink_to(original, target_is_directory=original.is_dir())
    (work / storyboard).write_text(
        prepare_storyboard((source / storyboard).read_text(encoding="utf-8")),
        encoding="utf-8",
    )
    return work / "ke_chuyen/dung_phim.py"


def render(job_path, output, engine_root, music_dir):
    job = load_job(job_path)
    music = job.get("nhac")
    if music_dir is not None and not music_dir.is_dir():
        raise ValueError(f"Music folder does not exist: {music_dir}")
    if music not in (None, "", "tat"):
        if not isinstance(music, str) or Path(music).name != music:
            raise ValueError("Use a music filename stem in the job.")
        if music_dir is None:
            raise ValueError("Supply --music-dir with your local audio files, or set nhac to 'tat'.")
        if not any((music_dir / f"{music}{suffix}").is_file() for suffix in (".m4a", ".mp3", ".wav")):
            raise ValueError(f"No matching audio file for {music} in {music_dir}.")
    elif music_dir is None:
        job["nhac"] = "tat"
    with tempfile.TemporaryDirectory(prefix="vie-sticky-man-") as temporary:
        work = Path(temporary)
        entry = stage_engine(engine_root, work)
        if music_dir is not None:
            (work / "engine/assets/nhac").symlink_to(music_dir, target_is_directory=True)
        staged_job = work / "job.json"
        staged_job.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        env = os.environ.copy()
        if not env.get("FFMPEG"):
            env["FFMPEG"] = imageio_ffmpeg.get_ffmpeg_exe()
        subprocess.run([sys.executable, str(entry), str(staged_job), str(output)],
                       env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("output", type=Path, help="Directory for the resulting MP4 and cover.")
    parser.add_argument("--engine", type=Path, default=DEFAULT_ENGINE,
                        help="Path to the existing original renderer checkout.")
    parser.add_argument("--music-dir", type=Path, help="Optional local audio library to use.")
    args = parser.parse_args()
    music_dir = args.music_dir.resolve() if args.music_dir is not None else None
    try:
        render(args.job, args.output.resolve(), args.engine.resolve(), music_dir)
    except subprocess.CalledProcessError as error:
        parser.exit(error.returncode or 1)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
