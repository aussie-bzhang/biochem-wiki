---
title: "Polysaccharide Conformation Simulator"
content_type: python_bioinformatics
topic: "Carbohydrates & Glycobiology"
language: python
gamsat_relevance: 0.8
difficulty: 3
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [python, bioinformatics, biochemistry, carbohydrates, glycobiology]
---

## Purpose
This code simulates the conformational differences between α- and β-linked polysaccharides, exploring how stereochemical differences in glycosidic bonds lead to distinct 3D architectures in starch and cellulose.

## Biochemical Background
The 3D shape of a polysaccharide is determined by dihedral angles at each glycosidic bond. The Φ (phi) and Ψ (psi) angles dictate the orientation of the sugar rings and the backbone conformation. α- and β-linkages result in different conformations, affecting the physical properties of the polysaccharide. 
Link to: [[Carbohydrate Conformation]]

## Code Overview
```python
def build_chain(n, phi, psi, pos0=None, F0=None):
    for i in range(1, n):
        F = F @ Rz(phi) @ Rx(psi)
        p = p + BOND * F[:, 0]
```

## How to Run
```bash
python project1_polysaccharide_conformation.py
```

## Key Functions / Algorithms
| Function | Input | Output | Biological Meaning |
|----------|-------|--------|--------------------|
| build_chain | Number of residues, phi, psi angles, initial position and frame | Polysaccharide chain coordinates | Simulates the conformation of the polysaccharide based on glycosidic bond angles |
| chain_stats | Chain coordinates | Geometry statistics | Computes end-to-end distance, extension per residue, compaction, and mean radius of the chain |

## Output Interpretation
The output visualizes the 3D structures of α- and β-linked polysaccharides and provides geometry statistics that can be used to compare the compactness and extension of the chains.

## Extensions / Ideas
- Introduce different types of glycosidic linkages and observe their effects on conformation.
- Simulate the effect of branching on polysaccharide structure.

## Related Wiki Pages
- [[Carbohydrate Conformation]]
- [[Polysaccharide Structure]]