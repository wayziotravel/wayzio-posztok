#!/usr/bin/env python3
"""Ugyanaz az ország ne menjen ki egymás utáni napokon.

Szabály: egy ország két posztja között legalább MIN_NAP nap teljen el
(ugyanazon a napon vagy a következő napon nem lehet ugyanaz az ország).

  python karusszel/gen/keveres.py            # ellenőrzés: kiírja a szabálysértéseket
  python karusszel/gen/keveres.py --rendez   # a még ki nem ment részt újrarendezi (a kiment posztok helye nem változik)

Az ország a spec 'orszag' mezőjéből jön. GitHub Actionsben az ellenőrzés figyelmeztetést ír ki, de nem állítja meg a posztolást.
"""
import datetime as dt, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MIN_NAP = 2


def orszag(ut):
    p = ROOT / "spec" / f"{ut}.json"
    return json.load(open(p))["orszag"] if p.exists() else ut.rsplit("-", 1)[0]


def kiment_db(s):
    ma = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
    # a mai nap posztjai már rögzítettnek számítanak (a képeik elkészültek)
    napok = (ma - dt.date.fromisoformat(s["kezdes"])).days + 1
    return min(len(s["sor"]), max(0, napok) * s["naponta"])


def hibak(sor, naponta):
    utolso = {}
    out = []
    for i, ut in enumerate(sor):
        o, nap = orszag(ut), i // naponta
        if o in utolso and nap - utolso[o][0] < MIN_NAP:
            out.append(f"{i + 1}. {ut} ({o}) – túl közel a(z) {utolso[o][1]} poszthoz")
        utolso[o] = (nap, ut)
    return out


def rendez(s):
    n, fix = s["naponta"], kiment_db(s)
    sor, maradek = s["sor"][:fix], s["sor"][fix:]
    while maradek:
        nap = len(sor) // n
        def tav(ut):
            o = orszag(ut)
            korabbi = [j // n for j, x in enumerate(sor) if orszag(x) == o]
            return nap - korabbi[-1] if korabbi else 10**6
        # a legrégebben látott ország jön; egyenlőségnél az eredeti sorrend
        legjobb = max(range(len(maradek)), key=lambda k: (tav(maradek[k]), -k))
        sor.append(maradek.pop(legjobb))
    return sor


if __name__ == "__main__":
    f = ROOT / "sorrend.json"
    s = json.load(open(f))
    if "--rendez" in sys.argv:
        s["sor"] = rendez(s)
        f.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n")
        print("Újrarendezve.")
    h = hibak(s["sor"], s["naponta"])
    fix = kiment_db(s)
    jovo = [x for x in h if int(x.split(".")[0]) > fix]
    if jovo:
        for x in jovo:
            print(f"::warning::Ország-ismétlés: {x}. Futtasd: python karusszel/gen/keveres.py --rendez")
    else:
        print(f"Rendben: a hátralévő sorban nincs ország egymás utáni napokon ({MIN_NAP} nap a minimum).")
