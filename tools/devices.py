#!/usr/bin/env python3
"""Build kompatibilitaet/devices.json for the eSIM compatibility checker.

Source: tools/devices-source.json, a copy of the open dataset published by NXTL eSIM
(https://github.com/nxtlsim/esim-compatibility-check, MIT licence). Every device entry there
links to the manufacturer page it was verified against.

German texts come from tools/devices-de.json. A note, exception or region that has no German
text stops the build and is listed, so a refreshed dataset is never published half-translated.

Usage: python3 tools/devices.py
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = json.loads((ROOT / "tools/devices-source.json").read_text(encoding="utf-8"))
de = json.loads((ROOT / "tools/devices-de.json").read_text(encoding="utf-8"))

notes, exceptions, regions = de["notes"], de["exceptions"], de["regions"]
missing = []

def tr(table, value, kind):
    if value in table:
        return table[value]
    missing.append(f"{kind}: {value}")
    return value

# Texts repeat across devices, so they are stored once and referenced by index.
pool, order = {}, []
def ref(text):
    if text not in pool:
        pool[text] = len(order); order.append(text)
    return pool[text]

devices = []
for d in src["devices"]:
    status = de["status"].get(d["s"])
    if not status:
        missing.append(f"status: {d['s']}"); continue
    if d["c"] not in de["category"]:
        missing.append(f"category: {d['c']}")
    row = {
        "b": d["b"],
        "m": d["m"],
        "c": d["c"],
        "s": status["k"],
        "n": ref(tr(notes, d["n"], "note")),
        "k": d.get("k") or [],
        "src": d["src"],
    }
    # Model codes that are an exception to the device's status, with the reason.
    warn = {}
    for key in ("x", "w"):
        for code, text in (d.get(key) or {}).items():
            warn[code] = ref(tr(exceptions, text, "exception"))
    if warn:
        row["x"] = warn
    reg = {c: tr(regions, v, "region") for c, v in (d.get("r") or {}).items()}
    if reg:
        row["r"] = reg
    # Alternative spellings are only used for the search, not shown.
    alt = [a for a in (d.get("a") or []) if a.lower() != d["m"].lower()]
    if alt:
        row["a"] = alt
    devices.append(row)

if missing:
    print("Fehlende deutsche Texte in tools/devices-de.json:", file=sys.stderr)
    for m in sorted(set(missing)):
        print("  " + m, file=sys.stderr)
    sys.exit(1)

out = {
    "reviewed": src["reviewed"],
    "checked": src.get("codes_sources", {}).get("checked", ""),
    "source": src["source"],
    "status": {v["k"]: v["l"] for v in de["status"].values()},
    "category": de["category"],
    "t": order,
    "d": devices,
}
path = ROOT / "kompatibilitaet/devices.json"
path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(f"{path.relative_to(ROOT)}: {len(devices)} Geräte, {len(order)} Texte, {path.stat().st_size // 1024} KB")
