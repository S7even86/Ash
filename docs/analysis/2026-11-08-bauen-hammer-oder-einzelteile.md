# Bauen: Hammer oder Einzelteile? (Brainstorming 08.11.2026)

Nur Für und Wider, keine Entscheidung und kein Bau (S7even: „soll erstmal nur ein Brainstorming werden“). Die Entscheidung vom 07.10. (Bauteile als Gegenstände, ARK-Art) gilt weiter, bis S7even anders entscheidet.

## Frage
Wie wählt und setzt der Spieler Bauteile?
- **Einzelteile (ARK-Art, heutiger Stand):** Teile an der Werkbank herstellen, im Inventar tragen, aus der Schnellleiste setzen.
- **Hammer (Conan-, Valheim- und Rust-Art):** Werkzeug in die Hand nehmen, Teil im Menü wählen. Die Rohstoffe werden erst beim Setzen verbraucht.

Einrasten, Flaggen-Regel, Abriss und die House-Forge-Modelle sind nicht Teil der Frage.

## Stimmen der Freunde
- **Freund 1:** Das Rad ist bequemer. Es braucht keinen Platz im Inventar, und man muss Hergestelltes nicht erst in die Leiste ziehen. „Beides fein.“
- **Freund 2:** Das Conan-System mit Hammer gefällt ihm, wenn man es raushat. Besonders gut fand er, ein stehendes Teil per Klick „aufzunehmen“ und sofort dasselbe Teil weiterzusetzen (im Folgenden Pipette).

## Gelernt: was UMPS mitbringt
Aus den Dateien in H:\ASH gelesen (Namen und Texte in den Blueprints), **nicht im Spiel getestet**.

| Teil | Was es kann |
|---|---|
| `Items/Holdable/Building/BP_Holdable_BuildingPlan` + `UI/RadialMenu/W_RadialPart_Building` | Bauplan mit Rad. Kosten aus `DT_Crafting_Building`, Prüfung „Has enough Items“, Rohstoffe werden aus dem Inventar genommen. |
| dasselbe Rad | Aufwerten, Reparieren und Abreißen („Cannot Upgrade/Repair/Demolish“) |
| `Core/Input/Player/IA_UpgradeMode`, Feld `UpgradeBuildingID` je Teil | Aufwerten eines stehenden Teils auf die nächste Stufe (zum Beispiel Holz → Stein) |
| `Items/Holdable/Building/DA_HoldableAnimSettings_BuildHammer` | Haltung und Animationen für einen Bau-Hammer |
| `Items/Holdable/BP_Holdable_Building` | Gegenstand aus dem Inventar setzen (ARK-Art). So läuft heute die Timber Wall aus U1. |

UMPS kann also **beide Wege nebeneinander**. Nicht gefunden: die Pipette und Bauen mit Rohstoffen aus Kisten.

## Gelernt: wie Conan Exiles baut
- **Seit „Age of Sorcery“ (2022):** Construction Hammer in die Hand, F öffnet ein **Fenster (kein Rad)**. Es hat Reiter (Bauteile, Stationen, Deko) und links Untergruppen. Grün oder rot zeigt, ob die Rohstoffe reichen, dazu steht die Zahl der möglichen Teile. Bauteile sind keine Gegenstände, die Rohstoffe werden beim Setzen verbraucht. Rechtsklick wechselt zwischen Setzen und Abreißen. Die mittlere Maustaste auf ein stehendes Teil nimmt es auf (Pipette). Alle Tasten sind frei belegbar. [Funcom](https://conanexiles.com/?p=11071)
- **Patch 2.16 (Dezember 2025):** Der Hammer nimmt die Rohstoffe auch aus dem Inventar des Begleiters. [mp1st](https://mp1st.com/title-updates-and-patches/conan-exiles-december-2025-update-patch-2-16)
- **Conan Exiles Enhanced (UE5, 5. Mai 2026):** Herstellen nimmt die Zutaten aus nahen Kisten und vom Begleiter. [wccftech](https://wccftech.com/conan-exiles-enhanced-free-ue5-upgrade/)

## Für und Wider

### A) Einzelteile (heutiger Stand)
**Für**
- Planen und Tragen: daheim herstellen, Kisten voller Wände mitnehmen, Gewicht spüren. Das passt zu Survival.
- Koop-Arbeitsteilung: Einer stellt her, der andere baut.
- Bauteile lassen sich einlagern, tauschen und plündern.
- Die Werkbank hat klar einen Sinn.
- Schon gebaut: 131 House-Forge-Teile, der UMPS-Weg ist mit U1 bestätigt.

**Wider**
- Das Inventar wird voll, das Herstellen-Fenster wird mit über hundert Einträgen lang.
- Umweg: herstellen, in die Leiste ziehen, setzen. Das bremst beim Bauen.
- Fehlt eine Wand, muss man zurück zur Werkbank.
- Mehr Pflege: Jedes Teil braucht laut Sinn-Regel Quelle und Nutzen und muss auf die Testkarte.

### B) Hammer
**Für**
- Man baut flüssig, das Inventar bleibt frei.
- In UMPS fast fertig: Rad, Kosten, Aufwerten, Reparieren, Abreißen.
- Die Pipette passt natürlich dazu und ist klein: Teil anvisieren, seine Bau-ID im Bauplan wählen.
- Weniger Gegenstände heißt weniger Datenpflege.
- Conan, Valheim und Rust machen es so, beide Freunde wollen es.

**Wider**
- Planen und Tragen fallen weg, außer die Rohstoffe kommen aus nahen Kisten (wie Conan Enhanced).
- Über hundert Teile passen nicht in ein Rad. Nötig wären Gruppen (Stroh/Holz/Stein, dann Wand/Boden/Dach) oder ein Fenster im Ash-Stil wie bei Conan.
- Ein Menü ist zusätzliche Oberfläche (nur im Baumodus), der Stil will wenig UI.
- Umbau: Die Teile ziehen von Gegenständen nach `DT_Crafting_Building` um. Abriss gibt Rohstoffe statt des Teils zurück. Kisten und Testkarte `L_AshTests_V2` müssen nachgezogen werden.
- Die Werkbank braucht für das Bauen eine neue Rolle, zum Beispiel „Bauen nur in ihrer Nähe“.

### C) Mittelwege
1. **Hammer für Grundteile, Gegenstände für Besonderes:** Wände, Böden und Dächer kommen über den Hammer. Türen, Stationen und Einrichtung werden weiter hergestellt und gesetzt. UMPS kann beides gleichzeitig.
2. **Hammer mit Rohstoffen aus naher Kiste:** flüssig bauen und trotzdem etwas Planen (gemeinsame Baukiste im Koop), so wie Conan Enhanced.
3. **Einzelteile behalten, mehr Komfort:** Die Pipette holt den passenden Stapel aus dem Inventar in die Hand, dazu ein Schnellwahl-Rad über die Bauteile im Rucksack. Kleinster Umbau, aber das Inventar bleibt voll.

## Tendenz (nicht entschieden)
Hammer im Conan-Stil: Fenster oder Rad mit Gruppen, Pipette, später Rohstoffe aus naher Kiste. Stationen und Einrichtung bleiben Gegenstände (Mittelweg 1 und 2 zusammen).

## Offen
- Entscheidung von S7even: Einzelteile bleiben, Hammer oder Mittelweg.
- Falls Hammer: Fenster oder Rad mit Gruppen? Woher kommen die Rohstoffe (nur Rucksack oder auch nahe Kisten)? Welche Teile bleiben Gegenstände?
- Im Spiel nachprüfen, ob der UMPS-Bauplan mit Ash-Teilen läuft (Einrasten, Koop, Speichern). Bisher nur aus den Dateien gelesen.

## Aus STAND übernommen (09.11.2026)

- **U4b Schritt 11 (Bauanzeige am Hammer) wandert ins Bauen-Kapitel (S7even 08.11.).** Offen dort zuerst: Bauen mit dem Hammer oder über die Bauteile als Gegenstände, noch nicht entschieden. Für und Wider, UMPS-Bauplan mit Rad (Aufwerten, Reparieren, Abreißen) und Conan-Lösung (Fenster, Pipette, Rohstoffe aus Kisten) samt Tendenz: [Brainstorming 08.11.](analysis/2026-11-08-bauen-hammer-oder-einzelteile.md).
