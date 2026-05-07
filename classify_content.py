# classify_content.py
# Read every converted markdown file, use GLM-4-flash to classify
# into the BioChemWiki taxonomy. Output: content_manifest.json
#
# Run: python classify_content.py
# Env: krd (ZhipuAI API, VPN off)
# ASCII-only, GBK-safe

import os
import json
import time
from pathlib import Path
from zhipuai import ZhipuAI

# ----------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------
CONVERTED_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\converted_md")
MANIFEST_FILE  = Path(r"F:\LLM wiki\GitHub - bio-chemitry\content_manifest.json")
MODEL          = "glm-4-flash"
MAX_CHARS      = 3000   # chars sent to LLM per file (first N chars)
SLEEP_BETWEEN  = 0.3    # seconds between API calls

SUBDIRS = [
    "study_pack",
    "GAMSAT-style Practice Set",
    "ppt",
    "python_project",
]

# ----------------------------------------------------------------
# TAXONOMY  (mirrors the vault structure in the blueprint)
# ----------------------------------------------------------------
TOPICS = [
    "biomolecules/amino_acids",
    "biomolecules/carbohydrates",
    "biomolecules/lipids",
    "biomolecules/nucleic_acids",
    "metabolism/glycolysis",
    "metabolism/TCA_cycle",
    "metabolism/oxidative_phosphorylation",
    "metabolism/gluconeogenesis",
    "metabolism/fatty_acid_metabolism",
    "metabolism/amino_acid_catabolism",
    "metabolism/integration",
    "molecular_biology/DNA_replication",
    "molecular_biology/transcription",
    "molecular_biology/translation",
    "molecular_biology/gene_regulation",
    "enzymology/kinetics",
    "enzymology/inhibition",
    "enzymology/allosteric",
    "cell_signaling",
    "GAMSAT_practice",
    "python_bioinformatics",
    "general_biochemistry",
    "other",
]

CONTENT_TYPES = [
    "lecture_notes",
    "textbook_chapter",
    "practice_questions",
    "GAMSAT_questions",
    "python_code",
    "summary_sheet",
    "diagram_heavy",
    "other",
]

# ----------------------------------------------------------------
# PROMPT
# ----------------------------------------------------------------
CLASSIFY_PROMPT = """\
You are a biochemistry education expert. Analyse the following course material excerpt and return a JSON object ONLY, no markdown, no explanation.

JSON schema (all fields required):
{
  "title": "<inferred title, max 60 chars>",
  "primary_topic": "<one value from TOPICS list>",
  "secondary_topics": ["<0-2 additional topics from TOPICS list>"],
  "content_type": "<one value from CONTENT_TYPES list>",
  "gamsat_relevance": <0.0-1.0, how relevant to GAMSAT exam>,
  "difficulty": <1-5, 1=introductory, 5=advanced>,
  "key_concepts": ["<3-6 short concept strings>"],
  "has_practice_questions": <true|false>,
  "estimated_wiki_pages": <1-5, how many Obsidian pages this file should become>,
  "notes": "<optional one sentence note about content quality or coverage>"
}

TOPICS list: %s
CONTENT_TYPES list: %s

Material excerpt:
---
%s
---
""" % (json.dumps(TOPICS), json.dumps(CONTENT_TYPES), "{content}")


# ----------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------
def read_excerpt(path, max_chars=MAX_CHARS):
    """Read first max_chars of a file, skip YAML frontmatter."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        # Strip frontmatter
        if raw.startswith("---"):
            end = raw.find("---", 3)
            if end != -1:
                raw = raw[end + 3:].strip()
        return raw[:max_chars]
    except Exception as e:
        return ""


def classify_file(client, excerpt):
    """Call GLM-4-flash, return parsed dict or None."""
    prompt = CLASSIFY_PROMPT.replace("{content}", excerpt)
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=512,
        )
        text = resp.choices[0].message.content.strip()
        # Strip markdown code fences if present
        if text.startswith("```"):
            lines = text.split("\n")
            text  = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        return json.loads(text)
    except json.JSONDecodeError as e:
        return {"error": "json_parse: %s" % str(e)[:80], "raw": text[:200]}
    except Exception as e:
        return {"error": str(e)[:120]}


def progress_bar(done, total, width=30):
    filled = int(width * done / total) if total else 0
    bar    = "#" * filled + "-" * (width - filled)
    return "[%s] %d/%d" % (bar, done, total)


# ----------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------
def run():
    api_key = os.environ.get("ZHIPUAI_API_KEY", "")
    if not api_key:
        print("[ERROR] ZHIPUAI_API_KEY not set.")
        print("  CMD:  set ZHIPUAI_API_KEY=your_key")
        return

    client = ZhipuAI(api_key=api_key)

    # Collect all markdown files
    all_files = []
    for subdir in SUBDIRS:
        sd = CONVERTED_ROOT / subdir
        if not sd.exists():
            continue
        for f in sorted(sd.rglob("*.md")):
            all_files.append((subdir, f))

    total = len(all_files)
    print("=" * 62)
    print("BioChemWiki Content Classifier")
    print("Files to classify: %d" % total)
    print("Model: %s" % MODEL)
    print("=" * 62)

    manifest = []
    errors   = []

    for idx, (subdir, fpath) in enumerate(all_files, 1):
        rel     = fpath.relative_to(CONVERTED_ROOT)
        excerpt = read_excerpt(fpath)

        if not excerpt.strip():
            print("  [SKIP-EMPTY] %s" % rel)
            manifest.append({
                "subdir": subdir,
                "file":   str(rel),
                "title":  fpath.stem,
                "error":  "empty file",
            })
            continue

        print("  %s  %s" % (progress_bar(idx, total), rel))

        result = classify_file(client, excerpt)

        entry = {
            "subdir":    subdir,
            "file":      str(rel),
            "file_stem": fpath.stem,
        }
        entry.update(result)
        manifest.append(entry)

        if "error" in result:
            errors.append(str(rel))
            print("    [WARN] Classification failed: %s" % result["error"][:60])
        else:
            print("    topic=%-40s type=%-20s gamsat=%.1f" % (
                result.get("primary_topic","?")[:40],
                result.get("content_type","?")[:20],
                result.get("gamsat_relevance", 0),
            ))

        time.sleep(SLEEP_BETWEEN)

    # ---- Save manifest ----
    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    # ---- Summary ----
    print("\n" + "=" * 62)
    print("SUMMARY")
    print("=" * 62)
    print("  Total classified : %d" % len(manifest))
    print("  Errors           : %d" % len(errors))
    print("  Manifest saved   : %s" % MANIFEST_FILE)

    # Topic distribution
    from collections import Counter
    topic_counts = Counter(
        e.get("primary_topic", "unknown")
        for e in manifest
        if "error" not in e
    )
    print("\nTOPIC DISTRIBUTION:")
    for topic, count in topic_counts.most_common():
        bar = "#" * count
        print("  %-42s %2d  %s" % (topic[:42], count, bar))

    # Content type distribution
    type_counts = Counter(
        e.get("content_type", "unknown")
        for e in manifest
        if "error" not in e
    )
    print("\nCONTENT TYPE DISTRIBUTION:")
    for ctype, count in type_counts.most_common():
        print("  %-25s %2d" % (ctype[:25], count))

    if errors:
        print("\nFAILED FILES:")
        for e in errors:
            print("  %s" % e)


if __name__ == "__main__":
    run()
