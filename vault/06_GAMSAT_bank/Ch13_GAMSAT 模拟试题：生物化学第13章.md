---
title: "GAMSAT-bioenergetics-1"
content_type: GAMSAT_question
topic: "bioenergetics"
difficulty: 3
answer: B
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, bioenergetics, free_energy]

---
## Stem
A researcher is studying an enzyme-catalyzed reaction under physiological conditions. The reaction involves the conversion of compound X to compound Y. At 25°C and pH 7, the equilibrium constant K'eq = 0.01. The researcher observes that when [X] = 10 mM and [Y] = 0.01 mM, the reaction proceeds spontaneously in the forward direction.

**R = 8.314 J/mol·K; F = 96,485 J/V·mol; T = 298 K; ln10 ≈ 2.303**

## Options
- **A.** −11.4 kJ/mol
- **B.** +11.4 kJ/mol
- **C.** −5.7 kJ/mol
- **D.** +5.7 kJ/mol

## Answer & Rationale
**Correct: B**

> **解析：** ΔG'° = −RT ln K'eq = −(8.314)(298) ln(0.01) = −2478 × (−4.606) = **+11.4 kJ/mol** K'eq < 1 → ΔG'° > 0，产物热力学含量高于反应物（参见 Table 13-2）

## Concept Link
This question tests: [[Free Energy and Equilibrium]]

## Key Principle
> The standard free-energy change (ΔG'°) indicates the spontaneity of a reaction; a positive ΔG'° suggests that the products are more stable than the reactants.

---

title: "GAMSAT-bioenergetics-2"
content_type: GAMSAT_question
topic: "bioenergetics"
difficulty: 3
answer: B
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, bioenergetics, free_energy]

---
## Stem
Calculate the actual free-energy change ΔG for the reaction when [X] = 10 mM and [Y] = 0.01 mM.

## Options
- **A.** +4.7 kJ/mol
- **B.** −4.7 kJ/mol
- **C.** +11.4 kJ/mol
- **D.** −11.4 kJ/mol

## Answer & Rationale
**Correct: B**

> **解析：** ΔG = ΔG'° + RT ln ([Y]/[X]) = +11,400 + (8.314)(298) ln (0.01/10) = +11,400 + 2478 × ln(0.001) = +11,400 + 2478 × (−6.908) = +11,400 − 17,118 = **−5,718 ≈ −5.7 kJ/mol**
>
> 注：ΔG'° 为正，但实际浓度下 ΔG 为负 → 反应自发向前进行 这正是 passage 所描述的现象，验证了"criterion for spontaneity is ΔG, not ΔG'°"

## Concept Link
This question tests: [[Free Energy and Reaction Direction]]

## Key Principle
> The actual free-energy change (ΔG) depends on the concentrations of reactants and products, and can differ from the standard free-energy change (ΔG'°) under non-standard conditions.

---

title: "GAMSAT-bioenergetics-3"
content_type: GAMSAT_question
topic: "bioenergetics"
difficulty: 3
answer: C
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, bioenergetics, free_energy]

---
## Stem
A student claims: "Because ΔG'° is positive, this reaction can never proceed spontaneously in the forward direction." This statement is:

## Options
- **A.** Correct, because positive ΔG'° always prevents spontaneous forward reaction
- **B.** Incorrect, because enzymes can change the equilibrium constant to make ΔG'° negative
- **C.** Incorrect, because actual ΔG depends on reactant/product concentrations, not just ΔG'°
- **D.** Correct, because cells must use ATP coupling whenever ΔG'° > 0

## Answer & Rationale
**Correct: C**

> **解析：** ΔG = ΔG'° + RT ln Q 当反应物浓度远高于产物时，RT ln Q 项为足够大的负值，使 ΔG < 0，反应自发进行。 酶**不能改变**平衡常数（B 错）。ATP 偶联不是唯一途径（D 过于绝对）。

## Concept Link
This question tests: [[Spontaneity of Reactions]]

## Key Principle
> The spontaneity of a reaction is determined by the actual free-energy change (ΔG), which depends on the concentrations of reactants and products, not just the standard free-energy change (ΔG'°).

---

title: "GAMSAT-bioenergetics-4"
content_type: GAMSAT_question
topic: "bioenergetics"
difficulty: 3
answer: B
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, bioenergetics, ATP]

---
## Stem
If the reaction X → Y is coupled to ATP hydrolysis (ΔG'° = −30.5 kJ/mol), what is the overall ΔG'° for the coupled reaction?

## Options
- **A.** −30.5 kJ/mol
- **B.** −19.1 kJ/mol
- **C.** +41.9 kJ/mol
- **D.** −42.0 kJ/mol (approximately)

## Answer & Rationale
**Correct: B**

> **解析：** ΔG'°(overall) = ΔG'°(X→Y) + ΔG'°(ATP hydrolysis) = +11.4 + (−30.5) = **−19.1 kJ/mol** 自由能变化具有可加性（additivity of ΔG'°）

## Concept Link
This question tests: [[Coupling Reactions with ATP Hydrolysis]]

## Key Principle
> The overall free-energy change of a coupled reaction is the sum of the free-energy changes of the individual reactions.

---

title: "GAMSAT-bioenergetics-5"
content_type: GAMSAT_question
topic: "bioenergetics"
difficulty: 3
answer: B
gamsat_relevance: 1.0
prolog_verified: false
contamination_score: 0.0
wiki_status: draft
tags: [GAMSAT, bioenergetics, ATP]

---
## Stem
The phosphorylation potential (ΔGp) of ATP was measured in two different human cell types:

| Cell type   | [ATP] (mM) | [ADP] (mM) | [Pi] (mM) |
| ----------- | ---------- | ---------- | --------- |
| Erythrocyte | 2.25       | 0.25       | 1.65      |
| Hepatocyte  | 3.38       | 1.32       | 4.8       |

ΔG'° for ATP hydrolysis = −30.5 kJ/mol; T = 37°C (310 K); R = 8.314 J/mol·K

Which cell type has a more negative ΔGp (greater phosphorylation potential), and what is the physiological significance?

## Options
- **A.** Hepatocyte; more ATP available for biosynthetic reactions
- **B.** Erythrocyte; lower [ADP][Pi]/[ATP] ratio means greater energy release per ATP hydrolysis
- **C.** Both are identical because ΔG'° is the same
- **D.** Hepatocyte; because it has higher [ATP]

## Answer & Rationale
**Correct: B**

> **解析：** ΔGp = ΔG'° + RT ln ([ADP][Pi]/[ATP]) 红细胞：Q = (0.25 × 1.65)/2.25 = 0.183 mM (units aside, ratio ~0.183×10⁻³) 肝细胞：Q = (1.32 × 4.8)/3.38 ≈ 1.875 × 10⁻³
>
> 红细胞 Q 更小 → ln Q 更负 → ΔGp 更负 关键原则：细胞维持高 [ATP]/([ADP][Pi]) 比值以保持 ATP 高能量"效力"

## Concept Link
This question tests: [[ATP Phosphorylation Potential]]

## Key Principle
> The phosphorylation potential (ΔGp) of ATP is a measure of the energy available for cellular work