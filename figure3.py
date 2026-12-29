# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Reproduce Figure 3. See README.md for usage."""

from validation import load_release
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

plt.switch_backend("Agg")
if len(sys.argv) != 3:
    raise SystemExit("Usage: python figure3.py DATA_DIR OUTPUT_DIR")
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
D = load_release(Path(sys.argv[1]))
types = ["acute", "mental_disorder", "substance_influenced", "cumulative", "other", "indeterminate"]
forms = ["vehicle_related", "physical_assault", "fire"]
assert all(set(x["violence_type"].split("|")) <= set(forms) for x in D)
r = [
    [set(x["violence_type"].split("|")) for x in D if x["case_type"] == k]
    for k in types
]
n = list(map(len, r))
m = np.array([[sum(f in z for z in row) for f in forms] for row in r])
assert sum(n) == 94 and m.sum() == sum(len(x["violence_type"].split("|")) for x in D)
p = m / np.array(n)[:, None] * 100
ink = "#1c1d20"
mpl.rcParams.update(
    {
        "font.family": "Times New Roman",
        "font.size": 9,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
    }
)
if not any(f.name == "Times New Roman" for f in mpl.font_manager.fontManager.ttflist):
    mpl.rcParams["font.family"] = "DejaVu Serif"
W, H = 440, 179
fig = plt.figure(figsize=(W / 72, H / 72))
ax = fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0))
ax.axis("off")
navy = "#344961"
slate = "#8395a8"
grey = "#505862"


def line(x, y, u, v, c="#d1d4d7", lw=0.6, **kw):
    ax.plot([x, u], [y, v], color=c, lw=lw, solid_capstyle="round", **kw)


def label(x, y, t, size=9, c=ink, ha="center", bold=False):
    ax.text(
        x,
        y,
        t,
        ha=ha,
        va="center",
        fontsize=size,
        color=c,
        weight="bold" if bold else "normal",
    )


def dot(x, y, c):
    ax.plot(x, y, "o", ms=6.0, mfc=c, mec="white", mew=0.65, zorder=5)


def ref(x, y):
    ax.plot(x, y, "D", ms=3.7, mfc="white", mec=ink, mew=0.9, zorder=6)


base = m.sum(axis=0) / sum(n) * 100
label(4, 10, "Case type", 10, ha="left", bold=True)
label(4, 23, "Cases in group", 8.5, grey, "left")
line(4, 31, 437, 31, grey, 0.75)
for i, t in enumerate(
    ["Acute", "Mental disorder", "Substance-influenced", "Cumulative"]
):
    y = 41 + 22 * i
    label(4, y - 5, t, 9.5, ha="left")
    label(4, y + 5, f"n = {n[i]}", 8.5, grey, "left")
    line(4, y + 11, 437, y + 11, grey if i == 3 else "#d7d9dc")
for j, t in enumerate(["Vehicle-related", "Physical assault", "Fire-setting"]):
    x = 157 + j * 112
    label(x, 10, t, 10, bold=True)
    label(x, 23, f"{m[:, j].sum()} / {len(D)}  ({base[j]:.1f}%)", 8.5, grey)
    for i in range(4):
        y = 41 + 22 * i
        b = x - 44 + 0.88 * base[j]
        a = x - 44 + 0.88 * p[i, j]
        c = navy if a > b else slate
        label(x, y - 5, f"{m[i, j]} ({p[i, j]:.1f}%)", 9.5)
        y += 5
        line(x - 44, y, x + 44, y, "#d0d4d9", 1.1)
        for u in [-44, 0, 44]:
            line(x + u, y - 1.8, x + u, y + 1.8, "#949494", 0.6)
        line(b, y, a, y, c, 2.4)
        dot(a, y, c)
        ref(b, y)
for i, title in enumerate(["Other", "Indeterminate"], 4):
    y = 128 + 15 * (i - 4)
    label(4, y, f"{title} (n = {n[i]})", 9, ha="left")
    for j in range(3):
        label(157 + j * 112, y, str(m[i, j]), 9.5)
line(4, 151, 437, 151, grey, 0.75)
ref(7, 161)
label(15, 161, f"All cases (n = {len(D)})", 8.5, ha="left")
dot(124, 161, navy)
label(132, 161, "Above pooled share", 8.5, ha="left")
dot(222, 161, slate)
label(230, 161, "Below pooled share", 8.5, ha="left")
line(337, 161, 425, 161, grey)
for x, t in [(337, "0%"), (381, "50%"), (425, "100%")]:
    line(x, 159, x, 163, grey)
    label(x, 171, t, 8, grey)
for ext in ["pdf", "svg", "png"]:
    fig.savefig(out / ("Figure_3_violence_by_case_type." + ext), dpi=600)
