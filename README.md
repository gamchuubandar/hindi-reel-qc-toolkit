# Hindi Reel QC Toolkit

Open-source quality-check toolkit for Hindi and Punjabi short-form video
creators (Instagram Reels / YouTube Shorts).

It grew out of a real production workflow for a Hindi/Punjabi short-form
channel, where the same mistakes kept reaching publish time: slideshow-like
static stretches, unclear or clipping audio, wrong aspect ratio, and a weak
first 5 seconds. This toolkit catches those mechanically before posting.

## What it checks

- Duration, resolution and vertical 9:16 aspect ratio
- Audio presence, mean/max volume (voice clarity, clipping risk)
- Scene-change pacing — warns on long static stretches
- First-5-seconds movement (hook check)

## Usage

Requires `ffmpeg`/`ffprobe` on PATH and Python 3. No third-party packages.

```sh
python3 qc_check.py your-reel.mp4
python3 qc_check.py your-reel.mp4 --max-static 3.5
```

Exit code `0` means the basic checks passed; `1` lists what to fix.

## Roadmap

- Word-by-word caption timing checks for Hindi/Punjabi scripts
- Script checker: hook strength, dialogue length, estimated spoken duration
- Loudness (LUFS) targets for dialogue over background music
- Contact-sheet generation for visual repetition checks

## License

MIT
