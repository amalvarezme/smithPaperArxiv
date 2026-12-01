"""Render the SOTA atlas (sota-pool/atlas.json) as a static figure.

One node per system, grouped and coloured by its pool family
(sota-pool/candidates.json); node area grows with the system's planet count;
grey edges are the atlas links between systems. Reads files only.
"""
import json, math, collections, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

atlas = json.load(open("sota-pool/atlas.json"))
pool = json.load(open("sota-pool/candidates.json"))["candidates"]
norm = lambda i: str(i).replace("arXiv:", "").lower()
family = {norm(r["identifier"]): r.get("family", "Other") for r in pool}

systems = atlas["systems"]
fam_of = {s["id"]: family.get(norm(s["id"]), "Other") for s in systems}
fams = sorted(set(fam_of.values()), key=lambda f: -sum(1 for v in fam_of.values() if v == f))
by_fam = collections.defaultdict(list)
for s in systems:
    by_fam[fam_of[s["id"]]].append(s)

pos = {}
R = 1.0
for k, f in enumerate(fams):
    ang = 2 * math.pi * k / len(fams)
    cx, cy = R * math.cos(ang), R * math.sin(ang)
    members = by_fam[f]
    r = 0.09 + 0.028 * len(members)
    for j, s in enumerate(members):
        a = 2 * math.pi * j / max(1, len(members)) + ang
        pos[s["id"]] = (cx + r * math.cos(a), cy + r * math.sin(a))

palette = ["#1b6ca8", "#d1495b", "#2e8b57", "#edae49", "#7b5ea7", "#00798c", "#8c564b", "#7f7f7f"]
colour = {f: palette[i % len(palette)] for i, f in enumerate(fams)}

fig, ax = plt.subplots(figsize=(7.0, 4.6))
cross = 0
for l in atlas["links"]:
    a, b = l["from_system"], l["to_system"]
    if a in pos and b in pos:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        same = fam_of[a] == fam_of[b]
        cross += 0 if same else 1
        ax.plot([x1, x2], [y1, y2], color="#9a9a9a", lw=0.6, alpha=0.55, zorder=1,
                linestyle=":" if same else "-")
for s in systems:
    x, y = pos[s["id"]]
    n = len(s.get("planets", []))
    ax.scatter([x], [y], s=12 + 9 * n, color=colour[fam_of[s["id"]]], edgecolor="white",
               linewidth=0.6, zorder=2)
for k, f in enumerate(fams):
    ang = 2 * math.pi * k / len(fams)
    cx, cy = math.cos(ang), math.sin(ang)
    r = 0.09 + 0.028 * len(by_fam[f]) + 0.12
    ha = "left" if cx > 0.25 else ("right" if cx < -0.25 else "center")
    va = "bottom" if cy > 0.6 else ("top" if cy < -0.6 else "center")
    words = f.split(); half = (len(words) + 1) // 2
    label = " ".join(words[:half]) + "\n" + " ".join(words[half:]) + f" ({len(by_fam[f])})"
    ax.text(cx + r * cx, cy + r * cy, label, ha=ha, va=va, fontsize=7, color=colour[f])
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], color="#9a9a9a", lw=0.8, label="link between families"),
                   Line2D([], [], color="#9a9a9a", lw=0.8, ls=":", label="link within a family")],
          loc="lower left", fontsize=7, frameon=False)
ax.set_xlim(-2.4, 2.4); ax.set_ylim(-1.65, 1.65)
ax.set_aspect("equal"); ax.axis("off")
fig.tight_layout(pad=0.2)
fig.savefig("paper/Figures/fig-atlas.pdf")
print(json.dumps({"systems": len(systems), "planets": sum(len(s.get("planets", [])) for s in systems),
                  "links": len(atlas["links"]), "cross_family_links": cross,
                  "families": {f: len(by_fam[f]) for f in fams}}))
