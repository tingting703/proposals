#!/usr/bin/env python3
"""
Render a DMG fragment as a figure suitable for a preliminary-studies panel.

Draws the CellState developmental backbone (permitted transitions solid,
prohibited transitions dashed red), overlays the disease Perturbation and its
targets, and marks terminal validation milestones. Node fill encodes lineage;
edge labels show temporal windows.

Usage:
    python src/visualize.py graphs/als_c9_neuroinflammation.json \
        --out outputs/dmg_fragment.png

Dependencies: networkx, matplotlib.
"""
import argparse
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx

LINEAGE_COLOR = {
    "pluripotent": "#cbd5e1",
    "neural": "#bfdbfe",
    "neuromesodermal": "#a5b4fc",
    "spinal_ventral": "#93c5fd",
    "myeloid": "#fcd34d",
    "neural_glial": "#86efac",
    "spinal_multicellular": "#f9a8d4",
}

# Manual layout (x, y) keeps the three lineages in readable lanes.
LAYOUT = {
    "ipsc": (0.0, 2.0),
    "neuroectoderm": (1.2, 3.0),
    "nmp": (1.2, 2.0),
    "mn_progenitor": (2.4, 2.5),
    "spinal_mn": (3.6, 2.5),
    "mature_spinal_mn": (4.8, 3.2),
    "macrophage_precursor": (1.6, 0.4),
    "ipsc_microglia": (3.2, 0.4),
    "astrocyte_progenitor": (2.4, 4.2),
    "ipsc_astrocyte": (3.6, 4.2),
    "spinal_microtissue": (5.2, 2.2),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("graph")
    ap.add_argument("--out", default="outputs/dmg_fragment.png")
    args = ap.parse_args()

    with open(args.graph) as fh:
        graph = json.load(fh)

    nodes = {n["id"]: n for n in graph["nodes"]}
    cell_states = [n for n in graph["nodes"] if n["type"] == "CellState"]

    G = nx.DiGraph()
    for n in cell_states:
        G.add_node(n["id"])

    permitted_edges, prohibited_edges, edge_labels = [], [], {}
    for e in graph["edges"]:
        if e["type"] != "transition":
            continue
        s, t = e["source"], e["target"]
        if s not in nodes or t not in nodes:
            continue
        if e["attributes"].get("permitted") is True:
            permitted_edges.append((s, t))
            tw = e["attributes"].get("temporal_window_days")
            if tw:
                edge_labels[(s, t)] = f"{int(tw['min'])}-{int(tw['max'])}d"
        elif e["attributes"].get("permitted") is False:
            prohibited_edges.append((s, t))

    pos = {nid: LAYOUT.get(nid, (0, 0)) for nid in G.nodes}

    fig, ax = plt.subplots(figsize=(14, 9))

    node_colors = [LINEAGE_COLOR.get(
        nodes[nid]["attributes"].get("lineage"), "#e5e7eb") for nid in G.nodes]
    nx.draw_networkx_nodes(G, pos, node_size=2600, node_color=node_colors,
                           edgecolors="#334155", linewidths=1.5, ax=ax)

    nx.draw_networkx_edges(G, pos, edgelist=permitted_edges, ax=ax,
                           width=2.0, edge_color="#334155",
                           arrows=True, arrowsize=18,
                           node_size=2600, connectionstyle="arc3,rad=0.06")
    nx.draw_networkx_edges(G, pos, edgelist=prohibited_edges, ax=ax,
                           width=2.0, edge_color="#dc2626", style="dashed",
                           arrows=True, arrowsize=18,
                           node_size=2600, connectionstyle="arc3,rad=0.18")

    labels = {nid: nodes[nid]["label"].replace(" (", "\n(").replace(
        " / ", "\n") for nid in G.nodes}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=7.2, ax=ax)
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7,
                                 font_color="#1e3a8a", ax=ax,
                                 bbox=dict(boxstyle="round,pad=0.15",
                                           fc="white", ec="none", alpha=0.8))

    # Perturbation overlay: C9orf72 -> targets
    c9_targets = [e["target"] for e in graph["edges"]
                  if e["type"] == "perturbs" and e["source"] == "c9orf72_hre"
                  and e["target"] in pos]
    for t in c9_targets:
        x, y = pos[t]
        ax.scatter([x], [y], s=3400, facecolors="none",
                   edgecolors="#b91c1c", linewidths=2.2, zorder=1)

    legend = [
        mpatches.Patch(color=LINEAGE_COLOR["spinal_ventral"], label="Motor neuron lineage"),
        mpatches.Patch(color=LINEAGE_COLOR["myeloid"], label="Microglia lineage"),
        mpatches.Patch(color=LINEAGE_COLOR["neural_glial"], label="Astrocyte lineage"),
        mpatches.Patch(color=LINEAGE_COLOR["spinal_multicellular"], label="Integrated microtissue"),
        plt.Line2D([0], [0], color="#334155", lw=2, label="Permitted transition (temporal window)"),
        plt.Line2D([0], [0], color="#dc2626", lw=2, ls="--", label="Prohibited transition"),
        plt.Line2D([0], [0], marker="o", markerfacecolor="none",
                   markeredgecolor="#b91c1c", markersize=14, lw=0,
                   label="C9orf72 perturbation target"),
    ]
    ax.legend(handles=legend, loc="lower left", fontsize=8.5, framealpha=0.95)

    ax.set_title("Disease Model Graph fragment: C9orf72 ALS neuroinflammation\n"
                 "three convergent hiPSC lineages, temporal/prohibited "
                 "transition constraints, and disease perturbation",
                 fontsize=12.5)
    ax.axis("off")
    plt.tight_layout()
    fig.savefig(args.out, dpi=170, bbox_inches="tight")
    print(f"Figure written to {args.out}")


if __name__ == "__main__":
    main()
