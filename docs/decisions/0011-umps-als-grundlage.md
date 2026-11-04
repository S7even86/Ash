# Entscheidung 0011: UMPS soll die Grundlage von Ash werden (vorläufig)

Datum: 2026-11-04 · Status: **beabsichtigt (S7even), endgültig erst nach dem Probe-Kapitel** · Bezug: 0009 (ESRPG-Abbau), 0010 (Arbeitsweise)

## Frage
Bleibt Ash auf dem eigenen Gerüst (Rest-ESRPG plus Eigenbau), oder wird das gekaufte Paket „Ultimate Multiplayer Survival Engine“ (UMPS, UE 5.8, Ordner `Dreamrise_UMSE`) die neue Grundlage?

## Was S7even festgestellt hat
- UMPS kann schon: Steuerung, Bäume fällen, Schwert, Bogen, Halterungen, Farming, Züchten, Koop über Steam (Advanced Sessions wie in Ash), MetaHuman-Erstellung.
- Koop-Test allein mit zwei Fenstern im Editor (04.11.): alles hat funktioniert. Der Test über Steam mit einem Freund fehlt noch.
- Fast keine Low-Poly-Modelle, anders als ESRPG.
- Nicht gut: die Oberfläche. Dafür nehmen wir die Ash-Fenster.
- Zu viel drin für Ash: Pistolen, Fahrzeuge, Drohne. Diese Teile werden umgebaut oder entfernt.

## Was aus Ash mitkommt
Nur diese drei Teile fehlen in UMPS oder sind dort schwächer:
1. Bauen mit House Forge, mit allen Prüfungen
2. Crafting mit den Stationen
3. Kleidung, die sich im Spiel am MetaHuman wirklich ändert (in UMPS ändert sie sich nicht)

Stall und Gehege aus Ash kommen nicht mit, weil S7even damit nicht zufrieden ist.

## Gefahr
Wie bei ESRPG dürfen keine zwei Gerüste nebeneinander laufen. Was mitkommt, hängt danach am UMPS-Inventar und an der UMPS-Speicherung, nicht an den Ash-Datentabellen.

## Weg
1. **Probe-Kapitel** in einem eigenen Chat: Eine Kopie von UMPS wird ein eigenes Projekt (zum Beispiel `G:\AshUMPS`). G:\Game bleibt unberührt. House Forge zieht als erstes um und wird an das UMPS-Inventar angebunden.
2. Gelingt das ohne Verbiegen, wird diese Entscheidung endgültig. Danach ziehen die Stationen und die Kleidung um.
3. Gelingt es nicht, bleibt Ash auf dem eigenen Gerüst, und die Kopie wird verworfen.

## Bis dahin
- **Baustopp in Ash** für Teile, die UMPS schon hat: Stall, Fällen, Waffen, Bewegung, Koop. Diese Arbeit wäre sonst verloren.
- Weiter erlaubt: Arbeiten, die sowieso mitkommen (House Forge, Stationen, Kleidung) und Arbeiten ohne Editor.
- Die Herkunft von UMPS kommt in `docs/reference/lager-lizenzen.md`, sobald es eingebaut wird.
