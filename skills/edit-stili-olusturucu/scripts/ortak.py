"""Shared helpers: tool locations, process running, media probing."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(os.environ.get("EDIT_ARACLARI_DIR") or Path.home() / ".claude" / "edit-araclari")
VENV_DIR = TOOLS_DIR / "venv"
ENV_FILE = TOOLS_DIR / "ortam.json"


def utf8():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass


def venv_python():
    return VENV_DIR / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def enter_venv():
    """Re-run the current script with the shared venv, if setup created one."""
    py = venv_python()
    if py.exists() and Path(sys.prefix).resolve() != VENV_DIR.resolve():
        sys.exit(subprocess.call([str(py), *sys.argv]))


def ffmpeg():
    if ENV_FILE.exists():
        path = json.loads(ENV_FILE.read_text(encoding="utf-8")).get("ffmpeg")
        if path and Path(path).exists():
            return path
    path = shutil.which("ffmpeg")
    if not path:
        sys.exit("ffmpeg bulunamadı. Önce kurulum.py çalıştırılmalı.")
    return path


def has_filter(exe, name):
    out = subprocess.run([exe, "-hide_banner", "-filters"], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return re.search(rf"^\s*\S+\s+{name}\s", out, re.M) is not None


def run(args, cwd=None):
    """Run ffmpeg and return stderr; stop with the last lines on failure."""
    proc = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *map(str, args)], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        sys.exit("ffmpeg hatası:\n" + "\n".join(proc.stderr.splitlines()[-25:]))
    return proc.stderr


def probe(path):
    """Read duration, display size, fps, audio and HDR info from `ffmpeg -i` (no ffprobe needed)."""
    proc = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    text = proc.stderr
    duration = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    video = re.search(r"Stream #.*Video:.*?[ ,](\d{2,5})x(\d{2,5})[ ,\[].*", text)
    if not duration or not video:
        sys.exit(f"Video okunamadı: {path}\n{text[-800:]}")
    h, m, s = duration.groups()
    width, height = int(video.group(1)), int(video.group(2))
    rotation = re.search(r"rotation of (-?[\d.]+) degrees", text)
    if rotation and abs(round(float(rotation.group(1)))) % 180 == 90:
        width, height = height, width
    fps = re.search(r"([\d.]+) fps", video.group(0))
    return {
        "sure": int(h) * 3600 + int(m) * 60 + float(s),
        "genislik": width,
        "yukseklik": height,
        "fps": float(fps.group(1)) if fps else 30.0,
        "ses": re.search(r"Stream #.*Audio:", text) is not None,
        "hdr": re.search(r"arib-std-b67|smpte2084", text) is not None,
    }


def silences(path, min_len, total):
    """Silent intervals; the threshold follows the clip's own loudness."""
    stats = run(["-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"])
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", stats)
    threshold = max(-50.0, min(-28.0, float(mean.group(1)) - 12)) if mean else -35.0
    log = run(["-i", path, "-vn", "-af", f"silencedetect=noise={threshold:.1f}dB:d={min_len}",
               "-f", "null", "-"])
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", log)]
    ends += [total] * (len(starts) - len(ends))
    return [[round(a, 3), round(b, 3)] for a, b in zip(starts, ends)]


def transcribe(path, model_name="small", language="tr"):
    """Word-level transcript with faster-whisper, fully local."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper yok. Önce kurulum.py çalıştırılmalı.")
    import numpy
    # Decode with ffmpeg: faster-whisper's own PyAV decoder breaks on newer PyAV releases.
    raw = subprocess.run([ffmpeg(), "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1",
                          "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = numpy.frombuffer(raw, dtype=numpy.float32)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio, language=language or None, word_timestamps=True,
                                      vad_filter=True, condition_on_previous_text=False)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({"k": w.word.strip(), "b": round(w.start, 3), "s": round(w.end, 3)})
    return words, info.language


def read_json(path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
