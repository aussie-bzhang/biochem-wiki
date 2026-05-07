# repo_init.py
# Initialize biochem-wiki GitHub repository structure
# Copies all pipeline scripts to correct locations
# Creates environment.yml, .gitignore, pipeline/__init__.py
#
# Run ONCE from: F:\LLM wiki\GitHub - bio-chemitry\
# ASCII-only, GBK-safe

import os
import shutil
from pathlib import Path

REPO_ROOT = Path(r"F:\LLM wiki\GitHub - bio-chemitry")

# ----------------------------------------------------------------
# DIRECTORY STRUCTURE
# ----------------------------------------------------------------
DIRS = [
    "vault/_meta",
    "pipeline",
    "rules",
    "tests",
    ".github/workflows",
    "docs",
]

# ----------------------------------------------------------------
# PIPELINE SCRIPTS TO COPY  (source_name, dest_in_pipeline)
# All scripts assumed to be in REPO_ROOT currently
# ----------------------------------------------------------------
PIPELINE_SCRIPTS = [
    "scan_raw.py",
    "convert_raw_to_md.py",
    "classify_content.py",
    "vault_builder.py",
    "fix_vault.py",
    "prolog_verifier.py",
]

# ----------------------------------------------------------------
# .gitignore
# ----------------------------------------------------------------
GITIGNORE = """\
# Python
__pycache__/
*.py[cod]
*.pyo
.env
.venv/
*.egg-info/

# Anaconda / Jupyter
.ipynb_checkpoints/
*.ipynb

# Secrets
*.key
.env
zhipuai_key.txt

# Raw materials (large, not for public repo)
raw/
converted_md/

# Build artifacts
vault_checkpoint.json
vault_build_log.json
fix_log.json
conversion_log.json

# OS
.DS_Store
Thumbs.db
desktop.ini

# Obsidian internals
.obsidian/workspace
.obsidian/workspace.json
.obsidian/plugins/*/data.json
"""

# ----------------------------------------------------------------
# environment.yml
# ----------------------------------------------------------------
ENVIRONMENT_YML = """\
name: biochem-wiki
channels:
  - defaults
  - conda-forge
dependencies:
  - python=3.11
  - pip
  - pip:
    - zhipuai>=2.0.0
    - markitdown>=0.1.5
    - pathlib
"""

# ----------------------------------------------------------------
# GitHub Actions CI
# ----------------------------------------------------------------
CI_WORKFLOW = """\
name: BioChemWiki Quality Check

on:
  push:
    paths:
      - 'vault/**'
      - 'rules/**'
      - 'pipeline/**'
  pull_request:

jobs:
  verify:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Install SWI-Prolog
        run: |
          sudo apt-get update -qq
          sudo apt-get install -y swi-prolog

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install Python dependencies
        run: pip install zhipuai markitdown

      - name: Run Prolog KB self-test
        run: |
          swipl -q -g "consult('rules/biochemistry.pl'), run_all_checks, halt."

      - name: Run Prolog vault scan
        env:
          ZHIPUAI_API_KEY: ${{ secrets.ZHIPUAI_API_KEY }}
        run: |
          python pipeline/prolog_verifier.py

      - name: Check health score
        run: |
          python -c "
          import json, sys
          try:
              r = json.load(open('vault/_meta/prolog_report.json'))
              score = r.get('health_score', 0)
              print('Health score: %.3f' % score)
              fails = r.get('FAIL', 0)
              if fails > 5:
                  print('FAIL: %d verification failures exceed threshold' % fails)
                  sys.exit(1)
              print('OK')
          except FileNotFoundError:
              print('No report yet - skipping')
          "

      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: prolog-verification-report
          path: vault/_meta/prolog_report.json
"""

# ----------------------------------------------------------------
# pipeline/__init__.py
# ----------------------------------------------------------------
PIPELINE_INIT = """\
# BioChemWiki Pipeline
# Formal biochemistry wiki with Prolog verification
__version__ = '1.0.0'
"""

# ----------------------------------------------------------------
# tests/test_prolog_rules.py
# ----------------------------------------------------------------
TEST_PROLOG = """\
# test_prolog_rules.py
# pytest suite for Prolog knowledge base
# Run: pytest tests/

import subprocess
import sys
from pathlib import Path

SWIPL   = r"C:\\Program Files\\swipl\\bin\\swipl.exe"
KB_PATH = str(Path("rules/biochemistry.pl").resolve()).replace("\\\\", "/")

def run_prolog_goal(goal):
    full = "consult('%s'), (%s -> true ; true), halt." % (KB_PATH, goal)
    proc = subprocess.run(
        [SWIPL, "-q", "-g", full],
        capture_output=True, text=True, timeout=15
    )
    return proc.stdout + proc.stderr

def test_kb_loads():
    out = run_prolog_goal("true")
    assert "ERROR" not in out

def test_glycolysis_reactions():
    out = run_prolog_goal(
        "verify_reaction(test, hexokinase, glucose, glucose_6p)"
    )
    assert "[PASS]" in out

def test_pfk1_inhibited_by_atp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, atp, inhibits)"
    )
    assert "[PASS]" in out

def test_pfk1_activated_by_amp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, amp, activates)"
    )
    assert "[PASS]" in out

def test_pfk1_activated_by_f26bp():
    out = run_prolog_goal(
        "verify_regulation(test, pfk1, fructose_26bp, activates)"
    )
    assert "[PASS]" in out

def test_hexokinase_product_inhibition():
    out = run_prolog_goal(
        "verify_regulation(test, hexokinase, glucose_6p, inhibits)"
    )
    assert "[PASS]" in out

def test_pfk1_irreversible():
    out = run_prolog_goal(
        "check_thermodynamics(test, pfk1, claimed_irreversible)"
    )
    assert "[PASS]" in out

def test_pgi_reversible():
    out = run_prolog_goal(
        "check_thermodynamics(test, pgi, claimed_reversible)"
    )
    assert "[PASS]" in out

def test_competitive_inhibition_km():
    out = run_prolog_goal(
        "inhibition_effect(competitive, km, X), X = increases"
    )
    assert "ERROR" not in out

def test_noncompetitive_vmax():
    out = run_prolog_goal(
        "inhibition_effect(noncompetitive, vmax, X), X = decreases"
    )
    assert "ERROR" not in out

def test_atp_yield_modern():
    out = run_prolog_goal(
        "atp_yield_fact(glucose_complete_oxidation, Y, _), Y =:= 30"
    )
    assert "ERROR" not in out

def test_tca_reactions():
    out = run_prolog_goal(
        "verify_reaction(test, citrate_synthase, acetyl_coa, citrate)"
    )
    assert "[PASS]" in out

def test_full_self_check():
    out = run_prolog_goal("run_all_checks")
    assert "[FAIL]" not in out
    assert "All checks complete" in out
"""

# ----------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------
def run():
    print("=" * 60)
    print("biochem-wiki Repository Initializer")
    print("Root: %s" % REPO_ROOT)
    print("=" * 60)

    # 1. Create directories
    print("\n[1] Creating directory structure...")
    for d in DIRS:
        p = REPO_ROOT / d
        p.mkdir(parents=True, exist_ok=True)
        print("  mkdir %s" % d)

    # 2. Copy pipeline scripts
    print("\n[2] Copying pipeline scripts...")
    for script in PIPELINE_SCRIPTS:
        src = REPO_ROOT / script
        dst = REPO_ROOT / "pipeline" / script
        if src.exists():
            shutil.copy2(src, dst)
            print("  [COPY] %s -> pipeline/%s" % (script, script))
        else:
            print("  [SKIP] %s not found in root" % script)

    # 3. Write config files
    print("\n[3] Writing config files...")

    def write(rel_path, content, mode="w"):
        p = REPO_ROOT / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, mode, encoding="utf-8") as f:
            f.write(content)
        print("  [WRITE] %s" % rel_path)

    write(".gitignore",                              GITIGNORE)
    write("environment.yml",                         ENVIRONMENT_YML)
    write(".github/workflows/wiki_quality_check.yml",CI_WORKFLOW)
    write("pipeline/__init__.py",                    PIPELINE_INIT)
    write("tests/test_prolog_rules.py",              TEST_PROLOG)
    write("tests/__init__.py",                       "")

    # 4. Verify README exists
    readme = REPO_ROOT / "README.md"
    if readme.exists():
        print("  [OK]    README.md already present")
    else:
        print("  [WARN]  README.md not found — copy it to %s" % REPO_ROOT)

    # 5. Verify Prolog KB exists
    kb = REPO_ROOT / "rules" / "biochemistry.pl"
    if kb.exists():
        print("  [OK]    rules/biochemistry.pl present")
    else:
        print("  [WARN]  rules/biochemistry.pl missing")

    print("\n" + "=" * 60)
    print("DONE — repository structure ready")
    print("=" * 60)
    print("""
Next steps:
  1. cd "F:\\LLM wiki\\GitHub - bio-chemitry"
  2. git init
  3. git add .
  4. git commit -m "Initial commit: biochem-wiki v1.0"
  5. Create repo on GitHub: https://github.com/new  (name: biochem-wiki)
  6. git remote add origin https://github.com/YOUR_USERNAME/biochem-wiki.git
  7. git push -u origin main
""")


if __name__ == "__main__":
    run()
