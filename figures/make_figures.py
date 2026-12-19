"""
Example figures for the FormalCRRC manuscript.

Every number below is transcribed from the tables in main.tex (Analysis 1-3,
label swap, Qwen3 anchor, Qwen2.5 reason-then-score ablation).  Figure 1 uses
SYNTHETIC margin curves purely to illustrate Theorem 1 and should be replaced
by real curves selected from the frozen Analysis 3 score files.

Run:  python3 make_figures.py      (writes PDF + PNG into this directory)
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams.update({
    "font.family": "serif", "font.size": 9, "axes.titlesize": 9.5,
    "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#8a8984", "axes.linewidth": 0.8,
    "xtick.color": "#52514e", "ytick.color": "#52514e", "grid.color": "#e6e5e0",
    "grid.linewidth": 0.6, "pdf.fonttype": 42,
})

# Categorical colours (validated palette, fixed order).  Judges keep their colour
# in every figure; protocol variants change marker, not hue.
JUDGE = {
    "Qwen2.5-14B": "#2a78d6", "Llama-3.1-8B": "#eb6834",
    "Mistral-7B": "#1baf7a", "Gemma-2-9B": "#4a3aa7",
}
QWEN3 = "#e34948"          # anchor: distinct hue, distinct marker
GREY, INK, MUTED = "#8a8984", "#0b0b0b", "#52514e"


# --------------------------------------------------------------------------
# Figure 1 -- Theorem 1 illustrated on synthetic margin curves
# --------------------------------------------------------------------------
def fig_theorem():
    s = np.arange(9)
    jstar = 4
    curves = {
        "(a) reachable:\n$M(j^*)$ is a strict prefix record low":
            np.array([3.0, 2.6, 2.4, 2.1, 1.2, 1.4, 0.7, 0.2, -0.5]),
        "(b) unreachable:\nan earlier level lies below $M(j^*)$":
            np.array([3.0, 2.6, 0.9, 2.2, 1.5, 1.1, 0.6, 0.0, -0.6]),
        "(c) unreachable:\nexact tie with an earlier level":
            np.array([3.0, 2.6, 1.5, 2.2, 1.5, 1.1, 0.6, 0.0, -0.6]),
    }
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.5), sharey=True)
    for ax, (title, M) in zip(axes, curves.items()):
        prefix_min = np.minimum.accumulate(M)
        rec = [j for j in range(1, 9) if M[j] < prefix_min[j - 1]]
        ax.axhline(0, color=GREY, lw=0.8, ls=":")
        ax.plot(s, M, color=JUDGE["Qwen2.5-14B"], lw=1.6, marker="o", ms=4.5,
                mfc="white", mew=1.4, zorder=3)
        ax.step(np.r_[s, 9], np.r_[prefix_min, prefix_min[-1]], where="post",
                color=GREY, lw=1, ls="--", label="running prefix minimum")
        ax.scatter(rec, M[rec], s=38, facecolor="#1baf7a", edgecolor="white",
                   lw=0.8, zorder=4, label="reachable crossings")
        ax.axvline(jstar, color="#e34948", lw=0.9, ls="-", alpha=0.8)
        ax.text(jstar + 0.12, 3.1, "$j^*$", color="#e34948", fontsize=9)
        lo, hi = -prefix_min[jstar - 1], -M[jstar]
        if hi > lo:  # feasible translation interval exists
            ax.annotate("", xy=(8.6, M[jstar]), xytext=(8.6, prefix_min[jstar - 1]),
                        arrowprops=dict(arrowstyle="<->", color="#1baf7a", lw=1.2))
            ax.text(8.75, (M[jstar] + prefix_min[jstar - 1]) / 2, r"$\alpha$",
                    color="#1baf7a", va="center", fontsize=9)
        else:
            blocker = int(np.argmin(M[:jstar]))
            ax.annotate("", xy=(jstar, M[jstar]), xytext=(blocker, M[blocker]),
                        arrowprops=dict(arrowstyle="-", color="#e34948", lw=1.2,
                                        ls="--"))
        ax.set_title(title, loc="left", fontsize=8.2)
        ax.set_xlabel("rubric strictness $s$")
        ax.set_xticks(s); ax.set_ylim(-1.1, 3.6); ax.grid(axis="y")
    axes[0].set_ylabel("margin $M_x(s)=S_A-S_B$")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False,
               bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout()
    fig.savefig("fig1_theorem_illustration.pdf", bbox_inches="tight")
    fig.savefig("fig1_theorem_illustration.png", dpi=220, bbox_inches="tight")


# --------------------------------------------------------------------------
# Figure 2 -- Pointwise accuracy vs boundary localization (TCE)
# --------------------------------------------------------------------------
def fig_acc_vs_tce():
    raw = {  # Analysis 1, Table analysis1
        "Qwen2.5-14B": (3.543, 76.03), "Llama-3.1-8B": (4.944, 53.36),
        "Mistral-7B": (2.858, 66.98), "Gemma-2-9B": (3.380, 63.07),
    }
    fam = {  # Analysis 2 family-corrected (Table analysis2-baselines + text)
        "Qwen2.5-14B": (2.954, 80.18), "Llama-3.1-8B": (2.830, 71.40),
        "Mistral-7B": (2.284, 75.10), "Gemma-2-9B": (1.966, 79.08),
    }
    refs = {  # analytic references
        "fixed centre ($\\hat j=5$)": (2.222, 75.31),
        "random crossing": (2.963, 67.08),
        "always met": (4.000, 55.56),
        "always not met": (5.000, 44.44),
    }
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    t = np.linspace(0, 5.2, 50)
    ax.plot(t, 100 * (1 - t / 9), color=GREY, lw=0.9, ls="--",
            label="single-step identity\nacc $=1-$TCE$/9$")
    offs = {"fixed centre ($\\hat j=5$)": (6, -9), "random crossing": (6, -9),
            "always met": (-6, 6), "always not met": (6, -3)}
    has = {"always met": "right"}
    for name, (x, y) in refs.items():
        ax.scatter(x, y, s=42, facecolor="white", edgecolor=INK, lw=1, zorder=3)
        ax.annotate(name, (x, y), xytext=offs[name], textcoords="offset points",
                    fontsize=7, color=MUTED, ha=has.get(name, "left"))
    for j, c in JUDGE.items():
        (x0, y0), (x1, y1) = raw[j], fam[j]
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="->", color=c, lw=0.9, alpha=0.6))
        ax.scatter(x0, y0, s=40, color=c, marker="o", zorder=4, label=j)
        ax.scatter(x1, y1, s=40, color=c, marker="s", zorder=4)
    # Qwen2.5 protocol ablation (Analysis 3 partition) and Qwen3 anchor
    ax.annotate("", xy=(1.522, 96.50), xytext=(3.373, 76.78),
                arrowprops=dict(arrowstyle="->", color=JUDGE["Qwen2.5-14B"], lw=1.4))
    ax.scatter(3.373, 76.78, s=40, color=JUDGE["Qwen2.5-14B"], marker="o", zorder=4)
    ax.scatter(1.522, 96.50, s=60, color=JUDGE["Qwen2.5-14B"], marker="^", zorder=4)
    ax.annotate("Qwen2.5 reason-then-score", (1.522, 96.5), xytext=(9, 2),
                textcoords="offset points", fontsize=7, color=MUTED, va="center")
    ax.scatter(0.401, 91.56, s=60, color=QWEN3, marker="D", zorder=4,
               label="Qwen3-30B-A3B anchor")
    ax.set_xlabel("mean threshold-crossing error (TCE, levels)  $\\leftarrow$ better")
    ax.set_ylabel("pointwise accuracy (%)")
    ax.set_xlim(0, 5.3); ax.set_ylim(40, 100); ax.grid(True)
    ax.legend(loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=6.8, ncol=1)
    ax.text(0.02, 0.03, "circle = raw immediate readout\nsquare = family-corrected\n"
            "triangle = reason-then-score\nopen = artifact-blind reference",
            transform=ax.transAxes, va="bottom", fontsize=6.6, color=MUTED)
    fig.tight_layout()
    fig.savefig("fig2_accuracy_vs_tce.pdf", bbox_inches="tight")
    fig.savefig("fig2_accuracy_vs_tce.png", dpi=220, bbox_inches="tight")


# --------------------------------------------------------------------------
# Figure 3 -- Nested oracle hierarchy (location-only bounds)
# --------------------------------------------------------------------------
def fig_hierarchy():
    H = {  # Table hierarchy: Raw, Oracle-G, Oracle-F, Oracle-A
        "Qwen2.5-14B": (3.373, 2.370, 1.907, 0.886),
        "Llama-3.1-8B": (4.904, 2.963, 2.664, 1.148),
        "Mistral-7B": (2.938, 2.534, 2.241, 1.136),
        "Gemma-2-9B": (3.361, 2.515, 1.880, 0.457),
    }
    x = np.arange(4); labels = ["raw", "oracle-G\n(1 shift / judge)",
                                "oracle-F\n(1 / family)", "oracle-A\n(1 / artifact)"]
    fig, ax = plt.subplots(figsize=(4.4, 3.0))
    ax.axhspan(2.222, 2.963, color="#f2f1ec", zorder=0)
    ax.axhline(2.222, color=GREY, lw=0.8, ls="--")
    ax.axhline(2.963, color=GREY, lw=0.8, ls=":")
    ax.text(3.05, 2.19, "fixed-centre reference", fontsize=6.8, color=MUTED, va="top")
    ax.text(3.05, 2.99, "random-crossing reference", fontsize=6.8, color=MUTED, va="bottom")
    for j, c in JUDGE.items():
        ax.plot(x, H[j], color=c, lw=1.6, marker="o", ms=4.5, label=j)
    ax.scatter([0], [1.522], s=60, color=JUDGE["Qwen2.5-14B"], marker="^", zorder=5)
    ax.annotate("Qwen2.5 reason-then-score,\nno calibration", (0, 1.522),
                xytext=(6, -6), textcoords="offset points", fontsize=6.8, color=MUTED, va="top")
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_ylabel("mean TCE (levels)"); ax.set_ylim(0, 5.2); ax.grid(axis="y")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig("fig3_oracle_hierarchy.pdf", bbox_inches="tight")
    fig.savefig("fig3_oracle_hierarchy.png", dpi=220, bbox_inches="tight")


# --------------------------------------------------------------------------
# Figure 4 -- True-boundary reachability (TRR) across judges, families, conditions
# --------------------------------------------------------------------------
def fig_reachability():
    rows = [  # (label, coverage, max-violation, numeric-tolerance, all)
        ("Qwen2.5-14B, immediate",          34.4, 25.0, 84.4, 47.9),
        ("Qwen2.5-14B, A/B swapped",        28.1, 20.8, 81.2, 43.4),
        ("Qwen2.5-14B, reason-then-score",  72.9, 95.8, 100.0, 89.6),
        ("Llama-3.1-8B, immediate",         29.2, 31.2, 20.8, 27.1),
        ("Llama-3.1-8B, A/B swapped",       44.8, 35.4, 37.5, 39.2),
        ("Mistral-7B, immediate",            3.1, 66.7, 30.2, 33.3),
        ("Mistral-7B, A/B swapped",          2.1, 66.7, 27.1, 31.9),
        ("Gemma-2-9B, immediate",           43.8, 60.4, 77.1, 60.4),
        ("Gemma-2-9B, A/B swapped",         28.1, 52.1, 76.0, 52.1),
        ("Qwen3-30B-A3B, native reasoning", 100.0, 100.0, 100.0, 100.0),
    ]
    cols = ["coverage", "max\nviolation", "numeric\ntolerance", "all\nfamilies"]
    M = np.array([r[1:] for r in rows])
    fig, ax = plt.subplots(figsize=(5.3, 3.6))
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=7.5,
                    color="white" if v > 60 else INK,
                    fontweight="bold" if j == 3 else "normal")
    ax.set_xticks(range(4)); ax.set_xticklabels(cols, fontsize=7.5)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows], fontsize=7.5)
    ax.tick_params(length=0)
    for sp in ax.spines.values(): sp.set_visible(False)
    for y in (2.5, 4.5, 6.5, 8.5):
        ax.axhline(y, color="white", lw=2.5)
    ax.axvline(2.5, color="white", lw=2.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("nontrivial TRR (%)", fontsize=8); cb.outline.set_visible(False)
    ax.set_title("Reachable formal boundaries (nontrivial TRR, %)", loc="left", fontsize=8.5)
    fig.tight_layout()
    fig.savefig("fig4_reachability_heatmap.pdf", bbox_inches="tight")
    fig.savefig("fig4_reachability_heatmap.png", dpi=220, bbox_inches="tight")


# --------------------------------------------------------------------------
# Figure 5 -- Within-model ablation: unreachable boundaries by family
# --------------------------------------------------------------------------
def fig_ablation():
    fams = ["coverage", "max violation", "numeric tol.", "all"]
    imm = [65.62, 75.00, 15.62, 52.08]
    rts = [27.08, 4.17, 0.00, 10.42]
    y = np.arange(4)[::-1]
    fig, ax = plt.subplots(figsize=(4.4, 2.4))
    c = JUDGE["Qwen2.5-14B"]
    for yi, a, b in zip(y, imm, rts):
        ax.plot([b, a], [yi, yi], color=c, lw=2, alpha=0.35, solid_capstyle="round")
        ax.scatter(a, yi, s=46, color=c, marker="o", zorder=3)
        ax.scatter(b, yi, s=60, color=c, marker="^", zorder=3)
        ax.text(a + 1.5, yi, f"{a:.1f}", va="center", fontsize=7, color=MUTED)
        ax.text(b, yi - 0.32, f"{b:.1f}", va="top", ha="center", fontsize=7, color=MUTED)
    ax.scatter([0] * 4, y, s=40, color=QWEN3, marker="D", zorder=2, alpha=0.9)
    ax.set_yticks(y); ax.set_yticklabels(fams)
    ax.set_xlim(-6, 88); ax.set_ylim(-0.7, 3.5); ax.set_xlabel("unreachable nontrivial boundaries (%)  $\\leftarrow$ better")
    ax.grid(axis="x")
    ax.scatter([], [], color=c, marker="o", label="Qwen2.5 immediate readout")
    ax.scatter([], [], color=c, marker="^", label="Qwen2.5 reason-then-score (same weights)")
    ax.scatter([], [], color=QWEN3, marker="D", label="Qwen3 anchor (0/288)")
    ax.legend(frameon=False, fontsize=6.8, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.tight_layout()
    fig.savefig("fig5_ablation_by_family.pdf", bbox_inches="tight")
    fig.savefig("fig5_ablation_by_family.png", dpi=220, bbox_inches="tight")


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    fig_theorem(); fig_acc_vs_tce(); fig_hierarchy(); fig_reachability(); fig_ablation()
    print("done")
