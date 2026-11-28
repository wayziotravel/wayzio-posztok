# Hírfigyelő

- `hirposzt.py` – a hírposzt képeit készíti egy `spec.json`-ból (4 Facebook-kép 1080×1080 + 4 Instagram-kép 1080×1350). Minta: `minta-spec.json` (Amalfi-teszt).
- `latott.json` – a már kirakott/jelzett hírek, hogy egy téma ne menjen ki kétszer.
- A kész hírposzt helye: `posztok/ÉÉÉÉ-HH-NN/hir-1/` (reggeli futás) vagy `hir-2/` (délutáni futás), ugyanazzal a `poszt.json` szerkezettel, mint az ajánlatposztok. A Make ezeket külön scenarióval rakja ki.
- Naponta legfeljebb 1 hírposzt.
