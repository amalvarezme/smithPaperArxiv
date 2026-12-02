"""Generate the TikZ figures that replace cut dashboard screenshots.

Reads the anonymized case workspace (problem tree, pillars, hypotheses,
citations, manuscript summary graph) and writes standalone TikZ sources in
paper/Figures/, in the palette and type size of fig-proposal-overview.tex.

The stage line and the AI History phase map are drawn from the state the
dashboard showed at capture (2026-12-01), which is the state the manuscript
describes; that state is fixed below as data, not read from the live
workspace.

Usage: python3 make_tikz_figs.py [--case <workspace>]
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.normpath(os.path.join(HERE, "..", "Figures"))

PREAMBLE = r"""\documentclass[tikz,border=0.6pt]{standalone}
\usepackage{amssymb}
\usetikzlibrary{positioning,arrows.meta,calc,shapes.geometric,fit}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\definecolor{ink}{RGB}{32,37,43}
\definecolor{cool}{RGB}{79,124,172}
\definecolor{cooltint}{RGB}{229,237,245}
\definecolor{amber}{RGB}{224,159,62}
\definecolor{ambertint}{RGB}{253,244,228}
\definecolor{grayar}{RGB}{122,122,122}
\definecolor{softgray}{RGB}{244,245,247}
\definecolor{pgreen}{RGB}{16,150,105}
\definecolor{pblue}{RGB}{43,143,214}
\definecolor{pred}{RGB}{214,64,64}
\tikzset{
  main/.style={font=\fontsize{9pt}{10.8pt}\selectfont},
  small/.style={font=\fontsize{8pt}{9.6pt}\selectfont},
  box/.style={draw=ink, line width=0.7pt, rounded corners=2pt, fill=white,
    align=left, inner sep=3pt, main},
  stage/.style={draw=ink, line width=0.9pt, rounded corners=2pt, fill=cooltint,
    align=center, inner sep=2.5pt, main},
  flow/.style={-{Stealth[length=2.4mm]}, line width=1.2pt, draw=ink},
  thin/.style={-{Stealth[length=2mm]}, line width=0.8pt, draw=ink},
  coord/.style={-{Stealth[length=2.1mm]}, line width=0.9pt, draw=grayar, dashed},
  head/.style={font=\fontsize{9pt}{10.8pt}\selectfont\bfseries, text=ink},
  gate/.style={draw=ink, line width=0.8pt, shape=regular polygon,
    regular polygon sides=6, fill=white, inner sep=0pt, minimum size=5.5mm},
}
\begin{document}
"""

END = "\\end{document}\n"


def tex(s):
    s = s.replace("\\", r"\textbackslash{}")
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_"),
                 ("$", r"\$"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}")):
        s = s.replace(a, b)
    return s


def write(name, body):
    path = os.path.join(FIG, name + ".tex")
    with open(path, "w", encoding="utf-8") as f:
        f.write(PREAMBLE + body + END)
    return path


def load(case, rel):
    with open(os.path.join(case, rel), encoding="utf-8") as f:
        return json.load(f)


def pool_index(case):
    pool = load(case, "sota-pool/candidates.json")
    cands = pool["candidates"] if isinstance(pool, dict) else pool
    out = {}
    for c in cands:
        key = str(c["identifier"]).lower().replace("https://doi.org/", "")
        out[key] = c
    return out


def short_title(t):
    t = re.split(r":\s", t)[0]
    return t


# --------------------------------------------------------------------------
# Problem tree
# --------------------------------------------------------------------------
def problem_tree_tex(case):
    spec = load(case, ".papersmith/model_spec.json")["novelty"]
    pt = spec["problem_tree"]
    cites = load(case, ".papersmith/citations.json")["ideas"]
    pool = pool_index(case)
    xs = [25.5, 80, 134.5]
    w = 51
    L = [r"\begin{tikzpicture}[x=1mm,y=1mm]"]
    # effects (top row)
    eff = pt["effects"]
    for j, e in enumerate(eff):
        cols = [int(x[2:]) - 1 for x in e["caused_by"]]
        cx = sum(xs[c] for c in cols) / len(cols)
        tw = (xs[max(cols)] - xs[min(cols)]) + w - 6
        L.append(rf"\node[box, text width={tw:.1f}mm, anchor=south] (e{j}) at ({cx:.1f},0)"
                 rf" {{\textbf{{{e['id']}}}\enspace {tex(e['text'])}}};")
    L.append(r"\node[small, text=grayar, anchor=south west, inner sep=0] at (0,13) {\itshape Effects};")
    # central problem
    L.append(rf"\node[box, fill=ambertint, draw=amber, line width=1.4pt, align=center, text width=153mm, anchor=north] (cp) at (80,-9)"
             rf" {{\textbf{{Central problem}}\\ {tex(pt['central']['text'])}}};")
    for j, e in enumerate(eff):
        L.append(rf"\draw[flow] (cp.north -| e{j}.south) -- (e{j}.south);")
    # causes
    for i, c in enumerate(pt["causes"]):
        L.append(rf"\node[box, fill=cooltint, text width={w-6}mm, anchor=north] (c{i}) at ({xs[i]},-31)"
                 rf" {{\textbf{{{c['id']}}}\enspace {tex(c['text'])}}};")
        L.append(rf"\draw[flow] (c{i}.north) -- (c{i}.north |- cp.south);")
    L.append(r"\node[small, text=grayar, anchor=south west, inner sep=0] at (0,-30.2) {\itshape Direct causes};")
    for i, c in enumerate(pt["causes"]):
        items = []
        for e in cites.get("cause:" + c["id"], []):
            p = pool.get(e["id"].lower())
            if p:
                items.append(rf"\textbullet\ {tex(short_title(p['title']))} ({p['year']})")
        txt = r"\\[1pt]".join(items)
        L.append(rf"\node[box, small, draw=grayar, line width=0.5pt, fill=softgray, text width={w-6}mm, anchor=north] (s{i})"
                 rf" at ([yshift=-4mm]c{i}.south) {{\textit{{Cited state-of-the-art works}}\\[2pt] {txt}}};")
        L.append(rf"\draw[grayar, line width=0.7pt] (s{i}.north) -- (c{i}.south);")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)


# --------------------------------------------------------------------------
# Pillars and hypotheses
# --------------------------------------------------------------------------
def pillars_tex(case):
    spec = load(case, ".papersmith/model_spec.json")["novelty"]
    colors = {"pillar-1": "pgreen", "pillar-2": "pblue", "pillar-3": "pred"}
    # pillar box: x0, width; hypothesis columns: list of x0 under the pillar
    lay = {"pillar-1": (0, 36, [0]), "pillar-2": (40, 78, [40, 80]), "pillar-3": (122, 38, [122])}
    hw = 38
    L = [r"\begin{tikzpicture}[x=1mm,y=1mm]"]
    for p in spec["pillars"]:
        x0, w, _ = lay[p["id"]]
        name = re.sub(r"^Pillar \d+:\s*", "", p["name"])
        name = name[0].upper() + name[1:]
        num = p["id"].split("-")[1]
        col = colors[p["id"]]
        L.append(rf"\node[box, text width={w-6}mm, anchor=north west, minimum height=28.5mm] ({p['id']}) at ({x0},0)"
                 rf" {{{{\color{{{col}}}\bfseries Pillar {num} \textperiodcentered\ {tex(p['badge'].lower())}}}\\[1pt] {tex(name)}}};")
        L.append(rf"\draw[{col}, line width=2.4pt] ([xshift=0.8mm]{p['id']}.north west) -- ([xshift=-0.8mm]{p['id']}.north east);")
    for pid, (x0, w, cols) in lay.items():
        col = colors[pid]
        hs = [h for h in spec["hypotheses"] if pid in h["pillars"]]
        per = -(-len(hs) // len(cols))
        for ci, cx in enumerate(cols):
            prev = None
            for h in hs[ci * per:(ci + 1) * per]:
                exps = h.get("experiments") or []
                etxt = "tested in " + ", ".join(exps) if exps else ""
                nid = "h" + h["id"].lower()
                at = f"({cx+4},-33)" if prev is None else f"([yshift=-1.6mm]{prev}.south west)"
                L.append(rf"\node[box, small, text width={hw-10}mm, anchor=north west, draw={col}, line width=0.6pt] ({nid})"
                         rf" at {at} {{\textbf{{{h['id']}}}\enspace {tex(h['title'])}\\{{\color{{grayar}}{etxt}}}}};")
                L.append(rf"\draw[{col}, line width=0.9pt, -{{Stealth[length=1.8mm]}}] ({cx+1.5},-28.5) |- ({nid}.west);")
                prev = nid
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)

# --------------------------------------------------------------------------
# Manuscript summary graph, by layer
# --------------------------------------------------------------------------
def summary_tex(case):
    g = load(case, ".papersmith/manuscript_graph.json")
    kind = {n["id"]: n["type"] for n in g["nodes"]}
    counts = {}
    for n in g["nodes"]:
        counts[n["type"]] = counts.get(n["type"], 0) + 1
    edges = {}
    for e in g["edges"]:
        k = (kind[e["from"]], e["rel"], kind[e["to"]])
        edges[k] = edges.get(k, 0) + 1
    name = {"topic": "Topic", "problem": "Problem", "pillar": "Pillars",
            "hypothesis": "Hypotheses", "sota": "Main state-of-the-art works",
            "base_concept": "Base mathematics", "novelty_concept": "Novelty mathematics",
            "experiment": "Experiments", "finding": "Findings", "conclusion": "Conclusions"}
    pos = {"base_concept": (0, 22), "novelty_concept": (42, 22), "sota": (84, 22),
           "topic": (0, 0), "problem": (42, 0), "pillar": (84, 0), "hypothesis": (126, 0),
           "conclusion": (42, -22), "finding": (84, -22), "experiment": (126, -22)}
    L = [r"\begin{tikzpicture}[x=1mm,y=1mm]"]
    for k, (x, y) in pos.items():
        fill = "ambertint" if k in ("base_concept", "novelty_concept") else (
            "softgray" if k == "sota" else "cooltint")
        draw = "amber" if k in ("base_concept", "novelty_concept") else "ink"
        L.append(rf"\node[stage, fill={fill}, draw={draw}, text width=23mm, minimum height=12mm, anchor=west] ({k}) at ({x},{y})"
                 rf" {{{name[k]}\\ {{\bfseries {counts.get(k, 0)}}}}};")
    lab = {"frames": "frames", "decomposes_into": r"decomposes\\into", "predicts": "predicts",
           "tested_in": "tested in", "yields": "yields", "summarized_in": r"summarized\\in",
           "about": "about", "builds_on": "builds on"}
    route = {
        ("topic", "problem"): ("(topic.east)", "(problem.west)", "above"),
        ("problem", "pillar"): ("(problem.east)", "(pillar.west)", "above"),
        ("pillar", "hypothesis"): ("(pillar.east)", "(hypothesis.west)", "above"),
        ("hypothesis", "experiment"): ("(hypothesis.south)", "(experiment.north)", "right"),
        ("sota", "pillar"): ("(sota.south)", "(pillar.north)", "right"),
        ("experiment", "finding"): ("(experiment.west)", "(finding.east)", "above"),
        ("finding", "conclusion"): ("(finding.west)", "(conclusion.east)", "above"),
        ("base_concept", "novelty_concept"): ("(base_concept.east)", "(novelty_concept.west)", "above"),
    }
    for (a, rel, b), n in sorted(edges.items()):
        if (a, b) not in route:
            continue
        s, t, where = route[(a, b)]
        text = rf"{lab[rel]}\\({n})" if where == "above" and "\\" not in lab[rel] else rf"{lab[rel]} ({n})"
        L.append(rf"\draw[thin] {s} -- node[small, {where}, align=center, inner sep=1.5pt] {{{text}}} {t};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L), counts, edges

# --------------------------------------------------------------------------
# Stage line and AI History phase map (captured state)
# --------------------------------------------------------------------------
CASE_PHASES = [
    # number, label, gate, status at capture, events, decisions (success, iteration, pending)
    (1, "Harness", "G-HARNESS", "PASS", 0, (0, 0, 0)),
    (2, "Plausibility", "G-SOTA", "PASS", 0, (0, 0, 0)),
    (3, "Ingestion", "G-INGEST", "PASS", 0, (0, 0, 0)),
    (4, "Proposal deliberation", "G-PROP", "ACTIVE", 44, (0, 21, 1)),
    (5, "Proof of concept and experiments", "G-EXP-POC", "ACTIVE", 23, (0, 22, 1)),
    (6, "Scaffolding", "G-SCAFFOLD", "PASS", 0, (0, 0, 0)),
    (7, "Declarations", "G-DECLARATIONS", "PASS", 27, (1, 12, 0)),
    (8, "Writing", "G-WRITING", "PASS", 0, (0, 0, 0)),
    (9, "Figures", "G-FIGURES", "PASS", 0, (0, 0, 0)),
    (10, "Paper", "G-PDF", "PASS", 0, (0, 0, 0)),
    (11, "Audit", "G-AUDIT", "PENDING", 0, (0, 0, 0)),
]

STATUS_WORD = {"PASS": "passed", "ACTIVE": "in progress", "PENDING": "pending"}


def status_style(st):
    if st == "PASS":
        return "draw=ink, fill=cooltint"
    if st == "ACTIVE":
        return "draw=amber, fill=ambertint, line width=1.4pt"
    return "draw=grayar, fill=white, dashed"


def stage_line_tex():
    L = [r"\begin{tikzpicture}[x=1mm,y=1mm]"]
    step = 14.6
    for i, (n, label, gate, st, ev, dec) in enumerate(CASE_PHASES):
        x = 7 + i * step
        L.append(rf"\node[circle, minimum size=8mm, inner sep=0, line width=0.9pt, {status_style(st)}, main] (p{n}) at ({x},0) {{\bfseries {n}}};")
        lab = {"Proof of concept and experiments": "Proof of concept, experiments"}.get(label, label)
        tw = ", text width=24mm" if " " in lab else ""
        if i % 2 == 0:
            L.append(rf"\node[small, align=center{tw}, inner sep=1pt, anchor=north] at ({x},-5.2) {{{lab}}};")
        else:
            L.append(rf"\node[small, align=center{tw}, inner sep=1pt, anchor=south] at ({x},5.2) {{{lab}}};")
        if i:
            prev = CASE_PHASES[i - 1][0]
            sty = "flow" if CASE_PHASES[i - 1][3] == "PASS" and st == "PASS" else "coord"
            L.append(rf"\draw[{sty}, line width=1pt] (p{prev}.east) -- (p{n}.west);")
    L.append(r"\node[small, anchor=north, align=center] at (76,-14) {"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[circle, draw=ink, fill=cooltint, line width=0.7pt, minimum size=3mm, inner sep=0]{};\ passed (8)\qquad"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[circle, draw=amber, fill=ambertint, line width=1.4pt, minimum size=3mm, inner sep=0]{};\ in progress (2)\qquad"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[circle, draw=grayar, dashed, line width=0.7pt, minimum size=3mm, inner sep=0]{};\ pending (1)};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)

def history_map_tex():
    L = [r"\begin{tikzpicture}[x=1mm,y=1mm]"]
    bw, gap, rowh = 30, 13.3, 28
    rows = [CASE_PHASES[0:4], CASE_PHASES[4:8], CASE_PHASES[8:11]]
    pos = {}
    for r, row in enumerate(rows):
        for c, ph in enumerate(row):
            col = c if r != 1 else 3 - c
            pos[ph[0]] = (col * (bw + gap) + bw / 2, -r * rowh)
    short = {"Proof of concept and experiments": "Proof of concept and experiments",
             "Proposal deliberation": "Proposal deliberation"}
    for (n, label, gate, st, ev, dec) in CASE_PHASES:
        x, y = pos[n]
        s, it, pe = dec
        parts = [f"{ev} ev"]
        if s:
            parts.append(rf"\checkmark{s}")
        if it:
            parts.append(rf"$\cdots${it}")
        if pe:
            parts.append(rf"?{pe}")
        meta = r"\enspace ".join(parts)
        L.append(rf"\node[box, {status_style(st)}, text width={bw-5}mm, minimum height=19mm, align=left, inner sep=2.5pt] (p{n}) at ({x},{y})"
                 rf" {{{{\small\color{{grayar}}Phase {n}}}\\{{\bfseries {short.get(label, label)}}}\\{{\small {meta}}}}};")
    tt = r"\fontsize{7.8pt}{9pt}\ttfamily"
    for (n, label, gate, st, ev, dec) in CASE_PHASES:
        x, y = pos[n]
        if n == 11:
            L.append(rf"\node[gate] (g{n}) at ({x+bw/2+gap/2},{y}) {{}};")
            L.append(rf"\node[font={tt}, anchor=south, inner sep=1pt] at ({x+bw/2+gap/2},{y+10.2}) {{{gate}}};")
            L.append(rf"\draw[grayar, line width=0.5pt] (g{n}.north) -- ({x+bw/2+gap/2},{y+10.2});")
            L.append(rf"\draw[thin] (p{n}.east) -- (g{n});")
            continue
        a, b = pos[n], pos[n + 1]
        if a[1] == b[1]:
            gx = (a[0] + b[0]) / 2
            L.append(rf"\node[gate] (g{n}) at ({gx},{a[1]}) {{}};")
            L.append(rf"\node[font={tt}, anchor=south, inner sep=1pt] at ({gx},{a[1]+10.2}) {{{gate}}};")
            L.append(rf"\draw[grayar, line width=0.5pt] (g{n}.north) -- ({gx},{a[1]+10.2});")
            e1, e2 = ("east", "west") if b[0] > a[0] else ("west", "east")
            L.append(rf"\draw[thin] (p{n}.{e1}) -- (g{n}); \draw[thin] (g{n}) -- (p{n+1}.{e2});")
        else:
            gy = (a[1] + b[1]) / 2
            L.append(rf"\node[gate] (g{n}) at ({a[0]},{gy}) {{}};")
            L.append(rf"\node[font={tt}, anchor=west, inner sep=1pt] at ([xshift=1.2mm]g{n}.east) {{{gate}}};")
            L.append(rf"\draw[thin] (p{n}.south) -- (g{n}); \draw[thin] (g{n}) -- (p{n+1}.north);")
    L.append(r"\node[small, anchor=north west, align=left] at (0,-67) {"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[draw=ink, fill=cooltint, line width=0.7pt, minimum width=4mm, minimum height=3mm, inner sep=0]{};\ passed\quad"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[draw=amber, fill=ambertint, line width=1.4pt, minimum width=4mm, minimum height=3mm, inner sep=0]{};\ in progress\quad"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[draw=grayar, dashed, line width=0.7pt, minimum width=4mm, minimum height=3mm, inner sep=0]{};\ pending\quad"
             r"\tikz[baseline={([yshift=-0.6ex]current bounding box.center)}]\node[gate, minimum size=3.6mm]{};\ gate\quad"
             r" ev: events\quad \checkmark\ successful\quad $\cdots$ iteration\quad ? to be decided};")
    L.append(r"\end{tikzpicture}")
    return "\n".join(L)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default=os.path.expanduser("~/Documents/josePinns/Paper_EEIA"))
    a = ap.parse_args()
    print(write("fig-problem-tree", problem_tree_tex(a.case)))
    print(write("fig-pillars-hypotheses", pillars_tex(a.case)))
    body, counts, edges = summary_tex(a.case)
    print(write("fig-summary-graph", body))
    print(counts)
    print(edges)
    print(write("fig-stage-line", stage_line_tex()))
    print(write("fig-history-map", history_map_tex()))


if __name__ == "__main__":
    main()
