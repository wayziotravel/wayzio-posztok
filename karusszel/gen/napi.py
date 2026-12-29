#!/usr/bin/env python3
"""Napi futás (GitHub Actions): a mai és a holnapi karusszeleket rendereli a kimeneti mappába.

Mappa: <ki>/<ÉÉÉÉ-HH-NN>/<sorszám>/  →  01.jpg … NN.jpg + poszt.json
"""
import datetime as dt, json, pathlib, sys
from render import render, ROOT

REPO_RAW = "https://raw.githubusercontent.com/wayziotravel/wayzio-posztok/karusszel-kepek"

def stilus_napra(nap):
    """A sorrend.json 'stilusok' listája: [{"tol": "ÉÉÉÉ-HH-NN", "stilus": "utinaplo"}, …] – az utolsó, már elkezdődött érvényes."""
    st = None
    for x in json.load(open(ROOT / "sorrend.json")).get("stilusok", []):
        if dt.date.fromisoformat(x["tol"]) <= nap: st = x["stilus"]
    return st

def tetelek(nap):
    s = json.load(open(ROOT / "sorrend.json"))
    k = dt.date.fromisoformat(s["kezdes"]); n = s["naponta"]
    if nap < k: return []
    i0 = (nap - k).days * n
    # null = kihagyott hely (pl. amikor a sor kifogyott), azon a napon nincs poszt
    return [(j + 1, s["sor"][i0 + j]) for j in range(n) if i0 + j < len(s["sor"]) and s["sor"][i0 + j]]

if __name__ == "__main__":
    ki = pathlib.Path(sys.argv[1]); ma = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
    for nap in (ma, ma + dt.timedelta(days=1)):
        for sorszam, slug in tetelek(nap):
            d = nap.isoformat(); out = ki / d / str(sorszam)
            render(slug, out, d, sorszam, f"{REPO_RAW}/{d}/{sorszam}", stilus_napra(nap))
            print("kész:", d, sorszam, slug)
    for i, slug in enumerate(json.load(open(ROOT / "sorrend.json")).get("proba", []), 1):
        render(slug, ki / "proba" / str(i), "proba", i, f"{REPO_RAW}/proba/{i}")
        print("próba kész:", i, slug)
