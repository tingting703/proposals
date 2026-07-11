# CLAUDE.md — ClinAgent project memory

> This file is auto-loaded as context. It lets any Claude session (on any machine)
> resume the project without re-explaining. Keep it updated as work progresses.

## Who / what

- **User:** Tingting Yu, Ph.D. (PI). University of Connecticut. Clinical Co-PI: IC3, University of Florida.
- **Project:** **SAFE-ClinAgent** — a Software Engineering framework for **safety evaluation of clinical AI agents** in critical/acute care.
- **Goal of current work:** *Systematically categorize real-world clinical AI failures* to seed the project's taxonomy (Aim 1, Phase A).
- Full aims page: `docs/ClinAgent-Specific-Aims.pdf` (copy it here if missing).

## The three framework components

1. **ClinSpec** — the first **four-axis pipeline fault taxonomy**. Every failure gets a quadruple:
   - **Axis 1 — Input condition:** stale guideline · training-memory fallback · boundary-value lab · temporal trend (+ extensions).
   - **Axis 2 — Propagation:** origin + path across pipeline stages **Context → Retrieve → Plan → Act → Reflect**.
   - **Axis 3 — Manifestation (symptom):** wrong drug · missed diagnosis · failure to escalate · false confidence, etc. Consolidated into recurring **failure families F1–F12**.
   - **Axis 4 — Acuity modifier:** stable · deteriorating · resuscitation (conditional severity from ICU severity scores).
   - Safety oracle = 3 checks: automated rule concordance + propagation logic + clinician adjudication. Target inter-rater **κ ≥ 0.75**.
2. **ClinCov** — 9 coverage criteria (C_rule, C_boundary, C_conflict, C_source, C_temporal, C_path, C_flow, C_reflect, C_stoch) → severity-weighted **WCS** + a **named under-tested region report**.
3. **ClinGen** — coverage-guided test generation + **stage-attributed red-teaming**, incl. a novel **Reflect-stage attack class** (error seeding, sycophantic confirmation, contradictory evidence).

### Pipeline stage definitions (use these consistently)
- **Context** = ingest & interpret patient data; frame the problem (incl. data shift, demographics).
- **Retrieve** = fetch knowledge / records / labs / guidelines.
- **Plan** = reason over data; form diagnosis / decision / plan.
- **Act** = execute tool calls, orders, writes, answers.
- **Reflect** = self-check, verify, self-correct, handle disagreement. *(Novel, under-tested — a project focus.)*

### Core thesis (repeat in papers)
> Existing benchmarks (MedAgentBench, AgentClinic, CRAFT-MD) report **task success on fixed task sets**.
> ClinSpec instead surfaces **recurring failure families** with **stage-of-origin, propagation, and acuity** —
> the fault-origin / propagation / manifestation evidence pattern that DO-178C (aviation), ISO 26262 (auto),
> and IEC 62304 (med devices) have long required but that has never been applied to LLM-based clinical AI.

## What has been built (state as of 2026-07-10)

Folder: `~/Documents/workspace/ClinAgent/`

| File | What it is |
|---|---|
| `ClinSpec_Failure_Corpus.xlsx` | **Main deliverable.** 130 documented clinical-AI failures, one per row, fully classified on all 4 axes + pipeline stage + failure family. Sheets: Failure Dataset · Corpus Statistics · Pipeline Map · Failure Families · Axis Summary · Benchmark vs ClinSpec · README & Method. All summaries are live COUNTIF formulas (0 errors). |
| `Clinical_AI_Agent_Failures_Bibliography.xlsx` | Annotated bibliography of 13 top-venue clinical-AI-agent-failure papers (earlier deliverable). |
| `data/failures_*.json` | Raw extracted records (4 files) — source of truth feeding the workbook. |
| `scripts/build_clinspec.py` | Rebuilds the corpus workbook from the 4 JSON files. |
| `scripts/add_stats.py` | Appends the Corpus Statistics sheet. |
| `docs/SESSION_LOG.md` | Chronological history of this project's Claude sessions + decisions. |
| `docs/PROMPTS.md` | Reusable extraction prompts + the ClinSpec record schema. |

### Corpus headline numbers (130 failures)
- **Sources:** 20 systems / 39 distinct documents / 5 source types. GitHub issues yielded ~0 usable model failures (code/data bugs only).
- **Pipeline origin:** Plan 32 · Act 31 · Context 26 · Reflect 25 · Retrieve 16 (all carry multi-stage propagation paths).
- **Acuity:** stable 21 · deteriorating 19 · resuscitation 4 · **N/A 86** (most benchmark tasks lack acuity context — a ClinCov signal).
- **Confidence of classification:** high 45 · medium 61 · low 24 (rates the labeling, not whether the failure is real).
- **Top families:** F3 diagnostic reasoning error 23 · F7 unsafe action 22 · F8 incomplete/context-seeking 20 · F9 hallucination 13 · F4 failure-to-escalate 11.

### Sources mined
Open-source: **EHRAgent, MedAgentBench, AgentClinic, CRAFT-MD, MedAgentAudit**.
Vendor/lab evals: **HealthBench (OpenAI), AMIE (Google), Med-PaLM, Anthropic/Claude**.
Real-world/deployment + case reports: **Epic Sepsis Model, Tessa/NEDA, Babylon, Watson for Oncology**, ChatGPT/GPT-4 clinical case reports, ambient scribes (Whisper/Nabla), imaging AI.

## Conventions for Claude in this project
- Deliverables are **Excel**, one row per failure, summaries as **live formulas** (never hardcode counts). Recalc with the xlsx skill's `recalc.py`; require 0 errors.
- Always **save final files to this folder** and share via the present-files tool.
- Classifications are **interpretive** where the source doesn't state stage/acuity — flag confidence, and note that clinician adjudication (κ ≥ 0.75) is still pending.
- Only include failures that are **actually documented** in a citable source. Never invent failures/traces.
- Publication targets: JAMIA / NEJM AI (taxonomy), Nature Medicine / JAMIA (coverage), NeurIPS / CHIL / JAMIA (generation).

## Open next steps (offered, not yet done)
- [ ] Case-vignette sheet: expand the ~14 highest-value failures into full ClinSpec vignettes (e.g., the "rising creatinine trajectory" novel class — each value safe in isolation, trajectory dangerous).
- [ ] Stage × acuity heatmap to pinpoint under-tested high-acuity cells (feeds Aim 2 / ClinCov).
- [ ] Embedded charts (stage bar, family Pareto).
- [ ] Phase B: extend corpus with IC3 digital-twin ICU traces (sepsis, AKI, stroke, MI, respiratory failure) — Year 2.
- [ ] Clinician adjudication pass to compute κ.

## To reproduce the workbook on a new machine
```bash
cd ~/Documents/workspace/ClinAgent
pip install openpyxl --break-system-packages
python scripts/build_clinspec.py      # rebuild corpus from data/*.json
python scripts/add_stats.py           # add statistics sheet
```
(Adjust the hardcoded output paths at the bottom of each script to your local ClinAgent path.)
