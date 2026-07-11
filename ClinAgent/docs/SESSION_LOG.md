# ClinAgent — Session Log

Chronological record of Claude sessions so context is portable across machines.
Newest entries at the top.

---

## Session 1 — 2026-07-10 — Build the ClinSpec failure corpus

**Context:** PI is building SAFE-ClinAgent / ClinSpec (four-axis pipeline fault taxonomy). See `CLAUDE.md`.

### Turn-by-turn

1. **Literature search.** User asked for 2023–2026 papers on clinical AI agents, esp. *agent failures*, in top CS + medical venues. Searched Consensus, PubMed, Web. Identified top-venue set (AMIE/Nature, CRAFT-MD/Nature Medicine, MedAgentBench/NEJM AI, MAC/npj Digital Medicine, MAST "Why Do Multi-Agent LLM Systems Fail?"/NeurIPS 2025, Agent-SafetyBench, MedAgentAudit, SycoEval-EM, TAO, etc.).

2. **Bibliography.** Compiled → `Clinical_AI_Agent_Failures_Bibliography.xlsx` (13 papers, venue tiers, failure-mode tags). Finding: peer-reviewed *clinical-agent + failure* work in top venues is still thin; most failure-specific work is 2025–26 preprints.

3. **Failure collection (first attempt).** User asked to collect 100–300 failures from MedAgentBench / AgentClinic / EHRAgent / OpenAI-Anthropic reports / case reports, e.g. from GitHub issues. Scouted sources; **key finding: GitHub issue trackers are barren** (AgentClinic = 9 issues, mostly data-access/collab requests + 1 pipeline bug; MedAgentBench & EHRAgent = none usable). Raw per-example benchmark logs are unpublished. Confirmed sourcing = curate from published error-analysis sections, one failure instance per row, Excel output.

4. **Reframe to ClinSpec (this is the current deliverable).** User uploaded `ClinAgent-Specific-Aims.pdf` and asked to redo aligned to the project: collect real-world failures (starting open-source), show they fall into the **Context→Retrieve→Plan→Act→Reflect** pipeline, classify on the **four axes** (input condition, propagation, manifestation, acuity), and show the **benchmarks-report-only-task-success vs ClinSpec-finds-failure-families** contrast.
   - Ran **4 parallel extraction subagents** → 130 documented failures written to `data/failures_*.json`:
     - EHRAgent + MedAgentBench (19)
     - AgentClinic + CRAFT-MD + MedAgentAudit (42)
     - Real-world incidents + case reports (33)
     - HealthBench + AMIE + Med-PaLM + Anthropic (36)
   - Built `ClinSpec_Failure_Corpus.xlsx` via `scripts/build_clinspec.py`: assigned pipeline stage, propagation path, input group, 12 failure families, acuity. 6 sheets, live formulas.

5. **Statistics.** User asked for corpus statistics (how much screened, how much contained failures, pipeline distribution). Added **Corpus Statistics** sheet via `scripts/add_stats.py` (screening funnel, source-type table, stage/acuity/confidence/family distributions).

6. **Portability.** User asked for CLAUDE.md so context reloads on other machines. Created `CLAUDE.md`, this log, `docs/PROMPTS.md`; copied `data/` + `scripts/` into the project folder.

### Key decisions / rulings
- One row = one documented failure instance. Only real, citable failures — never invented.
- Summaries = live COUNTIF formulas; recalc to 0 errors before delivering.
- Pipeline-stage & acuity are interpretive where sources don't state them → confidence flag per row; clinician adjudication (κ ≥ 0.75) still pending.
- Acuity N/A for 66% of records is treated as a *finding* (benchmarks lack acuity context), not missing data.

### Open items carried forward
See "Open next steps" in `CLAUDE.md` (case vignettes, stage×acuity heatmap, charts, IC3 Phase-B traces, adjudication κ).
