# CLAUDE.md — AIStem project context

> This file is auto-loaded by Claude at the start of a session when it has access
> to this folder. It re-establishes project context on any machine. Read the
> linked docs in `docs/` for full detail; the most important is
> `docs/session-log.md` (what we've decided and done so far).

## What this project is

**AIStem** is an R01 grant effort (NOFO **PAR-26-040**, NLM; $250k/yr direct,
4-yr max, computationally-focused) to build a **generalizable, human-supervised
framework for planning, evaluating, and optimizing hiPSC-based disease models**.
Central hypothesis: disease modeling is a *biological state engineering* problem
solvable by combining computable developmental knowledge with multimodal
fidelity assessment. ALS-associated neuroinflammation is the proof-of-concept
testbed; the methods are meant to be disease-agnostic.

Three aims:
- **Aim 1 — Disease Model Graph (DMG):** a computable graph of cellular states,
  developmental transitions, signaling/temporal constraints, protocol actions,
  perturbations, and validation milestones; plus planning agents that turn
  objectives into constrained, evidence-supported experimental plans.
- **Aim 2 — Disease Model Fidelity Engine (DMFE):** multimodal (imaging, bulk +
  single-cell transcriptomics, functional) scoring of how faithfully a model
  reproduces the intended human disease state, with interpretable per-dimension
  fidelity profiles.
- **Aim 3 — Scientist-in-the-loop closed-loop optimization:** orchestrate Aims 1
  and 2 into an iterative propose→evaluate→diagnose→recommend loop, evaluated
  prospectively in an active ALS project.

Full aims text: `docs/specific-aims.md`.
Master preliminary-results roadmap (owner's strategy): `docs/preliminary-results-plan.md`.

## Current status (see docs/session-log.md for the running record)

**Done — Aim 1 Priority #1 deliverable: a DMG prototype** in `dmg-prototype/`.
- Disease-agnostic JSON Schema (`schema/dmg_schema.json`) + docs (`schema/SCHEMA.md`).
- A populated, evidence-linked instance graph anchored on **C9orf72 microglia →
  motor-neuron toxicity in a hiPSC spinal microtissue tri-culture**
  (`graphs/als_c9_neuroinflammation.json`).
- Validator + coverage/provenance reporter (`src/validate.py`) and figure
  renderer (`src/visualize.py`).
- Metrics: 41 nodes / 40 edges; 100% evidence provenance; 12/12 schema
  constraint types exercised; 13 permitted + 4 prohibited transitions; 3 lineages
  converging on the microtissue. All 10 citations verified via PubMed.

**Not yet built (candidate next steps, in the owner's priority order):**
1. Expert-annotation harness for Aim 1A (proportion of expert-identified protocol
   elements representable; inter-rater agreement).
2. Planning benchmark (20–30 tasks) with critical-error-per-plan scoring vs.
   LLM-only and RAG baselines (Aim 1B).
3. Second-context (non-ALS, ideally non-neural) transfer graph for the
   disease-agnostic claim.
4. DMFE pilot design (fidelity dimensions, held-out donor/batch splits, modality
   ablation) — Aim 2.
5. Retrospective closed-loop replay design — Aim 3.

## Key decisions locked in

- **Anchor mechanism:** C9orf72 microglia-driven motor-neuron toxicity, spinal
  microtissue tri-culture. Chosen because Sonustun et al. 2025 (Studer lab)
  provides one real system with published protocols for all three lineages, a
  defined disease genotype, an IL-6/IL-8 endpoint, and a validated modification —
  it seeds the Aim 1→3 vertical slice.
- **Data policy:** everything so far is **literature-derived** (public protocols
  via PubMed). Internal protocols/datasets are not used yet; when added they plug
  into `references` and tighten temporal windows / acceptance criteria.
- **Provenance is mandatory:** every graph element must cite a real, verified
  source. Empty `evidence` is a warning; unverifiable citations are not allowed.

## Conventions for working in this repo

- **Deliverables live under** `/Users/tiy23003/Documents/workspace/AIStem/`.
- **Verify before claiming.** Run `dmg-prototype/src/validate.py`; it must exit 0
  (zero structural errors, schema PASS) before a graph is considered valid. A
  negative-control test (injecting a bad edge) should exit non-zero.
- **Cite real sources only.** Confirm PMIDs/DOIs via PubMed before adding a
  reference. When reporting PubMed-derived facts, attribute to PubMed and include
  DOI links.
- **Keep the schema disease-agnostic.** Add disease context by adding nodes/edges
  and references, not by changing the schema.
- **Reproduce the prototype:**
  ```bash
  cd dmg-prototype
  pip install -r requirements.txt
  python src/validate.py graphs/als_c9_neuroinflammation.json \
      --schema schema/dmg_schema.json --report outputs/coverage_report.json
  python src/visualize.py graphs/als_c9_neuroinflammation.json \
      --out outputs/dmg_fragment.png
  ```

## Tools / environment notes

- Grant owner: Tingting Yu (tingting703@gmail.com).
- The `bio-research` plugin provides literature/data MCPs (PubMed, bioRxiv,
  ClinicalTrials, ChEMBL, Open Targets, Consensus). Some servers (BioRender,
  Owkin, Synapse, Wiley) require OAuth authorization in an interactive session
  before use.
- The DMG PubMed search tool AND-expands multi-keyword queries aggressively; use
  few, specific terms (author + 2 keywords) to get hits.

## Map of the repo

```
AIStem/
├── CLAUDE.md                     # this file — auto-loaded project context
├── docs/
│   ├── specific-aims.md          # full Specific Aims text
│   ├── preliminary-results-plan.md  # master roadmap / priority order
│   └── session-log.md            # running record of decisions & work
└── dmg-prototype/                # Aim 1 DMG prototype (see its README)
    ├── README.md
    ├── schema/{dmg_schema.json, SCHEMA.md}
    ├── graphs/als_c9_neuroinflammation.json
    ├── src/{validate.py, visualize.py}
    └── outputs/{coverage_report.json, dmg_fragment.png}
```
