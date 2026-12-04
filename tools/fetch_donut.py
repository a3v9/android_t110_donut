#!/usr/bin/env python3
"""Shallow-clone every project of the AOSP android-1.6_r2 manifest (no repo tool needed).

usage: fetch_donut.py <manifest.xml> <dest_dir> [jobs]
"""
import os, subprocess, sys, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

BASE = "https://android.googlesource.com/"
TAG = "android-1.6_r2"

manifest, dest = sys.argv[1], os.path.abspath(sys.argv[2])
jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
root = ET.parse(manifest).getroot()
projects = root.findall("project")


def fetch(p):
    path, name = p.get("path", p.get("name")), p.get("name")
    out = os.path.join(dest, path)
    if os.path.isdir(os.path.join(out, ".git")):
        return path, "skip"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for attempt in range(3):
        r = subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", TAG,
                            BASE + name, out], capture_output=True, text=True)
        if r.returncode == 0:
            for cf in p.findall("copyfile"):
                src, dst = os.path.join(out, cf.get("src")), os.path.join(dest, cf.get("dest"))
                with open(src, "rb") as a, open(dst, "wb") as b:
                    b.write(a.read())
            return path, "ok"
        subprocess.run(["rm", "-rf", out])
    return path, "FAIL " + r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "FAIL"


os.makedirs(dest, exist_ok=True)
failed = []
with ThreadPoolExecutor(jobs) as ex:
    for i, (path, st) in enumerate(ex.map(fetch, projects), 1):
        print(f"[{i}/{len(projects)}] {path}: {st}", flush=True)
        if st.startswith("FAIL"):
            failed.append(path)
print("FAILED:", failed if failed else "none")
sys.exit(1 if failed else 0)
