# Karusszel-posztok – Make-forgatókönyv

Két forgatókönyv kell, egyforma felépítéssel: **1-es (12:00)** és **2-es (20:00)** – minden nap, hétvégén is.
A második az első másolata, csak a sorszám és az időpont más.

## Honnan olvas?
`https://raw.githubusercontent.com/wayziotravel/wayzio-posztok/karusszel-kepek/{{formatDate(now; "YYYY-MM-DD"; "Europe/Budapest")}}/1/poszt.json`
(a 2-esben `/2/poszt.json`). Ha aznapra nincs poszt, 404 jön → a forgatókönyv megáll, nem posztol.

A `karusszel-kepek` ágat a GitHub minden hajnalban 04:30-kor újragyártja (mai + holnapi posztok), lásd `.github/workflows/karusszel.yml`.

## Modulok
1. **Időzítő**: naponta egyszer, 12:00 (ill. 20:00), Europe/Budapest.
2. **HTTP – Make a request**: GET a fenti URL, *Parse response: Yes*. Szűrő utána: státusz = 200.
3. **Iterator** a `kepek` tömbön → **Array aggregator** (képlinkek tömbje). Így mindegy, hány dia van (14–16).
4. **Instagram for Business – karusszel-poszt**: a képek az aggregátorból, leírás: `ig_szoveg`.
   ⚠️ Ha a Make 10 képnél többet nem enged, az `ig_kepek` mezőt használjuk, és a renderelő 10 diás Instagram-változatot ad.
5. **Facebook Pages – több fotós poszt**: képek az aggregátorból, szöveg: `fb_szoveg`.
6. **Facebook Pages – komment** a poszthoz: `fb_komment1`, majd még egy: `fb_komment2`.

## poszt.json mezők
`datum, sorszam, slug, ut, ut_link, kulcsszo (ORSZÁG), dia_db, ig_szoveg, fb_szoveg, fb_komment1, fb_komment2, kepek[], ig_kepek[], kep1…kepN, kepforras`
