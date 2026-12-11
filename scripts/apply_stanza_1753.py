"""Stanza 1.15.1 uchun foydalanuvchi taqdim etgan patchni qo'llash."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches" / "stanza-1753.diff"
SITE = Path("venv-stanza") / "Lib" / "site-packages"
PATCH_SHA256 = "3ae824e7f7673ff30b0d2396293fdac651dda69c42557f9d162fc46199b8ab28"
COMMIT = "53d604d067c507837471354bbee16938585c164b"
EXPECTED = {
    "model.py": "26cc711dbf09ce85c7292d6d4e1a4b1a080c999a386019a9b39243ab4765d773",
    "trainer.py": "f922b1fdd63bb145800875db85fdbc7c9d0b019ecea8a5b0220509fb5cb93dbb",
    "parser.py": "ba9f6547532b016e5c41472bb7de062b53aa0746b449b82e1beadc4122e2c005",
}
FILES = {
    "model.py": SITE / "stanza" / "models" / "depparse" / "model.py",
    "trainer.py": SITE / "stanza" / "models" / "depparse" / "trainer.py",
    "parser.py": SITE / "stanza" / "models" / "parser.py",
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if sha256(PATCH) != PATCH_SHA256:
        raise ValueError("Patch SHA-256 mos emas.")
    direct_url = ROOT / SITE / "stanza-1.15.1.dist-info" / "direct_url.json"
    if json.loads(direct_url.read_text(encoding="utf-8"))["vcs_info"]["commit_id"] != COMMIT:
        raise ValueError("Stanza commit pini mos emas.")
    hashes = {name: sha256(ROOT / path) for name, path in FILES.items()}
    if hashes == EXPECTED:
        print("Patch avval qo'llangan; barcha SHA-256 mos.")
        return
    command = [
        "git", "apply", "--no-index", "--verbose",
        "--exclude=*test_parser.py", f"--directory={SITE}", str(PATCH),
    ]
    subprocess.run(command[:3] + ["--check"] + command[3:], cwd=ROOT, check=True)
    if args.check:
        print("Patchni qo'llash mumkin; fayllar o'zgartirilmadi.")
        return
    subprocess.run(command, cwd=ROOT, check=True)
    hashes = {name: sha256(ROOT / path) for name, path in FILES.items()}
    if hashes != EXPECTED:
        raise ValueError(f"Qo'llangan fayllar SHA-256 mos emas: {hashes}")
    print("Patch qo'llandi; barcha SHA-256 mos.")


if __name__ == "__main__":
    main()
