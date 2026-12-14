"""Figure 5 - Human experiments that test three model predictions.

Rows
  Experiment 1 (a-c)  recall error by set size (a), misbinding rate by set
                      size and target-distractor spatial distance in human
                      participants (b), and the 16 cell means against those
                      of MemGP in Fig. 2m (c)
  Experiment 2 (d-f)  retrocue and confidence: recall error (d), confidence
                      rating (e), and recall error at each rating (f)
  Experiment 3 (g-i)  retrocue and repulsion between two colors: recall
                      error (g), bias (h), and error distributions (i)

Inputs: data/memgp_experiments (participant-level tables without identifiers)
and results/setsize/setsize_misbinding_trials.csv (Fig. 2m, for panel c).

Sizing and style follow Figure 3: drawn at the printed size, no text below
7 pt except the legend of panel c (6 pt), human panels in plum, lighter = neutral.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats

from figures import nature_style as ns
from figures.fig2_setsize import misbinding_rate


ns.set_style(8)
FIG_W, FIG_H = 6.5, 6.75

FS_MIN = 7.0
FS_LEGEND = 6.0  # legend inside panel c
FS_NOTE = 7.5
FS_HEAD = 8.0
FS_PANEL = 11.0

OUT = Path(ns.out_path("fig5_experiments"))
SOURCE = OUT.parent / "fig5_experiments_source_data.csv"
DATA = Path(ns.data_path("memgp_experiments"))

INK = ns.INK
GREY = ns.GREY
HUMAN = dict(accent=ns.PLUM, cued=ns.PLUM, neutral=ns.PLUM_LT)
HUMAN_CMAP = LinearSegmentedColormap.from_list("human_seq", ["#FBF8FB"] + ns.PLUM_SEQ)
# Histogram conditions use the human shades of the bar panels.
PAIR = dict(neutral=ns.PLUM_LT, valid=ns.PLUM)

ROW_TITLES = (
    "Experiment 1: misbinding across set sizes and target–distractor distances",
    "Experiment 2: recall error and confidence after a retrocue",
    "Experiment 3: repulsion between two colors after a retrocue",
)


def head(ax, text, color):
    ax.set_title(text, loc="left", fontsize=FS_HEAD, fontweight="bold",
                 color=color, pad=3)


def stars(p):
    return "***" if p < 1e-3 else "**" if p < 1e-2 else "*" if p < 0.05 else "ns"


def sig_bracket(ax, p, y, x0=0, x1=1):
    lo, hi = ax.get_ylim()
    tick = 0.028 * (hi - lo)
    ax.plot([x0, x0, x1, x1], [y - tick, y, y, y - tick], color=INK, lw=0.9,
            clip_on=False, zorder=6)
    label = stars(p)
    ax.text((x0 + x1) / 2, y + 0.008 * (hi - lo), label, ha="center",
            va="bottom", fontsize=FS_HEAD + 1 if label != "ns" else FS_MIN,
            fontweight="bold" if label != "ns" else "normal", color=INK)


# ---------------------------------------------------------------------------
# data
# ---------------------------------------------------------------------------
def wide(name, index, column, value):
    d = pd.read_csv(DATA / name)
    return d.pivot(index=index, columns=column, values=value)


def exp1_cells():
    d = pd.read_csv(DATA / "exp1_human_cell_rates.csv")
    subj = d.pivot_table(index="subject", columns=["set_size", "distance"],
                         values="misbinding_rate") * 100.0
    Ns, dists, model, model_sem = misbinding_rate()
    mean = subj.mean().unstack("distance").reindex(index=Ns, columns=dists)
    sem = subj.sem().unstack("distance").reindex(index=Ns, columns=dists)
    return dict(Ns=Ns, dists=dists, human=mean.to_numpy(), human_sem=sem.to_numpy(),
                model=model, model_sem=model_sem, n=len(subj))


# ---------------------------------------------------------------------------
# Experiment 1
# ---------------------------------------------------------------------------
def error_by_set_size(ax):
    """Mean absolute error by set size: thin lines are the subjects; points
    are means +/- s.e.m. across subjects."""
    err = wide("exp1_human_error_by_set_size.csv", "subject", "set_size", "abs_error")
    x = np.arange(err.shape[1])
    for _, row in err.iterrows():
        ax.plot(x, row.to_numpy(), color=GREY, lw=0.4, alpha=0.5, zorder=1)
    ax.errorbar(x, err.mean().to_numpy(), yerr=err.sem().to_numpy(), color=ns.PLUM,
                marker="o", ms=4.5, mec=INK, mew=0.5, lw=1.5, capsize=1.5,
                elinewidth=0.9, zorder=3)
    ax.axhline(90, color=GREY, lw=0.8, ls=(0, (3, 2)), zorder=0)
    ax.text(-0.25, 88, "chance", ha="left", va="top", fontsize=FS_MIN, color=GREY)
    ax.set_xticks(x)
    ax.set_xticklabels([int(n) for n in err.columns])
    ax.set_xlim(-0.3, x[-1] + 0.3)
    ax.set_ylim(0, 95)
    ax.set_yticks([0, 30, 60, 90])
    ax.set_xlabel("Set size $N$")
    ax.set_ylabel("Recall error (deg)")
    ns.clean(ax)
    head(ax, "Recall error", HUMAN["accent"])
    return err


def heatmap(ax, cells, key, cmap, theme, title, vmax):
    rate = cells[key]
    im = ax.imshow(rate, aspect="auto", origin="lower", cmap=cmap, vmin=0.0, vmax=vmax)
    ax.set_xticks(range(len(cells["dists"])))
    ax.set_xticklabels(cells["dists"])
    ax.set_yticks(range(len(cells["Ns"])))
    ax.set_yticklabels(cells["Ns"])
    ax.set_xlabel("Spatial distance (deg)")
    ax.set_ylabel("Set size $N$")
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = ax.figure.colorbar(im, ax=ax, fraction=0.05, pad=0.03)
    cb.ax.tick_params(labelsize=FS_MIN, length=2)
    cb.ax.set_title("%", fontsize=FS_MIN, pad=2)
    cb.outline.set_visible(False)
    head(ax, title, theme["accent"])


def cell_scatter(ax, cells):
    h, m = cells["human"], cells["model"]
    markers = ("o", "s", "^", "D")
    shades = ns.PLUM_SEQ[1:]
    for i, N in enumerate(cells["Ns"]):
        for j, dist in enumerate(cells["dists"]):
            ax.errorbar(h[i, j], m[i, j], xerr=cells["human_sem"][i, j],
                        yerr=cells["model_sem"][i, j], fmt="none", ecolor=GREY,
                        elinewidth=0.7, zorder=2)
            ax.plot(h[i, j], m[i, j], ls="none", marker=markers[j], ms=4.8,
                    mfc=shades[i], mec=INK, mew=0.5, zorder=3)
    hi = 21.0
    ax.plot([0, hi], [0, hi], color=GREY, lw=0.8, ls=(0, (3, 2)), zorder=1)
    r, p = stats.pearsonr(h.ravel(), m.ravel())
    ax.text(0.97, 0.05, f"$r$ = {r:.2f}", transform=ax.transAxes, ha="right",
            va="bottom", fontsize=FS_NOTE, color=INK)
    ax.set_xlim(0, hi)
    ax.set_ylim(0, hi)
    ax.set_xticks([0, 10, 20])
    ax.set_yticks([0, 10, 20])
    ax.set_xlabel("Human misbinding (%)")
    ax.set_ylabel("MemGP misbinding (%)")
    ns.clean(ax)
    size_handles = [plt.Line2D([], [], ls="none", marker="o", ms=3.3, mfc=shades[i],
                               mec=INK, mew=0.5, label=f"$N$={N}")
                    for i, N in enumerate(cells["Ns"])]
    dist_handles = [plt.Line2D([], [], ls="none", marker=markers[j], ms=3.3, mfc="white",
                               mec=INK, mew=0.7, label=f"{d}°")
                    for j, d in enumerate(cells["dists"])]
    ax.legend(handles=size_handles + dist_handles, ncol=2, fontsize=FS_LEGEND,
              loc="upper left", bbox_to_anchor=(-0.02, 1.02), handletextpad=0.0,
              borderpad=0.0, labelspacing=0.1, columnspacing=0.3)
    head(ax, "Human vs. MemGP", INK)
    return r, p


# ---------------------------------------------------------------------------
# paired conditions (Experiments 2 and 3)
# ---------------------------------------------------------------------------
def paired_bars(ax, table, first, second, labels, theme, ylabel, title,
                solid, lines=True, ylim=None, scale=1.0):
    """Two within-subject conditions: bars are means +/- s.e.m. across
    subjects; thin lines are the subjects."""
    a = table[first].to_numpy(float) * scale
    b = table[second].to_numpy(float) * scale
    if lines:
        for ya, yb in zip(a, b):
            ax.plot([0, 1], [ya, yb], color=GREY, lw=0.4, alpha=0.45, zorder=3)
    kw = dict(edgecolor="white", linewidth=0.8) if solid else dict(linewidth=0)
    for x, y, key in ((0, a, "neutral"), (1, b, "cued")):
        ax.bar(x, y.mean(), 0.60, color=theme[key], zorder=2, **kw)
        ax.errorbar(x, y.mean(), yerr=stats.sem(y), fmt="none", ecolor=INK,
                    elinewidth=1.0, capsize=2.2, capthick=1.0, zorder=5)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(list(labels))
    ax.set_xlim(-0.62, 1.62)
    ax.set_ylabel(ylabel)
    if ylim is None:
        top = max(a.max(), b.max()) if lines else max(a.mean() + stats.sem(a), b.mean() + stats.sem(b))
        ylim = (0, top * (1.20 if lines else 1.34))
    ax.set_ylim(*ylim)
    ns.clean(ax)
    if ylim[0] < 0:
        ax.axhline(0, color=INK, lw=0.6, zorder=1)
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(axis="x", length=0)
    t = stats.ttest_rel(b, a)
    sig_bracket(ax, t.pvalue, ylim[0] + 0.90 * (ylim[1] - ylim[0]))
    head(ax, title, theme["accent"])
    return dict(n=len(a), first=a.mean(), second=b.mean(), first_sem=stats.sem(a),
                second_sem=stats.sem(b), t=t.statistic, p=t.pvalue)


def error_by_confidence(ax):
    d = pd.read_csv(DATA / "exp2_human_error_by_confidence.csv")
    for cond, key, marker in (("neutral", "neutral", "o"), ("cued", "cued", "s")):
        g = d[d.condition == cond].groupby("confidence")["abs_error"]
        mean, sem = g.mean(), g.sem()
        ax.errorbar(mean.index, mean.values, yerr=sem.values, color=HUMAN[key],
                    lw=1.5, marker=marker, ms=4.2, mfc=HUMAN[key], mec="white",
                    mew=0.5, elinewidth=0.9, capsize=2.0, capthick=0.9,
                    label=cond, zorder=3 if cond == "cued" else 2)
    ax.axhline(90, color=GREY, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.text(6.1, 88, "chance", ha="right", va="top", fontsize=FS_MIN, color=GREY)
    ax.set_xticks([1, 2, 3, 4, 5, 6])
    ax.set_xlim(0.6, 6.4)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 30, 60, 90])
    ax.set_xlabel("Confidence rating")
    ax.set_ylabel("Recall error (deg)")
    ns.clean(ax)
    ax.legend(fontsize=FS_MIN, loc="upper right", bbox_to_anchor=(1.04, 0.84),
              handlelength=1.3, borderpad=0.15, labelspacing=0.2, handletextpad=0.4)
    head(ax, "Error by rating", HUMAN["accent"])


def oriented_errors(ax):
    d = pd.read_csv(DATA / "exp3_human_oriented_errors.csv")
    bins = np.arange(-92.5, 92.6, 5.0)
    for cue, label in (("neutral", "neutral"), ("valid", "cued")):
        e = d.loc[d.cue_type == cue, "oriented_error"]
        ax.hist(e, bins=bins, density=True, histtype="stepfilled", color=PAIR[cue],
                alpha=0.30, lw=0)
        ax.hist(e, bins=bins, density=True, histtype="step", color=PAIR[cue], lw=1.3,
                label=label)
    ax.axvline(0, color=GREY, lw=0.7, ls=(0, (3, 2)), zorder=0)
    ax.axvline(-45, color=INK, lw=0.7, ls=(0, (1, 1.5)), zorder=0)
    ax.text(-48, 0.62, "other\ncolor", transform=ax.get_xaxis_transform(), ha="right",
            va="top", fontsize=FS_MIN, color=INK, linespacing=0.95)
    ax.set_xlim(-90, 90)
    ax.set_xticks([-90, -45, 0, 45, 90])
    ax.set_yticks([])
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Error (deg)\npositive = away")
    ax.set_ylabel("Density")
    ns.clean(ax)
    handles = [plt.Line2D([], [], color=PAIR[c], lw=1.6, label=l)
               for c, l in (("neutral", "neutral"), ("valid", "cued"))]
    ax.legend(handles=handles, fontsize=FS_MIN, loc="upper left", bbox_to_anchor=(0.58, 1.02),
              handlelength=0.9, borderpad=0.1, labelspacing=0.2, handletextpad=0.3)
    head(ax, "Error distribution", HUMAN["accent"])


def row_title(fig, axes, text):
    y = max(ax.get_position().y1 for ax in axes) + 0.047
    fig.text(0.012, y, text, ha="left", va="bottom", fontsize=FS_HEAD + 0.5,
             fontweight="bold", color=INK)
    fig.add_artist(plt.Line2D([0.012, 0.988], [y - 0.004, y - 0.004], color=ns.GREY_LT,
                              lw=0.6))


def main():
    cells = exp1_cells()
    fig = plt.figure(figsize=(FIG_W, FIG_H))
    outer = fig.add_gridspec(3, 1, height_ratios=[1.0, 1.0, 1.0], left=0.095,
                             right=0.975, top=0.925, bottom=0.085, hspace=0.72)

    # ---- Experiment 1 ----
    g1 = outer[0].subgridspec(1, 6, width_ratios=[1.0, 0.62, 1.0, 0.62, 1.0, 0.0],
                              wspace=0.0)
    ax_a = fig.add_subplot(g1[0, 0])
    ax_b = fig.add_subplot(g1[0, 2])
    ax_c = fig.add_subplot(g1[0, 4])
    err1 = error_by_set_size(ax_a)
    heatmap(ax_b, cells, "human", HUMAN_CMAP, HUMAN, "Misbinding",
            float(cells["human"].max()))
    r, p = cell_scatter(ax_c, cells)

    # ---- Experiment 2 ----
    g2 = outer[1].subgridspec(1, 3, wspace=0.62)
    ax_d, ax_e, ax_f = (fig.add_subplot(g2[0, k]) for k in range(3))
    err2 = wide("exp2_human_conditions.csv", "subject", "condition", "abs_error")
    conf2 = wide("exp2_human_conditions.csv", "subject", "condition", "confidence")
    s_d = paired_bars(ax_d, err2, "neutral", "cued", ("neutral", "cued"), HUMAN,
                      "Recall error (deg)", "Recall error", solid=False)
    s_e = paired_bars(ax_e, conf2, "neutral", "cued", ("neutral", "cued"), HUMAN,
                      "Confidence (1\u20136)", "Confidence", solid=False, ylim=(1, 6.6))
    ax_e.set_yticks([1, 2, 3, 4, 5, 6])
    ax_e.spines["left"].set_bounds(1, 6)
    error_by_confidence(ax_f)

    # ---- Experiment 3 ----
    g3 = outer[2].subgridspec(1, 3, wspace=0.62)
    ax_g, ax_h, ax_i = (fig.add_subplot(g3[0, k]) for k in range(3))
    bias3 = wide("exp3_human_conditions.csv", "subject", "cue_type", "bias_pct")
    err3 = wide("exp3_human_conditions.csv", "subject", "cue_type", "abs_error")
    oriented_errors(ax_i)
    s_h = paired_bars(ax_h, bias3, "neutral", "valid", ("neutral", "cued"), HUMAN,
                      "Bias (%)", "Repulsion bias", solid=False, ylim=(-40, 34))
    s_g = paired_bars(ax_g, err3, "neutral", "valid", ("neutral", "cued"), HUMAN,
                      "Recall error (deg)", "Recall error", solid=False)

    ns.panel(ax_b, "b", x=-0.32, y=1.04, size=FS_PANEL)
    ns.panel(ax_c, "c", x=-0.30, y=1.04, size=FS_PANEL)
    for ax, letter in ((ax_a, "a"), (ax_d, "d"), (ax_e, "e"), (ax_f, "f"),
                       (ax_g, "g"), (ax_h, "h"), (ax_i, "i")):
        ns.panel(ax, letter, x=-0.30, y=1.04, size=FS_PANEL)

    for axes, text in (((ax_a, ax_b, ax_c), ROW_TITLES[0]),
                       ((ax_d, ax_e, ax_f), ROW_TITLES[1]),
                       ((ax_g, ax_h, ax_i), ROW_TITLES[2])):
        row_title(fig, axes, text)

    for suffix, kw in ((".svg", {}), (".png", dict(dpi=400)), (".pdf", {})):
        fig.savefig(OUT.with_suffix(suffix), bbox_inches=None, facecolor="white", **kw)
    plt.close(fig)

    rows = [dict(panel="c", measure="Pearson r, 16 cell means", n=16, value=r, p=p)]
    for N in err1.columns:
        rows.append(dict(panel="a", measure=f"recall error (deg), N={int(N)}", n=len(err1),
                         human=err1[N].mean(), human_sem=err1[N].sem()))
    for panel, name, s in (("d", "recall error (deg)", s_d), ("e", "confidence", s_e),
                           ("g", "recall error (deg)", s_g), ("h", "bias (pp)", s_h)):
        rows.append(dict(panel=panel, measure=name, n=s["n"], neutral=s["first"],
                         neutral_sem=s["first_sem"], cued=s["second"],
                         cued_sem=s["second_sem"], t=s["t"], p=s["p"]))
    for i, N in enumerate(cells["Ns"]):
        for j, dist in enumerate(cells["dists"]):
            rows.append(dict(panel="b-c", measure=f"misbinding (%), N={N}, {dist} deg",
                             n=cells["n"], human=cells["human"][i, j],
                             human_sem=cells["human_sem"][i, j], model=cells["model"][i, j],
                             model_sem=cells["model_sem"][i, j]))
    out = pd.DataFrame(rows)
    out.to_csv(SOURCE, index=False, float_format="%.6g")
    print(out.head(7).to_string())
    print("saved fig5_experiments.svg / .png / .pdf")


if __name__ == "__main__":
    main()
