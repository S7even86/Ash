# Schaden an einer Stelle, Fassung für UMPS (Entwurf)

Stand: 11.11.2026. Status: Entwurf, nichts gebaut, von S7even noch nicht gelesen. Ersetzt für H:\ASH den Entwurf vom 02.11. ([alt, für das alte Gerüst](2026-11-02-schaden-eine-stelle-design.md)). Grundlage: Lese-Bericht eines Helfers vom 11.11. (nur Dateien, kein Editor) und der [Balance-Check Kampf](../../analysis/2026-11-11-balance-check-kampf.md).

## Ziel
Jeder Schadens-, Rüstungs- und Haltbarkeitswert von Ash steht genau einmal in einer Tabelle, die S7even lesen und ändern kann. Ein Skript schreibt sie ins Spiel, ein Prüfskript meldet Abweichungen. Erst danach lohnt Balance.

## Vorgaben von S7even (gelten weiter)
- Kampfaxt mehr Schaden als das Schwert, Holzschaden wie das Eisenbeil, kein Erzschaden (10.10.).
- Banditen 90 / 70 / 180 Leben, Treffer etwa 18 / 25 (Handtest 04.10.).
- Pfeilbruch 10 % an der Wand, 25 % an der Figur (10.10.).
- Bäume fallen nach 5 / 10 / 15 Hieben mit dem Steinbeil (16.10.).
- Stufen gut und meisterhaft: Wirkung × 1,2 / × 1,4, Haltbarkeit × 1,5 / × 2 (05.10.); eigenes Kapitel nach dem Gleichstand.
- Zielbereiche für die Balance erst im Feintuning (11.11.).
- UMPS liefert die Technik, keine zwei Gerüste nebeneinander (Entscheidung 0011).

## Was heute in H:\ASH gilt (belegt aus Dateien, nicht im Editor geprüft)
| Wert | Wo er steht | Befund |
|---|---|---|
| Nahkampf-Schaden | in der Halte-Klasse der Waffe (`BP_HoldableMeleeWeapon_Sword` und andere), nicht in `DT_ItemData` | 28 Ash-Nahkampfwaffen teilen sich wenige Halte-Klassen. Vermutung: Alle Schwerter machen denselben Schaden. Zahlen nicht gelesen. |
| Bogen-Schaden | `BP_Projectile_Arrow`, Halte-Klasse `BP_Holdable_RangeWeapon_Bow` | Zahlen nicht gelesen. |
| Rüstung | `DT_ItemData`, Spalte `Armor Properties`, Feld `Armor Protection Percent` | Alle 58 Ash-Rüstungsteile stehen auf 0 (so gesetzt in `Tools/ash_tables/u3_umrechnen.py`, Zeilen 118–127). Ash-Kleidung schützt heute also nicht. |
| Haltbarkeit | je Gegenstand im Inventar ein Wert von 0 bis 1, kein Höchstwert in der Tabelle | Wie viel ein Hieb abzieht, steht in den Halte-Klassen. Nicht gelesen. |
| Werkzeug gegen Holz und Stein | `BP_Environmental_Tree`, `BP_Environmental_Rock`: Leben und Faktor je Schadensart | Zahlen nicht gelesen. Alle Bäume geben `Wood`. |
| Gegner und Tiere | `BP_AIBase` und Kinder, Leben über das Fähigkeiten-System | Zahlen nicht gelesen. |
| Bauteile | `DT_ItemData`, Spalte `Building Data`, Feld `Health` | 437 von 438 Ash-Zeilen haben 500 (aus der Vorlage kopiert). |
| Feuer | unbekannt | nicht gefunden. |

Nebenbefunde:
- Die Ash-Beile (`Ash_Hatchet_*`) haben in `DT_ItemData` die Art „Range Weapon“. Das ist vermutlich falsch und wirkt sich auf alles aus, was nach Art unterscheidet (zum Beispiel die Reise-Regel im Speicher-Umbau).
- Der Balance-Check vom 11.11. rechnet mit der alten Tabelle `DT_Items.csv`. Seine Zahlen beschreiben nicht das Spiel in H:\ASH.
- `CLAUDE.md` nennt als Testkarte `L_AshTests_V2`. In H:\ASH heißt sie `L_AshTests`.

## Lösung (Vorschlag)

### 1. Eine Quelle: `Tools/ash_tables/ash_schaden.csv`
Spalten `bereich,ziel,wert,zahl,bemerkung` wie im alten Entwurf. Bereiche: waffe, bogen, pfeil, werkzeug, kleidung, gegner, tier, rohstoff, bau, feuer, stufe. `ziel` ist die UMPS-Zeile (`Ash_Sword_Steel`) oder die Klasse (`BP_AIBase`-Kind).

### 2. Werte je Gegenstand statt je Halte-Klasse
UMPS kennt Schaden nur je Halte-Klasse. Ash braucht ihn je Gegenstand (Holz-, Eisen-, Stahlschwert). Zwei Wege:
- **A (Empfehlung): eine eigene Daten-Stelle `BP_AshSchadenDaten`** mit Maps Gegenstands-ID → Zahl (`Schaden`, `HolzSchaden`, `SteinSchaden`, `HaltbarkeitJeHieb`). Das Skript füllt die Maps aus der CSV. In den Halte-Klassen wird an der einen Stelle, an der der Schaden angewendet wird, ein Knoten eingehängt, der den Wert für den gehaltenen Gegenstand holt; fehlt ein Eintrag, gilt der UMPS-Wert. Maps aus Grundtypen lassen sich mit den vorhandenen Werkzeugen anlegen, neue Tabellen-Strukturen nicht.
- **B: je Waffe eine eigene Halte-Klasse** als Kind. Kein Eingriff in fremde Graphen, aber 46 Klassen zu pflegen, und die Werte stünden wieder verstreut.

### 3. Was das Schreib-Skript `apply_schaden.py` schreibt
- waffe, bogen, werkzeug → Maps in `BP_AshSchadenDaten`.
- kleidung → `Armor Protection Percent` (und später `Temperature to Add`) in `DT_ItemData`, über den Weg von `u3_umrechnen.py` und `u3_einspielen.py`.
- bau → `Health` in `Building Data` von `DT_ItemData`.
- gegner, tier, rohstoff, feuer → Standardwerte der jeweiligen Blueprints, je Klasse einmal, mit Rücklesen.

### 4. Prüfskript `check_schaden.py`
Liest jeden Wert aus dem Spiel zurück und vergleicht mit der CSV. Dazu im Play eine Messreihe an einer Puppe: Hiebe bis zum Tod je Waffe, gegen die erwartete Zahl aus der Tabelle.

## Was nicht dazugehört
- Balance selbst (Zielbereiche, Staffel der Waffen): Feintuning, nach diesem Kapitel.
- Stufen gut und meisterhaft: eigenes Kapitel.
- Kombo, Block, Taumeln, Hinrichtung: Kampf-Kapitel.

## Offene Fragen
1. Weg A oder B für Werte je Gegenstand? Vorschlag A.
2. Haltbarkeit: UMPS zählt von 1 auf 0 herunter. Ash hatte Höchstwerte (Stahlschwert 150). Vorschlag: Die Tabelle führt „Hiebe bis kaputt“, das Skript rechnet daraus den Abzug je Hieb.
3. Rüstung: UMPS rechnet in Prozent Schutz je Teil. Ash hatte Rüstungspunkte (Summe 52). Vorschlag: Die Tabelle führt Prozent, die alten Punkte werden einmal umgerechnet und S7even zur Durchsicht gezeigt.
4. Sollen die Ash-Beile die Art „Melee Weapon“ bekommen?
5. Soll `CLAUDE.md` auf die Testkarte `L_AshTests` umgestellt werden?

## Nächster Schritt
Bestandsaufnahme im Editor, nur lesend: die fehlenden Zahlen aus den Halte-Klassen, `BP_Projectile_Arrow`, `BP_Environmental_Tree`, `BP_Environmental_Rock`, `BP_AIBase` und Kindern sowie dem Lagerfeuer lesen und als Nachschlagewerk `docs/reference/schaden-werte-umps.md` ablegen. Dazu die Stelle finden, an der Nahkampf-Schaden angewendet wird (für Weg A). Erst mit diesen Zahlen wird der Bau-Plan geschrieben. Der Schritt braucht den Editor und wartet, bis die laufenden Bau-Chats ihn freigeben.
