#!/usr/bin/env python3
"""Quality checks for Hindi/Punjabi short-form videos (reels/Shorts).

Checks a finished video file before publishing:
  - duration, resolution and aspect ratio (vertical 9:16 expected)
  - audio presence, mean/max volume (voice should be clear, not clipping)
  - scene-change pacing (long static stretches lose viewers)
  - first-5-seconds hook reminder based on early scene changes

Requires ffmpeg/ffprobe on PATH. No third-party Python packages.

Usage:
    python3 qc_check.py video.mp4 [--max-static 4.0]
"""

import argparse
import json
import re
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    out = run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", path,
    ])
    if out.returncode != 0:
        sys.exit(f"ffprobe failed: {out.stderr.strip()}")
    return json.loads(out.stdout)


def volume_stats(path):
    out = run([
        "ffmpeg", "-i", path, "-af", "volumedetect", "-f", "null", "-",
    ])
    text = out.stderr
    mean = re.search(r"mean_volume:\s*(-?[\d.]+) dB", text)
    peak = re.search(r"max_volume:\s*(-?[\d.]+) dB", text)
    return (
        float(mean.group(1)) if mean else None,
        float(peak.group(1)) if peak else None,
    )


def scene_changes(path, threshold=0.35):
    out = run([
        "ffmpeg", "-i", path,
        "-filter:v", f"select='gt(scene,{threshold})',showinfo",
        "-f", "null", "-",
    ])
    times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", out.stderr)]
    return sorted(times)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("--max-static", type=float, default=4.0,
                        help="warn if a stretch without a scene change "
                             "exceeds this many seconds (default 4)")
    args = parser.parse_args()

    info = probe(args.video)
    duration = float(info["format"]["duration"])
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)

    problems, notes = [], []

    print(f"Duration: {duration:.1f}s")
    if video:
        w, h = int(video["width"]), int(video["height"])
        print(f"Resolution: {w}x{h}")
        if h <= w:
            problems.append("not vertical video (reels/Shorts expect 9:16)")
        if (w, h) != (1080, 1920):
            notes.append(f"resolution is {w}x{h}, 1080x1920 recommended")
    else:
        problems.append("no video stream")

    if audio:
        mean, peak = volume_stats(args.video)
        print(f"Audio mean volume: {mean} dB, max volume: {peak} dB")
        if mean is not None and mean < -30:
            problems.append("audio is very quiet; voice may be unclear")
        if peak is not None and peak > -0.5:
            notes.append("audio peaks near clipping; check background music level")
    else:
        problems.append("no audio stream")

    cuts = scene_changes(args.video)
    print(f"Scene changes detected: {len(cuts)} at {[round(c, 1) for c in cuts]}")
    marks = [0.0] + cuts + [duration]
    longest = max(b - a for a, b in zip(marks, marks[1:]))
    print(f"Longest stretch without a scene change: {longest:.1f}s")
    if longest > args.max_static:
        problems.append(
            f"static stretch of {longest:.1f}s exceeds {args.max_static}s; "
            "viewers may drop off (slideshow risk)")
    if not any(c <= 5 for c in cuts):
        notes.append("no scene change in the first 5 seconds; "
                     "check the hook frame and opening movement")

    for note in notes:
        print(f"NOTE: {note}")
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        sys.exit(1)
    print("PASS: basic reel QC checks look good")


if __name__ == "__main__":
    main()
