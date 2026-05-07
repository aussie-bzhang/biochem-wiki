# fix_vault.py
# One-pass fix for three vault issues:
#   1. ROUTING  - Move GAMSAT/Python files to correct directories
#   2. LEAKAGE  - Strip raw source content appended to Python pages
#   3. YAML     - Close unclosed frontmatter blocks in GAMSAT pages
#   4. EMPTY    - Remove empty H2 sections in lecture notes
#
# Run ONCE after vault_builder.py completes.
# No API calls needed.
#
# ASCII-only, GBK-safe

import json
import re
import shutil
from pathlib import Path
from collections import defaultdict

VAULT_ROOT     = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault")
MANIFEST_FILE  = Path(r"F:\LLM wiki\GitHub - bio-chemitry\content_manifest.json")
BUILD_LOG      = Path(r"F:\LLM wiki\GitHub - bio-chemitry\vault_build_log.json")
FIX_LOG        = Path(r"F:\LLM wiki\GitHub - bio-chemitry\fix_log.json")

# content_type -> forced vault directory (overrides topic-based routing)
CONTENT_TYPE_OVERRIDE = {
    "GAMSAT_questions":      "06_GAMSAT_bank",
    "practice_questions":    "06_GAMSAT_bank",
    "python_code":           "07_python_bioinformatics",
    "python_bioinformatics": "07_python_bioinformatics",
}

# Patterns that indicate leaked source content
LEAK_PATTERNS = [
    r"\nSource content \(topic:",
    r"\n---\n# [^\n]+Chapter",
    r"\n---\n## Overview: Three Programming",
    r"\n---\n\*\*Course:\*\*",
    r"\n```\s*\nSource content",
    r"\nSource content \(",
]

# Empty H2 sections (heading with no content before next heading or EOF)
EMPTY_SECTION_RE = re.compile(
    r"^## [^\n]+\n+(?=## |\Z)",
    re.MULTILINE
)

# ----------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return None

def write_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def fix_yaml_frontmatter(content):
    """
    Ensure YAML frontmatter blocks are properly closed with ---.
    Handles multi-question GAMSAT files where each block needs proper closing.
    """
    lines = content.split("\n")
    result = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Detect YAML frontmatter open (--- at start of block)
        if line.strip() == "---":
            result.append(line)
            i += 1
            # Consume YAML lines
            in_yaml = True
            yaml_lines = []
            while i < len(lines):
                l = lines[i]
                if l.strip() == "---":
                    # Proper close found
                    yaml_lines.append(l)
                    in_yaml = False
                    i += 1
                    break
                elif l.startswith("## ") or l.startswith("# "):
                    # Heading found without closing --- : inject close
                    yaml_lines.append("---")
                    in_yaml = False
                    break
                else:
                    yaml_lines.append(l)
                    i += 1
            result.extend(yaml_lines)
            continue
        result.append(line)
        i += 1
    return "\n".join(result)

def strip_source_leakage(content):
    """Remove raw source content appended after wiki page content."""
    original_len = len(content)
    for pattern in LEAK_PATTERNS:
        match = re.search(pattern, content)
        if match:
            content = content[:match.start()].rstrip() + "\n"
            break
    stripped = len(content) < original_len - 50
    return content, stripped

def remove_empty_sections(content):
    """Remove H2 sections that have no content."""
    cleaned = EMPTY_SECTION_RE.sub("", content)
    return cleaned, cleaned != content

def split_gamsat_questions(content, stem_path):
    """
    If a GAMSAT file has multiple questions separated by ---,
    split into individual files. Returns list of (filename, content) tuples.
    """
    # Split on horizontal rules that separate questions
    # Pattern: a line with just --- between two YAML blocks
    blocks = re.split(r"\n---\n(?=---\n)", content)
    blocks = [b.strip() for b in blocks if b.strip()]

    if len(blocks) <= 1:
        return [(stem_path.stem, content)]

    results = []
    for idx, block in enumerate(blocks, 1):
        # Extract title from YAML if present
        title_match = re.search(r'^title:\s*"?([^"\n]+)"?', block, re.MULTILINE)
        if title_match:
            title = title_match.group(1).strip()
            # Make safe filename from title
            safe = re.sub(r'[\\/:*?"<>| ]', "_", title)[:60]
            fname = "%s_%02d_%s" % (stem_path.stem, idx, safe)
        else:
            fname = "%s_%02d" % (stem_path.stem, idx)

        # Ensure block has proper YAML
        block = fix_yaml_frontmatter(block)
        results.append((fname, block))

    return results

# ----------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------

def run():
    if not MANIFEST_FILE.exists():
        print("[ERROR] content_manifest.json not found.")
        return

    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # Build lookup: file_stem -> manifest entry
    stem_to_entry = {}
    for entry in manifest:
        stem = entry.get("file_stem", "")
        if stem:
            stem_to_entry[stem] = entry

    log = {
        "routed":   [],
        "leaked":   [],
        "yaml_fix": [],
        "empty_rm": [],
        "split":    [],
        "errors":   [],
    }

    print("=" * 64)
    print("BioChemWiki Vault Fixer")
    print("Vault: %s" % VAULT_ROOT)
    print("=" * 64)

    # Walk every .md file in vault (except MOC and _meta)
    all_md = [
        p for p in VAULT_ROOT.rglob("*.md")
        if "00_MOC" not in str(p) and "_meta" not in str(p)
    ]

    print("\nScanning %d vault pages...\n" % len(all_md))

    for fpath in sorted(all_md):
        stem   = fpath.stem
        entry  = stem_to_entry.get(stem, {})
        ctype  = entry.get("content_type", "")
        rel    = fpath.relative_to(VAULT_ROOT)

        content = read_file(fpath)
        if content is None:
            log["errors"].append(str(rel))
            continue

        changed  = False
        messages = []

        # ---- FIX 1: ROUTING ----
        forced_dir = CONTENT_TYPE_OVERRIDE.get(ctype, "")
        if forced_dir:
            correct_dir = VAULT_ROOT / forced_dir
            if fpath.parent != correct_dir:
                # Need to move this file
                correct_dir.mkdir(parents=True, exist_ok=True)
                new_path = correct_dir / fpath.name
                # Handle name collision
                if new_path.exists() and new_path != fpath:
                    new_path = correct_dir / (fpath.stem + "_moved.md")

                # For GAMSAT: optionally split multi-question files
                if ctype in ("GAMSAT_questions", "practice_questions"):
                    splits = split_gamsat_questions(content, fpath)
                    if len(splits) > 1:
                        # Write individual question files
                        for qname, qcontent in splits:
                            q_path = correct_dir / (qname + ".md")
                            write_file(q_path, qcontent)
                        fpath.unlink()
                        messages.append("SPLIT->%d questions in %s" % (len(splits), forced_dir))
                        log["split"].append(str(rel))
                        log["routed"].append(str(rel))
                        print("  [SPLIT+ROUTE] %-40s -> %d files in %s" % (
                            str(rel)[:40], len(splits), forced_dir))
                        continue
                    else:
                        shutil.move(str(fpath), str(new_path))
                        fpath = new_path
                        content = read_file(fpath)
                        messages.append("ROUTED->%s" % forced_dir)
                        log["routed"].append(str(rel))
                        print("  [ROUTE] %-45s -> %s" % (str(rel)[:45], forced_dir))
                else:
                    shutil.move(str(fpath), str(new_path))
                    fpath   = new_path
                    content = read_file(fpath)
                    messages.append("ROUTED->%s" % forced_dir)
                    log["routed"].append(str(rel))
                    print("  [ROUTE] %-45s -> %s" % (str(rel)[:45], forced_dir))

        # ---- FIX 2: SOURCE LEAKAGE ----
        content, was_leaked = strip_source_leakage(content)
        if was_leaked:
            changed = True
            messages.append("LEAK_STRIPPED")
            log["leaked"].append(str(rel))
            print("  [LEAK]  %-55s stripped" % str(rel)[:55])

        # ---- FIX 3: YAML FRONTMATTER ----
        fixed_yaml = fix_yaml_frontmatter(content)
        if fixed_yaml != content:
            content = fixed_yaml
            changed = True
            messages.append("YAML_CLOSED")
            log["yaml_fix"].append(str(rel))
            print("  [YAML]  %-55s fixed" % str(rel)[:55])

        # ---- FIX 4: EMPTY SECTIONS ----
        cleaned, had_empty = remove_empty_sections(content)
        if had_empty:
            content = cleaned
            changed = True
            messages.append("EMPTY_RM")
            log["empty_rm"].append(str(rel))
            print("  [EMPTY] %-55s cleaned" % str(rel)[:55])

        if changed:
            write_file(fpath, content)

    # ---- REGENERATE MOCs ----
    print("\n[MOC] Regenerating Maps of Content...")
    regenerate_mocs()

    # ---- SAVE LOG ----
    with open(FIX_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 64)
    print("FIX COMPLETE")
    print("=" * 64)
    print("  Routed (moved to correct dir) : %d" % len(log["routed"]))
    print("  Source leakage stripped       : %d" % len(log["leaked"]))
    print("  YAML frontmatter fixed        : %d" % len(log["yaml_fix"]))
    print("  Empty sections removed        : %d" % len(log["empty_rm"]))
    print("  Multi-question files split    : %d" % len(log["split"]))
    print("  Errors                        : %d" % len(log["errors"]))
    print("  Fix log -> %s" % FIX_LOG)

# ----------------------------------------------------------------
# MOC REGENERATION
# ----------------------------------------------------------------

MOC_SECTIONS = {
    "MOC_biomolecules":      ("01_biomolecules",          "Biomolecules"),
    "MOC_metabolism":        ("02_metabolism",            "Metabolism"),
    "MOC_molecular_biology": ("03_molecular_biology",     "Molecular Biology"),
    "MOC_enzymology":        ("04_enzymology",            "Enzymology"),
    "MOC_cell_signaling":    ("05_cell_signaling",        "Cell Signaling"),
    "MOC_GAMSAT":            ("06_GAMSAT_bank",           "GAMSAT Bank"),
    "MOC_python":            ("07_python_bioinformatics", "Python Bioinformatics"),
}

def regenerate_mocs():
    moc_dir = VAULT_ROOT / "00_MOC"
    moc_dir.mkdir(parents=True, exist_ok=True)

    overview_lines = [
        "---",
        "title: BioChemWiki Master Index",
        "content_type: MOC",
        "wiki_status: auto_generated",
        "tags: [MOC, biochemistry]",
        "---",
        "",
        "# BioChemWiki — Master Index",
        "",
        "> University of Melbourne Biochemistry",
        "",
    ]

    for moc_name, (section_dir, section_title) in MOC_SECTIONS.items():
        section_path = VAULT_ROOT / section_dir
        if not section_path.exists():
            continue

        pages = sorted(section_path.rglob("*.md"))
        links = []
        for p in pages:
            rel     = p.relative_to(VAULT_ROOT)
            subpath = str(rel.parent).replace("\\", "/")
            stem    = p.stem
            display = stem.replace("_", " ")
            links.append("- [[%s/%s|%s]]" % (subpath, stem, display))

        moc_content = "\n".join([
            "---",
            "title: \"%s\"" % section_title,
            "content_type: MOC",
            "wiki_status: auto_generated",
            "tags: [MOC, biochemistry]",
            "---",
            "",
            "# %s" % section_title,
            "",
            "> %d pages" % len(pages),
            "",
            "## Pages",
            "",
        ] + links + [""])

        out = moc_dir / (moc_name + ".md")
        write_file(out, moc_content)
        print("  [MOC] %-30s %d pages" % (moc_name, len(pages)))

        # Add to overview
        overview_lines.append("## [[00_MOC/%s|%s]]" % (moc_name, section_title))
        overview_lines.append("> %d pages" % len(pages))
        overview_lines.append("")

    write_file(moc_dir / "MOC_overview.md", "\n".join(overview_lines))
    print("  [MOC] MOC_overview.md")


if __name__ == "__main__":
    run()
