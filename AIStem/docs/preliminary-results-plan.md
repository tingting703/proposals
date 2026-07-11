# Preliminary-results roadmap (owner's strategy)

> The grant owner's master plan for what preliminary data to collect and in what
> order. Preserved so any session can align to it. The single most important idea
> is the **vertical slice** (§1): show the three aims work *together*, not as
> three separate software projects.

## 1. Highest-value result: one end-to-end "vertical slice"

One compact demonstration spanning all three aims, on a real ALS modeling
objective (e.g. a defined neuron–glia inflammatory mechanism):

1. Prototype DMG identifies required cell populations, developmental states,
   temporal relationships, perturbations, validation checkpoints.
2. Planner generates an executable workflow with evidence provenance and flags
   ≥1 biologically invalid alternative.
3. An existing experimental model is evaluated by the prototype fidelity engine.
4. The fidelity report identifies a specific mismatch (inadequate maturation,
   wrong composition, deficient disease signaling, molecular/functional discord).
5. The system recommends a targeted modification.
6. Historical or small prospective data show the modification moves the
   prespecified fidelity dimension in the predicted direction.

Target claim: *"A prototype DMG generated a biologically constrained plan with
fewer critical errors than LLM and RAG baselines; a prototype DMFE correctly
identified a known model deficiency; and the integrated system nominated a
targeted modification that improved a prespecified biological endpoint."*

## 2. Aim 1 preliminary results — prove the graph is useful, not merely possible

**A. Schema expressiveness & expert validity.** Build a small real DMG from
published + internal protocols and reviews, covering cellular/developmental
states; permitted/prohibited transitions; temporal windows & ordering; signaling
inputs & protocol actions; perturbations; assays & validation milestones;
evidence provenance & confidence. Have ≥2 experts independently identify
essential elements; measure the proportion representable. Report: % of
expert-identified elements representable; % of temporal/biological constraints
captured; inter-annotator agreement; concepts that could not be represented; %
of relationships linked to explicit evidence.

**B. Graph-constrained planning beats strong baselines.** Pilot benchmark of
20–30 tasks: construct-from-objective; adapt protocol to new target; find missing
developmental step; detect invalid temporal sequence; select validation assays;
repair a partially incorrect plan; abstain when evidence is inadequate. Include
ALS + a reserved non-ALS subset. Compare LLM-only, RAG (same corpus),
DMG-constrained planner, and an ablation (no graph constraints / no temporal
reasoning). Primary outcome: **critical biological errors per plan**. Secondary:
temporal correctness, completeness, evidence support, executability, unsupported
claims, expert pairwise preference, correction time. Use 3 blinded expert raters.

**C. Adversarial & uncertainty cases.** Show the system rejects/flags impossible
transitions, incompatible culture conditions, missing maturation stages,
out-of-window interventions, unsupported LLM claims, conflicting evidence — and
show an abstention output.

## 3. Aim 2 preliminary results — establish that "fidelity" is biologically valid

The main risk is the ground-truth definition. Use several anchors, not one.

**A.** Assemble known high/intermediate/low-fidelity conditions (early vs mature
timepoints; successful vs failed batches; correct vs altered compositions;
disease vs isogenic control; responders vs nonresponders; deficient protocols;
cross-lab models). Include a controlled degradation series; a good metric responds
monotonically to worsening biology but not to irrelevant technical variation.

**B. Triangulate the target** against (1) human-reference agreement, (2) blinded
expert rubric ratings, (3) known biological controls, (4) an orthogonal functional
endpoint not used to build the score. Rubric scores cell identity, composition,
maturity, disease relevance, morphology, function separately; report inter-rater
reliability.

**C. Held-out performance without leakage.** Independent unit = donor / cell line
/ batch / dataset — never individual cells. Leave-one-cell-line-out,
leave-one-batch-out, ideally external-dataset validation; confidence intervals;
calibration; label-shuffling and batch-only negative controls. Avoid
pseudoreplication (tiny p-values from thousands of cells, few cultures).

**D. Multimodal added value.** Compare transcriptomics / imaging / functional
alone vs integrated; and integrated with one modality missing. Show *when*
integration helps.

**E. Preserve dimensional scores** — output a fidelity profile (identity,
composition, maturity, disease programs, morphology, function, uncertainty), not
just a composite.

## 4. Aim 3 preliminary results — retrospective replay before big prospective work

**A. Retrospective closed-loop replay** of historical optimization cycles: at
each cycle, expose only information available then; generate the diagnosis; rank
candidate changes; compare to actual outcomes. Report rank of the change that
succeeded; whether it found the same mismatch scientists did; predicted vs
observed direction; fraction of unsuccessful changes deprioritized; estimated
cycles saved. (Shows prioritization/decision support, not causality.)

**B. One tightly controlled prospective optimization cycle:** one baseline model,
one prespecified deficiency, one system-selected + scientist-approved
modification, a matched control, independent batches/lines, a primary endpoint
tied to the deficiency, secondary endpoints confirming no harm. Change one thing.

**C. Uncertainty gating:** include a case where the system declines to recommend
(high uncertainty / modality disagreement) — a meaningful stop/defer/request-more
option.

**D. Do NOT** attempt the full four-arm wet-lab comparison as preliminary work.
Do most four-way comparisons on standardized planning tasks + retrospective
episodes; use a limited number of prospectively executed recommendations for
biological confirmation; predefine how candidates are chosen for testing.

## 5. One generalization result outside ALS

Second context, ideally a different disease and non-neural lineage. For the DMG:
% of node/relation types reused, new concepts added, manual curation steps,
performance before/after limited adaptation. For the DMFE: performance without
retraining, after minimal calibration, which dimensions transfer.

## 6. Supporting evidence reviewers will notice

- **Expert-evaluation feasibility:** pilot the blinded rubric now — inter-rater
  reliability, median rating time, disagreement categories, adjudication.
- **Data readiness inventory:** cell lines/donors, independent differentiations/
  batches, modalities per sample, ALS + control conditions, human references,
  functional endpoints, metadata completeness, data-use permissions. Collaborator
  letters confirming dataset + testbed access.
- **Reproducibility/provenance:** version-controlled repo with schema, sample
  graph, benchmark format, scoring code, environment/container spec, example
  diagnostic report, model/data version tracking (PAR-26-040 prioritizes open,
  documented, reproducible, extensible products).
- **Failure-mode characterization:** ≥1 limitation per component + handling
  (incomplete graph, conflicting literature, missing modality, OOD data,
  low-confidence consensus, a recommendation that fails).

## Recommended figures

- **Fig 1 — End-to-end prototype:** objective → DMG plan → data → DMFE diagnosis
  → recommendation → observed/retrospective improvement (one ALS case).
- **Fig 2 — DMG validity & planning benchmark:** graph fragment w/ provenance;
  schema coverage; critical-error rate LLM vs RAG vs DMG; blinded expert ratings;
  one invalid plan detected + repaired.
- **Fig 3 — DMFE biological validity:** fidelity dimensions across known
  high/intermediate/low-quality models; held-out discrimination; correlation with
  expert + functional; modality ablation; one diagnostic report catching a known
  defect.
- **Fig 4 — Optimization & transfer:** retrospective replay; top-ranked changes
  vs outcomes; one prospective controlled improvement; transfer to a second
  context.

## Priority order

**Essential before submission**
1. A real DMG prototype with evidence provenance.  ← **DONE (dmg-prototype/)**
2. Blinded, held-out comparison vs LLM and RAG baselines.
3. DMFE pilot validated against known controls, experts, orthogonal function.
4. Retrospective closed-loop replay.
5. A demonstration outside ALS.
6. Evidence that data, expert panel, and software infrastructure exist.

**Highly valuable**
7. One controlled prospective protocol modification.
8. External-lab / external-dataset validation.
9. Missing-modality and uncertainty calibration.
10. Initial public repository + reproducible example workflow.  ← **STARTED**

**Lower priority (avoid over-investing)**
- Making the graph enormous; a polished UI; comparing many near-identical LLMs; a
  broad wet-lab perturbation screen; ALS-only observations; cell-level
  significance without culture-level replication.
