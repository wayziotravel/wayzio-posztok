#!/usr/bin/env python3
"""Wayzio hírposzt-képgyártó: spec.json -> fb-1..4.jpg (1080x1080) + ig-1..4.jpg (1080x1350).
Használat: python3 hirposzt.py <spec.json> <kimeneti-mappa>
A spec mezői (minden szöveg magyarul, csak forrásból igazolt tény):
{
 "forras": "AIRportal.hu",                       # a borítón és az infó képen
 "foto1": "kep1.jpg", "foto2": "kep2.jpg", "foto3": "kep3.jpg",   # a kimeneti mappához képest vagy abszolút út
 "foto1_pos": "30% 35%",                          # opcionális, CSS background-position
 "borito": {"kicker": "WIZZ AIR · 2027 NYÁR", "cim": ["BUDAPESTRŐL","KÖZVETLENÜL AZ","AMALFI-PARTRA"],
            "alcim": "Új járat <b>Salernóba</b> 2027. június 6-tól,<br>hetente kétszer: <b>szerdán és vasárnap</b>."},
 "info": {"kicker": "A JÁRAT RÖVIDEN", "sorok": [{"ikon":"✈️","cimke":"ÚTVONAL","ertek":"Budapest → Salerno","kicsi":"Wizz Air"}, ...]},  # 3–5 sor
 "miert": {"kicker": "MIÉRT JÓ HÍR?", "cim": ["AZ AMALFI-PART","KAPUJÁBA REPÜLSZ"], "pontok": ["🍋 ...","⛵ ...","🌅 ..."]},
 "ut": {"cim": ["8 NAP","AMALFI-PART","ÉS CAPRI"], "rovid": "Nápoly · Positano · Ravello · Capri",
        "pontok": ["Retúr repülőjegy feladott poggyásszal", ...], "ar": "500 000 FT-TÓL / FŐ"}   # vagy null: ekkor általános Wayzio-zárókép
}
"""
import json,sys,os,html
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
CSS="""@font-face{font-family:B;src:url(FONTS/BebasNeue.ttf)}@font-face{font-family:M;src:url(FONTS/Montserrat.ttf);font-weight:100 900}
body{margin:0} .c{position:relative;overflow:hidden;background:#14100d;font-family:M,'Noto Color Emoji';color:#efe2cb}
.bg{position:absolute;inset:0;background-size:cover}
.num{position:absolute;top:72px;right:72px;color:#c9935f;font-weight:700;font-size:26px;letter-spacing:4px}
.f{position:absolute;left:72px;right:72px;bottom:40px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;opacity:.85}
.f span:first-child{font-family:B;font-size:34px;letter-spacing:8px;color:#f2eae0;opacity:1}
.k{text-shadow:0 2px 8px rgba(0,0,0,.8);color:#c9935f;font-weight:700;font-size:28px;letter-spacing:6px;margin-bottom:14px}
.t{font-family:B;color:#f2eae0;line-height:.92;letter-spacing:1px}
.row{display:flex;gap:26px;align-items:flex-start;padding:30px 0;border-top:1px solid rgba(201,147,95,.35)}
.row:first-child{border-top:none}
.ic{font-size:40px;width:56px;text-align:center;line-height:1.1}
.rt{font-size:22px;letter-spacing:3px;color:#c9935f;font-weight:700;margin-bottom:4px}
.rv{font-size:36px;font-weight:600;color:#f6efe4;line-height:1.25}
.rs{font-size:28px;font-weight:500;color:#efe2cb}
.box{position:absolute;left:72px;right:72px}
.li{font-size:34px;line-height:1.35;margin:12px 0;font-weight:500}
.li b{color:#fff}
.price{font-family:B;font-size:72px;color:#c9935f;letter-spacing:1px}
.cta{display:inline-block;margin-top:26px;background:#b07a4e;color:#fff;font-weight:800;font-size:32px;padding:18px 30px;border-radius:16px}
"""
def sp(s): return ' &nbsp;'.join(' '.join(w) for w in s.split(' ')).replace('·','&nbsp;·&nbsp;')
def shade(a,b,c): return f"<div class=bg style=\"background:linear-gradient(180deg,rgba(20,16,13,{a}) 0%,rgba(20,16,13,{b}) 35%,rgba(20,16,13,{c}) 60%,#14100d 100%)\"></div>"
def main(spec_path,out):
    S=json.load(open(spec_path,encoding='utf-8')); os.makedirs(out,exist_ok=True)
    def img(k):
        p=S[k]; p=p if os.path.isabs(p) else os.path.abspath(os.path.join(out,p)); return 'file://'+p
    src=html.escape(S.get('forras',''))
    def foot(s=True): return f"<div class=f><span>WAYZIO</span><span>{'Forrás: '+src if s and src else 'wayziotravel.hu'}</span></div>"
    def cover(H):
        big=H>1100; B=S['borito']; n=len(B['cim']); fs=(132 if big else 118) if n<=3 else (110 if big else 96)
        return f"""<div class=bg style="background-image:url('{img('foto1')}');background-position:{S.get('foto1_pos','50% 40%')}"></div>{shade('.55','0','.9')}
<div class=box style="bottom:{120 if big else 104}px"><div class=k>{sp(B['kicker'])}</div>
<div class=t style="font-size:{fs}px">{'<br>'.join(B['cim'])}</div>
<div class=li style="margin-top:22px">{B['alcim']}</div></div>{foot()}"""
    def info(H,n):
        big=H>1100; I=S['info']; rows=''.join(f"<div class=row><div class=ic>{r['ikon']}</div><div><div class=rt>{r['cimke']}</div><div class=rv>{r['ertek']}{'<br><span class=rs>'+r['kicsi']+'</span>' if r.get('kicsi') else ''}</div></div></div>" for r in I['sorok'][:(5 if big else 4)])
        return f"""<div class=bg style="background-image:url('{img('foto2')}');background-position:60% 40%;height:{420 if big else 300}px"></div>
<div class=bg style="height:{430 if big else 310}px;background:linear-gradient(180deg,rgba(20,16,13,.35),#14100d)"></div>
<div class=num>{n} / 4</div><div class=box style="top:{330 if big else 170}px"><div class=k>{sp(I['kicker'])}</div>{rows}</div>{foot()}"""
    def why(H,n):
        M=S['miert']
        return f"""<div class=bg style="background-image:url('{img('foto3')}');background-position:50% 50%"></div>{shade('.5','.05','.92')}
<div class=num>{n} / 4</div><div class=box style="bottom:104px"><div class=k>{sp(M['kicker'])}</div>
<div class=t style="font-size:96px">{'<br>'.join(M['cim'])}</div>
<div style="margin-top:18px">{''.join('<div class=li>'+p+'</div>' for p in M['pontok'][:3])}</div></div>{foot(False)}"""
    def offer(H,n,ig):
        big=H>1100; U=S.get('ut'); cta='💬 Írd be kommentbe: UTAZÁS' if ig else '👉 Részletek kommentben'
        bg=f"""<div class=bg style="background-image:url('{img('foto1')}');background-position:70% 60%;filter:blur(2px);transform:scale(1.05)"></div><div class=bg style="background:rgba(20,16,13,.84)"></div><div class=num>{n} / 4</div>"""
        if U:
            body=f"""<div class=k>{sp('WAYZIO ÚT')}</div><div class=t style="font-size:{120 if big else 104}px">{'<br>'.join(U['cim'])}</div>
<div class=li style="margin-top:22px;font-size:30px">{U['rovid']}</div>
<div class=li style="font-size:31px">{'<br>'.join('✓ '+p for p in U['pontok'][:4])}</div>
<div class=price style="margin-top:14px">{U['ar']}</div><div class=cta>{cta}</div>"""
        else:
            body=f"""<div class=k>{sp('WAYZIO')}</div><div class=t style="font-size:{120 if big else 104}px">IDE UTAZNÁL?<br>MI MEGSZERVEZZÜK.</div>
<div class=li style="margin-top:26px">Repülő, szállás, napi útiterv – <b>egyedi utazásszervezés</b>, nem sablonos csomagok.</div><div class=cta>{cta}</div>"""
        return bg+f"<div class=box style=\"top:{200 if big else 130}px\">{body}</div>"+foot(False)
    jobs=[('fb-1',1080,cover(1080)),('fb-2',1080,info(1080,2)),('fb-3',1080,why(1080,3)),('fb-4',1080,offer(1080,4,False)),
          ('ig-1',1350,cover(1350)),('ig-2',1350,info(1350,2)),('ig-3',1350,why(1350,3)),('ig-4',1350,offer(1350,4,True))]
    css=CSS.replace('FONTS','file://'+os.path.join(HERE,'fonts'))
    with sync_playwright() as p:
        b=p.chromium.launch(); t=os.path.join(out,'_t.html')
        for name,H,body in jobs:
            open(t,'w',encoding='utf-8').write(f"<!doctype html><meta charset=utf-8><style>{css}</style><div class=c id=x style='width:1080px;height:{H}px'>{body}</div>")
            pg=b.new_page(viewport={'width':1080,'height':H}); pg.goto('file://'+os.path.abspath(t)); pg.wait_for_timeout(700)
            pg.locator('#x').screenshot(path=os.path.join(out,name+'.jpg'),type='jpeg',quality=90); pg.close()
        b.close(); os.remove(t)
    print('kész:',out)
if __name__=='__main__': main(sys.argv[1],sys.argv[2])
