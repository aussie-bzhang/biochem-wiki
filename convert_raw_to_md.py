# convert_raw_to_md.py  v2 - clean rewrite
# ASCII-only, GBK-safe

import os
import shutil
import json
import time
from pathlib import Path
from markitdown import MarkItDown

RAW_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\raw")
OUT_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\converted_md")
LOG_FILE = Path(r"F:\LLM wiki\GitHub - bio-chemitry\conversion_log.json")

SUBDIRS = [
    "study_pack",
    "GAMSAT-style Practice Set",
    "ppt",
    "python_project",
]

CONVERT_EXTS = {".pptx", ".ppt", ".pdf", ".docx", ".doc", ".html", ".htm"}
COPY_EXTS    = {".md", ".txt", ".py", ".ipynb"}


def inject_frontmatter(content, src_name, src_type):
    if content.startswith("---"):
        return content
    header = (
        "---\n"
        "source_file: %s\n"
        "source_type: %s\n"
        "wiki_status: raw_import\n"
        "prolog_verified: false\n"
        "contamination_score: 0.0\n"
        "---\n\n"
    ) % (src_name, src_type)
    return header + content


def copy_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".md":
        with open(src, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        content = inject_frontmatter(content, src.name, "MD")
        with open(dst, "w", encoding="utf-8") as f:
            f.write(content)
    else:
        shutil.copy2(src, dst)


def write_converted(dst, text, src_name, src_type):
    dst.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "---\n"
        "source_file: %s\n"
        "source_type: %s\n"
        "converted_by: markitdown-0.1.5\n"
        "conversion_date: %s\n"
        "wiki_status: raw_import\n"
        "prolog_verified: false\n"
        "contamination_score: 0.0\n"
        "---\n\n"
    ) % (src_name, src_type, time.strftime("%Y-%m-%d"))
    with open(dst, "w", encoding="utf-8") as f:
        f.write(header + text)


def run():
    converter = MarkItDown()
    log = {"converted": [], "copied": [], "skipped": [], "failed": []}

    print("=" * 62)
    print("BioChemWiki Conversion Pipeline  v2")
    print("Output: %s" % OUT_ROOT)
    print("=" * 62)

    for subdir in SUBDIRS:
        src_dir = RAW_ROOT / subdir
        dst_dir = OUT_ROOT / subdir
        if not src_dir.exists():
            print("\n[MISS] %s" % subdir)
            continue

        files = sorted(f for f in src_dir.rglob("*") if f.is_file())
        print("\n[DIR] %s  (%d files)" % (subdir, len(files)))
        print("-" * 62)

        for src in files:
            ext = src.suffix.lower()
            rel = src.relative_to(src_dir)

            # 1. Copy markdown / py / ipynb as-is
            if ext in COPY_EXTS:
                dst = dst_dir / rel
                try:
                    copy_file(src, dst)
                    print("  [COPY]    %s" % rel)
                    log["copied"].append(str(rel))
                except Exception as e:
                    print("  [ERR-CP]  %s -> %s" % (rel, e))
                    log["failed"].append({"file": str(rel), "error": str(e)})
                continue

            # 2. Convert non-markdown with markitdown
            if ext in CONVERT_EXTS:
                dst = dst_dir / rel.with_suffix(".md")
                try:
                    t0      = time.time()
                    result  = converter.convert(str(src))
                    text    = result.text_content.strip()
                    elapsed = time.time() - t0

                    if not text:
                        print("  [EMPTY]   %s  (%.1fs)" % (rel, elapsed))
                        log["skipped"].append({"file": str(rel), "reason": "empty output"})
                        continue

                    src_type = ext.lstrip(".").upper()
                    write_converted(dst, text, src.name, src_type)
                    words = len(text.split())
                    print("  [CONV]    %-40s %5d words  %.1fs" % (str(rel)[:40], words, elapsed))
                    log["converted"].append({
                        "src": str(rel),
                        "dst": str(dst.relative_to(OUT_ROOT)),
                        "words": words,
                    })
                except Exception as e:
                    print("  [FAIL]    %s -> %s" % (rel, str(e)[:70]))
                    log["failed"].append({"file": str(rel), "error": str(e)})
                continue

            # 3. Unknown — skip
            print("  [SKIP]    %s  (%s)" % (rel, ext))
            log["skipped"].append({"file": str(rel), "reason": "ext not handled"})

    print("\n" + "=" * 62)
    print("SUMMARY")
    print("=" * 62)
    print("  Converted : %d" % len(log["converted"]))
    print("  Copied    : %d" % len(log["copied"]))
    print("  Skipped   : %d" % len(log["skipped"]))
    print("  Failed    : %d" % len(log["failed"]))

    if log["failed"]:
        print("\nFAILED:")
        for item in log["failed"]:
            print("  %s" % item["file"])
            print("    -> %s" % item.get("error", "")[:80])

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
    print("\nLog -> %s" % LOG_FILE)


if __name__ == "__main__":
    run()
