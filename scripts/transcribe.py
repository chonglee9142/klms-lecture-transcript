"""Transcribe lecture videos to timestamped text with mlx-whisper (Apple Silicon).

Usage: python -I transcribe.py <out_dir> <video1.mp4> [video2.mp4 ...]
Writes <out_dir>/<video name>.txt with one "[HH:MM:SS] text" line per segment.
"""
import os
import sys

import mlx_whisper

MODEL = os.environ.get("WHISPER_MODEL", "mlx-community/whisper-large-v3-turbo")
LANG = os.environ.get("WHISPER_LANG", "ko")

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for f in sys.argv[2:]:
    name = os.path.splitext(os.path.basename(f))[0]
    dest = os.path.join(out, name + ".txt")
    if os.path.exists(dest):
        print("skip", name, flush=True)
        continue
    # condition_on_previous_text=False keeps Whisper from looping on repeated phrases in long lectures
    r = mlx_whisper.transcribe(f, path_or_hf_repo=MODEL, language=LANG,
                               condition_on_previous_text=False)
    with open(dest, "w") as fh:
        for s in r["segments"]:
            m, sec = divmod(int(s["start"]), 60)
            h, m = divmod(m, 60)
            fh.write(f"[{h:02d}:{m:02d}:{sec:02d}] {s['text'].strip()}\n")
    print("done", name, flush=True)
