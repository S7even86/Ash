# Nacharbeit Tagebuch (Fassung 2) – Festlegungen S7even 08.10. (Vormittag), abgenommen „passt“

Vorschau (verbindlich): `docs/archiv/vor-umps/tests/seiten/ash-tagebuch-vorschau.html` (Artifact TKuBpPAvkmmrKYbGa5JiqV; #quest, #notiz), Bild
`docs/tests/bilder/interface/vorgabe/tagebuch-v2-vorschau.png`. Rahmen/Ring aus „Inventar Fassung 2“. Kein Cormorant mehr im Tagebuch.

- **Kopfzeile:** nur der Ring (Tagebuch aktiv). Tag/Uhrzeit nicht mehr in der Kopfzeile, sondern in der Kennzeile des Quest-Kastens.
- **Links (30 em):** Filterzeile (Symbole mit Tooltip: Alle, Hauptquest, Siedlung, Nebenquests, Erledigt, Notizen) + Suchfeld; darunter
  die Liste in Gruppen Hauptquest · Siedlung · Nebenquests · Erledigt (gedimmt, Haken) · **Notizen** (gefundene Zettel, gestricheltes
  Symbol); je Zeile Wappen/Symbol, Name, Ort/Untertitel klein, rechts Rautenkette (ESRPG-Fortschrittsschritte). Gruppen heute aus
  `GroupOf` (Soft-Vertrag `DT_AshQuestInfo`: Spalten Gruppe/Belohnung/Kennzeile, Paket 12); ESRPG-Demo-Notizen („Basic Controls“ …)
  kommen in die Gruppe Notizen, bis Ash eigene hat.
- **Mitte (dunkler Kasten):** Kennzeile: rundes Wappen, Name (Oswald), darunter „<Gruppe> · <Kapitel> · <Status> · Tag n, hh:mm“;
  „Ziele“ als Liste (ESRPG `QuestProgressText` zerlegen: offen = Ring, erledigt = Haken + durchgestrichen, aktuelles Ziel fett);
  „Belohnung“ mit Symbolen (Berufs-Erfahrung, Münzen; fehlt → Zeile weg, nicht „noch nicht festgelegt“); „Ort“ mit Entfernung in Schritt;
  unten Knöpfe **Verfolgen (F, gold wenn nicht verfolgt / „Nicht verfolgen“ wenn verfolgt)** und **Auf der Karte (M)**.
- **Rechts (30 em, dunkler Kasten):** Titel Gold (Oswald 1,25 em), Zeile „Eintrag vom Tag n“ klein, Text in **Source Sans** (normale
  Schrift), Absätze; bei Notizen der Wortlaut des Zettels + „Gefunden Tag n · Ort“.
- Notiz gewählt: Mitte zeigt „Notiz · gefunden Tag n · Ort“ und „Gehört zu <Quest>“, Knöpfe „Zur Quest (Enter)“ und „Auf der Karte (M)“.
- Hintergrund: die vier schrägen Zettel (5 %) bleiben.
- **Fußzeile:** F Verfolgen · M Auf der Karte · Q/E Reiter · Esc Zurück.
- Prüfung: `check_windows.py` Tagebuch-Schritte anpassen; Bilder `tagebuch`, `tagebuch-notiz`.
