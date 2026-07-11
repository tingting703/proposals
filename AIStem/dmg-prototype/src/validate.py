#!/usr/bin/env python3
"""
DMG validator and coverage reporter.

Checks a Disease Model Graph instance against the DMG JSON Schema, verifies
referential and evidence integrity, and computes the coverage / provenance
statistics that make a graph *useful* rather than merely large (the Aim 1
"schema expressiveness and expert validity" outcomes).

Usage:
    python src/validate.py graphs/als_c9_neuroinflammation.json \
        --schema schema/dmg_schema.json --report outputs/coverage_report.json

Dependencies: jsonschema (pip install jsonschema). If jsonschema is absent the
script still runs the structural/coverage checks and notes that formal schema
validation was skipped.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

VALID_NODE_TYPES = {
    "CellState", "SignalingInput", "ProtocolAction",
    "Perturbation", "Assay", "ValidationMilestone",
}
VALID_EDGE_TYPES = {
    "transition", "requires_signal", "requires_action", "perturbs",
    "validated_by", "assesses", "incompatible_with",
}
# Which endpoint types are legal for each edge type (source_types, target_types).
EDGE_ENDPOINT_RULES = {
    "transition": ({"CellState"}, {"CellState"}),
    "incompatible_with": ({"ProtocolAction", "SignalingInput", "CellState"},
                          {"ProtocolAction", "SignalingInput", "CellState"}),
    "requires_signal": ({"__edge__"}, {"SignalingInput"}),
    "requires_action": ({"__edge__"}, {"ProtocolAction"}),
    "perturbs": ({"Perturbation"}, {"CellState", "__edge__"}),
    "validated_by": ({"CellState"}, {"Assay", "ValidationMilestone"}),
    "assesses": ({"Assay"}, {"ValidationMilestone"}),
}


def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def formal_schema_validation(graph, schema):
    try:
        import jsonschema
    except ImportError:
        return None, ["jsonschema not installed; formal schema validation skipped "
                      "(pip install jsonschema to enable)."]
    validator = jsonschema.Draft202012Validator(schema)
    errors = [f"{'/'.join(str(p) for p in e.path)}: {e.message}"
              for e in validator.iter_errors(graph)]
    return (len(errors) == 0), errors


def structural_checks(graph):
    """Referential integrity, endpoint typing, evidence resolvability."""
    errors, warnings = [], []
    nodes = {n["id"]: n for n in graph["nodes"]}
    edges = {e["id"]: e for e in graph["edges"]}
    refs = set(graph.get("references", {}).keys())

    if len(nodes) != len(graph["nodes"]):
        errors.append("Duplicate node id detected.")
    if len(edges) != len(graph["edges"]):
        errors.append("Duplicate edge id detected.")

    # node/edge id namespace can overlap (edges reference edges), so track both
    id_type = {}
    for nid, n in nodes.items():
        id_type[nid] = n["type"]
    for eid in edges:
        id_type.setdefault(eid, "__edge__")

    # evidence resolvability
    for n in graph["nodes"]:
        for c in n.get("evidence", []):
            if c not in refs:
                errors.append(f"Node '{n['id']}' cites unknown reference '{c}'.")
    for e in graph["edges"]:
        for c in e.get("evidence", []):
            if c not in refs:
                errors.append(f"Edge '{e['id']}' cites unknown reference '{c}'.")

    # endpoint referential integrity + typing
    for e in graph["edges"]:
        src, tgt = e["source"], e["target"]
        if src not in id_type:
            errors.append(f"Edge '{e['id']}' source '{src}' does not exist.")
        if tgt not in id_type:
            errors.append(f"Edge '{e['id']}' target '{tgt}' does not exist.")
        rule = EDGE_ENDPOINT_RULES.get(e["type"])
        if rule and src in id_type and tgt in id_type:
            src_ok, tgt_ok = rule
            if id_type[src] not in src_ok:
                warnings.append(
                    f"Edge '{e['id']}' ({e['type']}) source type "
                    f"'{id_type[src]}' not in expected {sorted(src_ok)}.")
            if id_type[tgt] not in tgt_ok:
                warnings.append(
                    f"Edge '{e['id']}' ({e['type']}) target type "
                    f"'{id_type[tgt]}' not in expected {sorted(tgt_ok)}.")

    # unsupported elements (empty evidence) -> warning, not error
    for item, kind in [(n, "Node") for n in graph["nodes"]] + \
                      [(e, "Edge") for e in graph["edges"]]:
        if not item.get("evidence"):
            warnings.append(f"{kind} '{item['id']}' has no evidence "
                            f"(confidence={item.get('confidence')}).")
    return errors, warnings


def coverage_stats(graph):
    nodes, edges = graph["nodes"], graph["edges"]
    node_type_counts = Counter(n["type"] for n in nodes)
    edge_type_counts = Counter(e["type"] for e in edges)

    all_items = nodes + edges
    with_evidence = sum(1 for i in all_items if i.get("evidence"))
    provenance_rate = with_evidence / len(all_items) if all_items else 0

    transitions = [e for e in edges if e["type"] == "transition"]
    permitted = [e for e in transitions if e["attributes"].get("permitted") is True]
    prohibited = [e for e in transitions if e["attributes"].get("permitted") is False]
    with_temporal = [e for e in transitions
                     if e["attributes"].get("temporal_window_days")]
    with_signal = [e for e in transitions
                   if e["attributes"].get("required_signal_ids")]
    with_ordering = [e for e in transitions
                     if e["attributes"].get("ordering_constraint")]

    # constraint-type coverage: which of the schema's constraint categories the
    # instance actually exercises (the "distinctions necessary for model
    # construction" argument)
    constraint_coverage = {
        "cellular_and_developmental_states": node_type_counts.get("CellState", 0) > 0,
        "permitted_transitions": len(permitted) > 0,
        "prohibited_transitions": len(prohibited) > 0,
        "temporal_windows": len(with_temporal) > 0,
        "ordering_constraints": len(with_ordering) > 0,
        "signaling_inputs": node_type_counts.get("SignalingInput", 0) > 0,
        "protocol_actions": node_type_counts.get("ProtocolAction", 0) > 0,
        "perturbations": node_type_counts.get("Perturbation", 0) > 0,
        "assays": node_type_counts.get("Assay", 0) > 0,
        "validation_milestones": node_type_counts.get("ValidationMilestone", 0) > 0,
        "evidence_provenance": with_evidence > 0,
        "incompatibility_constraints":
            edge_type_counts.get("incompatible_with", 0) > 0,
    }

    confidence_dist = Counter(i.get("confidence") for i in all_items)

    fidelity_dims = Counter()
    for n in nodes:
        fd = n.get("attributes", {}).get("fidelity_dimension")
        if fd:
            fidelity_dims[fd] += 1

    return {
        "n_nodes": len(nodes),
        "n_edges": len(edges),
        "node_type_counts": dict(node_type_counts),
        "edge_type_counts": dict(edge_type_counts),
        "evidence_provenance_rate": round(provenance_rate, 3),
        "elements_with_evidence": with_evidence,
        "elements_total": len(all_items),
        "transitions_total": len(transitions),
        "transitions_permitted": len(permitted),
        "transitions_prohibited": len(prohibited),
        "transitions_with_temporal_window": len(with_temporal),
        "transitions_with_required_signal": len(with_signal),
        "transitions_with_ordering_constraint": len(with_ordering),
        "temporal_constraint_capture_rate":
            round(len(with_temporal) / len(permitted), 3) if permitted else None,
        "constraint_type_coverage": constraint_coverage,
        "constraint_types_covered":
            f"{sum(constraint_coverage.values())}/{len(constraint_coverage)}",
        "confidence_distribution": dict(confidence_dist),
        "fidelity_dimensions_represented": dict(fidelity_dims),
    }


def path_check(graph):
    """Report a permitted developmental path to the terminal disease model,
    demonstrating the graph supports end-to-end planning."""
    permitted = defaultdict(list)
    for e in graph["edges"]:
        if e["type"] == "transition" and e["attributes"].get("permitted") is True:
            permitted[e["source"]].append(e["target"])
    # DFS from ipsc to spinal_microtissue
    target = "spinal_microtissue"
    stack = [("ipsc", ["ipsc"])]
    found = []
    while stack:
        node, path = stack.pop()
        if node == target:
            found.append(path)
            continue
        for nxt in permitted.get(node, []):
            if nxt not in path:
                stack.append((nxt, path + [nxt]))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("graph")
    ap.add_argument("--schema", default="schema/dmg_schema.json")
    ap.add_argument("--report", default="outputs/coverage_report.json")
    args = ap.parse_args()

    graph = load_json(args.graph)
    schema = load_json(args.schema)

    ok_schema, schema_msgs = formal_schema_validation(graph, schema)
    struct_errors, struct_warnings = structural_checks(graph)
    stats = coverage_stats(graph)
    paths = path_check(graph)

    report = {
        "graph_id": graph["metadata"]["graph_id"],
        "schema_validation_passed": ok_schema,
        "schema_messages": schema_msgs,
        "structural_errors": struct_errors,
        "structural_warnings": struct_warnings,
        "coverage_stats": stats,
        "permitted_ipsc_to_microtissue_paths": paths,
    }

    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    with open(args.report, "w") as fh:
        json.dump(report, fh, indent=2)

    print(f"=== DMG validation: {graph['metadata']['graph_id']} ===")
    print(f"Formal schema validation: "
          f"{'PASS' if ok_schema else 'FAIL' if ok_schema is False else 'SKIPPED'}")
    for m in schema_msgs:
        print(f"  schema: {m}")
    print(f"Structural errors:   {len(struct_errors)}")
    for m in struct_errors:
        print(f"  ERROR: {m}")
    print(f"Structural warnings: {len(struct_warnings)}")
    for m in struct_warnings:
        print(f"  warn: {m}")
    print()
    print(f"Nodes: {stats['n_nodes']}  Edges: {stats['n_edges']}")
    print(f"Evidence provenance rate: {stats['evidence_provenance_rate']*100:.1f}% "
          f"({stats['elements_with_evidence']}/{stats['elements_total']})")
    print(f"Constraint types covered: {stats['constraint_types_covered']}")
    print(f"Transitions: {stats['transitions_total']} "
          f"(permitted {stats['transitions_permitted']}, "
          f"prohibited {stats['transitions_prohibited']}, "
          f"temporal-windowed {stats['transitions_with_temporal_window']})")
    print(f"Permitted iPSC->microtissue paths found: {len(paths)}")
    for p in paths:
        print("  " + " -> ".join(p))
    print(f"\nReport written to {args.report}")

    # exit non-zero only on hard errors
    hard_fail = bool(struct_errors) or ok_schema is False
    sys.exit(1 if hard_fail else 0)


if __name__ == "__main__":
    main()
