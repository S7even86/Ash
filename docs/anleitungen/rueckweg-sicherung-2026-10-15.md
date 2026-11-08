# Rückweg: Sammel-Sicherung vom 15.10.2026

Am 15.10. abends wurden alle offenen Änderungen gesichert (S7even: „wir können alles abspeichern“). Falls danach ein Fehler auftaucht,
der von diesen Dateien kommt, führt einer der Wege unten zurück.

## Marken (Git-Tags, auf GitHub)

| Marke | Stand | Inhalt |
|---|---|---|
| `sicherung-2026-10-15-vor-sammel` | `a1f687152` | nur geprüfte Arbeit: Grundgerüst Bewegung + Kampf ohne Waffen, Schwimmen/Tauchen |
| `sicherung-2026-10-15` | nach den beiden Sammel-Commits | alles, inkl. der lange offenen Dateien |

Die zwei Sammel-Commits dazwischen:
- **`7f4779862` Sammel 1/2:** 37 geänderte Dateien (seit 09.10. offen). Geprüft: Blueprints/Widgets gleiche Standardwerte, Materialien
  gleiche Parameter, Animationen gleich (Länge, Marken, Kurven, Wurzel); **Logik der Blueprints nicht fertig verglichen**.
  Echte Text-Änderungen: Plugin ElectronicNodes an, Editor startet mit `L_AshTests`, 18 neue UI-Texte (`ST_Ash_UI.csv`),
  `build_pickup.json` geleert, Sichtungsliste neu. `L_AshTests` = S7evens Stand 21:25 (tieferes Becken, Wasser angepasst).
- **`f6f692d4a` Sammel 2/2:** neue Dateien (Rohstoff-Skripte, Tabellen-Sicherungen, Kapitel Werkzeuge, Konzeptbilder General).

## Vorher immer

1. **Unreal-Editor schließen** (Dateien werden sonst im Speicher gehalten; nie per Python neu laden).
2. Nur **einzelne Dateien** zurückholen, nie ganze Ordner (sonst gehen andere offene Arbeiten verloren).
3. Danach Editor starten, Fehler prüfen.

## Weg 1 – eine Datei zurück auf den geprüften Stand

```bash
git checkout sicherung-2026-10-15-vor-sammel -- "Ash/Content/Ash/Systems/Water/AC_AshWater.uasset"
```

(Pfad der betroffenen Datei einsetzen; Git holt den Inhalt aus LFS automatisch.) Danach sichern:
`git commit -m "AC_AshWater zurück auf Stand vor Sammel-Sicherung"`.

## Weg 2 – eine ganze Sammel-Sicherung zurücknehmen

```bash
git revert 7f4779862
```

Nimmt nur Sammel 1/2 zurück (für 2/2: `git revert f6f692d4a`). Ergebnis ist ein neuer Commit, nichts geht verloren.

## Weg 3 – nur ansehen, wie es vorher war

```bash
git switch -c rettung-2026-10-15 sicherung-2026-10-15-vor-sammel
```

Eigener Zweig mit dem alten Stand; zurück mit `git switch phase0-fundament`.

## Zusätzliche Kopien

`Ash/Saved/Vergleich/<Name>_HEAD.uasset` = die 30 Unreal-Dateien im Stand **vor** der Sammel-Sicherung (für Vergleiche im Editor
unter `/Temp/Vergleich/...` ladbar, siehe `docs/archiv/vor-umps/analysis/2026-10-15-abschluss-grundgeruest-bewegung-faust.md` §3 „Wiederherstellen“).
Automatische Editor-Sicherungen: `Ash/Saved/Autosaves/Game/...` (unter `/Temp/Autosaves/...` ladbar).

## Vergleich weiterführen

Der Logik-Vergleich (alle Graphen als DSL) wurde abgebrochen. Weitermachen: Werkzeuge im Notizordner der Sitzung `vgl.mjs` /
`vgl_alle.py` – oder Claude bitten „Logik-Vergleich der Sammel-Sicherung fortsetzen“ (Vergleich gegen `sicherung-2026-10-15-vor-sammel`).
