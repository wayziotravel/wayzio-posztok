#!/usr/bin/env python3
"""Karusszel kiposztolása Instagramra a Meta hivatalos felületén (Graph API), Make nélkül.

Használat (GitHub Actions futtatja):
    python karusszel/gen/posztol.py <cel> [--proba]

<cel>:  "auto"      → a mai poszt (12 órakor az 1., 19 órakor a 2.)
        "proba/1"   → a karusszel-kepek ág proba/1 mappája
        "2026-12-05/1" → adott nap adott posztja
--proba: mindent létrehoz az Instagram rendszerében, de NEM posztol ki.

Titkos adatok csak környezeti változóból (GitHub Secrets): IG_TOKEN, IG_ID.
A kulcs soha nem kerül a naplóba: csak a kérés törzsében megy, és a hibaüzenetből is kiszűrjük.
"""
import datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

GRAPH = "https://graph.facebook.com/v25.0"
REPO_RAW = "https://raw.githubusercontent.com/wayziotravel/wayzio-posztok/karusszel-kepek"
TOKEN = os.environ.get("IG_TOKEN", "")
IG_ID = os.environ.get("IG_ID", "")


def _rejt(s):
    return s.replace(TOKEN, "***") if TOKEN else s


def api(method, path, **params):
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        req = urllib.request.Request(f"{GRAPH}/{path}?" + data.decode())
    else:
        req = urllib.request.Request(f"{GRAPH}/{path}", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = _rejt(e.read().decode(errors="replace"))
        try:
            err = json.loads(body).get("error", {})
            msg = f"{err.get('message')} (code {err.get('code')}, subcode {err.get('error_subcode')})"
        except Exception:
            msg = body[:500]
        sys.exit(f"HIBA a Meta válaszában – {method} {path.split('?')[0]}: {msg}")


def var_kesz(cid, nev, max_mp=180):
    t0 = time.time()
    while True:
        st = api("GET", cid, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"HIBA: a(z) {nev} feldolgozása nem sikerült ({st}).")
        if time.time() - t0 > max_mp:
            sys.exit(f"HIBA: a(z) {nev} {max_mp} mp alatt sem lett kész (állapot: {st}).")
        time.sleep(3)


def cel_mappa(cel):
    if cel != "auto":
        return cel.strip("/")
    # Az ütemező téli és nyári időre is indul (UTC-ben dupla időpont); csak magyar 12 és 19 órakor posztolunk.
    most = dt.datetime.now(ZoneInfo("Europe/Budapest"))
    # A GitHub ütemezője akár egy órát is késhet, ezért nem pontos órát nézünk, hanem idősávot:
    # 12:00–18:59 között a nap 1. posztja, 19:00 után a 2. Ami már kint van, azt a mar_kint_van() kiszűri.
    if most.hour < 12:
        print(f"Most magyar idő szerint {most:%H:%M} van – még nincs posztolási idő, kihagyom.")
        sys.exit(0)
    return f"{most.date().isoformat()}/{1 if most.hour < 19 else 2}"


def poszt_adat(mappa):
    url = f"{REPO_RAW}/{mappa}/poszt.json"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"Nincs poszt ehhez: {mappa} – kihagyom.")
            sys.exit(0)
        raise


def mar_kint_van(szoveg):
    """Dupla posztolás elleni védelem: az utolsó 10 poszt között szerepel-e már ez a leírás eleje."""
    eleje = szoveg[:80]
    for m in api("GET", f"{IG_ID}/media", fields="caption", limit=10).get("data", []):
        if (m.get("caption") or "")[:80] == eleje:
            return True
    return False


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proba = "--proba" in sys.argv
    if not TOKEN or not IG_ID:
        sys.exit("HIBA: hiányzik az IG_TOKEN vagy az IG_ID (GitHub Secrets).")
    mappa = cel_mappa(sys.argv[1])
    p = poszt_adat(mappa)
    kepek, szoveg = p["kepek"], p["ig_szoveg"]
    print(f"{mappa}: {p['slug']} – {len(kepek)} dia, {'PRÓBA (nem posztol)' if proba else 'ÉLES'}")

    if not proba and mar_kint_van(szoveg):
        print("Ez a poszt már kint van az Instán – nem posztolom újra.")
        return

    gyerekek = []
    for i, url in enumerate(kepek, 1):
        cid = api("POST", f"{IG_ID}/media", image_url=url, is_carousel_item="true")["id"]
        gyerekek.append(cid)
        print(f"  {i:2}/{len(kepek)} kép feltöltve")
    for i, cid in enumerate(gyerekek, 1):
        var_kesz(cid, f"{i}. kép")
    print("Minden kép feldolgozva.")

    karusszel = api("POST", f"{IG_ID}/media", media_type="CAROUSEL",
                    children=",".join(gyerekek), caption=szoveg)["id"]
    var_kesz(karusszel, "karusszel")
    print(f"A Meta elfogadta a {len(gyerekek)} diás karusszelt.")

    if proba:
        print("PRÓBA SIKERES – nem posztoltam ki (a létrehozott tároló 24 óra múlva magától törlődik).")
        return
    media = api("POST", f"{IG_ID}/media_publish", creation_id=karusszel)["id"]
    link = api("GET", media, fields="permalink").get("permalink", "")
    print(f"KINT VAN: {link}")


if __name__ == "__main__":
    main()
