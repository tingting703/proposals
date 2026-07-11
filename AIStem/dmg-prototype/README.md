# DMG Prototype — Disease Model Graph (Aim 1 preliminary studies)

A working prototype of the **Disease Model Graph (DMG)** proposed in Aim 1: a
disease-agnostic, computable representation of the developmental and protocol
knowledge required to plan, build, and validate hiPSC-based disease models. This
package is designed to produce the specific Aim 1 preliminary-results outcomes a
reviewer will look for — *schema expressiveness, constraint capture, and
evidence provenance* — rather than a large, unvalidated node count.

The instance graph is anchored on a real, recently published system: the hiPSC
**spinal microtissue tri-culture** (motor neurons + astrocytes + microglia) in
which **C9orf72 microglia drive motor-neuron toxicity via IL-6/IL-8**
(Sonustun et al., *Stem Cell Reports* 2025). This is a deliberate choice: it is a
tractable neuron–glia inflammatory mechanism with published protocols for every
component, a defined disease perturbation, a measurable fidelity endpoint, and a
validated protocol modification — everything the Aim 1 → Aim 3 "vertical slice"
needs.

## What's here

```
dmg-prototype/
├── schema/
│   ├── dmg_schema.json      # DMG v0.1 as a JSON Schema (draft 2020-12)
│   └── SCHEMA.md            # human-readable schema documentation
├── graphs/
│   └── als_c9_neuroinflammation.json   # the populated, evidence-linked instance
├── src/
│   ├── validate.py          # schema + referential + coverage/provenance checks
│   └── visualize.py         # renders the graph-fragment figure
├── outputs/
│   ├── coverage_report.json # machine-readable Aim 1 metrics (generated)
│   └── dmg_fragment.png     # figure panel (generated)
└── requirements.txt
```

## Reproduce

```bash
pip install -r requirements.txt
python src/validate.py graphs/als_c9_neuroinflammation.json \
    --schema schema/dmg_schema.json --report outputs/coverage_report.json
python src/visualize.py graphs/als_c9_neuroinflammation.json \
    --out outputs/dmg_fragment.png
```

`validate.py` exits non-zero on any hard error (schema violation, dangling
reference, unresolved citation), so it can gate a CI check.

## Prototype metrics (this instance)

All numbers below are emitted by `validate.py`:

| Metric | Value |
|---|---|
| Nodes / edges | 41 / 40 |
| Cell states / signaling inputs / protocol actions | 11 / 8 / 9 |
| Perturbations / assays / validation milestones | 2 / 6 / 5 |
| Developmental transitions (permitted / prohibited) | 17 (13 / 4) |
| Transitions with an explicit temporal window | 13 / 13 permitted (100%) |
| **Evidence provenance rate** (elements linked to a citation) | **81 / 81 = 100%** |
| **Schema constraint types exercised** | **12 / 12** |
| Distinct fidelity dimensions represented | 6 (identity, composition, maturity, pathway/disease program, morphology-via-imaging, function) |
| Confidence distribution | 68 high / 13 medium / 0 unsupported |

The 12 constraint categories the schema is designed to capture — cellular and
developmental states, permitted and prohibited transitions, temporal windows,
ordering constraints, signaling inputs, protocol actions, perturbations, assays,
validation milestones, evidence provenance, and incompatibility constraints —
are **all instantiated** in this single small graph. That is the point: it
captures the *distinctions needed to construct a model*, not just volume.

## Why this supports the aims

**It is a graph that is useful, not merely possible (Aim 1A).** Every node and
edge resolves to a real, verified citation (100% provenance), so a planner can
distinguish what is *supported*, *prohibited*, or *uncertain*. The graph encodes
four biologically prohibited transitions — e.g. iPSC → post-mitotic motor neuron
skipping the OLIG2⁺ pMN stage, or iPSC → microglia skipping the MYB-independent
macrophage precursor — which is exactly what lets a DMG-constrained planner
*reject* a plausible-looking but fatal plan.

**It supports end-to-end planning (Aim 1B / vertical slice).** The included path
check recovers all three convergent lineages reaching the terminal disease
model:

- iPSC → neuroectoderm → pMN → spinal motor neuron → spinal microtissue
- iPSC → MYB-independent macrophage precursor → microglia → spinal microtissue
- iPSC → neuroectoderm → astrocyte progenitor → astrocyte → spinal microtissue

**It carries the fidelity hooks for Aim 2.** Assays and milestones are tagged
with the fidelity dimension they interrogate (cell identity, composition,
maturity, disease program, function), so the same graph that plans the model
also specifies how its fidelity is measured — including the IL-6/IL-8
neuroinflammatory endpoint and the motor-neuron survival endpoint that drive the
Aim 3 optimization loop.

## Scope and honest limitations

- **Literature-derived, not lab-specific.** Marker sets and time windows are
  literature-typical planning values, not a particular SOP. Internal protocols
  and datasets plug in by adding references and tightening `temporal_window_days`
  / `acceptance_criteria`.
- **One disease context.** This instance is C9orf72 ALS neuroinflammation. The
  disease-agnostic claim requires a second-context transfer graph (a separate
  planned deliverable); the schema is unchanged across contexts by design.
- **Expert validation is the next step.** The natural companion result is to have
  ≥2 domain experts annotate the source protocols and measure the proportion of
  expert-identified elements the schema can represent, plus inter-annotator
  agreement. The schema and validator are built to score exactly that.

## References (all verified via PubMed)

According to PubMed, the graph draws on:

1. Chambers et al. 2009, *Nat Biotechnol* — dual-SMAD neural induction. [DOI](https://doi.org/10.1038/nbt.1529)
2. Maury et al. 2015, *Nat Biotechnol* — combinatorial motor-neuron patterning. [DOI](https://doi.org/10.1038/nbt.3049)
3. Whye et al. 2022, *Curr Protoc* — neuromesodermal organoid protocol. [DOI](https://doi.org/10.1002/cpz1.568)
4. Castillo Bautista & Sterneckert 2023, *Front Cell Dev Biol* — iPSC→spinal MN review. [DOI](https://doi.org/10.3389/fcell.2022.1089970)
5. Haenseler et al. 2017, *Stem Cell Reports* — iPSC macrophage→microglia neuronal co-culture. [DOI](https://doi.org/10.1016/j.stemcr.2017.05.017)
6. Haenseler & Rajendran 2019, *Stem Cells* — iPSC microglia neurodegeneration review. [DOI](https://doi.org/10.1002/stem.2995)
7. Sonustun et al. 2025, *Stem Cell Reports* — C9orf72 spinal microtissue tri-culture (anchor). [DOI](https://doi.org/10.1016/j.stemcr.2025.102535)
8. Birger et al. 2019, *EBioMedicine* — C9orf72 astrocyte oxidative stress / MN toxicity. [DOI](https://doi.org/10.1016/j.ebiom.2019.11.026)
9. Arredondo et al. 2022, *Neuron* — ALS/FTD astrocyte polyphosphate MN toxicity. [DOI](https://doi.org/10.1016/j.neuron.2022.02.010)
10. Han et al. 2022, *Int J Mol Sci* — 3D bioprinted spinal cord organoids. [DOI](https://doi.org/10.3390/ijms23105788)
