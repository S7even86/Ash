# Berufe und Fertigkeiten – Festlegungen S7even 08.10. (Vormittag), „Rest in Paket 9“

Vorschau: `docs/archiv/vor-umps/tests/seiten/ash-berufe-vorschau.html` (Artifact HdZWFiPKr6GvwcbCieHhPV; #liste, #skills), Bild
`docs/tests/bilder/interface/vorgabe/berufe-fertigkeiten-vorschau.png`. Beide Seiten sind Ring-Reiter im Rahmen aus „Inventar Fassung 2“.

## Berufe (gewählt: Liste + Karte)
- Links (30 em) Liste der drei Berufe: Ring mit Stufe (Fortschritt als Kreisanteil), Name, „nächste Stufe n %“, rechts „St. n“;
  gewählter Eintrag mit Goldrahmen; ↑↓ wechseln.
- Rechts Karte des gewählten Berufs: großer Ring + Name + „Stufe n · nächste Stufe n % · x / y Erfahrung“, Fortschrittsleiste,
  „So bekommst du Erfahrung“ (ein Satz je Beruf), darunter zwei Spalten: „Das schaltest du frei“ (Rezepte je Stufe aus `RecipeLevel`
  der Berufs-/Rezepttabellen: erreichte Stufen hell, kommende gedimmt „ab Stufe n“) und „Erreicht“ (Stufen-Meilensteine).
- Daten heute aus `AC_AshProfessions` (Stufe, Erfahrung, Name) und den Rezepttabellen; Texte „So bekommst du Erfahrung“ in `ST_Ash_UI`.
- Fußzeile: ↑↓ Beruf · Q/E Reiter · Esc Zurück.

## Fertigkeiten (passt so, Vorgabe §7 / f1)
- Links (34 em) Liste: Symbol, Name, Fortschrittsleiste, Stufe; Fertigkeiten ohne Quelle gedimmt (Stufe 0).
- Rechts Karte mit Eckmarken: Ring + Name + „Stufe n · nächste Stufe n %“, Leiste, „So steigst du auf“, zwei Spalten „Nächster Vorteil ·
  Stufe n+1“ und „Bisher“.
- Datenquelle `AC_AshSkills` kommt mit **Paket 9** – bis dahin Platzhalterwerte wie in Task 5 (gedimmt, Hinweis „kommt mit Paket 9“);
  der Berufe-Block aus `WBP_AshSkillsWindow` entfällt (eigene Seite).
