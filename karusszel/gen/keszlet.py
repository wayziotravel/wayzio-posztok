#!/usr/bin/env python3
"""Hány napra elég még a karusszel-sor? Kiírja, és ha 7 napnál kevesebb, FIGYELMEZTETES=1-et ad vissza
a GitHub Actionsnek (a workflow ilyenkor GitHub-issue-t nyit, amiről e-mail-értesítés megy)."""
import datetime as dt, json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
s = json.load(open(ROOT / "sorrend.json"))
ma = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
kezdes = dt.date.fromisoformat(s["kezdes"])
eltelt = max(0, (ma - kezdes).days) * s["naponta"]
maradt_poszt = max(0, len(s["sor"]) - eltelt)
maradt_nap = maradt_poszt // s["naponta"]
utolso = ma + dt.timedelta(days=maradt_nap - 1) if maradt_nap else ma
print(f"Még {maradt_poszt} poszt van a sorban (kb. {maradt_nap} nap), az utolsó nap: {utolso}.")
if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"maradt_nap={maradt_nap}\nutolso={utolso}\n")
        f.write(f"figyelmeztetes={1 if maradt_nap < 7 else 0}\n")
