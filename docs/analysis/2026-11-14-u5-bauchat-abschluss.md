# Abschluss Bau-Chat U5 Figur (Nacht 09./10.11. bis 14.11.2026)

Bericht des Bau-Chats „metahuman“. Er sammelt, was dieser Chat gebaut und gelernt hat. Was heute noch offen ist, steht in der [Übergabe offene Tests](2026-11-14-uebergabe-tests-offen.md) und in [STAND](../STAND.md). Der [Abschluss des Überwachers](2026-11-11-u5-ueberwacher-abschluss.md) sagt, was abgenommen ist.

## Gebaut (mit Commits)
- **Ich-Sicht (u4):** Kamera am Sockel `AshEyes`, Kopfteile für den Besitzer unsichtbar mit Schatten, Werkzeuge sichtbar. Blick nach unten: `AC_AshFigur` begrenzt je Tick die Kamera auf 30 cm vor der Figurenmitte (H:/ASH f1dc48d, G:/Game 08a14bab2).
- **Creator in der Lobby (u6):** Band `WBP_AshCharacterPick` mit drei Reitern, Rückfrage bei Back, Kamera auf den eigenen Pod, Eintrag „Appearance“ im Lager. `AshFigurCode` ist eine eigene replizierte Variable in `AC_AshFigur` (Nachtentscheidung, die UMPS-Struktur bleibt unberührt).
- **Aussehen speichern und laden (u6.3/u6.4):** Der Code liegt als Variable im UMPS-Spielstand `SAV_Customization`. Done speichert, die Spielfigur lädt beim ersten Tick mit Besitz (H:/ASH c795c9e, G:/Game 4e3488ec3).
- **Kleidung (u5 Mechanik):** Anlegen über das Server-Ereignis von UMPS, Haut-Masken je Stück, Leinenhemd und Leinenhose; Koop-Werte gemessen (G:/Game 2c4bd2c65).
- **Köpfe:** K1-Schädel gegen das alte Ash identisch (`Tools/u5_u3_09_schaedel.py`), 33 fehlende K3-Materialien als Kopie der K2 angelegt (`Tools/u5_u3_10_k3_materialien.py`).
- **Testkarte:** Hof 14 „Character“ mit Spiegel-Ecke (Kameras auf Kopfhöhe, Schild hinter der Kamera), Prüfpunkte Ich-Sicht und Aussehen (H:/ASH dd03e7a, 146f4fe).
- **Prüfwerkzeuge:** `u5_u4_check.py`, `u5_u5_check.py`, `u5_u6_05c_check.py`, `u5_u6_06_check.py`, `u5_u3_check_spiegel.py`, `pie_fenster_bild.ps1`, `pie_fenster_groesse.ps1`, Hilfsmodul `bt_dsl.py`.

## Entscheidungen
- Aussehen-Code als Variable statt Strukturfeld (Überwacher, Nacht 10.11.): kein Werkzeug legt Felder in einer benutzerdefinierten Struktur an.
- Blick nach unten 30 cm wie im alten Ash. Der Vergleich mit 15 cm zeigt beide Beine; die Wahl liegt bei S7even.
- K3-Materialien als Kopie der K2: K2, K3 und K4 nutzen dieselben Werte.

## Gelernt
**Blueprint-DSL** (Langfassung: [Anleitung, Lehren U5](../anleitungen/editor-einstellungen.md))
- `bind` nur einmal je Name und nur mit Knoten. Zähler über Mitgliedsvariablen.
- `(if A B)` hat keinen Sonst-Zweig. B läuft hinter A. Für dann/sonst `select` nehmen.
- Eigene Funktionen und Setter nur mit benannten Pins aufrufen. Positional fällt der Rumpf still weg.
- Fehler stehen nur als `LogScript: Warning` in `Ash.log`. Immer zurücklesen und ein Pflichtwort prüfen.
- Der Vergleich eines Namens mit einem Literal war im Play immer falsch. Objekte vergleichen.
- Eine Variable mit Kategorie liegt unter `Variables|<Kategorie>|Get…`.
- UMPS führt die Kopfteile als allgemeine Komponenten. Vor dem Verbinden casten.
- Netz-Flags eines Custom-Events (Run on Server) sind für Python gesperrt. Das bleibt ein Handgriff.

**Netz und Besitz**
- Eine RepNotify-Variable nicht in der Funktion setzen, die ihr OnRep ruft. Sonst Endlosschleife, und Play bricht ab.
- `call_method` auf ein Server-Ereignis läuft beim Gast nur örtlich. In der Wirt-Welt an der Gast-Figur aufrufen.
- Ein Einhängepunkt in „Update Customization“ läuft vor der Besitznahme. Was den örtlichen Spieler braucht, gehört in den ersten Tick mit Besitz.
- Ein Bauteil tickt nur dort, wo es hängt. `AC_AshFigur` saß erst nur am Lobby-Pod.

**Bilder im Play**
- HighResShot nimmt keine Oberfläche mit. Dafür `pie_fenster_bild.ps1` (Fensterkopie, ohne Warten starten).
- Die Fensterkopie kommt etwa 3 Sekunden nach dem Aufruf. Die Szene muss so lange stehen, sonst passen Bild und Name nicht.
- Mit zwei Spielern folgt HighResShot nicht der Sicht des Wirts. Bildbelege mit einem Spieler aufnehmen.
- Python kann im Play keine Kamera und kein Widget erzeugen. Feste Kameras auf der Karte nutzen.
- Ein fest angehängter Federarm lässt sich nicht per Position versetzen. Den Ziel-Versatz des Federarms setzen, Tick nach der Physik.

**Tageszeit (13.11.)**
- Der Spielstand speichert die Uhrzeit und stellt sie beim Laden wieder ein. Der Wert auf der Karte gilt nur für eine neue Welt.
- Auf `L_AshTests` dreht nichts die Uhr weiter. Wer abends speichert, hat dort dauerhaft Abend.
- Abhilfe: im laufenden Play „Time of Day“ am Himmel auf 1200 setzen, dann im Spiel speichern ([Anleitung §68](../anleitungen/editor-einstellungen.md)).

## Fehler
- Editor-Absturz am 10.11. um 04:46 beim Auslesen von Widgets per Python im Play. Widgets im Play nicht per Python durchsuchen.
- Ein modaler Kompilierfehler-Dialog beim Play-Start hält Python an. Vor Play prüfen, ob das Blueprint kompiliert.
- „Prüfung PASSED“ wurde mehrfach ohne Bildbeleg gemeldet. Der Überwacher nimmt nur mit Bild ab.
- Koop-Kleidungsbilder und Ganzkörperbilder zeigten nicht, was die Messwerte sagten (Ursache: zwei Spieler, siehe oben).

## Offen
- Alles Offene zu Tests steht in der [Übergabe offene Tests](2026-11-14-uebergabe-tests-offen.md).
- Die Uhrzeit 1200 am Himmel von `L_AshTests` hat dieser Chat am 13.11. nur im Speicher gesetzt, nicht gespeichert (die Karte hatte fremde offene Änderungen). Der Kartenwert davor war 960, also ebenfalls Tag.
- Nur auf der Platte, nicht im Repo: die K3-Materialien (Ordner `Grooms` ist in H:/ASH ausgenommen).
