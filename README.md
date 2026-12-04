# Wayzio posztok

A Wayzio Facebook- és Instagram-ajánlatposztjainak anyaga. A **Make** innen tölti le és rakja ki őket.

## Felépítés
```
posztok/ÉÉÉÉ-HH-NN/<sorszám>/
  poszt.json     – szövegek, kommentek, képlinkek
  fb-1…4.jpg     – négyzetes képek (Facebook, 1080×1080)
  ig-1…4.jpg     – álló képek (Instagram-karusszel, 1080×1350; az 1. címmel)
```
Sorszám: `1` = délelőtti, `2` = esti poszt. Ha egy napra nincs mappa, a Make aznap nem posztol.

## Szabályok
- Ár, napszám, ellátás csak a wayziotravel.hu adott út-oldaláról (soha nem becsült).
- Képek: Pexels (ingyenes, forrás a `poszt.json`-ban) vagy saját Wayzio-felvétel.
- Insta-felhívás: „Írd be kommentbe: UTAZÁS” (egy ManyChat-szabály kezeli).
- Csak hétköznap (H–P) van poszt, napi kettő: 1 = 10:00, 2 = 18:00.
- Semmi titkos adat (jelszó, kulcs, token) nem kerülhet ide – a tároló nyilvános.

## Útvonal-karusszelek (`karusszel/`)
Minden weboldalas útból egy 14–16 diás Instagram/Facebook-karusszel, naponta kettő (hétvégén is).
- `karusszel/spec/<út>.json` – egy út tartalma (diák szövege, Pexels-képazonosítók, térkép, kommentek)
- `karusszel/sorrend.json` – melyik nap melyik út megy
- `karusszel/gen/` – renderelő (`render.py`), napi futtató (`napi.py`), térképek, betűk
- A kész képek a `karusszel-kepek` ágra kerülnek (GitHub Actions, minden hajnalban). A Make innen olvas – lásd `karusszel/MAKE.md`.
- Instagram-posztolás Make nélkül: `karusszel/gen/posztol.py` + `.github/workflows/karusszel-poszt.yml` (12:00 és 20:00).
  Mind a 14–16 dia kimegy. Kell hozzá két GitHub Secret: `IG_TOKEN` (nem lejáró Meta oldal-kulcs) és `IG_ID`.
  Az ütemezett posztolás csak akkor fut, ha a `KARUSSZEL_ELES` repo-változó értéke `igen`.
  Kézi próba: Actions → Karusszel-posztolás → Run workflow, mod = proba (nem posztol ki).
