"""Transcribe lecture videos to timestamped text (macOS / Windows / Linux).

Usage: <venv python> transcribe.py <out_dir> <video1.mp4> [video2.mp4 ...]
Writes <out_dir>/<video name>.txt with one "[HH:MM:SS] text" line per segment.
Backend: mlx-whisper on Apple Silicon, faster-whisper elsewhere (see setup.py).
Env: WHISPER_LANG (default ko), WHISPER_MODEL (override model id).
"""
import os
import sys

LANG = os.environ.get("WHISPER_LANG", "ko")

# mlx-whisper shells out to `ffmpeg`; point PATH at the bundled imageio-ffmpeg binary
try:
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    ff_dir = os.path.join(os.path.dirname(sys.executable), "_ffmpeg")
    os.makedirs(ff_dir, exist_ok=True)
    link = os.path.join(ff_dir, "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if not os.path.exists(link):
        try:
            os.symlink(ff, link)
        except OSError:
            import shutil
            shutil.copy(ff, link)
    os.environ["PATH"] = ff_dir + os.pathsep + os.environ.get("PATH", "")
except ImportError:
    pass

try:
    import mlx_whisper

    MODEL = os.environ.get("WHISPER_MODEL", "mlx-community/whisper-large-v3-turbo")

    def transcribe(path):
        # condition_on_previous_text=False keeps Whisper from looping on repeated phrases in long lectures
        r = mlx_whisper.transcribe(path, path_or_hf_repo=MODEL, language=LANG,
                                   condition_on_previous_text=False)
        return [(s["start"], s["text"]) for s in r["segments"]]
except ImportError:
    from faster_whisper import WhisperModel

    MODEL = os.environ.get("WHISPER_MODEL", "large-v3-turbo")
    try:
        import ctranslate2
        cuda = ctranslate2.get_cuda_device_count() > 0
    except Exception:
        cuda = False
    _model = WhisperModel(MODEL, device="cuda" if cuda else "cpu",
                          compute_type="float16" if cuda else "int8")
    print("faster-whisper on", "cuda" if cuda else "cpu (slow: ~0.3-1x realtime)", flush=True)

    def transcribe(path):
        segs, _ = _model.transcribe(path, language=LANG, vad_filter=True,
                                    condition_on_previous_text=False)
        return [(s.start, s.text) for s in segs]


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for f in sys.argv[2:]:
    name = os.path.splitext(os.path.basename(f))[0]
    dest = os.path.join(out, name + ".txt")
    if os.path.exists(dest):
        print("skip", name, flush=True)
        continue
    lines = []
    for start, text in transcribe(f):
        m, sec = divmod(int(start), 60)
        h, m = divmod(m, 60)
        lines.append(f"[{h:02d}:{m:02d}:{sec:02d}] {text.strip()}\n")
    with open(dest, "w", encoding="utf-8") as fh:
        fh.writelines(lines)
    print("done", name, flush=True)
