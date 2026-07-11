# Session log — running record

> Chronological record of decisions and work, so a session on a new machine
> resumes with full context. Append a new dated entry each session; keep newest
> at the top.

---

## 2026-07-11 — Session 1: DMG prototype (Aim 1 Priority #1)

**Request.** Owner uploaded the Specific Aims page and a detailed
preliminary-results strategy (now `docs/preliminary-results-plan.md`) and asked
Claude to help collect preliminary results.

**Scope agreed (clarifying Q&A).**
- Start with: **DMG schema + sample graph** (the owner's Priority #1).
- Data source: **published literature only** (no internal data used yet).
- Anchor mechanism: **Claude picks the strongest** well-published, tractable
  iPSC neuron–glia neuroinflammation mechanism.

**Anchor chosen.** C9orf72 microglia → motor-neuron toxicity in a hiPSC **spinal
microtissue tri-culture** (MN + astrocyte + microglia). Rationale: Sonustun et
al. 2025 (Studer lab, *Stem Cell Reports*) gives one real system with published
protocols for all three lineages, a defined disease genotype (C9orf72 HRE), an
IL-6/IL-8 neuroinflammatory endpoint, and a validated protocol modification
(telmisartan rescues MN loss). It doubles as the seed for the Aim 1→3 vertical
slice.

**Built — `dmg-prototype/`.**
- `schema/dmg_schema.json` — DMG v0.1 as JSON Schema (draft 2020-12); typed
  property graph; mandatory `evidence` + `confidence` on every node/edge.
- `schema/SCHEMA.md` — schema documentation.
- `graphs/als_c9_neuroinflammation.json` — populated instance: 3 lineages, their
  permitted/prohibited transitions with temporal windows and signaling deps,
  C9orf72 + LPS perturbations, assays, validation milestones.
- `src/validate.py` — schema validation + referential integrity + coverage/
  provenance metrics + permitted-path check; exits non-zero on hard errors.
- `src/visualize.py` — graph-fragment figure.
- `outputs/coverage_report.json`, `outputs/dmg_fragment.png` — generated.
- `README.md`, `requirements.txt`.

**Verified metrics.** Schema PASS, 0 errors, 0 warnings. 41 nodes / 40 edges.
100% evidence provenance (81/81 elements cite a real source). 12/12 schema
constraint types exercised. 17 transitions = 13 permitted + 4 prohibited; 13/13
permitted transitions carry a temporal window. Path check recovers all 3 lineages
reaching the microtissue. Negative-control test (inject a dangling edge + unknown
citation + unsupported node) correctly fails with exit 1 — so the clean pass is
meaningful.

**Citations (10, all verified via PubMed):** Chambers 2009 (dual-SMAD); Maury
2015 (MN patterning); Whye 2022 (NMP organoid); Castillo Bautista 2023 (MN diff
review); Haenseler 2017 (iPSC microglia co-culture); Haenseler 2019 (review);
Sonustun 2025 (anchor tri-culture); Birger 2019 (C9 astrocyte toxicity);
Arredondo 2022 (astrocyte polyP toxicity); Han 2022 (3D spinal organoid). DOIs
are in `graphs/als_c9_neuroinflammation.json` under `references`.

**Then:** created this persistent context layer (`CLAUDE.md`, `docs/`) so the
project reloads on any machine.

**Open next steps (owner priority order).**
1. Expert-annotation harness for Aim 1A (schema coverage %, inter-rater agreement).
2. Planning benchmark (20–30 tasks) with critical-error-per-plan scoring vs.
   LLM-only and RAG baselines (Aim 1B) + adversarial/abstention cases (Aim 1C).
3. Second-context (non-ALS, ideally non-neural) transfer graph (§5).
4. DMFE pilot design (Aim 2).
5. Retrospective replay design (Aim 3).

**Notes / gotchas.**
- The PubMed MCP tool AND-expands multi-keyword queries; use author + ≤2
  keywords to get hits.
- BioRender / Owkin / Synapse / Wiley MCPs need OAuth in an interactive session
  before use.
- All values in the graph are literature-typical planning values, not lab SOPs;
  internal data plugs in via `references` + tightened windows/criteria.

---

<!-- Template for the next session:
## YYYY-MM-DD — Session N: <title>
**Request.**
**Decisions.**
**Built / changed.**
**Verified.**
**Open next steps.**
-->
