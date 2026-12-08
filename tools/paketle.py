"""Build dist/claude-edit-studio.zip with only the files viewers need."""
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist" / "claude-edit-studio.zip"

OUT.parent.mkdir(exist_ok=True)
files = [ROOT / "KURULUM.md", *(p for p in sorted((ROOT / "skills").rglob("*"))
                                if p.is_file() and "__pycache__" not in p.parts and "fonts" not in p.parts)]
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as archive:
    for path in files:
        archive.write(path, Path("claude-edit-studio") / path.relative_to(ROOT))
print(f"{OUT} ({OUT.stat().st_size // 1024} KB, {len(files)} files)")
