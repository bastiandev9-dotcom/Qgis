import json
import re
import statistics
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "Jumlah Industri dan Tenaga Kerja Menurut Kabupaten_Kota di Provinsi Jawa Tengah, 2025.xlsx"
OUT = ROOT / "docs" / "analisis.json"

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

CORRIDOR = ["Kab. Semarang", "Kota Semarang", "Kab. Kudus", "Kab. Jepara"]
SOLO_RAYA = [
    "Kota Surakarta", "Kab. Sukoharjo", "Kab. Karanganyar",
    "Kab. Wonogiri", "Kab. Sragen", "Kab. Boyolali", "Kab. Klaten",
]

BREAKS_INDUSTRI = [1083.0, 3347.666667, 7397.666667, 38691.0]
BREAKS_TK = [1808.0, 49241.0, 110885.333333, 383983.0]


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        root = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in root.iter(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    root = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in root.iter(NS + "row"):
        cells = []
        for c in row.findall(NS + "c"):
            v = c.find(NS + "v")
            val = ""
            if v is not None:
                val = shared[int(v.text)] if c.get("t") == "s" else v.text
            cells.append(val)
        rows.append(cells)
    return rows


def parse(rows):
    data = []
    for r in rows:
        if r and re.match(r"^33\d\d", r[0]):
            name = re.sub(r"^\d{4}\s*", "", r[0]).strip()
            kode = r[0][:4]
            name = name.replace("Kab.Pati", "Kab. Pati")
            data.append({
                "kode": kode,
                "name": name,
                "industri": int(float(r[1])),
                "tk": int(float(r[2])),
            })
    return data


def classify(values, breaks):
    low, mid, high = [], [], []
    for d in values:
        v = d["value"]
        if v >= breaks[0] and v < breaks[1]:
            low.append(d["name"])
        elif v >= breaks[1] and v < breaks[2]:
            mid.append(d["name"])
        else:
            high.append(d["name"])
    return {"breaks": breaks, "low": low, "mid": mid, "high": high}


def main():
    rows = read_xlsx(XLSX)
    prov = next(r for r in rows if r and "3300" in r[0])
    data = [d for d in parse(rows) if "Provinsi" not in d["name"]]
    assert len(data) == 35, f"jumlah wilayah {len(data)} != 35"

    total_ind = sum(d["industri"] for d in data)
    total_tk = sum(d["tk"] for d in data)
    assert total_ind == int(float(prov[1])), "total industri tidak cocok dengan baris provinsi"
    assert total_tk == int(float(prov[2])), "total tenaga kerja tidak cocok dengan baris provinsi"

    ind = [d["industri"] for d in data]
    tk = [d["tk"] for d in data]

    for d in data:
        d["ratio"] = d["tk"] / d["industri"]

    def extremes(key):
        ordered = sorted(data, key=lambda d: d[key])
        return ordered[0], ordered[-1]

    ind_min, ind_max = extremes("industri")
    tk_min, tk_max = extremes("tk")
    ratio_sorted = sorted(data, key=lambda d: d["ratio"])

    pr, pp = stats.pearsonr(ind, tk)
    sr, sp = stats.spearmanr(ind, tk)

    no_pur = [d for d in data if d["name"] != "Kab. Purworejo"]
    pr2, pp2 = stats.pearsonr([d["industri"] for d in no_pur], [d["tk"] for d in no_pur])
    sr2, sp2 = stats.spearmanr([d["industri"] for d in no_pur], [d["tk"] for d in no_pur])

    top5_tk = sum(sorted(tk, reverse=True)[:5])
    corridor = [d for d in data if d["name"] in CORRIDOR]
    soloraya = [d for d in data if d["name"] in SOLO_RAYA]

    out = {
        "n": len(data),
        "total_industri": total_ind,
        "total_tk": total_tk,
        "industri": {
            "min": ind_min["industri"], "min_name": ind_min["name"],
            "max": ind_max["industri"], "max_name": ind_max["name"],
            "mean": statistics.mean(ind), "median": statistics.median(ind),
        },
        "tk": {
            "min": tk_min["tk"], "min_name": tk_min["name"],
            "max": tk_max["tk"], "max_name": tk_max["name"],
            "mean": statistics.mean(tk), "median": statistics.median(tk),
        },
        "ratio": {
            "prov": total_tk / total_ind,
            "median": statistics.median(d["ratio"] for d in data),
            "min": ratio_sorted[0]["ratio"], "min_name": ratio_sorted[0]["name"],
            "max": ratio_sorted[-1]["ratio"], "max_name": ratio_sorted[-1]["name"],
            "purworejo": next(d["ratio"] for d in data if d["name"] == "Kab. Purworejo"),
            "kudus": next(d["ratio"] for d in data if d["name"] == "Kab. Kudus"),
            "rows": [
                {"name": d["name"], "kode": d["kode"], "industri": d["industri"],
                 "tk": d["tk"], "ratio": d["ratio"]}
                for d in ratio_sorted
            ],
        },
        "pearson": {"r": pr, "p": pp},
        "spearman": {"rho": sr, "p": sp},
        "pearson_no_purworejo": {"r": pr2, "p": pp2},
        "spearman_no_purworejo": {"rho": sr2, "p": sp2},
        "top5_tk_share": top5_tk / total_tk,
        "corridor": {
            "names": CORRIDOR,
            "tk": sum(d["tk"] for d in corridor),
            "industri": sum(d["industri"] for d in corridor),
            "share_tk": sum(d["tk"] for d in corridor) / total_tk,
            "share_industri": sum(d["industri"] for d in corridor) / total_ind,
        },
        "soloraya": {
            "names": SOLO_RAYA,
            "tk": sum(d["tk"] for d in soloraya),
            "industri": sum(d["industri"] for d in soloraya),
            "share_tk": sum(d["tk"] for d in soloraya) / total_tk,
            "share_industri": sum(d["industri"] for d in soloraya) / total_ind,
        },
        "classes_industri": classify(
            [{"name": d["name"], "value": d["industri"]} for d in data], BREAKS_INDUSTRI),
        "classes_tk": classify(
            [{"name": d["name"], "value": d["tk"]} for d in data], BREAKS_TK),
        "rows": [
            {"kode": d["kode"], "name": d["name"], "industri": d["industri"],
             "tk": d["tk"], "ratio": d["ratio"]}
            for d in sorted(data, key=lambda x: x["kode"])
        ],
    }

    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    f = lambda n: f"{n:,.0f}".replace(",", ".")
    print(f"n = {out['n']}; total industri = {f(total_ind)}; total TK = {f(total_tk)}")
    print(f"Industri: min {f(ind_min['industri'])} ({ind_min['name']}), "
          f"maks {f(ind_max['industri'])} ({ind_max['name']}), "
          f"mean {f(statistics.mean(ind))}, median {f(statistics.median(ind))}")
    print(f"TK: min {f(tk_min['tk'])} ({tk_min['name']}), maks {f(tk_max['tk'])} ({tk_max['name']}), "
          f"mean {f(statistics.mean(tk))}, median {f(statistics.median(tk))}")
    print(f"Rasio: prov {out['ratio']['prov']:.2f}, median {out['ratio']['median']:.2f}, "
          f"min {out['ratio']['min']:.2f} ({out['ratio']['min_name']}), "
          f"maks {out['ratio']['max']:.2f} ({out['ratio']['max_name']})")
    print(f"Pearson r={pr:.3f} (p={pp:.4f}); Spearman rho={sr:.3f} (p={sp:.4f})")
    print(f"Tanpa Purworejo: Pearson r={pr2:.3f} (p={pp2:.4f}); Spearman rho={sr2:.3f} (p={sp2:.4f})")
    print(f"Koridor: TK {f(out['corridor']['tk'])} ({out['corridor']['share_tk']*100:.1f}%), "
          f"industri {f(out['corridor']['industri'])} ({out['corridor']['share_industri']*100:.1f}%)")
    print(f"Solo Raya: TK {f(out['soloraya']['tk'])} ({out['soloraya']['share_tk']*100:.1f}%)")
    print("Kelas industri:", {k: len(v) for k, v in out["classes_industri"].items() if k != "breaks"})
    print("Kelas TK:", {k: len(v) for k, v in out["classes_tk"].items() if k != "breaks"})
    print("Kelas industri tinggi:", ", ".join(out["classes_industri"]["high"]))
    print("Kelas TK tinggi:", ", ".join(out["classes_tk"]["high"]))
    print("Kelas industri rendah:", ", ".join(out["classes_industri"]["low"]))
    print("Kelas TK rendah:", ", ".join(out["classes_tk"]["low"]))
    print(f"\nTersimpan: {OUT}")


if __name__ == "__main__":
    main()
