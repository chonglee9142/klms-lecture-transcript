"""One-time setup for klms-lecture-transcript (macOS / Windows / Linux).

Usage:  python setup.py          (python3 on macOS, py on Windows)
Creates a venv at ~/.klms-transcript-venv and installs the speech-to-text backend:
  - Apple Silicon Mac  -> mlx-whisper (Metal GPU)
  - Windows / Intel Mac / Linux -> faster-whisper (CUDA if an NVIDIA GPU is present, else CPU)
Also installs imageio-ffmpeg so no system ffmpeg is needed.
Prints the venv's python path on the last line.
"""
import os
import platform
import subprocess
import sys

VENV = os.environ.get("KLMS_TX_VENV", os.path.join(os.path.expanduser("~"), ".klms-transcript-venv"))
IS_WIN = os.name == "nt"
VPY = os.path.join(VENV, "Scripts" if IS_WIN else "bin", "python.exe" if IS_WIN else "python")


def apple_silicon():
    if sys.platform != "darwin":
        return False
    # True even when this python runs under Rosetta (x86_64)
    out = subprocess.run(["sysctl", "-n", "hw.optional.arm64"], capture_output=True, text=True).stdout
    return out.strip() == "1"


def run(cmd):
    # On Apple Silicon force arm64 — mlx only installs/runs natively
    if apple_silicon():
        cmd = ["arch", "-arm64"] + cmd
    subprocess.run(cmd, check=True)


def main():
    backend = "mlx-whisper" if apple_silicon() else "faster-whisper"
    if not os.path.exists(VPY):
        run([sys.executable, "-m", "venv", VENV])
    run([VPY, "-m", "pip", "install", "-q", "--upgrade", "pip"])
    pkgs = [backend, "imageio-ffmpeg"]
    if backend == "faster-whisper":
        pkgs.append("av<16")  # faster-whisper 1.2 passes an arg PyAV 16+ removed
    run([VPY, "-m", "pip", "install", "-q"] + pkgs)
    print(f"backend: {backend}")
    print(VPY)


if __name__ == "__main__":
    main()
