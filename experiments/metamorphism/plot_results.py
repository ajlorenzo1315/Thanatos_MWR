import csv

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


ROOT = (
    Path(__file__).resolve()
    .parent.parent.parent
)

EVIDENCE = ROOT / "evidence" / "metamorphism"

with (EVIDENCE / "results.csv").open() as file:

    results = list(csv.DictReader(file))


metrics = [
    ("source_bytes", "Source size (bytes)"),
    ("bytecode_bytes", "Bytecode size (bytes)"),
    ("instructions", "Instruction count"),
    ("source_entropy", "Entropy (bits/byte)"),
    ("best_time_ns", "Best runtime (ns)"),
    ("equivalence_percent", "Equivalence (%)")
]

fig, axes = plt.subplots(
    2, 3,
    figsize=(15, 8)
)

names = [
    row["variant"]
    for row in results
]

for axis, (key, title) in zip(
    axes.flat,
    metrics
):

    values = [
        float(row[key])
        for row in results
    ]

    bars = axis.bar(
        names,
        values,
        color=[
            "#2563eb",
            "#0d9488",
            "#d97706",
            "#64748b"
        ]
    )

    axis.set_title(title)

    axis.bar_label(
        bars,
        fmt="%.2f",
        fontsize=8
    )

    axis.tick_params(
        axis="x",
        labelrotation=15
    )

    if key == "equivalence_percent":
        axis.set_ylim(0, 115)

fig.suptitle(
    "Thanatos - Metamorphism Laboratory"
)

plt.tight_layout()

plt.savefig(
    EVIDENCE / "metamorphism_comparison.png",
    dpi=200
)
