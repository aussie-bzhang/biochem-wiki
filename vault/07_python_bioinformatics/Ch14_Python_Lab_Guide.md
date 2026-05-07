---
title: "Glycolysis Kinetic Pathway Simulator"
content_type: python_bioinformatics
topic: "Glycolysis, Enzyme Kinetics, Allosteric Regulation"
language: python
gamsat_relevance: 0.8
difficulty: 4
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [python, bioinformatics, biochemistry, enzyme_kinetics, glycolysis]
---

## Purpose
This code simulates the glycolytic pathway using Michaelis-Menten kinetics with allosteric regulation to observe the dynamics of metabolite concentrations, ATP, and NADH under various conditions.

## Biochemical Background
The glycolytic pathway is a central metabolic process that converts glucose into pyruvate, producing ATP and NADH. The code implements the Michaelis-Menten equation for enzyme kinetics and allosteric regulation, which is crucial for understanding enzyme behavior under different physiological conditions.

Link to: [[Glycolysis]]

## Code Overview
```python
class Enzyme:
    def __init__(self, km, vmax, regulators):
        self.km = km
        self.vmax = vmax
        self.regulators = regulators

    def rate(self, substrate_concentration):
        return self.vmax * substrate_concentration / (self.km + substrate_concentration)

def build_glycolysis_pathway():
    # Define enzymes with their respective Km, Vmax, and regulators
    # ...

def run_simulation():
    # Implement Euler method ODE integration for the glycolytic pathway
    # ...
```

## How to Run
```bash
python project1_glycolysis_simulator.py
```

## Key Functions / Algorithms
| Function | Input | Output | Biological Meaning |
|----------|-------|--------|--------------------|
| Enzyme   | Km, Vmax, regulators | Rate of reaction | Describes the enzyme's catalytic efficiency and substrate affinity |
| build_glycolysis_pathway() | None | List of Enzyme objects | Constructs the glycolytic pathway with defined enzymes |
| run_simulation() | Simulation parameters | Simulation results | Simulates the glycolytic pathway dynamics over time |

## Output Interpretation
The output includes metabolite concentrations, ATP, and NADH levels over time. These results can be interpreted to understand the effects of enzyme inhibition, substrate availability, and energy charge on the glycolytic pathway.

## Extensions / Ideas
- Integrate feedback loops and regulatory mechanisms for a more comprehensive model.
- Simulate the effects of genetic mutations on enzyme kinetics.

## Related Wiki Pages
- [[Glycolysis]]
- [[Enzyme Kinetics]]
- [[Allosteric Regulation]]