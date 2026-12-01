import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "docs" / "figures"
LAYER_DIR = ROOT / "map"
LAYER_NAME = "LapakGIScom_BATAS_KABKOTA_AR_EDISI_JULI_2026__1.js"

SOFT_RED = "#C97A6D"
INK = "#1C1917"
HAIRLINE = "#E7E5E4"

CLASSES = [
    {
        "layer": "industri",
        "value_key": "industri",
        "breaks": [1083.0, 3347.666667, 7397.666667, 38691.0],
        "colors": ["#BFD8E6", "#A3C9A8", SOFT_RED],
        "title": "Sebaran Jumlah Industri \u2014 Jawa Tengah, 2025",
        "out": "Gambar1_Peta_Industri_300dpi.png",
        "unit": "unit",
    },
    {
        "layer": "tenaga-kerja",
        "value_key": "tng kerja",
        "breaks": [1808.0, 49241.0, 110885.333333, 383983.0],
        "colors": ["#E5D6A4", "#8FA9C9", SOFT_RED],
        "title": "Sebaran Jumlah Tenaga Kerja Industri \u2014 Jawa Tengah, 2025",
        "out": "Gambar2_Peta_Tenaga_Kerja_300dpi.png",
        "unit": "orang",
    },
]


def load_geojson(path):
    txt = path.read_text(encoding="utf-8")
    start = txt.index("=") + 1
    end = txt.rindex("}")
    return json.loads(txt[start:end + 1])


def idnum(n, dec=0):
    s = f"{n:,.{dec}f}"
    if dec:
        return s.replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace(",", ".")


def ring_area_centroid(ring):
    area = 0.0
    cx = 0.0
    cy = 0.0
    n = len(ring)
    for i in range(n - 1):
        x0, y0 = ring[i][0], ring[i][1]
        x1, y1 = ring[i + 1][0], ring[i + 1][1]
        cross = x0 * y1 - x1 * y0
        area += cross
        cx += (x0 + x1) * cross
        cy += (y0 + y1) * cross
    area *= 0.5
    if abs(area) < 1e-12:
        return 0.0, ring[0][0], ring[0][1]
    return abs(area), cx / (6.0 * area), cy / (6.0 * area)


def representative_point(polygons):
    best = (0.0, 0.0, 0.0)
    for poly in polygons:
        if not poly:
            continue
        area, cx, cy = ring_area_centroid(poly[0])
        if area > best[0]:
            best = (area, cx, cy)
    return best[1], best[2]


def classify(value, breaks):
    if value >= breaks[0] and value < breaks[1]:
        return 0
    if value >= breaks[1] and value < breaks[2]:
        return 1
    return 2


def plot_map(cfg):
    data = load_geojson(LAYER_DIR / cfg["layer"] / "layers" / LAYER_NAME)
    features = data["features"]

    patches = {"f": [], "c": []}
    labels = []
    xs, ys = [], []
    for feat in features:
        geom = feat["geometry"]
        if geom["type"] == "MultiPolygon":
            polygons = geom["coordinates"]
        else:
            polygons = [geom["coordinates"]]
        value = float(feat["properties"][cfg["value_key"]])
        idx = classify(value, cfg["breaks"])
        for poly in polygons:
            ring = poly[0]
            xy = [(p[0], p[1]) for p in ring]
            if len(xy) < 3:
                continue
            patches["f"].append(MplPolygon(xy, closed=True))
            patches["c"].append(cfg["colors"][idx])
            xs.extend(p[0] for p in xy)
            ys.extend(p[1] for p in xy)
        lx, ly = representative_point(polygons)
        labels.append((feat["properties"]["WADMKK"], lx, ly))

    lon_min, lon_max = min(xs), max(xs)
    lat_min, lat_max = min(ys), max(ys)
    pad_x = (lon_max - lon_min) * 0.02
    pad_y = (lat_max - lat_min) * 0.02

    fig, ax = plt.subplots(figsize=(7.4, 5.4), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    collection = PatchCollection(
        patches["f"], facecolors=patches["c"], edgecolors="#4A4A4A",
        linewidths=0.4, zorder=2,
    )
    ax.add_collection(collection)

    for name, lx, ly in labels:
        ax.text(lx, ly, name, fontsize=6.0, color=INK, ha="center", va="center",
                zorder=4, linespacing=1.0,
                path_effects=[pe.withStroke(linewidth=1.5, foreground="white")])

    ax.set_xlim(lon_min - pad_x, lon_max + pad_x)
    ax.set_ylim(lat_min - pad_y, lat_max + pad_y)
    lat_mean = (lat_min + lat_max) / 2.0
    ax.set_aspect(1.0 / math.cos(math.radians(abs(lat_mean))))

    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.yaxis.set_major_locator(MultipleLocator(0.5))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{abs(v):.1f}\u00b0E"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{abs(v):.1f}\u00b0S"))
    ax.tick_params(axis="both", labelsize=6.5, colors="#57534E")
    ax.grid(True, color=HAIRLINE, linewidth=0.5, zorder=1)
    for spine in ax.spines.values():
        spine.set_color(HAIRLINE)
        spine.set_linewidth(0.6)

    ax.set_title(cfg["title"], fontsize=11, fontweight="bold",
                 color=INK, loc="left", pad=8)

    from matplotlib.patches import Patch
    labels_leg = []
    b = cfg["breaks"]
    fmt_hi = lambda v: idnum(v) if float(v).is_integer() else idnum(v, 2)
    labels_leg.append(f"Rendah ({idnum(b[0])} \u2013 {fmt_hi(b[1])})")
    labels_leg.append(f"Sedang ({fmt_hi(b[1])} \u2013 {fmt_hi(b[2])})")
    labels_leg.append(f"Tinggi ({fmt_hi(b[2])} \u2013 {idnum(b[3])})")
    handles = [Patch(facecolor=cfg["colors"][i], edgecolor="#4A4A4A",
                     linewidth=0.5, label=labels_leg[i]) for i in range(3)]
    leg = ax.legend(handles=handles, loc="upper left", fontsize=7,
                    frameon=True, framealpha=0.95, edgecolor=HAIRLINE,
                    title=f"Jumlah {cfg['unit']}", title_fontsize=7.4,
                    borderpad=0.8, handlelength=1.6)
    leg.get_title().set_color("#44403C")

    km = 25
    dx = km / (111.32 * math.cos(math.radians(abs(lat_mean))))
    x0 = lon_min + (lon_max - lon_min) * 0.04
    y0 = lat_min + (lat_max - lat_min) * 0.05
    ax.plot([x0, x0 + dx], [y0, y0], color=INK, linewidth=1.6, zorder=6,
            solid_capstyle="butt")
    for x in (x0, x0 + dx):
        ax.plot([x, x], [y0, y0 + (lat_max - lat_min) * 0.022], color=INK,
                linewidth=1.0, zorder=6)
    ax.text(x0 + dx / 2, y0 + (lat_max - lat_min) * 0.035, f"\u00b1{km} km",
            fontsize=6.2, ha="center", va="bottom", color=INK, zorder=6,
            path_effects=[pe.withStroke(linewidth=1.2, foreground="white")])

    arrow_x = lon_max - (lon_max - lon_min) * 0.06
    arrow_y = lat_max - (lat_max - lat_min) * 0.12
    ax.annotate("", xy=(arrow_x, arrow_y + (lat_max - lat_min) * 0.07),
                xytext=(arrow_x, arrow_y), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.0))
    ax.text(arrow_x, arrow_y + (lat_max - lat_min) * 0.085, "U", fontsize=7.5,
            ha="center", va="bottom", color=INK, zorder=6,
            path_effects=[pe.withStroke(linewidth=1.2, foreground="white")])

    ax.text(lon_max - pad_x * 0.5, lat_min - pad_y * 1.6,
            "Sumber: BPS Provinsi Jawa Tengah (2025); batas administrasi: LapakGIS.com; diolah",
            fontsize=5.4, ha="right", va="bottom", color="#57534E")

    fig.tight_layout()
    out = FIG / cfg["out"]
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Tersimpan: {out} ({out.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    for cfg in CLASSES:
        plot_map(cfg)

