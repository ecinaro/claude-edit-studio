"""One-time setup for Windows and Mac: private venv, speech-to-text, and an ffmpeg with subtitle support.

Usage: python kurulum.py            install what is missing
       python kurulum.py --kontrol  only report the state
"""
import os
import shutil
import subprocess
import sys

from ortak import ENV_FILE, TOOLS_DIR, VENV_DIR, has_filter, read_json, utf8, venv_python, write_json


def usable(exe):
    if not exe:
        return False
    encoders = subprocess.run([exe, "-hide_banner", "-encoders"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace").stdout
    return has_filter(exe, "ass") and "libx264" in encoders


def pip(*packages):
    subprocess.check_call([str(venv_python()), "-m", "pip", "install", "--quiet",
                           "--disable-pip-version-check", *packages])


def packaged_ffmpeg():
    out = subprocess.run([str(venv_python()), "-c",
                          "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


def main():
    utf8()
    check_only = "--kontrol" in sys.argv
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 veya üstü gerekli.")
    if check_only:
        state = read_json(ENV_FILE)
        print("Kurulu:" if state else "Kurulu değil.", state or "")
        sys.exit(0 if state else 1)

    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    if not venv_python().exists():
        print("1/3 Ayrı bir Python ortamı açılıyor...", flush=True)
        subprocess.check_call([sys.executable, "-m", "venv", str(VENV_DIR)])
    print("2/3 Konuşmayı yazıya döken araç kuruluyor (birkaç dakika sürebilir)...", flush=True)
    pip("faster-whisper>=1.1,<2")

    print("3/3 ffmpeg kontrol ediliyor...", flush=True)
    exe = None if os.environ.get("EDIT_PAKET_FFMPEG") else shutil.which("ffmpeg")
    if not usable(exe):
        pip("imageio-ffmpeg")
        exe = packaged_ffmpeg()
    if not usable(exe):
        hint = ("winget install Gyan.FFmpeg" if os.name == "nt"
                else "brew install ffmpeg-full  (sonra çıkan PATH talimatını uygula)")
        sys.exit(f"Altyazı destekli ffmpeg bulunamadı. Şunu çalıştırıp tekrar dene: {hint}")
    write_json(ENV_FILE, {"ffmpeg": exe, "python": str(venv_python())})
    print(f"Kurulum tamam.\n  ffmpeg: {exe}\n  python: {venv_python()}")
    print("Not: İlk videoda konuşma modeli bir kez indirilir (yaklaşık 500 MB).")


if __name__ == "__main__":
    main()
