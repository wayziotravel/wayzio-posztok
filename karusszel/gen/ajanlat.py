#!/usr/bin/env python3
"""Wayzio ajánlatposzt – 6 diás Instagram-karusszel (1080×1350).

A poszt mappájában lévő poszt.json „ig_diak” mezőjéből rajzolja meg az ig-1…6.jpg képeket,
és frissíti a poszt.json Instagram-képlinkjeit (ig_kepek, ig_kep1…6). A Facebook-képek (fb-1…4) nem változnak.

Használat:  python karusszel/gen/ajanlat.py posztok/2026-12-09/1 [posztok/… …]

Dia-szerkezet (Dániel jóváhagyta, 2026-12-08):
  1. borító – konkrét ígéret + „Mentsd el” + ár
  2–4. napok – mindegyik ÖNÁLLÓAN is érthető (az Instagram a 2. képpel is újra feldobja a posztot)
  5. „Mit kapsz tőlünk?” – 4 pont + saját név, valós ár, „nem utazási iroda”
  6. felhívás – „Kommenteld, hogy UTAZÁS”

poszt.json → "ig_diak":
{
  "cimke": "8 nap · Thaiföld",            # kis réz felirat a cím fölött
  "cim": "Phuket + Phi Phi",              # nagy cím (Bebas)
  "igeret": "így oszd be a 8 napot",      # réz alcím
  "bal_also": "Napról napra, szállással",
  "ar": "490 000 Ft-tól / fő",            # CSAK a weboldal adataiból
  "napok": [ {"nap": "1–3. nap · Phuket", "cim": "Phang Nga-öböl", "szoveg": "…"}, … 3 db ],
  "kapsz": [ ["Útvonal", "…"], ["Szállás", "…"], ["Repjegy", "…"], ["Helyben", "…"] ],
  "kepek": [pexels_id × 4],               # 1 = borító, 2–4 = a három nap; a 6. dia a 2. képet használja elmosva
  "pos": ["50% 60%", …]                   # nem kötelező: képkivágás (object-position)
}
A napok szövege csak a weboldal útitervéből (ut.ts „g” mező) jöhet – semmit ne találj ki.
"""
import asyncio, html, json, pathlib, sys

GEN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(GEN))
from render import kep, _shots, ICONS  # noqa: E402

RAW = "https://raw.githubusercontent.com/wayziotravel/wayzio-posztok/main/"
N = 6
LOGO = '<img class="logo" src="wayzio-logo.png" style="height:40px;filter:brightness(0) invert(.92) drop-shadow(0 2px 8px rgba(0,0,0,.5))">'
FIT = """<script>
document.fonts.ready.then(()=>{for(const e of document.querySelectorAll('.fit')){let s=parseFloat(getComputedStyle(e).fontSize);
 while(e.scrollWidth>e.clientWidth+1&&s>60){s-=4;e.style.fontSize=s+'px';}}document.body.dataset.kesz='1';});
</script>"""


def e(x):
    return html.escape(str(x), quote=False)


def top(i):
    return (f'<div style="position:absolute;top:56px;left:66px;right:66px;display:flex;align-items:center;justify-content:space-between">'
            f'{LOGO}<span style="font-size:26px;font-weight:600;letter-spacing:.12em">{i}/{N}</span></div>')


def bg(pid, pos, extra=""):
    return f'<img src="{kep(pid)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{pos};{extra}">'


def diak(d):
    k, pos = d["kepek"], (d.get("pos") or []) + ["50% 50%"] * 4
    napszam_cim = f'{d["cimke"].split("·")[0].strip()}os útiterv: {d["cim"]}'  # „8 nap” → „8 napos útiterv: …”
    s = []
    s.append(f"""<section class="s">{bg(k[0], pos[0])}
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.78) 0%,rgba(20,16,13,.25) 30%,rgba(20,16,13,0) 50%,rgba(20,16,13,.6) 72%,rgba(20,16,13,.95) 100%)"></div>
{top(1)}
<div style="position:absolute;top:150px;right:66px;background:#c9935f;color:#14100d;font-weight:800;font-size:26px;letter-spacing:.1em;text-transform:uppercase;padding:14px 26px;border-radius:40px">Mentsd el</div>
<div style="position:absolute;left:66px;right:66px;bottom:150px">
 <div class="lbl">{e(d['cimke'])}</div>
 <div class="bb fit" style="font-size:168px;margin-top:16px;white-space:nowrap">{e(d['cim'])}</div>
 <div class="bb cu fit" style="font-size:112px;margin-top:4px;white-space:nowrap">{e(d['igeret'])}</div></div>
<div style="position:absolute;left:66px;right:66px;bottom:66px;display:flex;justify-content:space-between;font-size:30px;font-weight:600">
 <span>{e(d['bal_also'])}</span><span class="cu">{e(d['ar'])}</span></div></section>""")
    for i, n in enumerate(d["napok"][:3], 2):
        s.append(f"""<section class="s">{bg(k[i - 1], pos[i - 1])}
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.70) 0%,rgba(20,16,13,.10) 22%,rgba(20,16,13,0) 45%,rgba(20,16,13,.55) 66%,rgba(20,16,13,.94) 100%)"></div>
{top(i)}
<div style="position:absolute;left:66px;right:66px;bottom:196px">
 <div class="lbl">{e(n['nap'])}</div>
 <div class="bb fit" style="font-size:170px;margin-top:18px;white-space:nowrap">{e(n['cim'])}</div>
 <p style="font-size:38px;font-weight:500;line-height:1.32;margin-top:22px;max-width:900px">{e(n['szoveg'])}</p></div>
<div class="pill" style="bottom:56px;height:96px;font-size:28px"><span class="dot"></span><span>{e(napszam_cim)}</span><span class="r">lapozz →</span></div></section>""")
    li = "".join(f'<div style="display:flex;gap:30px;padding:30px 0;border-bottom:1.5px solid rgba(239,226,203,.25)">'
                 f'<div class="bb cu" style="font-size:64px;width:300px;flex:none">{e(a)}</div>'
                 f'<div style="font-size:34px;line-height:1.3;padding-top:6px">{e(b)}</div></div>' for a, b in d["kapsz"][:4])
    s.append(f"""<section class="s">{top(5)}
<div style="position:absolute;left:66px;right:66px;top:190px"><div class="lbl">Mit kapsz tőlünk?</div>
 <div class="bb" style="font-size:150px;margin-top:16px">Egy kész utat</div>
 <div style="margin-top:30px;border-top:1.5px solid rgba(239,226,203,.25)">{li}</div>
 <p style="font-size:32px;line-height:1.4;margin-top:46px;color:#e2d3b9">Mindent a <b style="color:#efe2cb">saját nevedre</b> foglalsz, <b style="color:#efe2cb">valós áron</b>. Utazási tanácsadó vagyunk, nem utazási iroda: nincs sablon csomag. A díjunk az utazás értékének 10%-a.</p></div></section>""")
    s.append(f"""<section class="s">{bg(k[1], pos[1], "filter:blur(6px) brightness(.35);transform:scale(1.05)")}
{top(6)}
<div style="position:absolute;left:80px;right:80px;top:320px;text-align:center"><div class="lbl">Neked is így kéne?</div>
 <div style="font-size:54px;font-weight:600;line-height:1.25;margin-top:34px">Kommenteld, hogy</div>
 <div class="bb cu" style="font-size:250px;margin-top:6px">UTAZÁS</div>
 <div style="font-size:40px;font-weight:500;line-height:1.35;margin-top:22px">és DM-ben elküldjük a teljes útitervet, majd a te időpontodra és keretedre szabjuk.</div></div>
<div style="position:absolute;left:0;right:0;bottom:200px;text-align:center;font-size:30px;font-weight:600;color:#cbb99d">wayziotravel.hu · {e(d['ar'])}</div>
<div style="position:absolute;left:0;right:0;bottom:84px;text-align:center">{ICONS}</div></section>""")
    return s


def egy(mappa):
    mappa = pathlib.Path(mappa).resolve()
    pj_f = mappa / "poszt.json"
    pj = json.loads(pj_f.read_text(encoding="utf-8"))
    d = pj["ig_diak"]
    assert len(d["napok"]) == 3 and len(d["kapsz"]) == 4 and len(d["kepek"]) == 4, "3 nap, 4 pont, 4 kép kell"
    slides = diak(d)
    css = (GEN / "stilus.css").read_text()
    h = GEN / f"_ajanlat_{mappa.parent.name}_{mappa.name}.html"
    h.write_text(f"<!doctype html><html lang=hu><meta charset=utf-8><style>{css}</style><body>{''.join(slides)}{FIT}</body></html>", encoding="utf-8")
    tmp = mappa / "_ki"; tmp.mkdir(exist_ok=True)
    try:
        asyncio.run(_shots(h, tmp, len(slides)))
    finally:
        h.unlink(missing_ok=True)
    for old in mappa.glob("ig-*.jpg"):
        old.unlink()
    for i in range(1, N + 1):
        (tmp / f"{i:02d}.jpg").rename(mappa / f"ig-{i}.jpg")
    tmp.rmdir()
    rel = mappa.relative_to(GEN.parent.parent).as_posix()
    urls = [f"{RAW}{rel}/ig-{i}.jpg" for i in range(1, N + 1)]
    pj["ig_kepek"] = urls
    for i in range(1, 11):
        pj.pop(f"ig_kep{i}", None)
    for i, u in enumerate(urls, 1):
        pj[f"ig_kep{i}"] = u
    pj["ig_dia_db"] = N
    ids = list(dict.fromkeys(d["kepek"]))
    pj_f.write_text(json.dumps(pj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("kész:", rel, "–", N, "dia; képek:", ", ".join(map(str, ids)))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for m in sys.argv[1:]:
        egy(m)
