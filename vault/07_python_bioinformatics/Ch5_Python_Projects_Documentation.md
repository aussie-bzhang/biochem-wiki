---
title: "Quantitative Protein–Ligand Binding Explorer"
content_type: python_bioinformatics
topic: "Protein–Ligand Binding Equilibria"
language: python
gamsat_relevance: 0.8
difficulty: 3
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [python, bioinformatics, biochemistry, protein_ligand_binding]
---

## Purpose
This code provides a quantitative toolset for exploring protein–ligand binding equilibria, including the calculation of dissociation constants (Kd and Ka), fractional saturation, and the effects of cooperativity, pH, and BPG on oxygen binding to hemoglobin.

## Biochemical Background
The code implements concepts from biochemistry, particularly focusing on protein–ligand binding equilibria, oxygen transport by hemoglobin, and the regulatory mechanisms that affect oxygen delivery. Key concepts include dissociation constants, fractional saturation, the Hill equation, the Bohr effect, and BPG regulation.

Link to: [[Protein–Ligand Binding Equilibria]]

## Code Overview
```python
def fractional_saturation(L, Kd):
    return L / (Kd + L)
# Additional core functions would be listed here
```

## How to Run
```bash
python project1_binding_explorer.py
```

## Key Functions / Algorithms
| Function | Input | Output | Biological Meaning |
|----------|-------|--------|--------------------|
| `fractional_saturation(L, Kd)` | Ligand concentration (L), Dissociation constant (Kd) | Fractional saturation (Y) | Calculates the fraction of protein sites bound by ligand at a given ligand concentration. |
| <Additional functions> | <Inputs> | <Outputs> | <Biological meanings> |

## Output Interpretation
The outputs from the code, such as fractional saturation and dissociation constants, provide insights into the binding affinity and cooperativity of proteins. These results can be used to understand the physiological implications of protein–ligand interactions in oxygen transport and other biochemical processes.

## Extensions / Ideas
- Implement a user interface to interactively explore the effects of different parameters on binding equilibria.
- Integrate the model with experimental data to validate the predictions.

## Related Wiki Pages
- [[Oxygen Transport by Hemoglobin]]
- [[Protein–Ligand Binding]]
```
