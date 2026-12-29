"""Váltakozó karusszel-stílusok ("receptek"). Minden stílus a render.py dia-típusait írja felül.
utinaplo  – világos papír, polaroid fotók, réz pecsét
magazin   – teljes képes, balra zárt nagy cím, oldalszám
beszallo  – beszállókártya: krém jegy elmosott fotó fölött
Az oldalszámot a {{OLDAL}} helyőrző jelöli, a render.py tölti ki."""
import html
import render as R

C, CB, DK, CR = "#c9935f", "#b07a4e", "#14100d", "#efe2cb"
K = lambda p: R.kep(p)
pos = lambda s: s.get("pos", "50% 50%")

def nevmeret(nev, alap):
    n = len(nev); return alap if n <= 6 else int(alap * (0.82 if n <= 8 else 0.66 if n <= 11 else 0.52 if n <= 15 else 0.44))

def terkep_lathato(sp, w, h):
    return R.terkep_svg(sp["terkep"], w, h).replace("<svg ", '<svg style="overflow:visible" ', 1)

def terkep_szines(sp, w, h, fold):
    s = terkep_lathato(sp, w, h)
    return s.replace('fill="#efe2cb"/>', f'fill="{fold}"/>', 1) if fold != CR else s

def logo(h=40, sotet=False):
    f = "filter:brightness(.25)" if sotet else "filter:drop-shadow(0 2px 8px rgba(0,0,0,.7)) brightness(1.6)"
    return f'<img src="wayzio-logo.png" style="height:{h}px;{f}">'

def ev_cta(kulcs="ORSZÁG"):
    return kulcs

# =====================================================================
# 1. ÚTINAPLÓ
# =====================================================================
BG1 = f"background:{CR};color:{DK}"
def pecset(t, sz=160, rot=-12):
    return (f'<div style="width:{sz}px;height:{sz}px;border-radius:50%;border:4px dashed {CB};display:flex;align-items:center;'
            f'justify-content:center;transform:rotate({rot}deg);color:{CB};text-align:center;font-family:Bebas;font-size:{int(sz*.3)}px;line-height:.9">{t}</div>')
def polaroid(img, p, w, h, rot, felirat=""):
    f = (f'<div style="position:absolute;left:0;right:0;bottom:26px;text-align:center;font-size:26px;font-weight:700;letter-spacing:.12em;'
         f'text-transform:uppercase;color:#6b5a48">{felirat}</div>') if felirat else ""
    return (f'<div style="position:relative;background:#fff;padding:22px 22px 90px;box-shadow:0 18px 50px rgba(20,16,13,.28);transform:rotate({rot}deg);width:{w+44}px">'
            f'<img src="{K(img)}" style="width:{w}px;height:{h}px;object-fit:cover;object-position:{p};display:block">{f}</div>')
def napcimke(t): return t.replace(" nap", "<br>NAP").replace("nap", "NAP")

def u_borito(s, sp):
    c = sp["orszag_nagy"]
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;top:60px;left:70px">{logo(40, True)}</div>
<div style="position:absolute;top:140px;left:70px;right:260px" class="bb"><div style="font-size:96px;color:{CB}">{sp["napok"]} napos</div>
<div style="font-size:{nevmeret(c, 250)}px;line-height:.82">{c}</div><div style="font-size:96px">útiterv</div></div>
<div style="position:absolute;right:60px;top:110px">{pecset(f"{sp['napok']}<br>NAP", 190, 14)}</div>
<div style="position:absolute;left:62px;top:560px">{polaroid(s["kep"], pos(s), 900, 640, 2, s["alcim"])}</div></section>'''

def u_kartya(s, sp):
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;left:60px;top:60px">{polaroid(s["kep"], pos(s), 912, 800, -1.5)}</div>
<div style="position:absolute;right:60px;top:930px">{pecset(napcimke(s["nap"]), 170, 10)}</div>
<div style="position:absolute;left:80px;right:250px;top:1010px"><div class="bb" style="font-size:{min(150, int(s.get("meret", 250) * .6))}px">{s["nev"]}</div>
<div style="font-size:34px;font-weight:600;line-height:1.25;margin-top:6px">{s["jelmondat"]}</div>
<div style="font-size:28px;margin-top:16px;color:{CB};font-weight:700">● {s["honnan"]} · {s["ido"]}</div></div></section>'''

def u_terkep(s, sp):
    return f'''<section class="s" style="{BG1}"><div class="bb" style="position:absolute;left:70px;top:70px;font-size:120px">Az útvonal</div>
<div style="position:absolute;left:190px;top:230px">{terkep_szines(sp, 700, 720, "#e3cfae")}</div>
<div style="position:absolute;left:70px;right:70px;bottom:80px"><div class="bb" style="font-size:96px;color:{CB}">{s["cim"]}</div>
<p style="font-size:31px;line-height:1.38;margin-top:14px">{s["szoveg"]}</p></div></section>'''

def u_napok(s, sp):
    r = "".join(f'<div style="display:flex;gap:30px;padding:28px 0;border-bottom:2px dashed rgba(176,122,78,.35)"><div style="flex:none;width:120px">{pecset(d, 104, -8)}</div>'
                f'<div><div style="font-size:33px;font-weight:700">{t}</div><div style="font-size:27px;line-height:1.36;margin-top:6px;color:#5c4b3b">{v}</div></div></div>' for d, t, v in s["napok"])
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;left:66px;right:66px;top:70px"><div class="lbl" style="color:{CB}">Napról napra</div>
<div class="bb" style="font-size:110px;margin-top:10px;margin-bottom:10px">{s.get("cim", "Így néz ki az út")}</div>{r}</div></section>'''

def u_reszlet(s, sp):
    r = "".join(f'<div style="display:flex;gap:30px;margin-top:24px"><div style="width:260px;flex:none;font-size:30px;font-weight:700">{k}</div><div style="font-size:28px;line-height:1.34;color:#5c4b3b">{v}</div></div>' for k, v in s["sorok"])
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;right:50px;top:60px">{polaroid(s["kep"], pos(s), 440, 470, 4)}</div>
<div style="position:absolute;left:66px;top:90px;width:470px"><div class="lbl" style="color:{CB}">{s["cim"]}</div><p style="font-size:35px;font-weight:600;line-height:1.3;margin-top:26px">{s["bevezeto"]}</p></div>
<div style="position:absolute;left:66px;right:66px;top:680px"><div class="lbl" style="color:{CB};padding-bottom:14px;border-bottom:2px dashed rgba(176,122,78,.45)">Kihagyhatatlan</div>{r}
<div class="lbl" style="color:{CB};margin-top:44px">{s["extra_cim"]}</div><div style="font-size:30px;line-height:1.36;margin-top:16px">{s["extra"].replace("<b>", f'<b style="color:{CB}">')}</div></div></section>'''

def u_duo(s, sp):
    a, b = s["elemek"]
    def blk(d, x, y, rot):
        return (f'<div style="position:absolute;left:{x}px;top:{y}px">{polaroid(d["kep"], pos(d), 420, 400, rot)}</div>')
    def txt(d, x, y):
        return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:440px"><div style="font-size:24px;font-weight:700;letter-spacing:.18em;color:{CB}">{d["cimke"].upper()}</div>'
                f'<div class="bb" style="font-size:{nevmeret(d["nev"], 110)}px;margin-top:8px">{d["nev"]}</div><div style="font-size:27px;line-height:1.35;margin-top:10px;color:#5c4b3b">{d["szoveg"]}</div></div>')
    return f'''<section class="s" style="{BG1}"><div class="bb" style="position:absolute;left:66px;top:66px;font-size:96px">{s["cim"]}</div>
{blk(a, 560, 170, 3)}{txt(a, 66, 260)}{blk(b, 50, 720, -3)}{txt(b, 580, 820)}</section>'''

def u_tippek(s, sp):
    r = "".join(f'<div style="display:flex;gap:30px;margin-top:40px"><div style="flex:none">{pecset(str(i), 96, -10)}</div><div><div style="font-size:35px;font-weight:700">{k}</div>'
                f'<div style="font-size:28px;line-height:1.38;margin-top:8px;color:#5c4b3b">{v}</div></div></div>' for i, (k, v) in enumerate(s["tippek"], 1))
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;left:66px;right:66px;top:80px"><div class="lbl" style="color:{CB}">Mielőtt indulsz</div>
<div class="bb" style="font-size:112px;margin-top:12px">{len(s["tippek"])} dolog, amit jó tudni</div>{r}</div></section>'''

def u_ar(s, sp):
    li = "".join(f'<div style="font-size:31px;line-height:1.35;margin-top:24px;display:flex;gap:22px"><b style="color:{CB}">✓</b><span>{x}</span></div>' for x in s["benne"])
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;right:50px;top:50px">{polaroid(s["kep"], pos(s), 300, 240, 6)}</div>
<div style="position:absolute;left:70px;top:110px"><div class="lbl" style="color:{CB}">Mennyibe kerül?</div>
<div style="display:inline-block;margin-top:34px;border:6px solid {CB};padding:24px 44px;transform:rotate(-3deg)"><div class="bb" style="font-size:124px;color:{CB}">{sp["ar"]}</div><div style="font-size:28px;font-weight:700;color:{CB}">-TÓL / FŐ</div></div></div>
<div style="position:absolute;left:70px;right:70px;top:560px">{li}<p style="font-size:27px;margin-top:50px;color:#6b5a48">Mindent a saját nevedre foglalsz, valós áron. Tervezési díj: az út értékének 10%-a.</p></div></section>'''

def u_cta(s, sp):
    return f'''<section class="s" style="{BG1}"><div style="position:absolute;top:80px;left:0;right:0;text-align:center">{logo(50, True)}</div>
<div style="position:absolute;left:80px;right:80px;top:300px;text-align:center"><div class="lbl" style="color:{CB}">Neked is így kéne?</div>
<div style="font-size:52px;font-weight:600;margin-top:34px">Kommenteld, hogy</div>
<div style="display:inline-block;margin-top:24px;border:7px solid {CB};padding:20px 50px;transform:rotate(-3deg)"><div class="bb" style="font-size:210px;color:{CB}">ORSZÁG</div></div>
<div style="font-size:40px;font-weight:500;line-height:1.35;margin-top:40px">és DM-ben elküldjük az összes útvonalunkat, országonként válogatva.</div></div>
<div style="position:absolute;left:0;right:0;bottom:110px;text-align:center;font-size:30px;font-weight:600;color:#6b5a48">Mentsd el, hogy meglegyen, amikor tervezel.</div></section>'''

# =====================================================================
# 2. MAGAZIN
# =====================================================================
GR = "linear-gradient(180deg,rgba(20,16,13,.55) 0%,rgba(20,16,13,0) 26%,rgba(20,16,13,0) 45%,rgba(20,16,13,.92) 86%)"
def fejlec(cimke): return (f'<div style="position:absolute;top:56px;left:66px;right:66px;display:flex;justify-content:space-between;align-items:center;'
                           f'font-size:24px;font-weight:700;letter-spacing:.2em;z-index:2">{logo(34)}<span>{cimke}</span><span>{{{{OLDAL}}}}</span></div>')
def teljes(img, p, extra=""): return (f'<img src="{K(img)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{p}">'
                                      f'<div class="shade" style="background:{GR}"></div>{extra}')
VONAL = f'<div style="height:3px;background:{C};width:220px"></div>'

def m_borito(s, sp):
    c = sp["orszag_nagy"]
    return f'''<section class="s">{teljes(s["kep"], pos(s))}{fejlec("ÚTITERV")}<div style="position:absolute;left:66px;right:66px;bottom:80px">
<div style="font-size:30px;font-weight:700;letter-spacing:.2em;color:{C}">{sp["napok"]} NAP · {sp.get("orszag", "").upper()}</div>
<div class="bb" style="font-size:{nevmeret(c, 330)}px;line-height:.78;margin-top:20px">{c}</div><div style="margin:34px 0 26px">{VONAL}</div>
<div style="font-size:34px;font-weight:600;line-height:1.3">{s["alcim"].replace(" · ", ", ")} – így járd be {sp["napok"]} nap alatt.</div></div></section>'''

def m_kartya(s, sp):
    return f'''<section class="s">{teljes(s["kep"], pos(s))}{fejlec(s["nap"].upper())}<div style="position:absolute;left:66px;right:66px;bottom:80px">
<div class="bb" style="font-size:{min(230, s.get("meret", 250))}px;line-height:.8">{s["nev"]}</div><div style="font-size:38px;font-weight:600;margin-top:24px;max-width:820px;line-height:1.25">{s["jelmondat"]}</div>
<div style="display:flex;gap:40px;margin-top:34px;font-size:26px;font-weight:700;letter-spacing:.12em;color:{C}"><span>{s["honnan"].upper()}</span><span>{s["ido"]}</span></div></div></section>'''

def m_terkep(s, sp):
    return f'''<section class="s">{fejlec("AZ ÚTVONAL")}<div style="position:absolute;left:190px;top:190px">{terkep_lathato(sp, 700, 740)}</div>
<div style="position:absolute;left:66px;right:66px;bottom:80px">{VONAL}<div class="bb" style="font-size:110px;margin-top:28px">{s["cim"]}</div>
<p style="font-size:31px;line-height:1.38;margin-top:14px;color:#e2d3b9">{s["szoveg"]}</p></div></section>'''

def m_napok(s, sp):
    r = "".join(f'<div style="display:flex;gap:30px;padding:26px 0;border-bottom:1.5px solid rgba(239,226,203,.18)"><div style="font-size:26px;font-weight:800;letter-spacing:.12em;color:{C};width:130px;flex:none;padding-top:6px">{d}. NAP</div>'
                f'<div><div class="bb" style="font-size:58px">{t}</div><div style="font-size:27px;line-height:1.36;margin-top:4px;color:#e2d3b9">{v}</div></div></div>' for d, t, v in s["napok"])
    return f'''<section class="s">{fejlec("NAPRÓL NAPRA")}<div style="position:absolute;left:66px;right:66px;top:150px">{VONAL}<div class="bb" style="font-size:110px;margin:26px 0 10px">{s.get("cim", "Így néz ki az út")}</div>{r}</div></section>'''

def m_reszlet(s, sp):
    r = "".join(f'<div style="margin-top:26px"><div style="font-size:24px;font-weight:800;letter-spacing:.14em;color:{C}">{k.upper()}</div><div style="font-size:30px;line-height:1.34;margin-top:6px">{v}</div></div>' for k, v in s["sorok"])
    return f'''<section class="s"><img src="{K(s["kep"])}" style="position:absolute;left:0;top:0;width:100%;height:640px;object-fit:cover;object-position:{pos(s)}">
<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,.5) 0%,rgba(20,16,13,0) 20%,rgba(20,16,13,0) 30%,#14100d 48%)"></div>{fejlec(s["cim"].upper())}
<div style="position:absolute;left:66px;right:66px;top:500px"><div class="bb" style="font-size:120px">{s["cim"]}</div><p style="font-size:33px;font-weight:600;line-height:1.3;margin-top:14px">{s["bevezeto"]}</p>
<div style="margin-top:20px">{VONAL}</div>{r}<div style="font-size:29px;line-height:1.36;margin-top:30px;color:#e2d3b9"><b class="cu">{s["extra_cim"]}:</b> {s["extra"]}</div></div></section>'''

def m_duo(s, sp):
    a, b = s["elemek"]
    def half(d, top):
        return (f'<div style="position:absolute;left:0;right:0;top:{top}px;height:675px;overflow:hidden"><img src="{K(d["kep"])}" style="width:100%;height:100%;object-fit:cover;object-position:{pos(d)}">'
                f'<div class="shade" style="background:linear-gradient(180deg,rgba(20,16,13,0) 40%,rgba(20,16,13,.88) 100%)"></div>'
                f'<div style="position:absolute;left:66px;right:66px;bottom:40px"><div style="font-size:24px;font-weight:800;letter-spacing:.16em;color:{C}">{d["cimke"].upper()}</div>'
                f'<div class="bb" style="font-size:{nevmeret(d["nev"], 140)}px;margin-top:6px">{d["nev"]}</div><div style="font-size:28px;margin-top:6px">{d["szoveg"]}</div></div></div>')
    return f'<section class="s">{half(a, 0)}{half(b, 675)}<div style="position:absolute;left:0;right:0;top:673px;height:4px;background:{C}"></div>{fejlec(s["cim"].upper())}</section>'

def m_tippek(s, sp):
    r = "".join(f'<div style="display:flex;gap:34px;margin-top:40px"><div class="bb cu" style="font-size:90px;width:80px;flex:none;line-height:.85">{i:02d}</div><div><div style="font-size:35px;font-weight:700">{k}</div>'
                f'<div style="font-size:28px;line-height:1.38;margin-top:8px;color:#e2d3b9">{v}</div></div></div>' for i, (k, v) in enumerate(s["tippek"], 1))
    return f'''<section class="s">{fejlec("MIELŐTT INDULSZ")}<div style="position:absolute;left:66px;right:66px;top:150px">{VONAL}<div class="bb" style="font-size:112px;margin-top:26px">{len(s["tippek"])} dolog, amit jó tudni</div>{r}</div></section>'''

def m_ar(s, sp):
    li = "".join(f'<div style="font-size:30px;line-height:1.35;margin-top:18px">— {x}</div>' for x in s["benne"])
    return f'''<section class="s">{teljes(s["kep"], pos(s), '<div class="shade" style="background:rgba(20,16,13,.45)"></div>')}{fejlec("ÁR")}<div style="position:absolute;left:66px;right:66px;bottom:80px">
<div style="font-size:30px;font-weight:700;letter-spacing:.2em;color:{C}">MENNYIBE KERÜL?</div><div class="bb" style="font-size:240px;line-height:.8;margin-top:20px">{sp["ar"]}</div>
<div style="font-size:34px;font-weight:600;margin-top:10px">-tól / fő</div><div style="margin:34px 0 10px">{VONAL}</div>{li}
<p style="font-size:26px;margin-top:30px;color:#cbb99d">Mindent a saját nevedre foglalsz, valós áron. Tervezési díj: az út értékének 10%-a.</p></div></section>'''

def m_cta(s, sp):
    k = s.get("kep") or sp["diak"][0]["kep"]
    return f'''<section class="s">{teljes(k, "50% 50%", '<div class="shade" style="background:rgba(20,16,13,.6)"></div>')}{fejlec("TERVEZD VELÜNK")}
<div style="position:absolute;left:66px;right:66px;bottom:100px"><div style="font-size:30px;font-weight:700;letter-spacing:.2em;color:{C}">NEKED IS ÍGY KÉNE?</div>
<div style="font-size:50px;font-weight:600;margin-top:30px">Kommenteld, hogy</div><div class="bb" style="font-size:280px;line-height:.8;margin-top:10px">ORSZÁG</div><div style="margin:30px 0 24px">{VONAL}</div>
<div style="font-size:38px;font-weight:500;line-height:1.35">és DM-ben elküldjük az összes útvonalunkat, országonként válogatva.</div>
<div style="font-size:28px;font-weight:600;color:#cbb99d;margin-top:30px">Mentsd el, hogy meglegyen, amikor tervezel.</div></div></section>'''

# =====================================================================
# 3. BESZÁLLÓKÁRTYA
# =====================================================================
def homalyos(img, p): return (f'<img src="{K(img)}" style="position:absolute;inset:-40px;width:1160px;height:1430px;object-fit:cover;'
                              f'object-position:{p};filter:blur(10px) brightness(.78)">')
def jegy(top, h, belso): return (f'<div style="position:absolute;left:70px;right:70px;top:{top}px;height:{h}px;background:{CR};color:{DK};border-radius:36px;'
                                 f'overflow:hidden;box-shadow:0 30px 80px rgba(0,0,0,.45)">{belso}</div>')
def perf(y): return f'<div style="position:absolute;left:30px;right:30px;top:{y}px;border-top:4px dashed rgba(20,16,13,.35)"></div>'
def mezo(k, v, x, y, sz=58): return (f'<div style="position:absolute;left:{x}px;top:{y}px"><div style="font-size:20px;font-weight:700;letter-spacing:.2em;color:#7a6650">{k}</div>'
                                     f'<div class="bb" style="font-size:{sz}px;margin-top:6px;white-space:nowrap">{v}</div></div>')
def cimke(t, y): return f'<div style="position:absolute;left:50px;top:{y}px;font-size:22px;font-weight:700;letter-spacing:.25em;color:{CB}">{t}</div>'
VONALKOD = "".join(f'<div style="width:{w}px;background:{DK};margin-right:{g}px"></div>' for w, g in [(6,4),(3,5),(8,3),(4,6),(3,3),(7,5),(5,4),(3,6),(8,3),(4,4),(6,5),(3,3),(5,6),(7,4),(3,5),(6,3),(4,6),(8,4),(3,3),(5,5)] * 3)
def elso_kep(sp): return sp["diak"][0]["kep"]

def b_borito(s, sp):
    j = sp.get("jarat", {}); h, hv = j.get("honnan", ["VIE", "Bécs"]), j.get("hova", ["", sp.get("orszag", "")])
    allomas = len(sp["terkep"]["sorrend"])
    return f'''<section class="s">{homalyos(s["kep"], pos(s))}<div style="position:absolute;top:40px;left:0;right:0;text-align:center">{logo(38)}</div>{jegy(110, 1200, f"""
<img src="{K(s['kep'])}" style="width:100%;height:700px;object-fit:cover;object-position:{pos(s)}">{cimke('BESZÁLLÓKÁRTYA · ÚTITERV', 735)}
<div style="position:absolute;left:50px;right:50px;top:775px;display:flex;align-items:center;justify-content:space-between"><div class="bb" style="font-size:150px">{h[0]}</div><div style="font-size:56px;color:{CB}">✈</div><div class="bb" style="font-size:150px">{hv[0]}</div></div>
<div style="position:absolute;left:50px;right:50px;top:925px;display:flex;justify-content:space-between;font-size:26px;font-weight:600"><span>{h[1]}</span><span>{hv[1]}</span></div>
{perf(985)}{mezo('NAPOK', sp['napok'], 50, 1010)}{mezo('ÁLLOMÁS', allomas, 300, 1010)}{mezo('ÁR / FŐ-TÓL', sp['ar'], 540, 1010)}
<div style="position:absolute;left:50px;right:50px;bottom:30px;height:44px;display:flex">{VONALKOD}</div>""")}</section>'''

def b_kartya(s, sp):
    return f'''<section class="s">{homalyos(s["kep"], pos(s))}{jegy(60, 1230, f"""<img src="{K(s['kep'])}" style="width:100%;height:850px;object-fit:cover;object-position:{pos(s)}">
{cimke(s['nap'].upper(), 880)}<div class="bb" style="position:absolute;left:50px;right:50px;top:915px;font-size:{min(140, int(s.get('meret', 250) * .56))}px;white-space:nowrap">{s['nev']}</div>
<div style="position:absolute;left:50px;right:50px;top:1045px;font-size:30px;font-weight:600;line-height:1.25">{s['jelmondat']}</div>{perf(1110)}
{mezo('HONNAN', s['honnan'].upper(), 50, 1132, 40)}{mezo('MENETIDŐ', s['ido'], 690, 1132, 40)}""")}</section>'''

def b_terkep(s, sp):
    return f'''<section class="s">{homalyos(elso_kep(sp), "50% 50%")}{jegy(60, 1230, f"""<div class="bb" style="position:absolute;left:50px;top:50px;font-size:100px">Az útvonal</div>
<div style="position:absolute;left:120px;top:190px">{terkep_szines(sp, 700, 700, '#e3cfae')}</div>{perf(930)}
<div class="bb" style="position:absolute;left:50px;top:960px;font-size:72px;color:{CB}">{s['cim']}</div><p style="position:absolute;left:50px;right:50px;top:1040px;font-size:28px;line-height:1.38">{s['szoveg']}</p>""")}</section>'''

def b_napok(s, sp):
    r = "".join(f'<div style="display:flex;gap:26px;padding:20px 0;border-bottom:3px dashed rgba(20,16,13,.18)"><div class="bb" style="font-size:54px;width:120px;flex:none;color:{CB};line-height:1">{d}.</div>'
                f'<div><div style="font-size:31px;font-weight:700">{t}</div><div style="font-size:25px;line-height:1.34;margin-top:4px;color:#5c4b3b">{v}</div></div></div>' for d, t, v in s["napok"])
    return f'''<section class="s">{homalyos(elso_kep(sp), "50% 50%")}{jegy(60, 1230, f"""{cimke('MENETREND', 50)}<div class="bb" style="position:absolute;left:50px;top:90px;font-size:100px">{s.get('cim', 'Így néz ki az út')}</div>
{perf(205)}<div style="position:absolute;left:50px;right:50px;top:215px">{r}</div>""")}</section>'''

def b_reszlet(s, sp):
    r = "".join(f'<div style="display:flex;gap:26px;margin-top:20px"><div style="width:250px;flex:none;font-size:28px;font-weight:700">{k}</div><div style="font-size:26px;line-height:1.34;color:#5c4b3b">{v}</div></div>' for k, v in s["sorok"])
    return f'''<section class="s">{homalyos(s["kep"], pos(s))}{jegy(60, 1230, f"""<img src="{K(s['kep'])}" style="width:100%;height:520px;object-fit:cover;object-position:{pos(s)}">
{cimke(s['cim'].upper(), 550)}<p style="position:absolute;left:50px;right:50px;top:590px;font-size:32px;font-weight:600;line-height:1.3">{s['bevezeto']}</p>{perf(760)}
<div style="position:absolute;left:50px;right:50px;top:770px">{r}<div style="font-size:27px;line-height:1.36;margin-top:28px"><b style="color:{CB}">{s['extra_cim']}:</b> {s['extra']}</div></div>""")}</section>'''

def b_duo(s, sp):
    a, b = s["elemek"]
    def stub(d, top):
        return jegy(top, 590, f'''<img src="{K(d['kep'])}" style="position:absolute;left:0;top:0;width:520px;height:590px;object-fit:cover;object-position:{pos(d)}">
<div style="position:absolute;left:520px;top:0;bottom:0;border-left:4px dashed rgba(20,16,13,.35)"></div><div style="position:absolute;left:556px;right:30px;top:50px">
<div style="font-size:22px;font-weight:700;letter-spacing:.22em;color:{CB}">{d['cimke'].upper()}</div><div class="bb" style="font-size:{nevmeret(d['nev'], 100)}px;margin-top:10px">{d['nev']}</div>
<div style="font-size:27px;line-height:1.35;margin-top:14px;color:#5c4b3b">{d['szoveg']}</div></div>''')
    return f'''<section class="s">{homalyos(a["kep"], pos(a))}<div class="bb" style="position:absolute;left:70px;top:40px;font-size:80px;text-shadow:0 4px 20px rgba(0,0,0,.5)">{s["cim"]}</div>{stub(a, 140)}{stub(b, 760)}</section>'''

def b_tippek(s, sp):
    r = "".join(f'<div style="display:flex;gap:28px;margin-top:34px"><div class="bb" style="font-size:80px;width:70px;flex:none;line-height:.85;color:{CB}">{i}</div><div><div style="font-size:33px;font-weight:700">{k}</div>'
                f'<div style="font-size:27px;line-height:1.38;margin-top:8px;color:#5c4b3b">{v}</div></div></div>' for i, (k, v) in enumerate(s["tippek"], 1))
    return f'''<section class="s">{homalyos(elso_kep(sp), "50% 50%")}{jegy(60, 1230, f"""{cimke('MIELŐTT INDULSZ', 50)}<div class="bb" style="position:absolute;left:50px;top:90px;font-size:96px">{len(s['tippek'])} dolog, amit jó tudni</div>
{perf(200)}<div style="position:absolute;left:50px;right:50px;top:200px">{r}</div>""")}</section>'''

def b_ar(s, sp):
    li = "".join(f'<div style="font-size:28px;line-height:1.33;margin-top:20px;display:flex;gap:20px"><b style="color:{CB}">✓</b><span>{x}</span></div>' for x in s["benne"])
    return f'''<section class="s">{homalyos(s["kep"], pos(s))}{jegy(60, 1230, f"""<img src="{K(s['kep'])}" style="width:100%;height:480px;object-fit:cover;object-position:{pos(s)}">
{cimke('MENNYIBE KERÜL?', 520)}<div class="bb" style="position:absolute;left:50px;top:560px;font-size:190px">{sp['ar']}</div><div style="position:absolute;left:54px;top:735px;font-size:30px;font-weight:700">-tól / fő</div>{perf(800)}
<div style="position:absolute;left:50px;right:50px;top:815px">{li}</div><div style="position:absolute;left:50px;right:50px;bottom:36px;font-size:23px;color:#7a6650">Mindent a saját nevedre foglalsz, valós áron. Tervezési díj: az út értékének 10%-a.</div>""")}</section>'''

def b_cta(s, sp):
    return f'''<section class="s">{homalyos(elso_kep(sp), "50% 50%")}<div style="position:absolute;top:50px;left:0;right:0;text-align:center">{logo(42)}</div>{jegy(150, 1060, f"""
{cimke('A KÖVETKEZŐ JÁRATOD', 60)}<div style="position:absolute;left:50px;right:50px;top:130px;text-align:center"><div style="font-size:48px;font-weight:600">Kommenteld, hogy</div>
<div class="bb" style="font-size:240px;margin-top:10px;color:{CB}">ORSZÁG</div><div style="font-size:36px;font-weight:500;line-height:1.35;margin-top:20px">és DM-ben elküldjük az összes útvonalunkat, országonként válogatva.</div></div>
{perf(760)}{mezo('KAPU', 'DM', 50, 790)}{mezo('BESZÁLLÁS', 'MOST', 300, 790)}{mezo('ÚTITERV', 'INGYENES', 600, 790)}
<div style="position:absolute;left:50px;right:50px;bottom:40px;height:60px;display:flex">{VONALKOD}</div>""")}
<div style="position:absolute;left:0;right:0;bottom:56px;text-align:center;font-size:28px;font-weight:600;text-shadow:0 2px 10px rgba(0,0,0,.6)">Mentsd el, hogy meglegyen, amikor tervezel.</div></section>'''

STILUSOK = {
    "utinaplo": dict(borito=u_borito, kartya=u_kartya, terkep=u_terkep, napok=u_napok, reszlet=u_reszlet, duo=u_duo, tippek=u_tippek, ar=u_ar, cta=u_cta),
    "magazin": dict(borito=m_borito, kartya=m_kartya, terkep=m_terkep, napok=m_napok, reszlet=m_reszlet, duo=m_duo, tippek=m_tippek, ar=m_ar, cta=m_cta),
    "beszallo": dict(borito=b_borito, kartya=b_kartya, terkep=b_terkep, napok=b_napok, reszlet=b_reszlet, duo=b_duo, tippek=b_tippek, ar=b_ar, cta=b_cta),
}
