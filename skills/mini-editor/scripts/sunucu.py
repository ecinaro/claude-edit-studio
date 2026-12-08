"""Local video review page. Standard library only.

Usage: sunucu.py VIDEO_OR_PROJECT_DIR [--tarayici-yok] [--port N] [--dakika 120]
Serves one video on 127.0.0.1 and saves notes to <video>.feedback.json next to it.
Exits when the user presses "send", or after the time limit.
"""
import argparse
import json
import mimetypes
import re
import secrets
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGE = Path(__file__).with_name("editor.html")


def pick_video(target):
    path = Path(target).expanduser().resolve()
    if path.is_dir():
        found = {int(m.group(1)): p for p in path.iterdir() if (m := re.fullmatch(r"v(\d+)\.mp4", p.name))}
        if not found:
            sys.exit(f"Bu klasörde vN.mp4 yok: {path}")
        return found[max(found)]
    if not path.is_file():
        sys.exit(f"Video bulunamadı: {path}")
    return path


def load(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return default


def clean(payload, video_name):
    notes = []
    for item in payload.get("notlar", [])[:500]:
        reaction = item.get("tepki") if item.get("tepki") in ("begendim", "begenmedim", "not") else "not"
        notes.append({"saniye": round(max(0.0, float(item["saniye"])), 2), "tepki": reaction,
                      "not": str(item.get("not", ""))[:2000]})
    return {"video": video_name, "durum": "gonderildi" if payload.get("gonder") else "taslak",
            "guncellendi": datetime.now().isoformat(timespec="seconds"),
            "genel_not": str(payload.get("genel_not", ""))[:4000],
            "notlar": sorted(notes, key=lambda n: n["saniye"])}


def make_handler(video, feedback, token, done):
    chart = video.with_name(video.stem + ".harita.json")

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def trusted_host(self):
            # Blocks DNS rebinding: only loopback host names are accepted.
            return (self.headers.get("Host") or "").split(":")[0] in ("127.0.0.1", "localhost")

        def send(self, code, body, kind="application/json; charset=utf-8"):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self.trusted_host():
                return self.send(403, b"{}")
            route = self.path.split("?")[0]
            if route == "/":
                html = PAGE.read_text(encoding="utf-8").replace("__TOKEN__", token)
                return self.send(200, html.encode("utf-8"), "text/html; charset=utf-8")
            if route == "/veri":
                data = {"video": video.name, "feedback": load(feedback, {}), "harita": load(chart, {})}
                return self.send(200, json.dumps(data, ensure_ascii=False).encode("utf-8"))
            if route == "/video":
                return self.send_video()
            self.send(404, b"{}")

        def send_video(self):
            size = video.stat().st_size
            start, end, code = 0, size - 1, 200
            match = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
            if match and any(match.groups()):
                first, last = match.groups()
                if first:
                    start, end = int(first), min(int(last) if last else end, size - 1)
                else:
                    start = max(0, size - int(last))
                code = 206
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(code)
            self.send_header("Content-Type", mimetypes.guess_type(video.name)[0] or "video/mp4")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Cache-Control", "no-store")
            if code == 206:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            try:
                with video.open("rb") as source:
                    source.seek(start)
                    left = end - start + 1
                    while left:
                        chunk = source.read(min(256 * 1024, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)
            except (ConnectionError, OSError):
                self.close_connection = True  # the browser aborts ranges while seeking

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            if (not self.trusted_host() or self.path != "/kaydet" or length > 1_000_000
                    or self.headers.get("X-Token") != token):
                self.close_connection = True
                return self.send(403, b"{}")
            try:
                payload = json.loads(self.rfile.read(length))
                record = clean(payload, video.name)
            except (ValueError, KeyError, TypeError, AttributeError):
                return self.send(400, b"{}")
            temp = feedback.with_suffix(".tmp")
            temp.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
            temp.replace(feedback)
            self.send(200, b'{"tamam": true}')
            if record["durum"] == "gonderildi":
                done.set()

    return Handler


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser()
    parser.add_argument("hedef")
    parser.add_argument("--tarayici-yok", action="store_true")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--dakika", type=float, default=120)
    args = parser.parse_args()
    video = pick_video(args.hedef)
    feedback = video.with_name(video.stem + ".feedback.json")
    done = threading.Event()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(video, feedback, secrets.token_hex(16), done))
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Mini editör: {url}\nVideo: {video}\nNotlar: {feedback}", flush=True)
    if not args.tarayici_yok:
        webbrowser.open(url)
    try:
        sent = done.wait(args.dakika * 60)
    except KeyboardInterrupt:
        sent = False
    server.shutdown()
    print(f"Notlar gönderildi: {feedback}" if sent else "Mini editör kapandı (gönderilmedi).")


if __name__ == "__main__":
    main()
