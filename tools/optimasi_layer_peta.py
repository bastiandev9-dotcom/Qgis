import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "industri": ROOT / "map/industri/layers/LapakGIScom_BATAS_KABKOTA_AR_EDISI_JULI_2026__1.js",
    "tenaga-kerja": ROOT / "map/tenaga-kerja/layers/LapakGIScom_BATAS_KABKOTA_AR_EDISI_JULI_2026__1.js",
}
TOLERANCE = 0.0005
DECIMALS = 4


def perp_dist(p, a, b):
    if a[0] == b[0] and a[1] == b[1]:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    x, y = a[0] + t * dx, a[1] + t * dy
    return math.hypot(p[0] - x, p[1] - y)


def douglas_peucker(points, tol):
    if len(points) < 3:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        s, e = stack.pop()
        max_d, max_i = -1.0, -1
        for i in range(s + 1, e):
            d = perp_dist(points[i], points[s], points[e])
            if d > max_d:
                max_d, max_i = d, i
        if max_d > tol and max_i > 0:
            keep[max_i] = True
            stack.append((s, max_i))
            stack.append((max_i, e))
    return [p for p, k in zip(points, keep) if k]


def simplify_ring(ring, tol):
    if len(ring) < 4:
        out = [[round(x, DECIMALS), round(y, DECIMALS)] for x, y in ring]
    else:
        closed = ring[0] == ring[-1]
        pts = ring[:-1] if closed else ring
        simplified = douglas_peucker(pts, tol)
        if closed:
            simplified = simplified + [simplified[0]]
        out = [[round(x, DECIMALS), round(y, DECIMALS)] for x, y in simplified]
    deduped = [out[0]]
    for p in out[1:]:
        if p != deduped[-1]:
            deduped.append(p)
    if deduped[0] != deduped[-1]:
        deduped.append(deduped[0])
    return deduped


def count_vertices(features):
    total = 0
    for feat in features:
        geom = feat["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for ring in poly:
                total += len(ring)
    return total


def props_hash(features):
    payload = json.dumps([f["properties"] for f in features], sort_keys=True,
                         ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main():
    for name, path in FILES.items():
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\s*var\s+(\w+)\s*=", text)
        if not match:
            raise SystemExit(f"Gagal menemukan deklarasi var di {path}")
        var_name = match.group(1)
        data = json.loads(text[text.index("=") + 1: text.rindex("}") + 1])

        features = data["features"]
        before_v = count_vertices(features)
        before_hash = props_hash(features)
        before_size = path.stat().st_size

        for feat in features:
            geom = feat["geometry"]
            if geom["type"] == "MultiPolygon":
                geom["coordinates"] = [
                    [simplify_ring(ring, TOLERANCE) for ring in poly]
                    for poly in geom["coordinates"]
                ]
            else:
                geom["coordinates"] = [
                    simplify_ring(ring, TOLERANCE) for ring in geom["coordinates"]
                ]

        payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
        out_text = f"var {var_name} = {payload};"
        path.write_text(out_text, encoding="utf-8")

        check = json.loads(path.read_text(encoding="utf-8")[len(f"var {var_name} = "): -1])
        assert len(check["features"]) == 35, "jumlah fitur berubah"
        assert props_hash(check["features"]) == before_hash, "properti berubah"

        after_v = count_vertices(check["features"])
        print(
            f"{name:12s} : {before_size/1048576:5.2f} MB -> "
            f"{path.stat().st_size/1024:7.1f} KB | vertex {before_v:,} -> {after_v:,} "
            f"({100*after_v/before_v:.0f}%) | 35 fitur & properti OK"
        )


if __name__ == "__main__":
    main()
