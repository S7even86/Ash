# Nacharbeit Zauberbuch (Fassung 2) – Festlegungen S7even 08.10. (Vormittag), abgenommen „passt“

Vorschau (verbindlich): `docs/archiv/vor-umps/tests/seiten/ash-zauberbuch-vorschau.html` (Artifact MstpH4UW4FDW9L3xhzraYQ; #bekannt, #unbekannt),
Bild `docs/tests/bilder/interface/vorgabe/zauberbuch-v2-vorschau.png`. Eigener Ring-Reiter (kein Inventar-Unterreiter mehr); Daten aus
`ST_AshSpellInfo` (Task 5, Schlüssel `<SpellID>.<Feld>`, `_ids`) + ESRPG-Fähigkeit (`Spell_Healing`); Rest mit **Paket 10**.

- **Kopfzeile:** nur der Ring (Zauberbuch aktiv).
- **Links (28 em):** Filterzeile (Alle, Heilung, Schutz, Angriff, Sicht, Unbekannt) + Suchfeld; Liste nach Art gruppiert: runder
  Symbolkreis (Mana-Farbe blass blau-grün #8fd0c8), Name, Untertitel („Stufe n · gelernt am Siegel“ / „Rune noch nicht gefunden“),
  rechts Mana-Kosten mit Tropfen; unbekannte gedimmt, Kreis gestrichelt. Heute: Heilung + 5 unbekannte.
- **Mitte (dunkler Kasten):** Kennzeile mit großem leuchtendem Kreis (Siegel-Optik), Name (Oswald 1,5 em), „<Art> · Stufe n · gelernt am
  Siegel, Tag n“; Beschreibung; Werte 2-spaltig mit Symbol: Mana, Wirkdauer, Heilung/Wirkung, Welt-Mana; „Nächste Stufe“ Text;
  Knöpfe **Auf Platz 6 legen (Enter)** (nur wenn ESRPG eine Zuweisung bietet, sonst Knopf gedimmt mit Tooltip) und **Wirken (Z)**.
  Unbekannt: gedimmter Kreis, Fragezeichen-Werte, „So lernst du ihn“, Knopf **Auf der Karte (M)** (Hinweisort, falls bekannt).
- **Rechts (24 em, dunkler Kasten) „Dein Siegel“:** großes Siegel (Pinsel `Medallion` = Konzept-Siegel A) mit Leuchten, Zeile „Ursiegel ·
  unversehrt“ (Siegelzustand aus Paket 10, Soft), Mana-Leiste „n / max“ (Spieler-Mana: ESRPG-Mana-Wert, sonst Platzhalter), Zeilen
  Welt-Mana im Tal (Paket 10, Soft), Zauber bekannt n von 6, Runen gefunden n, Zauber auf Platz 6; Erklärsatz.
- **Fußzeile:** Enter Auf Platz 6 · Z Wirken · Q/E Reiter · Esc Zurück.
- Prüfung: Schritte in `check_windows2.py` anpassen; Bilder `zauberbuch`, `zauberbuch-unbekannt`.
