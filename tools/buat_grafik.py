import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "docs" / "analisis.json").read_text(encoding="utf-8"))
FIG = ROOT / "docs" / "figures"

INK = "#1C1917"
EMERALD = "#0F5132"
GOLD = "#C8A96A"
BAR_GRAY = "#C9C5C1"
POINT_GRAY = "#6B6560"
HAIRLINE = "#E7E5E4"


def idnum(n, dec=0):
    s = f"{n:,.{dec}f}"
    if dec:
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace(",", ".")


def decimals(n, dec=2):
    return f"{n:.{dec}f}".replace(".", ",")


def short(name):
    return name.replace("Kab. ", "")


def chart_ratio():
    rows = DATA["ratio"]["rows"]
    names = [short(r["name"]) for r in rows]
    values = [r["ratio"] for r in rows]

    colors = []
    for r in rows:
        if r["name"] == "Kab. Purworejo":
            colors.append(GOLD)
        elif r["name"] == "Kab. Kudus":
            colors.append(EMERALD)
        else:
            colors.append(BAR_GRAY)

    highlight = {"Kab. Purworejo", "Kab. Kudus", "Kab. Brebes",
                 "Kab. Kebumen", "Kab. Semarang"}
    label_of = {r["name"]: short(r["name"]) for r in rows}

    fig, ax = plt.subplots(figsize=(10, 7.6), dpi=300)
    fig.patch.set_facecolor("white")
    bars = ax.barh(names, values, color=colors, edgecolor="white", linewidth=0.6, height=0.72)

    ax.axvline(DATA["ratio"]["prov"], color=INK, linestyle="--", linewidth=1)
    ax.set_ylim(-2.4, 34.5)
    ax.text(DATA["ratio"]["prov"] + 1.5, -1.5,
            f"Rata-rata provinsi {decimals(DATA['ratio']['prov'])}",
            fontsize=8.5, color=INK, va="center", ha="left")

    for bar, r in zip(bars, rows):
        if r["name"] in highlight:
            ax.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                    decimals(r["ratio"]), va="center", fontsize=8.5,
                    color=INK, fontweight="bold")

    ax.set_xlim(0, 138)
    ax.set_xlabel("Pekerja per unit industri", fontsize=10)
    ax.set_title("Rasio Tenaga Kerja per Unit Industri Menurut Kabupaten/Kota, 2025",
                 fontsize=13, fontweight="bold", pad=14, loc="left")
    ax.text(0, 1.005, "Provinsi Jawa Tengah", transform=ax.transAxes,
            fontsize=9.5, color=POINT_GRAY)
    ax.tick_params(axis="both", labelsize=8.5, colors=INK)
    ax.xaxis.grid(True, color=HAIRLINE, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(HAIRLINE)
    ax.spines["bottom"].set_color(HAIRLINE)
    ax.margins(y=0.01)

    fig.tight_layout()
    out = FIG / "Gambar3_Rasio_Tenaga_Kerja.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Tersimpan:", out)


def chart_scatter():
    rows = DATA["rows"]
    xs = [r["industri"] for r in rows]
    ys = [r["tk"] for r in rows]

    special = {
        "Kab. Purworejo": ("Purworejo", GOLD),
        "Kab. Kudus": ("Kudus", EMERALD),
        "Kab. Semarang": ("Kab. Semarang", EMERALD),
        "Kab. Brebes": ("Brebes", EMERALD),
    }
    offs = {
        "Kab. Purworejo": (0, 26, "center"),
        "Kab. Kudus": (16, -8, "left"),
        "Kab. Semarang": (16, 30, "left"),
        "Kab. Brebes": (14, 12, "left"),
    }

    fig, ax = plt.subplots(figsize=(9.2, 6.6), dpi=300)
    fig.patch.set_facecolor("white")

    for r in rows:
        if r["name"] in special:
            continue
        ax.scatter(r["industri"], r["tk"], s=46, color=POINT_GRAY,
                   alpha=0.75, edgecolor="white", linewidth=0.8, zorder=3)

    for r in rows:
        if r["name"] not in special:
            continue
        label, color = special[r["name"]]
        ax.scatter(r["industri"], r["tk"], s=110, color=color,
                   edgecolor="white", linewidth=1.2, zorder=5)
        dx, dy, ha = offs[r["name"]]
        ax.annotate(f"{label}\n{idnum(r['industri'])} unit · {idnum(r['tk'])} pekerja",
                    xy=(r["industri"], r["tk"]), xytext=(dx, dy),
                    textcoords="offset points", fontsize=8, color=INK,
                    ha=ha, va="center", linespacing=1.35)

    pr = DATA["pearson"]
    sr = DATA["spearman"]
    r3 = f"{abs(pr['r']):.3f}".replace(".", ",")
    rho3 = f"{sr['rho']:.3f}".replace(".", ",")
    p2 = f"{pr['p']:.2f}".replace(".", ",")
    p2s = f"{sr['p']:.2f}".replace(".", ",")
    ax.text(0.985, 0.97,
            f"r Pearson = −{r3} (p = {p2})\n"
            f"ρ Spearman = {rho3} (p = {p2s})\n"
            f"n = {DATA['n']}",
            transform=ax.transAxes, ha="right", va="top", fontsize=9,
            color=INK, linespacing=1.5,
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#FAF9F6", edgecolor=HAIRLINE))

    ax.set_xlim(-1500, max(xs) * 1.12)
    ax.set_ylim(-10000, max(ys) * 1.1)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: idnum(int(v))))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: idnum(int(v))))
    ax.set_xlabel("Jumlah industri (unit)", fontsize=10)
    ax.set_ylabel("Tenaga kerja (orang)", fontsize=10)
    ax.set_title("Hubungan Jumlah Industri dan Tenaga Kerja Menurut Kabupaten/Kota, 2025",
                 fontsize=13, fontweight="bold", pad=14, loc="left")
    ax.text(0, 1.005, "Provinsi Jawa Tengah", transform=ax.transAxes,
            fontsize=9.5, color=POINT_GRAY)
    ax.tick_params(axis="both", labelsize=8.5, colors=INK)
    ax.grid(True, color=HAIRLINE, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(HAIRLINE)
    ax.spines["bottom"].set_color(HAIRLINE)

    fig.tight_layout()
    out = FIG / "Gambar4_Scatter_Korelasi.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Tersimpan:", out)


if __name__ == "__main__":
    chart_ratio()
    chart_scatter()
