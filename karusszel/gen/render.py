#!/usr/bin/env python3
"""Wayzio útvonal-karusszel renderelő.

Egy spec (karusszel/spec/<slug>.json) → 1080×1350-es diák + poszt.json a Make-nek.
Használat:
  python render.py <slug> <kimeneti mappa> [--datum ÉÉÉÉ-HH-NN --sorszam N --url-alap URL]
A képek a Pexelsről jönnek azonosító alapján (images.pexels.com), kulcs nem kell.
"""
import argparse, asyncio, html, json, math, pathlib, re, urllib.request
from PIL import Image

GEN = pathlib.Path(__file__).resolve().parent
ROOT = GEN.parent
CACHE = GEN / ".kepcache"; CACHE.mkdir(exist_ok=True)

def kep(pid):
    f = CACHE / f"{pid}.jpg"
    if not f.exists():
        url = f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?w=2200"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 wayzio-karusszel"})
        f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        Image.open(f).verify()
    return f.as_uri()

# ---------------- térkép ----------------
def terkep_svg(t, W, H):
    data = json.load(open(GEN / "terkep" / f"{t['iso']}.json"))
    polys = [ring for terulet in data["teruletek"] for ring in terulet]
    xs = [p[0] for r in polys for p in r]; ys = [p[1] for r in polys for p in r]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    k = math.cos(math.radians((miny + maxy) / 2))
    sx, sy = (maxx - minx) * k, maxy - miny
    sc = min((W - 20) / sx, (H - 20) / sy); ox = (W - sx*sc) / 2; oy = (H - sy*sc) / 2
    pr = lambda lon, lat: (ox + (lon - minx) * k * sc, oy + (maxy - lat) * sc)
    def d_of(rings):
        return "".join("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in (pr(*p) for p in r)) + "Z" for r in rings)
    land = d_of(polys)
    hatar = "".join(f'<path d="{d_of(ter)}" fill="none" stroke="#14100d" stroke-opacity=".10" stroke-width="1.2"/>'
                    for ter in data["teruletek"]) if len(data["teruletek"]) > 1 else ""
    V = t["varosok"]; P = {n: pr(v[1], v[0]) for n, v in V.items()}
    seq = t["sorrend"] + ([t["sorrend"][0]] if t.get("kor") else [])
    d = ""
    for i, (a, b) in enumerate(zip(seq, seq[1:])):
        (x1, y1), (x2, y2) = P[a], P[b]
        mx, my = (x1+x2)/2, (y1+y2)/2; dx, dy = x2-x1, y2-y1; kk = .14
        if i == 0: d += f"M{x1:.1f},{y1:.1f}"
        d += f" Q{mx-dy*kk:.1f},{my+dx*kk:.1f} {x2:.1f},{y2:.1f}"
    st = 'stroke="#efe2cb" stroke-width="8" paint-order="stroke" stroke-linejoin="round"'
    fs = t.get("betumeret", 32); start = t["sorrend"][0]; m = ""
    for n, v in V.items():
        x, y = P[n]; dx, dy, an = v[2], v[3], v[4]; big = n == start
        if big:
            m += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="15" fill="#efe2cb" stroke="#14100d" stroke-width="5"/><circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="#c9935f"/>'
        else:
            m += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="#efe2cb" stroke="#14100d" stroke-width="4.5"/>'
        m += f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" font-family="Mont" font-weight="800" font-size="{fs+10 if big else fs}" fill="#14100d" {st}>{html.escape(n)}</text>'
        if big:
            m += f'<text x="{x+dx:.1f}" y="{y+dy-40:.1f}" text-anchor="{an}" font-family="Mont" font-weight="700" font-size="22" letter-spacing="2" fill="#7a6650" {st}>START</text>'
    return (f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}"><path d="{land}" fill="#efe2cb"/>{hatar}'
            f'<path d="{d}" fill="none" stroke="#14100d" stroke-width="5" stroke-dasharray="0.1 13" stroke-linecap="round"/>{m}</svg>')

# ---------------- dia-típusok ----------------
ARROW = '<svg width="150" height="24" viewBox="0 0 150 24"><path d="M0 12H146M134 2l12 10-12 10" fill="none" stroke="#efe2cb" stroke-width="3"/></svg>'
ICONS = """<svg width="300" height="90" viewBox="0 0 300 90" fill="none" stroke="#efe2cb" stroke-width="5" stroke-linejoin="round"><path d="M22 10h46v70l-23-18-23 18z"/><path d="M150 78s-38-22-38-46a20 20 0 0 1 38-9 20 20 0 0 1 38 9c0 24-38 46-38 46z"/><path d="M232 12l62 30-62 30 10-30z"/><path d="M242 42h52"/></svg>"""

def borito(s, sp):
    c = sp["orszag_nagy"]; size = 400 if len(c) <= 5 else (330 if len(c) <= 7 else 260)
    return f"""<section class="s cover"><img class="bg" src="{kep(s['kep'])}" style="object-position:{s.get('pos','50% 50%')}">
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.80) 0%,rgba(20,16,13,.40) 38%,rgba(20,16,13,0) 55%,rgba(20,16,13,.15) 78%,rgba(20,16,13,.85) 100%)"></div>
<div style="position:absolute;top:58px;left:0;right:0;text-align:center"><img class="logo" src="wayzio-logo.png"></div>
<div style="position:absolute;top:170px;left:0;right:0;text-align:center">
 <div class="bb cu" style="font-size:120px">{sp['napok']} napos</div>
 <div style="position:relative;display:inline-block"><div class="bb" style="font-size:{size}px;line-height:.82;text-shadow:0 8px 40px rgba(0,0,0,.35)">{c}</div>
  <span style="position:absolute;left:-92px;top:44%;font-size:34px;font-weight:600">{s.get('ev','2027')[:2]}</span>
  <span style="position:absolute;right:-92px;top:44%;font-size:34px;font-weight:600">{s.get('ev','2027')[2:]}</span></div>
 <div class="bb" style="font-size:132px;margin-top:4px">útiterv</div></div>
<div style="position:absolute;bottom:64px;left:0;right:0;text-align:center;font-size:30px;font-weight:600;letter-spacing:.14em;text-transform:uppercase">{s['alcim']}</div></section>"""

def terkep(s, sp):
    W, H = s.get("w", 1000), s.get("h", 800)
    return f"""<section class="s">
<div style="position:absolute;left:66px;top:76px" class="bb"><span style="font-size:118px">Az útvonal</span></div>
<div style="position:absolute;right:66px;top:108px;font-size:30px;font-weight:600;display:flex;align-items:center;gap:20px">lapozz {ARROW}</div>
<div style="position:absolute;left:{(1080-W)//2}px;top:190px">{terkep_svg(sp['terkep'], W, H)}</div>
<div style="position:absolute;left:66px;right:66px;bottom:72px"><div class="bb cu" style="font-size:100px">{s['cim']}</div>
 <p style="font-size:31px;line-height:1.38;margin-top:16px">{s['szoveg']}</p></div></section>"""

def kartya(s, sp):
    return f"""<section class="s"><div class="card"><img src="{kep(s['kep'])}" style="object-position:{s.get('pos','50% 50%')}">
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.85) 0%,rgba(20,16,13,.55) 32%,rgba(20,16,13,0) 58%)"></div>
<div class="t" style="color:#efe2cb"><div class="day">{s['nap']}</div><div class="bb name" style="font-size:{s.get('meret',250)}px">{s['nev']}</div><div class="tag">{s['jelmondat']}</div></div>
<div class="pill"><span class="dot"></span><span>{s['honnan']}</span><span class="r">{s['ido']}</span></div></div></section>"""

def reszlet(s, sp):
    r = "".join(f'<div class="row"><div class="k">{k}</div><div class="v">{v}</div></div>' for k, v in s["sorok"])
    return f"""<section class="s det"><img class="ph" src="{kep(s['kep'])}" style="object-position:{s.get('pos','50% 50%')}">
<div class="intro"><div class="city">{s['cim']}</div><p>{s['bevezeto']}</p></div>
<div class="sec" style="top:610px;bottom:70px;display:flex;flex-direction:column;justify-content:space-between">
<div><div class="h">Kihagyhatatlan</div>{r}</div><div><div class="h">{s['extra_cim']}</div><div class="u">{s['extra']}</div></div></div></section>"""

def duo(s, sp):
    def blk(d, side):
        nm = d["nev"]; fz = 124 if len(nm) <= 6 else (100 if len(nm) <= 8 else 80)
        if side == "r":
            im = f'<img class="im" src="{kep(d["kep"])}" style="right:0;top:270px;border-radius:44px 0 0 44px;object-position:{d.get("pos","50% 50%")}">'
            t = f'<div style="position:absolute;left:66px;top:300px;width:360px">'
        else:
            im = f'<img class="im" src="{kep(d["kep"])}" style="left:0;top:800px;border-radius:0 44px 44px 0;object-position:{d.get("pos","50% 50%")}">'
            t = f'<div style="position:absolute;left:654px;top:830px;width:370px">'
        return im + t + f'<span class="badge">{d["cimke"]}</span><div class="bb nm" style="font-size:{fz}px">{nm}</div><div class="tx">{d["szoveg"]}</div></div>'
    a, b = s["elemek"]
    return f'<section class="s duo"><div class="bb title">{s["cim"]}</div>{blk(a,"r")}{blk(b,"l")}</section>'

def napok(s, sp):
    r = "".join(f'<div style="display:flex;gap:30px;padding:32px 0;border-bottom:1.5px solid rgba(239,226,203,.18)"><div class="bb cu" style="font-size:64px;width:90px;flex:none;line-height:.95">{d}.</div><div><div style="font-size:33px;font-weight:700">{t}</div><div style="font-size:27px;line-height:1.36;margin-top:6px;color:#e2d3b9">{v}</div></div></div>' for d, t, v in s["napok"])
    return f'<section class="s"><div style="position:absolute;left:66px;right:66px;top:76px"><div class="lbl">Napról napra</div><div class="bb" style="font-size:110px;margin-top:12px;margin-bottom:18px">{s.get("cim","Így néz ki az út")}</div>{r}</div></section>'

def tippek(s, sp):
    r = "".join(f'<div style="display:flex;gap:34px;margin-top:46px"><div class="bb cu" style="font-size:84px;width:70px;flex:none;line-height:.9">{i}</div><div><div style="font-size:36px;font-weight:700">{k}</div><div style="font-size:29px;line-height:1.38;margin-top:10px;color:#e2d3b9">{v}</div></div></div>' for i, (k, v) in enumerate(s["tippek"], 1))
    return f'<section class="s"><div style="position:absolute;left:66px;right:66px;top:84px"><div class="lbl">Mielőtt indulsz</div><div class="bb" style="font-size:118px;margin-top:14px">{len(s["tippek"])} dolog, amit jó tudni</div>{r}</div></section>'

def ar(s, sp):
    li = "".join(f'<div style="display:flex;gap:26px;margin-top:28px;font-size:31px;line-height:1.32"><span class="cu" style="font-weight:800">✓</span><span>{x}</span></div>' for x in s["benne"])
    return f"""<section class="s"><img src="{kep(s['kep'])}" style="position:absolute;right:0;top:0;width:100%;height:520px;object-fit:cover;object-position:{s.get('pos','50% 50%')}">
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.15) 0%,rgba(20,16,13,.55) 25%,#14100d 39%)"></div>
<div style="position:absolute;left:66px;right:66px;top:330px"><div class="lbl">Mennyibe kerül?</div>
 <div class="bb" style="font-size:190px;margin-top:18px">{sp['ar']}</div>
 <div style="font-size:34px;font-weight:600;margin-top:6px">-tól / fő, mindennel együtt, ami lent van</div>
 <div style="margin-top:40px;padding-top:10px;border-top:1.5px solid rgba(239,226,203,.35)">{li}</div>
 <p style="font-size:28px;line-height:1.4;margin-top:44px;color:#cbb99d">Mindent a saját nevedre foglalsz, valós áron. A tervezési díjunk az utazás értékének 10%-a.</p></div></section>"""

def cta(s, sp):
    return f"""<section class="s"><div style="position:absolute;top:84px;left:0;right:0;text-align:center"><img class="logo" src="wayzio-logo.png" style="height:54px"></div>
<div style="position:absolute;left:80px;right:80px;top:330px;text-align:center"><div class="lbl">Neked is így kéne?</div>
 <div style="font-size:52px;font-weight:600;line-height:1.25;margin-top:34px">Kommenteld, hogy</div>
 <div class="bb cu" style="font-size:250px;margin-top:6px">ORSZÁG</div>
 <div style="font-size:40px;font-weight:500;line-height:1.35;margin-top:22px">és DM-ben elküldjük az összes útvonalunkat, országonként válogatva.</div></div>
<div style="position:absolute;left:0;right:0;bottom:200px;text-align:center;font-size:30px;font-weight:600;color:#cbb99d">Mentsd el, hogy meglegyen, amikor tervezel.</div>
<div style="position:absolute;left:0;right:0;bottom:84px;text-align:center">{ICONS}</div></section>"""

TIPUS = dict(borito=borito, terkep=terkep, kartya=kartya, reszlet=reszlet, duo=duo, napok=napok, tippek=tippek, ar=ar, cta=cta)

# ---------------- futtatás ----------------
async def _shots(htmlfile, outdir, n):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        await pg.goto(htmlfile.as_uri()); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(800)
        for i, e in enumerate(await pg.query_selector_all("section.s"), 1):
            tmp = outdir / f"_{i}.png"; await e.screenshot(path=str(tmp))
            Image.open(tmp).convert("RGB").resize((1080, 1350), Image.LANCZOS).save(outdir / f"{i:02d}.jpg", quality=90, optimize=True)
            tmp.unlink()
        await b.close()

def render(slug, outdir, datum=None, sorszam=None, url_alap=None):
    sp = json.load(open(ROOT / "spec" / f"{slug}.json"))
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    slides = [TIPUS[s["tipus"]](s, sp) for s in sp["diak"]]
    css = (GEN / "stilus.css").read_text()
    h = GEN / f"_{slug}.html"
    h.write_text(f"<!doctype html><html lang=hu><meta charset=utf-8><style>{css}</style><body>{''.join(slides)}</body></html>", encoding="utf-8")
    asyncio.run(_shots(h, outdir, len(slides))); h.unlink()
    n = len(slides); base = (url_alap or "").rstrip("/")
    kepek = [f"{base}/{i:02d}.jpg" for i in range(1, n + 1)]
    pj = {"datum": datum, "sorszam": sorszam, "slug": slug, "ut": sp["ut"], "ut_link": sp["ut_link"],
          "kulcsszo": "ORSZÁG", "dia_db": n, "ig_szoveg": sp["ig_szoveg"], "fb_szoveg": sp["fb_szoveg"],
          "fb_komment1": sp["fb_komment1"], "fb_komment2": sp.get("fb_komment2", ""),
          "kepek": kepek, "ig_kepek": [kepek[i] for i in ig_valogatas(sp["diak"])],
          "kepforras": "Pexels (" + ", ".join(str(x) for x in sp_ids(sp)) + ")"}
    for i, u in enumerate(kepek, 1): pj[f"kep{i}"] = u
    (outdir / "poszt.json").write_text(json.dumps(pj, ensure_ascii=False, indent=2), encoding="utf-8")
    return pj

IG_MAX = 10  # a Make Instagram-modulja legfeljebb 10 képet enged egy karusszelben
IG_SORREND = ["borito", "terkep", "cta", "ar", "kartya", "reszlet", "duo", "napok", "tippek"]

def ig_valogatas(diak):
    """Instagramra a legfontosabb 10 dia, eredeti sorrendben (Facebookra mind megy)."""
    if len(diak) <= IG_MAX: return list(range(len(diak)))
    rang = sorted(range(len(diak)), key=lambda i: (IG_SORREND.index(diak[i]["tipus"]), i))
    return sorted(rang[:IG_MAX])

def sp_ids(sp):
    ids = []
    for s in sp["diak"]:
        for x in [s] + s.get("elemek", []):
            if "kep" in x and x["kep"] not in ids: ids.append(x["kep"])
    return ids

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("slug"); a.add_argument("ki")
    a.add_argument("--datum"); a.add_argument("--sorszam", type=int); a.add_argument("--url-alap")
    o = a.parse_args(); print(json.dumps(render(o.slug, o.ki, o.datum, o.sorszam, o.url_alap), ensure_ascii=False)[:300])
