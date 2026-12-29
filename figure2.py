# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Reproduce Figure 2. See README.md for usage."""

from validation import load_release
import sys
from collections import Counter
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

plt.switch_backend("Agg")
if len(sys.argv) != 3:
    raise SystemExit("Usage: python figure2.py DATA_DIR OUTPUT_DIR")
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
TARGETS = ["multiple_direct_targets", "persons_in_setting_exposed", "single_target"]
teal = "#036879"
ochre = "#d4934e"
ink = "#172c35"
gray = "#bac6cc"
mpl.rcParams.update(
    {
        "font.family": "Times New Roman",
        "font.size": 8,
        "axes.linewidth": 0.55,
        "axes.edgecolor": "#7b8c95",
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.labelcolor": ink,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
    }
)
if not any(f.name == "Times New Roman" for f in mpl.font_manager.fontManager.ttflist):
    mpl.rcParams["font.family"] = "DejaVu Serif"
W, H = 440, 436
fig = plt.figure(figsize=(W / 72, H / 72))


def label(x, top, t, **kw):
    return fig.text(x / W, 1 - top / H, t, va="center", **kw)


def title(x, top, k, t):
    label(x, top, k, fontsize=12, weight="bold")
    label(x + 14, top, t, fontsize=9.5, weight="bold")


def axes(left, top, w, h):
    ax = fig.add_axes([left / W, 1 - (top + h) / H, w / W, h / H])
    ax.patch.set_visible(False)
    ax.tick_params(length=0, pad=4, labelsize=7.5)
    return ax


def grid(ax, d):
    ax.grid(axis=d, lw=0.45, color="#dce4e7")


rows = load_release(Path(sys.argv[1]))
off = [
    "endangering_public_security_by_dangerous_means",
    "arson",
    "intentional_homicide",
    "intentional_injury",
]


def tags(r, k):
    return set(r[k].split("|"))


matrix = [
    [sum(r["target_scope"] == t and o in tags(r, "offence") for r in rows) for o in off]
    for t in TARGETS
]
assert len(rows) == len({r["case_id"] for r in rows}) == 95
years = range(2009, 2024)
y = Counter(int(r["event_year"]) for r in rows)
assert sum(y[k] for k in years) == 95
title(3, 10, "a", "Cases by year of occurrence")
a = axes(31, 23, 404, 66)
a.set(
    xlim=(2008.5, 2023.5),
    ylim=(0, 21),
    xticks=list(years),
    yticks=[0, 5, 10, 15, 20],
    ylabel="Cases",
)
a.tick_params(axis="y", length=2, width=0.55)
for k in years:
    a.bar(k, y[k], width=0.62, color=teal if 2014 <= k <= 2018 else "#88b6bf")
    a.text(k, y[k] + 0.5, str(y[k]), ha="center", va="bottom", fontsize=8)
title(3, 121, "b", "Target selection by case type")
title(225, 121, "c", "Behavioural purposes by evidence source")
types = [
    "acute",
    "mental_disorder",
    "substance_influenced",
    "cumulative",
    "other",
    "indeterminate",
]
b = axes(81, 153, 130, 112)
b.set_axis_off()
b.set(xlim=(0, 4), ylim=(6, 0))
cmap = LinearSegmentedColormap.from_list("bluegreen", ["#f4f7f8", "#94bfc5", teal])
edges = [0, 0.94, 2.38, 3.15, 4]
for j, v in enumerate(["Specific", "Opportunistic", "Group", "Setting"]):
    b.text(
        (edges[j] + edges[j + 1]) / 2, -0.38, v, ha="center", va="center", fontsize=7.3
    )
for i, (k, t) in enumerate(
    zip(
        types,
        [
            "Acute",
            "Mental disorder",
            "Substance-influenced",
            "Cumulative",
            "Other",
            "Indeterminate",
        ],
    )
):
    group = [r for r in rows if r["case_type"] == k]
    n = len(group)
    b.text(-0.1, i + 0.5, t, ha="right", va="center", fontsize=7.5)
    vals = [
        sum(key in tags(r, "target_selection") for r in group)
        for key in ["specific_target", "opportunistic", "group_based", "setting_based"]
    ]
    for j, u in enumerate(vals):
        v = u / n
        b.add_patch(
            Rectangle(
                (edges[j], i),
                edges[j + 1] - edges[j],
                1,
                facecolor=cmap((u / 47) ** 0.78),
                edgecolor="white",
                lw=1,
            )
        )
        b.text(
            (edges[j] + edges[j + 1]) / 2,
            i + 0.5,
            str(u),
            ha="center",
            va="center",
            color="white" if u / 47 > 0.60 else ink,
        )
label(110, 291, "Cases per label (multiple labels allowed)", ha="center")
amber = "#ad531b"
for x, t, fc, ec in [
    (229, "Documented only", "white", ink),
    (313, "Including inferred purposes", amber, amber),
]:
    fig.add_artist(
        plt.Line2D(
            [x / W],
            [1 - 139 / H],
            transform=fig.transFigure,
            marker="o",
            markersize=4.8,
            mfc=fc,
            mec=ec,
            markeredgewidth=1,
        )
    )
    label(x + 6, 139, t)
c = axes(305, 153, 97, 112)
c.set(
    xlim=(-2, 42),
    ylim=(4.5, -0.5),
    yticks=range(5),
    yticklabels=[
        "Emotional release",
        "Retaliation",
        "Self-directed outcome",
        "Instrumental goal",
        "Attention seeking",
    ],
    xticks=[0, 10, 20, 30, 40],
)
grid(c, "x")
c.spines["left"].set_visible(False)
for i, key in enumerate(
    [
        "emotional_release",
        "retaliation",
        "self_directed_outcome",
        "instrumental_goal",
        "attention_seeking",
    ]
):
    z = sum(key in tags(r, "documented_purpose") for r in rows)
    q = sum(
        key in tags(r, "documented_purpose") | tags(r, "inferred_purpose") for r in rows
    )
    c.plot([z, q], [i, i], lw=1.5, c=amber)
    c.plot(z, i, "o", ms=5.7, mfc="white", mec=ink, mew=0.9)
    c.plot(q, i, "o", ms=3.1 if q - z <= 1 else 5.6, mfc=amber, mec="white", mew=0.4)
    c.text(51, i, f"{z} → {q}", ha="center", va="center")
label(353, 291, "Cases", ha="center")
title(3, 310, "d", "Scope of targeting by offence")
d = axes(135, 354, 302, 78)
d.set_axis_off()
d.set(xlim=(0, 4), ylim=(3, 0))
cm = LinearSegmentedColormap.from_list("teal", ["#f4f7f8", "#94bfc5", teal])
for j, t in enumerate(
    [
        "Endangering public\nsecurity by dangerous\nmeans",
        "Arson",
        "Intentional\nhomicide",
        "Intentional\ninjury",
    ]
):
    n = sum(row[j] for row in matrix)
    d.text(j + 0.5, -0.12, t + f"\n(n = {n})", ha="center", va="bottom", fontsize=7.8)
    for i, row in enumerate(matrix):
        v = row[j] / n
        d.add_patch(
            Rectangle((j, i), 1, 1, facecolor=cm(v**0.78), edgecolor="white", lw=1.1)
        )
        d.text(
            j + 0.5,
            i + 0.5,
            f"{row[j]} ({v:.0%})",
            ha="center",
            va="center",
            color="white" if v > 0.73 else ink,
            fontsize=9,
        )
for i, t in enumerate(
    ["Multiple direct targets", "People at risk in a place or vehicle", "Single target"]
):
    d.text(-0.08, i + 0.5, t, ha="right", va="center")
fig.canvas.draw()
for ext in ["png", "pdf", "svg"]:
    fig.savefig(out / ("Figure_2_dataset_overview." + ext), dpi=600)
