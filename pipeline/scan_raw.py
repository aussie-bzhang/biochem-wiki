# scan_raw.py
# Scan raw materials and produce inventory report
# ASCII-only, GBK-safe

import os
import sys
from pathlib import Path
from collections import defaultdict

RAW_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\raw")

SUBDIRS = [
    "study_pack",
    "GAMSAT-style Practice Set",
    "ppt",
    "python_project",
]

def human_size(n):
    for unit in ["B", "KB", "MB"]:
        if n < 1024:
            return "%d %s" % (n, unit)
        n //= 1024
    return "%d MB" % n

def is_text_md(filepath):
    """Quick check: does the file start with markdown-like content?"""
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            head = f.read(200)
        markers = ["#", "**", "---", "|", "-", "*"]
        return any(head.strip().startswith(m) for m in markers)
    except Exception:
        return False

def scan():
    print("=" * 60)
    print("BioChemWiki Raw Material Inventory")
    print("Root: %s" % RAW_ROOT)
    print("=" * 60)

    total_files = 0
    ext_counts = defaultdict(int)
    ext_sizes  = defaultdict(int)

    for subdir in SUBDIRS:
        sd = RAW_ROOT / subdir
        if not sd.exists():
            print("\n[MISSING] %s" % subdir)
            continue

        files = sorted(sd.rglob("*"))
        files = [f for f in files if f.is_file()]
        print("\n[DIR] %s  (%d files)" % (subdir, len(files)))
        print("-" * 50)

        for f in files:
            ext = f.suffix.lower() if f.suffix else "(no ext)"
            sz  = f.stat().st_size
            ext_counts[ext] += 1
            ext_sizes[ext]  += sz
            total_files += 1

            # Extra info for .md files
            note = ""
            if ext == ".md":
                note = " [MD-OK]" if is_text_md(f) else " [MD-EMPTY?]"
            elif ext in [".pptx", ".ppt"]:
                note = " [NEEDS-CONVERT]"
            elif ext in [".pdf"]:
                note = " [NEEDS-CONVERT]"
            elif ext in [".docx", ".doc"]:
                note = " [NEEDS-CONVERT]"

            rel = f.relative_to(sd)
            print("  %-45s %6s%s" % (str(rel)[:45], human_size(sz), note))

    print("\n" + "=" * 60)
    print("SUMMARY BY EXTENSION")
    print("=" * 60)
    for ext, count in sorted(ext_counts.items(), key=lambda x: -x[1]):
        print("  %-12s %3d files   %s" % (ext, count, human_size(ext_sizes[ext])))
    print("\nTotal: %d files" % total_files)

    # Check markitdown availability
    print("\n" + "=" * 60)
    print("TOOL CHECK")
    print("=" * 60)
    try:
        import markitdown
        print("  markitdown : OK  (version: %s)" % getattr(markitdown, "__version__", "unknown"))
    except ImportError:
        print("  markitdown : NOT INSTALLED  -> pip install markitdown")

    try:
        import swiplserver
        print("  swiplserver: OK")
    except ImportError:
        print("  swiplserver: not installed (needed later for Prolog)")

if __name__ == "__main__":
    scan()
