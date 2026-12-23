#!/usr/bin/env python3
"""Fetch the 3D galaxy turntable frames for Empire of Suzerain.

These ~450 MB of .webp spin frames are NOT in git (see .gitignore); they live as
a GitHub Release asset. Run this once after cloning to pull them into place:

    python3 tools/fetch_spin.py

The game runs without them (those galaxies just will not spin), so this is only
needed for the full 3D map. Re-run with --force to overwrite existing frames.

It tries the GitHub CLI first (works for a private repo if you are signed in with
`gh auth login`), then falls back to a direct download (works if the release is
public).
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from urllib.request import urlopen

REPO = "SackOTobacco/we_shall_see"
TAG = "spin-frames-v1"
ASSET = "we_shall_see_spin_frames.zip"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTRACT_INTO = os.path.join(ROOT, "game", "gui", "gmap")   # archive holds spin/...
SPIN_DIR = os.path.join(EXTRACT_INTO, "spin")
DIRECT_URL = "https://github.com/%s/releases/download/%s/%s" % (REPO, TAG, ASSET)


def already_present():
    return os.path.isdir(SPIN_DIR) and any(
        os.scandir(SPIN_DIR)
    )


def download_with_gh(dest):
    if shutil.which("gh") is None:
        return False
    print("Trying GitHub CLI (gh release download) ...")
    try:
        subprocess.run(
            ["gh", "release", "download", TAG, "--repo", REPO,
             "--pattern", ASSET, "--output", dest, "--clobber"],
            check=True,
        )
        return True
    except subprocess.CalledProcessError as exc:
        print("  gh failed (%s); falling back to direct download." % exc)
        return False


def download_direct(dest):
    print("Downloading %s ..." % DIRECT_URL)
    with urlopen(DIRECT_URL) as resp:
        total = int(resp.headers.get("Content-Length", 0))
        got = 0
        with open(dest, "wb") as out:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                out.write(chunk)
                got += len(chunk)
                if total:
                    sys.stdout.write("\r  %d / %d MB" % (got >> 20, total >> 20))
                    sys.stdout.flush()
        print()


def main():
    ap = argparse.ArgumentParser(description="Fetch the galaxy spin frames.")
    ap.add_argument("--force", action="store_true",
                    help="re-download and overwrite existing frames")
    args = ap.parse_args()

    if already_present() and not args.force:
        print("Spin frames already present at %s (use --force to refetch)." % SPIN_DIR)
        return

    os.makedirs(EXTRACT_INTO, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(prefix="spin_", suffix=".zip", delete=False)
    tmp.close()
    try:
        if not download_with_gh(tmp.name):
            download_direct(tmp.name)

        if not zipfile.is_zipfile(tmp.name):
            sys.exit("Downloaded file is not a valid zip. If the release is "
                     "private, run `gh auth login` first, or ask for a direct link.")

        print("Extracting into %s ..." % EXTRACT_INTO)
        with zipfile.ZipFile(tmp.name) as zf:
            zf.extractall(EXTRACT_INTO)
        print("Done. %d galaxies installed." %
              len([d for d in os.scandir(SPIN_DIR) if d.is_dir()]))
    finally:
        os.unlink(tmp.name)


if __name__ == "__main__":
    main()
