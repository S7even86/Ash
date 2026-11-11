# Nacharbeit Handel (Fassung 2) – Festlegungen S7even 08.10. (Nachmittag), abgenommen „passt“

**Fassung 3 für U4b auf UMPS (S7even 05.11.2026):** Handeln mit Korb statt Einzelkauf in der Mitte: Rucksack, Angebot, Korb rechts mit Summe und „Handel abschließen“. Einzelheiten in den U4b-Schritten, Schritt 10.

Vorschau (verbindlich): `docs/archiv/vor-umps/tests/seiten/ash-handel-vorschau.html` (Artifact LfRwwT3PvMksdA1g7sauxM; #kaufen, #verkaufen), Bild
`docs/tests/bilder/interface/vorgabe/handel-v2-vorschau.png`. Ersetzt den Task-5-Entwurf `WBP_AshTradeFrame`; ESRPG `BP_TradeComponent`/
`UI_Trade` umgehängt (Weg A). Händler-NPCs kommen mit Paket 12 (Test: ESRPG-Demo-Händler spawnen).

- **Kopfzeile:** kein Ring; Händlername (Oswald 1,45 em), darunter „<Ort> · kauft und verkauft“.
- **Links (1fr) „Dein Rucksack“:** ESRPG-Inventar umgehängt, 7 Spalten; in jedem belegten Fach unten links klein der **Verkaufspreis**
  (Münzsymbol + Zahl, gold); Hinweis „Preis = was er dir zahlt“; darunter Gewichtsleiste + eigene Münzen.
- **Rechts (1fr) „Angebot“:** Händler-Fächer, 7 Spalten, Kaufpreis im Fach; Hinweis „Preis = was du zahlst“; unten „Münzen des Händlers n“
  (kauft nur, solange er Münzen hat – ESRPG-Händlergeld, sonst Soft: unbegrenzt und Zeile weg).
- **Mitte (16 em, dunkler Kasten):** gewählter Gegenstand (Klick in einem der beiden Kästen, Goldrahmen): großes Bild, Name, Art ·
  Qualität, Beschreibung, Zeilen Stückpreis und Vorrat (beim Händler/bei dir), Menge [−] n [+] (Standard 1, max. Vorrat/Geld),
  Gesamt, „Deine Münzen danach“ (rot, wenn Geld nicht reicht → Knopf gedimmt), Knopf **Kaufen** bzw. **Verkaufen (Enter)**.
- Kästen vertikal mittig, nur so hoch wie der Inhalt. **Fußzeile:** Enter Kaufen/Verkaufen · Tab Seite wechseln · Esc Zurück.
- Prüfung: Schritte in `check_windows2.py` mit Demo-Händler (Kauf 1×, Verkauf 4×, Geld-zu-wenig-Fall); Bilder `handel`, `handel-verkaufen`.
