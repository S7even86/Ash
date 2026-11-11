# Bericht: Truhen, Kleiderpuppe und Reste (Kapitel 16, 31.10.)

## Gebaut
- Drei Truhen: klein aus Stöcken und Stroh (10 Plätze, eigenes Blender-Modell), mittel aus Holz (20, Warzone Nr. 138 ohne Metall), groß aus Hartholz und Eisen (40, Warzone Nr. 139). Bauskript `Tools/archiv-altes-ash/setup_truhen.py`, Commit `35fb6c9f9`.
- Kleiderpuppe Variante B: `BP_AshMannequin` mit MetaHuman-Körper in Holz und `AC_AshPuppe`, zeigt dieselben Kleidungsmodelle wie der Spieler. `Tools/archiv-altes-ash/setup_kleiderpuppe.py`.
- Mörser: `AC_AshRuehren` lässt den Stößel kreisen, solange gearbeitet wird.
- Kochtopf: zweiter Topf auf demselben Feuer nicht baubar.
- Symbole: Honig und drei Gerichte mit sichtbarem Inhalt (`Tools/archiv-altes-ash/build_essen_symbole.py`), dazu die Puppe.
- Berufsangaben nachgezogen (`setup_crafting.py`, 431 Rezepte), damit die mittlere Truhe mit Holz 2 freigeschaltet wird.
- Testkarte: Truhen im Hof Bauen, Puppen im Hof Kleidung.

## Entscheidungen
- S7even: drei Truhenstufen, Nr. 138 ohne Metall, Nr. 139, kleine Truhe aus Blender; Kleiderpuppe Variante B; Medieval-Ordner bleibt liegen.
- Von Claude gesetzt und noch nicht bestätigt: Plätze 10/20/40 und die Zutaten der Truhen. Das Metallschloss fällt als Zutat der großen Truhe weg.

## Geprüft
Koop im Play: `check_truhen`, `check_puppe`, `check_stoessel`. Nur Wirt: `check_topf_doppelt`, `check_truhen_bauen` (Rezeptkette ohne Play, Zerstören gibt die Zutaten zurück). Tabellen: `check_recipe_info`, `check_crafting_lists`. Unterseite der mittleren Truhe von unten angesehen, keine Löcher zu erkennen (Bild `archiv/vor-umps/tests/seiten/truhe-mittel-unten.png`, Unterseite liegt im Schatten). Nicht automatisch geprüft: Herstellen im Spiel und das Setzen mit der Bau-Vorschau; das steht im Handtest.

## Gelernt
- DSL-Argumente benannt schreiben: `(Components|SetIsReplicated true)` tut nichts, richtig ist `:ShouldReplicate true`.
- Nach einem Cast-Zweig läuft eine DSL-Funktion nicht weiter: den Zweig in eine eigene Funktion legen.
- `AC_AshCraftLook` schaltet Bauteile mit Tag `AshAktiv` alle 0,5 s aus, solange nichts hergestellt wird.
- Prüfungen: Die Zielsuche schießt von der Kamera, der erste Tastendruck im Gast-Fenster geht verloren, die Akteurs-Hülle enthält das Editor-Symbol.
- `build_recipe_info.py` setzt Handeinträge in `ash_recipe_info.csv` zurück. Die Zuchtrezepte stehen jetzt fest im Generator.

## Fehler
- Mein Generatorlauf setzte die Zuchtrezepte kurz auf Beruf und leerte die Liste der Steinmetzbank; sofort behoben.
- Ich habe die Sperrdatei des Tierchats einmal überschrieben und wiederhergestellt.
- Bluescreen 16:42 (0x154) kurz nach meinen Play-Läufen, Ursache unklar. Danach alle Prüfungen wiederholt: grün, nichts verloren.

## Offen
- Handtest: https://claude.ai/artifact/6MoufAj3j3Wx1PWHhvmcx9
- Entscheidungen zu Kessel, Mühlstein, Pressfass, Bienenwachs: https://claude.ai/artifact/XBV5piNwV1KD9BCFi3VZUK
- Löschen von `SM_AshWaterStorage_Fass`, sobald S7even Ja sagt.
