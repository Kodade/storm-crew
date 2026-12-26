"""Checks the parts of the repo that can be verified without Unreal installed."""
import configparser
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_PLAIN_BYTES = 1_000_000  # anything larger belongs in Git LFS
LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"
errors = []


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def check_project():
    project = json.loads((ROOT / "StormCrew.uproject").read_text())
    if project.get("EngineAssociation") != "5.9":
        errors.append("StormCrew.uproject must target Unreal 5.9")
    for ini in (ROOT / "Config").glob("*.ini"):
        # Unreal repeats keys on purpose, so duplicates are allowed.
        parser = configparser.RawConfigParser(strict=False, delimiters=("=",))
        try:
            parser.read_string(ini.read_text())
        except configparser.Error as error:
            errors.append(f"{ini.name}: {error}")


def check_files():
    # Staged blobs are read, so this catches a binary added without LFS before it is pushed.
    for line in git("ls-files", "-s", "-z").split("\0"):
        if not line:
            continue
        meta, name = line.split("\t", 1)
        blob = meta.split()[1]
        if name.startswith("Content/Fab/"):
            errors.append(f"{name}: Fab packs must not be committed")
        size = int(git("cat-file", "-s", blob))
        in_lfs = "filter: lfs" in git("check-attr", "filter", "--", name)
        if in_lfs:
            head = subprocess.run(["git", "cat-file", "blob", blob], cwd=ROOT, check=True, capture_output=True).stdout[:64]
            if not head.startswith(LFS_POINTER):
                errors.append(f"{name}: should be stored in Git LFS")
        elif size > MAX_PLAIN_BYTES:
            errors.append(f"{name}: {size:,} bytes is too big for plain git")


def check_links():
    for doc in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md")]:
        for target in re.findall(r"\]\(([^)#]+)[^)]*\)", doc.read_text()):
            if "://" not in target and not (doc.parent / target).exists():
                errors.append(f"{doc.name}: broken link to {target}")


check_project()
check_files()
check_links()
for error in errors:
    print("FAIL", error)
sys.exit(1 if errors else 0)
