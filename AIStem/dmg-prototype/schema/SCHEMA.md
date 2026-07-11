# DMG v0.1 schema documentation

The Disease Model Graph is a **typed property graph**. A graph instance is a
single JSON object with `dmg_version`, `metadata`, a `references` registry, an
array of `nodes`, and an array of `edges`. Every node and edge carries an
`evidence` array (citation ids into `references`) and a `confidence` value, so
reasoning can be gated on what is supported vs. asserted.

## Node types

| Type | Purpose | Key attributes |
|---|---|---|
| `CellState` | A cellular or developmental state | `cell_ontology`, `markers_positive/negative`, `lineage`, `developmental_stage`, `maturity_level` |
| `SignalingInput` | A signaling pathway modulation | `pathway`, `direction` (activate/inhibit/modulate), `agent` |
| `ProtocolAction` | An experimental manipulation | `action_class`, `reagents`, `dose`, `medium` |
| `Perturbation` | A disease genotype or experimental stimulus | `perturbation_class`, `gene`, `genotype`, `expected_effect` |
| `Assay` | A measurement / readout | `modality`, `readout`, `fidelity_dimension` |
| `ValidationMilestone` | An acceptance checkpoint | `acceptance_criteria`, `fidelity_dimension` |

`maturity_level` ∈ {progenitor, immature, maturing, mature, aged,
not_applicable}. `modality` ∈ {imaging, bulk_transcriptomics,
single_cell_transcriptomics, functional, biochemical, multimodal}.
`fidelity_dimension` ∈ {cell_identity, composition, maturity, pathway_activity,
disease_program, morphology, function, uncertainty} — this is the bridge to the
Aim 2 fidelity engine: assays and milestones declare which fidelity dimension
they interrogate.

## Edge types

| Type | Source → target | Meaning |
|---|---|---|
| `transition` | CellState → CellState | A developmental step. `permitted` true/false; carries `temporal_window_days`, `ordering_constraint`, `required_signal_ids`, `required_action_ids`. |
| `requires_signal` | transition → SignalingInput | The transition depends on this signal. |
| `requires_action` | transition → ProtocolAction | The transition depends on this protocol action. |
| `perturbs` | Perturbation → CellState/transition | Disease/experimental effect on a state. |
| `validated_by` | CellState → Assay/ValidationMilestone | How a state is validated. |
| `assesses` | Assay → ValidationMilestone | Which milestone an assay scores. |
| `incompatible_with` | Action/Signal/State ↔ same | Mutually exclusive conditions (e.g. incompatible media). |

## The two design decisions that matter

**1. Prohibited transitions are first-class.** A `transition` with
`permitted: false` and a `rationale` encodes biological impossibility (skipped
maturation stage, dedifferentiation, wrong ontogeny). This is what allows a
DMG-constrained planner to *reject* a fluent-but-fatal plan — the behavior that
distinguishes the approach from an LLM/RAG wrapper.

**2. Evidence and confidence are mandatory.** `evidence: []` (empty) marks an
asserted element and is surfaced by the validator; `confidence: "conflicting"`
flags literature disagreement; `confidence: "unsupported"` is the signal a
planner should use to **abstain**. Provenance is therefore measurable (the
validator reports the fraction of elements linked to evidence), which is exactly
the Aim 1 outcome "proportion of graph relationships linked to explicit
evidence."

## Extending to a new disease context

The schema does not change across diseases. To add a context: (a) add its
`references`; (b) add `CellState` nodes for its lineages; (c) add permitted and
prohibited `transition` edges with temporal/signaling constraints; (d) tag its
assays/milestones with fidelity dimensions. The transfer metric proposed in the
aims (percentage of node/relation types reused vs. newly added) is computable by
diffing two instances against the shared schema.
