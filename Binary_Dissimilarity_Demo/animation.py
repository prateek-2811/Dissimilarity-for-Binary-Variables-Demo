"""
animation.py - step-by-step matplotlib animation of the binary dissimilarity measures
(symmetric, asymmetric, Jaccard).

Examples
--------
    python animation.py                              # report example A -> demo.gif
    python animation.py --preset patients --a Jack --b Mary --out jack_mary.gif
    python animation.py --a 1,1,0,1,0,0,0,0 --b 1,0,0,1,1,0,0,0 --extra 40
    python animation.py --show                       # live window with a slider

Needs only:  pip install matplotlib numpy
"""
from __future__ import annotations
import argparse
import matplotlib
from dissimilarity import PRODUCTS, CUSTOMER_A, CUSTOMER_B, PATIENTS

COL = {"q": "#15803d", "r": "#2563eb", "s": "#ea7a0c", "t": "#6b7280"}
BG = {"q": "#d9f4e2", "r": "#dbe7ff", "s": "#ffe8cf", "t": "#e8eaee"}
MEANING = {
    "q": "both present  ->  q += 1",
    "r": "only A present  ->  r += 1",
    "s": "only B present  ->  s += 1",
    "t": "both absent  ->  t += 1   (asymmetric / Jaccard ignore t)",
}


def cls(x, y):
    return {(1, 1): "q", (1, 0): "r", (0, 1): "s", (0, 0): "t"}[(x, y)]


def counts_upto(a, b, k, extra):
    c = {"q": 0, "r": 0, "s": 0, "t": 0}
    for i in range(k):
        c[cls(a[i], b[i])] += 1
    c["t"] += extra
    return c


def build(a, b, attrs, na="A", nb="B", extra=0, interactive=False):
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    from matplotlib.patches import FancyBboxPatch, Rectangle

    p = len(a)
    state = {"extra": extra}
    fig = plt.figure(figsize=(10, 6.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1], width_ratios=[1.7, 1],
                          left=0.15, right=0.97, top=0.88, bottom=0.14 if interactive else 0.10,
                          hspace=0.28, wspace=0.12)
    ax_vec = fig.add_subplot(gs[0, 0]); ax_cm = fig.add_subplot(gs[0, 1])
    ax_bar = fig.add_subplot(gs[1, 0]); ax_txt = fig.add_subplot(gs[1, 1])
    title = fig.suptitle("", fontsize=13, fontweight="bold")

    def draw(frame):
        # frame 0 = nothing scanned; frame k = first k attributes scanned; extra frames hold the end
        k = min(frame, p)
        ex = state["extra"]
        c = counts_upto(a, b, k, ex)
        q, r, s, t = c["q"], c["r"], c["s"], c["t"]
        num = r + s
        d_sym = num / (q + r + s + t) if (q + r + s + t) else 0.0
        d_asym = num / (q + r + s) if (q + r + s) else 0.0
        jac = q / (q + r + s) if (q + r + s) else 1.0

        # --- vectors + classification row
        ax = ax_vec; ax.clear(); ax.set_xlim(-1.6, p); ax.set_ylim(-0.4, 3.6); ax.axis("off")
        for row, (vec, name, colr) in enumerate([(a, na, "#2563eb"), (b, nb, "#ea7a0c")]):
            y = 2.5 - row * 1.1
            ax.text(-1.5, y + .4, name, ha="left", va="center", fontsize=10, fontweight="bold", color=colr)
            for i, v in enumerate(vec):
                ax.add_patch(Rectangle((i + .05, y), .9, .8, fc="#1d2433" if v else "#e8eaee",
                                       ec=colr, lw=2.2 if i == k - 1 else 1.2, zorder=2))
                ax.text(i + .5, y + .4, str(v), ha="center", va="center", fontsize=11,
                        color="white" if v else "#667085", fontweight="bold", zorder=3)
        for i, name in enumerate(attrs):
            ax.text(i + .5, 3.55, name, ha="center", va="bottom", fontsize=7.5, rotation=0,
                    color="#7c3aed" if i == k - 1 else "#667085",
                    fontweight="bold" if i == k - 1 else "normal")
        ax.text(-1.5, 0.35, "A vs B", ha="left", va="center", fontsize=9, color="#667085")
        for i in range(p):
            if i < k:
                cc = cls(a[i], b[i])
                ax.add_patch(FancyBboxPatch((i + .08, 0.05), .84, .6, boxstyle="round,pad=0.02",
                                            fc=BG[cc], ec="none"))
                ax.text(i + .5, .35, cc, ha="center", va="center", fontsize=11, fontweight="bold", color=COL[cc])
            else:
                ax.text(i + .5, .35, "·", ha="center", va="center", color="#9aa4b8")
        if 1 <= k:   # highlight current column
            ax.add_patch(Rectangle((k - 1 + .0, -0.1), 1, 3.05, fc="none", ec="#7c3aed", lw=2, ls="--", zorder=4))

        # --- contingency table
        ax = ax_cm; ax.clear(); ax.set_xlim(-0.3, 2.4); ax.set_ylim(0, 2.6); ax.axis("off")
        ax.set_title(f"Contingency counts ({na} vs {nb})", fontsize=10, pad=10)
        pos = {"q": (0.2, 1.25), "r": (1.25, 1.25), "s": (0.2, 0.2), "t": (1.25, 0.2)}
        for key, (x0, y0) in pos.items():
            ax.add_patch(FancyBboxPatch((x0, y0), .95, .95, boxstyle="round,pad=0.02", fc=BG[key], ec="none"))
            ax.text(x0 + .1, y0 + .82, key, fontsize=11, fontweight="bold", color=COL[key], va="top")
            ax.text(x0 + .475, y0 + .45, str(c[key]), fontsize=22, fontweight="bold", color=COL[key],
                    ha="center", va="center")
        ax.text(0.675, 2.38, f"{nb} = 1", ha="center", fontsize=8, color="#ea7a0c")
        ax.text(1.725, 2.38, f"{nb} = 0", ha="center", fontsize=8, color="#ea7a0c")
        ax.text(0.1, 1.72, f"{na}=1", ha="right", fontsize=8, color="#2563eb", va="center")
        ax.text(0.1, 0.67, f"{na}=0", ha="right", fontsize=8, color="#2563eb", va="center")
        if ex:
            ax.text(1.725, 0.12, f"(incl. {ex} hidden)", ha="center", fontsize=7, color="#6b7280")

        # --- bars with the running measures
        ax = ax_bar; ax.clear()
        vals = [d_sym, d_asym, 1 - jac]
        labels = ["symmetric\n(r+s)/(q+r+s+t)", "asymmetric\n(r+s)/(q+r+s)", "Jaccard dist.\n1 - q/(q+r+s)"]
        bars = ax.barh(range(3), vals, color=["#1f5fa8", "#c0392b", "#7c3aed"], height=.55)
        ax.set_yticks(range(3)); ax.set_yticklabels(labels, fontsize=8.5)
        ax.set_xlim(0, 1.05); ax.invert_yaxis()
        ax.set_xlabel("dissimilarity (running value)", fontsize=9)
        for rect, v in zip(bars, vals):
            ax.text(min(v + .02, .93), rect.get_y() + rect.get_height() / 2, f"{v:.3f}", va="center", fontsize=10,
                    fontweight="bold")
        ax.spines[["top", "right"]].set_visible(False)

        # --- explanation text
        ax = ax_txt; ax.clear(); ax.axis("off")
        if k == 0:
            msg = ("Press play: each frame examines\none attribute and adds it to\n"
                   "q, r, s or t." + (f"\n\n{ex} hidden attributes with both = 0\nare already counted in t." if ex else ""))
        else:
            cc = cls(a[k - 1], b[k - 1])
            msg = (f"Attribute {k}/{p}: {attrs[k-1]}\n{na} = {a[k-1]},  {nb} = {b[k-1]}\n\nclass '{cc}': {MEANING[cc]}")
            if k == p:
                msg += f"\n\nDone.  d_sym = {num}/{q+r+s+t} = {d_sym:.3f}\n       d_asym = {num}/{q+r+s} = {d_asym:.3f}" \
                       if (q + r + s) else "\n\nBoth all-zero: d_asym undefined (0 by convention)"
        ax.text(0.0, 1.0, msg, va="top", ha="left", fontsize=9.5, family="monospace", wrap=True)
        title.set_text("Binary dissimilarity: scanning attributes one by one")

    anim = FuncAnimation(fig, draw, frames=p + 4, interval=900, repeat=True)

    if interactive:
        from matplotlib.widgets import Slider
        ax_s = fig.add_axes([0.25, 0.03, 0.5, 0.03])
        sl = Slider(ax_s, "hidden both-0 attributes ", 0, 200, valinit=extra, valstep=1)
        sl.on_changed(lambda v: state.update(extra=int(v)))
        fig._slider = sl           # keep a reference
    return fig, anim


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--preset", choices=["basket", "patients"], default="basket")
    ap.add_argument("--a", help="object A: patient name (patients preset) or comma-separated 0/1 list")
    ap.add_argument("--b", help="object B: patient name (patients preset) or comma-separated 0/1 list")
    ap.add_argument("--extra", type=int, default=0, help="hidden attributes where both objects are 0")
    ap.add_argument("--fps", type=float, default=1.2)
    ap.add_argument("--out", default="demo.gif", help="output GIF (ignored with --show)")
    ap.add_argument("--show", action="store_true", help="open a live window with a slider")
    args = ap.parse_args()

    def parse(v, default):
        if v is None:
            return default
        if v in PATIENTS:
            return PATIENTS[v]
        return [int(x) for x in v.split(",")]

    if args.preset == "patients":
        attrs = ["Fever", "Cough", "Test-1", "Test-2", "Test-3", "Test-4"]
        a = parse(args.a, PATIENTS["Jack"]); b = parse(args.b, PATIENTS["Mary"])
        na = args.a if args.a in PATIENTS else "A"; nb = args.b if args.b in PATIENTS else "B"
        if args.a is None: na = "Jack"
        if args.b is None: nb = "Mary"
    else:
        a = parse(args.a, CUSTOMER_A); b = parse(args.b, CUSTOMER_B)
        attrs = PRODUCTS if len(a) == len(PRODUCTS) else [f"a{i+1}" for i in range(len(a))]
        na, nb = "A", "B"
    if len(a) != len(b):
        raise SystemExit("A and B must have the same number of attributes")
    attrs = attrs[:len(a)] if len(attrs) >= len(a) else [f"a{i+1}" for i in range(len(a))]

    if not args.show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, anim = build(a, b, attrs, na, nb, args.extra, interactive=args.show)
    if args.show:
        plt.show()
    else:
        anim.save(args.out, writer="pillow", fps=args.fps, dpi=90)
        print("saved", args.out)


if __name__ == "__main__":
    main()
