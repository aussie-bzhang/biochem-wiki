# vault_builder.py
# Build the Obsidian vault from content_manifest.json
# Generates structured wiki pages per content type using GLM-4-flash
# Features: checkpoint resume, retry, progress, MOC generation
#
# Run: python vault_builder.py
# Env: krd  (ZHIPUAI_API_KEY set, VPN off)
# ASCII-only, GBK-safe

import os
import json
import time
import re
from pathlib import Path
from zhipuai import ZhipuAI

# ----------------------------------------------------------------
# PATHS
# ----------------------------------------------------------------
CONVERTED_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry\converted_md")
MANIFEST_FILE  = Path(r"F:\LLM wiki\GitHub - bio-chemitry\content_manifest.json")
VAULT_ROOT     = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault")
CHECKPOINT     = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault_checkpoint.json")
BUILD_LOG      = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault_build_log.json")

MODEL      = "glm-4-flash"
MAX_CHARS  = 4000   # content chars sent to LLM
SLEEP_SEC  = 0.4
MAX_RETRY  = 3

# ----------------------------------------------------------------
# VAULT DIRECTORY MAPPING
# ----------------------------------------------------------------
TOPIC_VAULT_MAP = {
    "biomolecules/amino_acids":              "01_biomolecules/amino_acids",
    "biomolecules/lipids":                   "01_biomolecules/lipids",
    "biomolecules/carbohydrates":            "01_biomolecules/carbohydrates",
    "biomolecules/nucleic_acids":            "01_biomolecules/nucleic_acids",
    "biomolecules/general_biochemistry":     "01_biomolecules/general",
    "metabolism/glycolysis":                 "02_metabolism/glycolysis",
    "metabolism/TCA_cycle":                  "02_metabolism/TCA_cycle",
    "metabolism/oxidative_phosphorylation":  "02_metabolism/oxidative_phosphorylation",
    "metabolism/gluconeogenesis":            "02_metabolism/gluconeogenesis",
    "metabolism/fatty_acid_metabolism":      "02_metabolism/fatty_acid_metabolism",
    "metabolism/amino_acid_catabolism":      "02_metabolism/amino_acid_catabolism",
    "metabolism/integration":               "02_metabolism/integration",
    "molecular_biology/DNA_replication":     "03_molecular_biology/DNA_replication",
    "molecular_biology/transcription":       "03_molecular_biology/transcription",
    "molecular_biology/translation":         "03_molecular_biology/translation",
    "molecular_biology/gene_regulation":     "03_molecular_biology/gene_regulation",
    "enzymology/kinetics":                   "04_enzymology/kinetics",
    "enzymology/inhibition":                 "04_enzymology/inhibition",
    "enzymology/allosteric":                 "04_enzymology/allosteric",
    "cell_signaling":                        "05_cell_signaling",
    "GAMSAT_practice":                       "06_GAMSAT_bank",
    "python_bioinformatics":                 "07_python_bioinformatics",
    "general_biochemistry":                  "01_biomolecules/general",
    "other":                                 "00_misc",
}

# ----------------------------------------------------------------
# PROMPTS  (one per content type)
# ----------------------------------------------------------------

PROMPT_LECTURE = """\
You are building a high-quality Obsidian wiki for a university biochemistry student \
preparing for both exams and the Australian GAMSAT medical admission test.

Transform the following raw lecture notes into a well-structured Obsidian wiki page.

STRICT OUTPUT FORMAT — output ONLY the markdown, no commentary before or after:

```markdown
---
title: "<concise title>"
topic: "<primary_topic>"
content_type: lecture_notes
key_concepts: [<comma-separated quoted strings>]
gamsat_relevance: <0.0-1.0>
difficulty: <1-5>
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [biochemistry, <topic_tag>]
---

## Overview
<2-3 sentence summary of what this page covers>

## Core Concepts

### <Concept 1>
<clear explanation with any relevant equations or structures>

### <Concept 2>
...

## Key Reactions / Mechanisms
<if applicable — use tables or numbered steps>

## Regulation & Control Points
<if applicable>

## Clinical / GAMSAT Relevance
> **GAMSAT tip:** <what aspect is commonly tested and how>

## Common Mistakes
- <mistake 1>
- <mistake 2>

## Linked Concepts
- [[<related page 1>]] — <one-line reason>
- [[<related page 2>]] — <one-line reason>

## Quick Revision Summary
| Key Point | Detail |
|-----------|--------|
| <point>   | <detail> |
```

RULES:
- Use wikilinks [[like this]] for any concept that deserves its own page
- For equations use LaTeX: $E = mc^2$ inline, $$...$$ for display
- Keep explanations precise, exam-focused
- If content contains multiple unrelated sub-topics, cover all of them under separate H3 headings
- Do NOT fabricate information not present in the source

Source content (topic: %s):
---
%s
---
"""

PROMPT_GAMSAT = """\
You are building an Obsidian GAMSAT question bank for a medical school student.

Transform the following raw GAMSAT-style practice material into structured \
individual question entries. If the source contains MULTIPLE questions, \
output ALL of them separated by a horizontal rule (---).

STRICT OUTPUT FORMAT for EACH question:

```markdown
---
title: "GAMSAT-<topic>-<sequential_hint>"
content_type: GAMSAT_question
topic: "<biochemistry topic>"
difficulty: <1-5>
answer: <A|B|C|D>
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, biochemistry, <topic_tag>]
---

## Stem
<question stem — full text>

## Options
- **A.** <option A>
- **B.** <option B>
- **C.** <option C>
- **D.** <option D>

## Answer & Rationale
**Correct: <letter>**

<step-by-step reasoning chain — explain WHY each distractor is wrong>

## Concept Link
This question tests: [[<relevant wiki page>]]

## Key Principle
> <one-sentence takeaway to remember>
```

RULES:
- Preserve ALL question text exactly
- If answer key is given in source, use it; if uncertain mark answer as "?"
- Reasoning chain must be logical and educational
- Keep distractors' explanations — they reinforce understanding

Source content (topic: %s):
---
%s
---
"""

PROMPT_PYTHON = """\
You are building an Obsidian wiki page for a bioinformatics Python project \
belonging to a biochemistry / medical student.

Transform the following Python code or project notes into a structured wiki page \
that connects the code to the underlying biochemistry concepts.

STRICT OUTPUT FORMAT:

```markdown
---
title: "<descriptive project title>"
content_type: python_bioinformatics
topic: "<biochemistry topic this code relates to>"
language: python
gamsat_relevance: <0.0-1.0>
difficulty: <1-5>
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [python, bioinformatics, biochemistry, <topic_tag>]
---

## Purpose
<2-3 sentences: what biological problem does this code solve?>

## Biochemical Background
<brief explanation of the biological concepts the code implements>
Link to: [[<relevant knowledge wiki page>]]

## Code Overview
```python
<cleaned/commented key code sections — not necessarily all code>
```

## How to Run
```bash
<run instructions if present in source>
```

## Key Functions / Algorithms
| Function | Input | Output | Biological Meaning |
|----------|-------|--------|--------------------|
| <fn>     | <in>  | <out>  | <meaning>          |

## Output Interpretation
<how to interpret results in biological context>

## Extensions / Ideas
- <possible extension 1>
- <possible extension 2>

## Related Wiki Pages
- [[<biochemistry concept page>]]
```

Source content (topic: %s):
---
%s
---
"""

PROMPT_GENERIC = """\
You are building an Obsidian wiki page for a biochemistry student.
Transform the following study material into a clean, structured wiki page.

Output ONLY markdown. Required sections: YAML frontmatter with title/topic/\
content_type/gamsat_relevance/difficulty/prolog_verified:false/\
contamination_score:0.0/wiki_status:draft/tags, then ## Overview, \
## Key Content (with H3 subsections), ## GAMSAT Relevance, ## Linked Concepts.
Use wikilinks [[like this]] and LaTeX equations where appropriate.

Source content (topic: %s):
---
%s
---
"""

CONTENT_TYPE_PROMPT = {
    "lecture_notes":      PROMPT_LECTURE,
    "textbook_chapter":   PROMPT_LECTURE,
    "summary_sheet":      PROMPT_LECTURE,
    "diagram_heavy":      PROMPT_LECTURE,
    "GAMSAT_questions":   PROMPT_GAMSAT,
    "practice_questions": PROMPT_GAMSAT,
    "python_code":        PROMPT_PYTHON,
    "python_bioinformatics": PROMPT_PYTHON,
    "other":              PROMPT_GENERIC,
}

# ----------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------

def clean_llm_output(text):
    """Strip outer markdown code fences if LLM wraps output."""
    text = text.strip()
    # Remove outer ```markdown ... ``` wrapper
    if text.startswith("```markdown"):
        text = text[len("```markdown"):].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
    elif text.startswith("```"):
        text = text[3:].strip()
        if text.endswith("```"):
            text = text[:-3].strip()
    return text


def safe_filename(stem):
    """Convert file stem to safe Obsidian filename."""
    stem = re.sub(r'[\\/:*?"<>|]', "_", stem)
    return stem[:80]


def read_converted(subdir, rel_path):
    """Read converted markdown, strip frontmatter, return content."""
    full = CONVERTED_ROOT / subdir / rel_path
    if not full.exists():
        # Try without subdir prefix (rel_path may already include subdir)
        full = CONVERTED_ROOT / rel_path
    if not full.exists():
        return ""
    try:
        with open(full, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        # Strip frontmatter
        if raw.startswith("---"):
            end = raw.find("---", 3)
            if end != -1:
                raw = raw[end + 3:].strip()
        return raw[:MAX_CHARS]
    except Exception:
        return ""


def call_llm(client, prompt, retry=MAX_RETRY):
    """Call GLM with retry."""
    for attempt in range(retry):
        try:
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.15,
                max_tokens=2048,
            )
            return resp.choices[0].message.content
        except Exception as e:
            if attempt < retry - 1:
                print("    [RETRY %d] %s" % (attempt + 1, str(e)[:60]))
                time.sleep(2 ** attempt)
            else:
                raise


def vault_path_for(entry):
    """Return vault subdirectory Path for a manifest entry."""
    topic    = entry.get("primary_topic", "other")
    subdir   = TOPIC_VAULT_MAP.get(topic, "00_misc")
    return VAULT_ROOT / subdir


def write_wiki_page(dst_dir, stem, content):
    """Write a wiki page, return the path written."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    out = dst_dir / (safe_filename(stem) + ".md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    return out


def load_checkpoint():
    if CHECKPOINT.exists():
        with open(CHECKPOINT, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()


def save_checkpoint(done_set):
    with open(CHECKPOINT, "w", encoding="utf-8") as f:
        json.dump(list(done_set), f)


# ----------------------------------------------------------------
# MOC GENERATION
# ----------------------------------------------------------------

MOC_SECTIONS = {
    "MOC_biomolecules":       ("01_biomolecules", "Biomolecules"),
    "MOC_metabolism":         ("02_metabolism",   "Metabolism"),
    "MOC_molecular_biology":  ("03_molecular_biology", "Molecular Biology"),
    "MOC_enzymology":         ("04_enzymology",   "Enzymology"),
    "MOC_cell_signaling":     ("05_cell_signaling","Cell Signaling"),
    "MOC_GAMSAT":             ("06_GAMSAT_bank",  "GAMSAT Bank"),
    "MOC_python":             ("07_python_bioinformatics", "Python Bioinformatics"),
}

def generate_mocs():
    """Scan vault and auto-generate Map of Content pages."""
    moc_dir = VAULT_ROOT / "00_MOC"
    moc_dir.mkdir(parents=True, exist_ok=True)

    all_links = []

    for moc_name, (section_dir, section_title) in MOC_SECTIONS.items():
        section_path = VAULT_ROOT / section_dir
        if not section_path.exists():
            continue

        pages = sorted(section_path.rglob("*.md"))
        links = []
        for p in pages:
            rel = p.relative_to(VAULT_ROOT)
            stem = p.stem
            subpath = str(rel.parent).replace("\\", "/")
            links.append("- [[%s/%s|%s]]" % (subpath, stem, stem.replace("_", " ")))
            all_links.append((section_title, stem, subpath))

        moc_content = (
            "---\n"
            "title: \"%s\"\n"
            "content_type: MOC\n"
            "wiki_status: auto_generated\n"
            "tags: [MOC, biochemistry]\n"
            "---\n\n"
            "# %s\n\n"
            "> Auto-generated Map of Content — %d pages\n\n"
            "## Pages\n\n"
            "%s\n"
        ) % (section_title, section_title, len(pages), "\n".join(links))

        out = moc_dir / (moc_name + ".md")
        with open(out, "w", encoding="utf-8") as f:
            f.write(moc_content)
        print("  [MOC] %s  (%d pages)" % (moc_name, len(pages)))

    # Master overview MOC
    overview_lines = ["# BioChemWiki — Master Index\n"]
    overview_lines.append("> Biochemistry wiki for Melbourne University course\n")
    overview_lines.append("> Auto-generated — do not edit manually\n\n")
    for moc_name, (_, title) in MOC_SECTIONS.items():
        overview_lines.append("## [[00_MOC/%s|%s]]" % (moc_name, title))
        # Count pages
        count = sum(1 for _ in (VAULT_ROOT / _).rglob("*.md")) if (VAULT_ROOT / _).exists() else 0
        overview_lines.append("> %d pages\n" % count)

    out = moc_dir / "MOC_overview.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(overview_lines))
    print("  [MOC] MOC_overview.md")


# ----------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------

def run():
    api_key = os.environ.get("ZHIPUAI_API_KEY", "")
    if not api_key:
        print("[ERROR] Set ZHIPUAI_API_KEY first.")
        return

    if not MANIFEST_FILE.exists():
        print("[ERROR] content_manifest.json not found. Run classify_content.py first.")
        return

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    client = ZhipuAI(api_key=api_key)
    done   = load_checkpoint()
    log    = {"success": [], "skipped": [], "failed": []}

    total = len(manifest)
    print("=" * 64)
    print("BioChemWiki Vault Builder")
    print("Vault : %s" % VAULT_ROOT)
    print("Total : %d entries  |  Already done: %d" % (total, len(done)))
    print("=" * 64)

    for idx, entry in enumerate(manifest, 1):
        file_key = entry.get("file", "")

        # Skip errored manifest entries
        if "error" in entry and "primary_topic" not in entry:
            print("  [SKIP-ERR] %s" % file_key)
            log["skipped"].append(file_key)
            continue

        # Checkpoint: skip already processed
        if file_key in done:
            print("  [DONE]  %d/%d  %s" % (idx, total, file_key))
            continue

        subdir   = entry.get("subdir", "")
        stem     = entry.get("file_stem", Path(file_key).stem)
        topic    = entry.get("primary_topic", "other")
        ctype    = entry.get("content_type",  "other")

        # Read source content
        content = read_converted(subdir, Path(file_key).name)
        if not content.strip():
            print("  [EMPTY] %d/%d  %s" % (idx, total, file_key))
            log["skipped"].append(file_key)
            done.add(file_key)
            save_checkpoint(done)
            continue

        # Select prompt
        prompt_tmpl = CONTENT_TYPE_PROMPT.get(ctype, PROMPT_GENERIC)
        prompt      = prompt_tmpl % (topic, content)

        print("  [BUILD] %d/%d  %-38s  [%s]" % (idx, total, str(file_key)[:38], ctype[:18]))

        try:
            raw_output = call_llm(client, prompt)
            wiki_md    = clean_llm_output(raw_output)

            if len(wiki_md) < 100:
                raise ValueError("LLM output too short (%d chars)" % len(wiki_md))

            dst_dir  = vault_path_for(entry)
            out_path = write_wiki_page(dst_dir, stem, wiki_md)

            rel_out = out_path.relative_to(VAULT_ROOT)
            print("    -> vault/%s  (%d chars)" % (rel_out, len(wiki_md)))
            log["success"].append({"src": file_key, "dst": str(rel_out)})
            done.add(file_key)
            save_checkpoint(done)

        except Exception as e:
            print("    [FAIL] %s" % str(e)[:80])
            log["failed"].append({"file": file_key, "error": str(e)[:120]})

        time.sleep(SLEEP_SEC)

    # ---- Generate MOCs ----
    print("\n[MOC] Generating Maps of Content...")
    generate_mocs()

    # ---- Save build log ----
    with open(BUILD_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)

    # ---- Summary ----
    print("\n" + "=" * 64)
    print("BUILD COMPLETE")
    print("=" * 64)
    print("  Success  : %d" % len(log["success"]))
    print("  Skipped  : %d" % len(log["skipped"]))
    print("  Failed   : %d" % len(log["failed"]))
    print("  Vault    : %s" % VAULT_ROOT)
    print("  Log      : %s" % BUILD_LOG)

    if log["failed"]:
        print("\nFAILED (re-run to retry via checkpoint):")
        for f in log["failed"]:
            print("  %s" % f["file"])


if __name__ == "__main__":
    run()
