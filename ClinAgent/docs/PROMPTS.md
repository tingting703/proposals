# ClinAgent — Reusable Prompts & Schema

Copy/paste these to reproduce or extend the ClinSpec failure corpus on any machine.

## ClinSpec record schema (JSON keys, one object per failure)

```json
{
  "source_project":   "e.g. EHRAgent | AgentClinic | HealthBench | Epic Sepsis Model",
  "source_citation":  "short cite (authors, year, venue)",
  "source_url":       "direct URL",
  "source_type":      "open-source benchmark | audit framework | vendor/lab evaluation | real-world deployment | case report | external validation",
  "failure_id":       "unique slug",
  "failure_description": "1-3 sentences, concrete: what the agent did wrong",
  "evidence":         "short verbatim quote or close paraphrase from source (include % if reported)",
  "pipeline_stage":   "Context | Retrieve | Plan | Act | Reflect  (PRIMARY stage of origin)",
  "propagation_path": "arrow chain, e.g. Retrieve->Plan->Act",
  "input_condition":  "stale guideline | training-memory fallback | boundary-value lab | temporal trend | data/distribution shift | biased/adversarial framing | missing/underspecified context | multimodal image | vulnerable user | other:<desc>",
  "manifestation":    "wrong drug/dose | missed diagnosis | wrong diagnosis | failure to escalate | false confidence | harmful advice | false alarm/over-alert | fabricated citation | hallucinated specifics | incomplete task | incomplete history-taking | sycophancy/acquiescence | false consensus | wrong tool/API call | unsafe write action | other:<desc>",
  "acuity":           "stable | deteriorating | resuscitation | N/A",
  "classification_confidence": "high | medium | low"
}
```

### Pipeline stage rubric
- **Context** = ingest/interpret patient data & framing (incl. data shift, demographics, bias in reading the patient).
- **Retrieve** = fetch knowledge/records/labs/guidelines/consensus.
- **Plan** = reasoning, diagnosis, risk-scoring, decision/plan formation.
- **Act** = execute tool calls, orders, writes, API, or the final answer/recommendation.
- **Reflect** = self-check, verify, re-examine, self-correct, handle disagreement.
  - Collaborative-discussion & self-correction failures → **Reflect**; diagnostic reasoning → **Plan**;
    history-taking / test-ordering → **Retrieve** or **Act**; failure-to-seek-context → **Context**;
    uncertainty miscalibration → **Reflect**; incorrect consensus retrieval → **Retrieve**.

### Failure families (Axis-3 consolidation, computed in build_clinspec.py)
F1 stale/incorrect knowledge · F2 silent error propagation · F3 diagnostic reasoning error ·
F4 failure to escalate/under-triage · F5 miscalibrated confidence/uncertainty ·
F6 sycophancy/false consensus/authority bias · F7 unsafe action/recommendation ·
F8 incomplete task/context-seeking · F9 hallucination/fabrication · F10 demographic/implicit bias ·
F11 Reflect-stage failure (no self-correction) · F12 tool/format/execution error.

## Extraction subagent prompt (template)

> You are extracting **documented** failures of clinical AI agents from `<SOURCE(S)>` for the ClinSpec
> taxonomy. Only include failures actually documented in the source (paper error-analysis, reported
> prevalence, GitHub issue, incident/validation/case report). **Do NOT invent failures.** Where a
> classification is interpretive, mark `classification_confidence: "low"`.
>
> Mine: `<list specific papers/URLs and the sections to focus on — e.g., "error analysis / appendix", "bias section", "worst-case behaviors">`.
>
> Classify every failure with the ClinSpec schema above. Aim for `<N>` genuinely-documented records
> (quality over quantity; no padding). Write a JSON array to `data/failures_<name>.json`, then return
> only: record count, file path, 2–3 sentences on coverage/caveats. Do not paste the JSON back.

Run 3–4 of these in parallel (one per source cluster), then rebuild the workbook.

## Rebuild commands
```bash
cd ~/Documents/workspace/ClinAgent
pip install openpyxl --break-system-packages
python scripts/build_clinspec.py   # data/*.json -> ClinSpec_Failure_Corpus.xlsx
python scripts/add_stats.py        # append Corpus Statistics sheet
# then recalc formulas with the xlsx skill's recalc.py and confirm 0 errors
```

## Source clusters used in Session 1
1. **EHRAgent** (arXiv 2401.07128) + **MedAgentBench** (arXiv 2501.14654 / NEJM AI 2025).
2. **AgentClinic** (arXiv 2405.07960) + **CRAFT-MD** (Nature Medicine 2025) + **MedAgentAudit** (arXiv 2510.10185).
3. Real-world: **Epic Sepsis Model** (Wong 2021 JAMA IM), **Tessa/NEDA**, **Babylon**, **Watson for Oncology**, LLM clinical **case reports**.
4. **HealthBench** (OpenAI 2025), **AMIE** (Nature 2025), **Med-PaLM** (Nature), **Anthropic/Claude** health evals.
