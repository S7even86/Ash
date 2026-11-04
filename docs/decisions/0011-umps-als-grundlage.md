# Entscheidung 0011: UMPS soll die Grundlage von Ash werden (vorläufig)

Datum: 2026-11-04 · Status: **endgültig** (Probe-Kapitel U1 am 04.11. bestanden, Handtest 9 von 9, [Bericht](../analysis/2026-11-04-umps-u1-bericht.md)) · Bezug: 0009 (ESRPG-Abbau), 0010 (Arbeitsweise)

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
1. **Probe-Kapitel** in einem eigenen Chat: Eine Kopie von UMPS wird ein eigenes Projekt (`H:\ASH`, Projektdatei `Ash.uproject`). G:\Game bleibt unberührt. House Forge zieht als erstes um und wird an das UMPS-Inventar angebunden.
2. Gelingt das ohne Verbiegen, wird diese Entscheidung endgültig. Danach ziehen die Stationen und die Kleidung um.
3. Gelingt es nicht, bleibt Ash auf dem eigenen Gerüst, und die Kopie wird verworfen.

## Technik und Aussehen
- **UMPS liefert die Technik, Ash das Aussehen.** Inventar, Herstellen, Speichern, Bewegung und Koop laufen über UMPS. Ash-Gegenstände werden dort als UMPS-Gegenstände eingetragen.
- **Fenster:** Die Ash-Fenster hängen an ESRPG (0008) und lassen sich nicht kopieren. Mitkommen Aufbau, Stil, Schriften, Symbole und die Animationen beim Öffnen. Die Fenster werden an die UMPS-Daten neu angebunden, danach fliegen die UMPS-Fenster raus.
- **Bauen mit einzelnen Teilen wie in Ash.** Das Baumenü von UMPS und die UMPS-Bauteile fliegen raus. Jedes Hausteil ist ein Gegenstand. Es wird an der Werkbank hergestellt, aus der Schnellleiste mit House Forge gesetzt und verbraucht, beim Abriss kommt es zurück. Die Fahne bleibt Pflicht, ausgenommen sind Schlafrolle und Lagerfeuer.

## Unabhängig werden (wie 0009)
1. **Updates einfrieren** gleich zu Beginn. Die gekaufte ZIP bleibt das saubere Original zum Nachschlagen.
2. **Jedes UMPS-Teil bekommt ein Urteil:** behalten, umbauen oder raus. Umbauen wird geprüft, bevor gelöscht wird. „Raus“ wird früh gelöscht, damit sich keine Verweise sammeln.
3. **Keine Spuren vom Paket:** Nirgends im Projekt steht UMPS, Dreamrise, UMSE oder UMSP, auch nicht in Wasserzeichen oder Werbe-Fenstern. Der Name steht nur in den Unterlagen (Herkunft, Lizenzliste).
4. **Der Kern wird Ash:** Er zieht in Ash-Ordner mit Ash-Namen und gilt danach als unser Code. Das geschieht direkt nach dem Probe-Kapitel, noch bevor eigene Teile auf ihn verweisen.

Kapitel-Folge, Zeitschätzung und Umbau-Ideen: [Entwurf Umzug](../superpowers/specs/2026-11-04-umps-umzug-design.md).

## Bis dahin
- **Baustopp in Ash** für Teile, die UMPS schon hat: Stall, Fällen, Waffen, Bewegung, Koop. Diese Arbeit wäre sonst verloren.
- Weiter erlaubt: Arbeiten, die sowieso mitkommen (House Forge, Stationen, Kleidung) und Arbeiten ohne Editor.
- Die Herkunft von UMPS kommt in `docs/reference/lager-lizenzen.md`, sobald es eingebaut wird.
