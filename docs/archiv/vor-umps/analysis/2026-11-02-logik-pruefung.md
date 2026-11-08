# Prüfung: Unfertiges und Logikfehler (02.11.)

Auftrag S7even: prüfen, was im Spiel noch nicht abgeschlossen ist und wo Logikfehler oder Unklarheiten bei Rezepten, Stationen und Mechaniken stecken. Nur gelesen, per Skript über die Tabellen-Ausfuhren und aus den Unterlagen; Blueprints nicht geöffnet, nichts im Spiel getestet. Die Station-zu-Liste-Zuordnung ist aus Namen abgeleitet.

## Blockiert das Spiel
1. Eschenholz (`Ash_Wood_Ash`) hat keine Quelle, kein Baum liefert es. Betroffen: `Ash_Recipe_HandleAsh` und alle 12 Stahl-Werkzeuge. Braucht S7even.
2. `Component_HerbalBase` hat keine Quelle, das Pressfass fehlt. Damit ist Distilled Essence unmöglich, 9 Rezepte der Alchemie hängen daran. Braucht S7even.
3. 65 Fund-Rezepte haben ihren Bauplan nur in Testkisten (dokumentierte Entscheidung, Verteilung offen). Braucht S7even.

Entschieden 02.11.: Punkt 1 Eschen-Baum einbauen, Punkt 2 Pressfass bauen, Punkt 3 später.

## Falsch, ohne S7even behebbar
- Stein-Weidezaun, -tor, -pfosten auf Stufe 1 statt Holz 2 (bei Bauen in Arbeit).
- 26 Gegenstands- und 25 Rezeptnamen ohne englische Übersetzung, auch nicht im Wörterbuch.
- Reste: `Linen_Feet_Gut` und `_Meister` in `ash_recipe_info.csv`, `Spell_Armageddon` in `Debug_SecretItems`.
- Namen weichen ab: Sword und Curved Sword, Planks und Plank, Water Jar und Fresh Water gegen Glass Bottle.
- `BgPfeilZeigen` und `AshArrowFate` greifen auf ungültige Objekte zu, Meldungen im Sekundentakt (STAND Einzelpunkt 22).

## Gebaut, aber Entscheidung liegt schon vor (gehört zu Kapitel 8 Schaden, gesperrt bis Handtest Bauteile)
- Rüstung ohne Stufen-Wirkung: Plattenharnisch schützt wie Lederwams.
- ESRPG-Beutewaffen 45–52 über der Ash-Leiter 31.
- Zwei Wölfe mit zwei Wertesätzen, Baum-Leben, Pfeiltempo und Kopftreffer doppelt definiert.

## Unklar, nur S7even
1. Herbal Base: neue Quelle oder Rezept ohne?
2. Eschenholz: Baum oder Ersatzholz?
3. Fund-Baupläne: wo im Spiel?
4. Wasser: Brunnen nutzbar erst mit Glasflasche, die Schmieden 2 braucht. Entschieden 02.11.: früher nutzbar machen, Weg klärt Farming.
5. Hühnerfutterstelle auf Stufe 1 braucht Eisenschaufel, Glas, Mais. Kochtopf braucht Kupfer, Wasserschlauch Leder. Entschieden 02.11.: Stufe anheben (Bugs); Wasserschlauch geht mit dem Brunnen an Farming.
6. Esse steht auf „Raus“, die Liste ist leer: Laut Commit 586cb18bc schon gestrichen, Schmelzofen ersetzt sie; nur der alte STAND-Eintrag zum Werkbereich ist überholt.
7. Keine Kupfer-Schaufel (Stein, Eisen, Stahl). Entschieden 02.11.: so lassen.
8. Bauregel Flagge: laut Plan Pflicht, vermutlich nicht umgesetzt (Kapitel 17). Entschieden 02.11.: bis dahin überall bauen.
9. Speichern: Entschieden 02.11.: vorerst jederzeit, Sperre mit Kapitel 17. Nie abgenommen, Koop-Laden auch nicht.
10. Welche Karte lädt „Neues Spiel“? Entschieden 02.11.: Testkarte V2, auch für Server und Paket, bis das Tal neu gebaut ist. Umstellen bei Bugs.
11. Tiere und NPCs fern der Spieler: verschwinden laut Regel, nur Banditen sind belegt. Vermutung: Rest nicht umgesetzt. Entschieden 02.11.: ganz verschwinden, zahme Tiere im Stall bleiben. Prüfen und Lücken schließen bei Tier-Chat, in der Reihe.
   Banditenlager 150/250 m und feste Testkarten-Gegner: S7even 02.11.: passt so.
12. Bogen gezogen, Tempo 515: S7even hatte keine Präferenz, Punkt bleibt so.

## Stand je System (gekürzt)
Offen nur wegen Handtest: Bauen, Kampf Faust und Schwert, Stationen, Tiere und Zucht, Farming Teil 1, Kleidung, Charakter Mann, Bäume, Testkarte, Symbole, Wasser. Halb fertig: Bogen-Griff und Leinenhemd (in der Reihe), Stein und Erz (Plan steht, Kapitel 3). Nicht begonnen: Flagge und Koop-Laden, Ausdauer, Schaden, Klettern, Gegner-KI, Werkzeuge Teil 2, Farming Teil 2 und 3, Pakete 9 bis 12, 14, 15.

## Gegen den Bericht geprüft und überholt
Wasserausstieg (Commits 0a26697a5), Stall-Tor (0ae18ba86) und Hof 3 sind am 02.11. behoben; Fertigstellung der Stationen ist belegt, anders als im Teilbericht vermutet.
