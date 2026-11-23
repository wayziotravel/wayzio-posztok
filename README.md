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
