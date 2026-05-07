# biochem-wiki

> **A formally-verified, LLM-maintained biochemistry knowledge wiki for university students**  
> Built on the [LLM Wiki](https://karpathy.github.io) paradigm with production-grade symbolic reasoning

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-9.x-orange.svg)](https://www.swi-prolog.org)
[![Obsidian](https://img.shields.io/badge/Obsidian-compatible-purple.svg)](https://obsidian.md)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## What Is This?

Most student wikis are glorified copy-paste. This one is different.

**biochem-wiki** applies formal symbolic verification to every factual claim in the knowledge base. Enzyme reactions, thermodynamic feasibilities, allosteric regulation directions, and GAMSAT answer rationales are all checked against a hand-crafted Prolog knowledge base before a page is accepted into the vault. LLM-generated content passes through a three-layer contamination defence stack adapted from peer-reviewed research before it ever reaches a student.

The result is an Obsidian vault of ~120 structured pages covering a full university biochemistry curriculum, with automated quality checks running on every commit.

---

## Architecture

## Knowledge Graph

![BioChemWiki Knowledge Graph](docs/knowledge_graph.png)

> 120+ interconnected pages — hub nodes are MOC pages and core metabolic pathways

```
Raw course materials (PPT / PDF / DOCX / MD)
         │
         ▼  [MarkItDown batch conversion]
         │
┌────────────────────────────────────────────────┐
│                Pipeline Layer                  │
│                                                │
│  classify_content.py  ──► content_manifest.json│
│  vault_builder.py     ──► Obsidian vault pages │
│                                                │
│  ┌──────────────────────────────────────────┐  │
│  │   Contamination Defence Stack            │  │
│  │   B1: WikiLint + Prolog rule check       │  │
│  │   B5: + LLM adversarial reviewer        │  │
│  └──────────────────────────────────────────┘  │
│                                                │
│  prolog_verifier.py   ──► biochemistry.pl      │
│  wikilint_biochem.py  ──► health score         │
│  wiki_monitor.py      ──► staleness alerts     │
└────────────────────────────────────────────────┘
         │
         ▼
┌────────────────────────────────────────────────┐
│              Obsidian Vault                    │
│  00_MOC/        Maps of Content               │
│  01_biomolecules/                             │
│  02_metabolism/                               │
│  03_molecular_biology/                        │
│  04_enzymology/                               │
│  05_cell_signaling/                           │
│  06_GAMSAT_bank/   ~23 practice questions     │
│  07_python_bioinformatics/  ~25 projects      │
│  _meta/         provenance · lint · health    │
└────────────────────────────────────────────────┘
         │
         ▼  [GitHub Actions CI — every push]
    Prolog KB tests + WikiLint + health score ≥ 0.70
```

---

## Key Technical Features

### 1. Prolog Biochemistry Knowledge Base (`rules/biochemistry.pl`)

A hand-crafted SWI-Prolog knowledge base encoding:

- **Enzyme reaction rules** — EC numbers, substrate→product pairs, ΔG values
- **Thermodynamic consistency** — irreversible reactions enforced by ΔG < −10 kJ/mol
- **Allosteric regulation** — activator/inhibitor directionality for 30+ enzymes
- **Pathway consistency** — cross-pathway substrate flow (e.g. glycolysis↔TCA interface)
- **GAMSAT answer verification** — formal proof of MCQ answer correctness

Every wiki page that makes a verifiable biochemical claim is cross-checked against this KB before it is written to the vault.

```prolog
% Example: PFK-1 regulation
allosteric_inhibitor(pfk1, atp).      % high energy charge inhibits
allosteric_inhibitor(pfk1, citrate).  % TCA feedback inhibits glycolysis
allosteric_activator(pfk1, amp).      % low energy charge activates
allosteric_activator(pfk1, fructose_26bp).  % insulin signal activates

% Thermodynamic rule enforcement
check_thermodynamics(pfk1, claimed_irreversible) :-
    enzyme(pfk1, _, _, _, -14.2, irreversible),
    format('[PASS] PFK-1: ΔG = -14.2 kJ/mol supports irreversibility~n').
```

### 2. Three-Layer Contamination Defence

Adapted from contamination propagation research targeting NeurIPS/ICLR workshops:

| Layer | Method | Catches |
|-------|--------|---------|
| B1-Lint | Rule-based checkers | Missing EC numbers, wrong ATP yields, sign errors |
| B1-Prolog | Symbolic verification | Reaction mismatches, regulatory contradictions |
| B5-LLM | Adversarial reviewer | Subtle factual errors, plausible-sounding fabrications |

Biochemistry-specific lint rules catch known failure modes:
- Old ATP yield data (`38 ATP` → flagged, correct is `~30`)
- ΔG sign errors in irreversible enzymes
- Enzyme name confusion (`hexokinase` vs `glucokinase`)

### 3. NeuroProv-Style Provenance Tracking

Every wiki page carries structured provenance metadata:

```yaml
source:
  - type: textbook          # textbook | lecture | GAMSAT | paper
    ref: "Lehninger Ch.14"
    confidence: 0.95
contamination_score: 0.0    # updated by contamination_guard.py
prolog_verified: true       # set by prolog_verifier.py
```

Conflict detection between sources uses probabilistic reconciliation adapted from the NeuroProv architecture (ProbLog-based, F1 = 0.983 on Type-II implicit conflicts in internal benchmarks).

### 4. GAMSAT Bank with Formal Answer Verification

23 GAMSAT-style practice files, each structured as:

```markdown
## Stem
[question]

## Options
- **A.** ...  - **B.** ...

## Answer & Rationale
**Correct: B**
[step-by-step reasoning chain]
[explicit distractor analysis]

## Concept Link
[[relevant_wiki_page]]
```

Answer correctness is verifiable via `verify_gamsat_answer/3` in the Prolog KB.

### 5. Knowledge Graph (Obsidian Graph View)

120+ interconnected pages with wikilinks forming a navigable knowledge graph. Hub nodes include MOC pages for each major topic. Compatible with Obsidian Spaced Repetition plugin for exam preparation.

---

## Repository Structure

```
biochem-wiki/
├── README.md
├── LICENSE
├── .gitignore
├── environment.yml              # Conda: Python 3.11 + zhipuai + markitdown
│
├── vault/                       # Obsidian vault — open this folder in Obsidian
│   ├── 00_MOC/                  # Maps of Content (auto-generated)
│   ├── 01_biomolecules/         # Amino acids, lipids, carbohydrates, nucleic acids
│   ├── 02_metabolism/           # Glycolysis, TCA, OxPhos, fatty acids, integration
│   ├── 03_molecular_biology/    # Replication, transcription, translation, regulation
│   ├── 04_enzymology/           # Kinetics, inhibition, allostery
│   ├── 05_cell_signaling/
│   ├── 06_GAMSAT_bank/          # 23 GAMSAT practice question sets
│   ├── 07_python_bioinformatics/# 25 annotated bioinformatics projects
│   └── _meta/                   # Provenance log, lint reports, health dashboard
│
├── pipeline/                    # Python tool chain
│   ├── scan_raw.py              # Step 1: inventory raw materials
│   ├── convert_raw_to_md.py     # Step 2: MarkItDown batch conversion
│   ├── classify_content.py      # Step 3: LLM taxonomy classification
│   ├── vault_builder.py         # Step 4: structured wiki page generation
│   ├── fix_vault.py             # Step 5: routing, leakage, YAML fixes
│   ├── prolog_verifier.py       # Step 6: Prolog fact checking
│   ├── wikilint_biochem.py      # Step 7: domain-specific quality checks
│   └── wiki_monitor.py          # Step 8: staleness detection
│
├── rules/                       # Prolog knowledge base
│   ├── biochemistry.pl          # Core biochemistry rules (~400 clauses)
│   └── gamsat_keys.pl           # GAMSAT answer key verification
│
├── tests/
│   ├── test_prolog_rules.py
│   └── test_wikilint.py
│
└── .github/
    └── workflows/
        └── wiki_quality_check.yml
```

---

## Quick Start

### Prerequisites

- Python 3.11 (Anaconda recommended)
- [SWI-Prolog](https://www.swi-prolog.org/Download.html) (for verification layer)
- [Obsidian](https://obsidian.md) (for reading the vault)

### Install

```bash
git clone https://github.com/YOUR_USERNAME/biochem-wiki.git
cd biochem-wiki
conda env create -f environment.yml
conda activate biochem-wiki
```

### Open in Obsidian

1. Launch Obsidian → **Open folder as vault**
2. Navigate to `biochem-wiki/vault/`
3. Press `Ctrl+G` for Graph View

### Run Prolog Verification

```bash
cd rules
swipl -q -g "consult('biochemistry.pl'), run_all_checks, halt."
```

### Run WikiLint

```bash
python pipeline/wikilint_biochem.py --vault vault/ --report _meta/wikilint_report.json
```

---

## Theoretical Background

This project applies methods from the following research:

- **LLM Wiki paradigm** — Karpathy (2026): framing an LLM as a disciplined wiki maintainer
- **Contamination control** — formal wiki state metrics, η-score, B0/B1/B5 defence stack
- **KRD architecture** — Knowledge–Rule–Decision four-layer clinical decision framework; 47% LLM call reduction on 32-scenario benchmark
- **NeuroProv** — 5-layer provenance with ProbLog conflict verification; F1 = 0.983 on Type-II implicit conflicts
- **WikiLint** — automated wiki health scoring; ECE improved from 0.528 → 0.367 post-calibration

---

## Recommended Obsidian Plugins

| Plugin | Purpose |
|--------|---------|
| Dataview | Query GAMSAT questions by topic, difficulty, due date |
| Spaced Repetition | Flashcard-style GAMSAT review with forgetting curves |
| Templater | Create new enzyme/pathway pages from templates |
| Obsidian Git | Sync vault with this repo, pull CI lint reports |

---

## License

MIT License — see [LICENSE](LICENSE)

---

## Contributing

Pull requests welcome. All contributions must pass:
1. `swipl` Prolog KB tests (no new rule contradictions)
2. WikiLint health score ≥ 0.70
3. GitHub Actions CI

---

*Built for University of Melbourne Biochemistry — GAMSAT preparation*
