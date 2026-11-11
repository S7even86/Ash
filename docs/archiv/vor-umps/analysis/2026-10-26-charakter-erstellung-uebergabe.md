# Übergabe: Charakter-Erstellung, Stand 26.10.2026 spät

## Worum es geht
Figur-Fenster „Deine Figur“ vor Spielbeginn (Mann fertig, Teil 1 und 2), Übergabe ins Tal und an Mitspieler, Frau als nächstes.
Entwürfe: [Teil 1/2](../superpowers/specs/2026-10-25-charakter-erstellung-design.md), [Teil 2](../superpowers/specs/2026-10-26-charakter-erstellung-teil2-design.md),
[Frau](../superpowers/specs/2026-10-26-charakter-erstellung-frau-design.md). Einzelheiten und Fallen: STAND.md (Zeile Charakter-Erstellung), Anleitung §55.

## Stand
- Fertig und per Skript geprüft: 13 Zeilen (Kopf K1–K4, Haut, Haar, Haarfarbe, Bart, Bartfarbe, Brauen, Augen, Narbe, Tätowierung, Sommersprossen,
  Alter, Schmutz), Namensfeld, Drehen mit Maus, Kulisse (Waldlichtung), zweisprachige Texte, Figur-Datei, Server-Ereignis `ServerSetzeFigur`
  (Aufgabe 0), Replikation, Koop-Prüfung (Host + Gast) grün, Ins Tal grün, Wiederbelebung grün, Teile grün.
- Frau: `Koepfe/MH_Ash_F_K1` mit eigenem Körper gebacken (kahl, ohne Brauen/Wimpern-Grooms, Creator-Unterwäsche). Bilder lagen S7even vor,
  sein Urteil (passt / noch ändern) steht aus. Nichts weiter gebaut.
- Letzte Commits: d94b18a47 (Aufgabe 0, Koop), 9d66e5d46 (Frau gebacken), 80b007605 (Kulisse, Gesichts-Schalter), 2f1fa3b42 (Namensfeld). Nicht gepusht.

- **27.10. Verfeinerung (Chat „Charakter-Creator verfeinerung“, Nachtmodus am Ende):** Hals bekommt Schmutz, Jess im Editor weg,
  Alter verstärkt und dann geparkt (S7even: noch nicht gut), zehn Tätowierungen neu inkl. Arme (Körpermaske in Spalte `material`),
  Belichtung 0,9, Kamera bleibt bei Tätowierung/Alter/Schmutz, Maus-Drehen über Eingabemodus Spiel und Oberfläche.
  Commits f06bf6027, 5481717ef, cc742dd43 und der Nacht-Commit. Teile-Prüfung testet jetzt „Krieger“ mit Arm-Tattoo (grün).
  Körpermaterial `M_AshSkinBaked` (Alter + Arm-Tattoo-Schicht) weiter nicht committet, weil Kleidungs-Änderungen darin stecken.

## Was der nächste Chat zuerst tut
0. Handtest-Seite (jetzt 29 Punkte) lesen; Punkt 23 Maus-Drehen ist nur von Hand prüfbar, Punkte 18 und 26–29 neu.
1. S7evens Handtest-Urteile lesen: https://claude.ai/artifact/GYqohVKzbxcYXo9CeEZAno (25 Punkte, Sammlung `handtest`), Punkte 23–25 sind neu.
2. Frage zur Frau klären (passt sie so?), dann den Frau-Entwurf abarbeiten: Grooms für F_K1 (`figur_grooms_build.py`, höchstens ~15 Builds je
   Editor-Sitzung), Wimpern-Zeilen Kopf_F1, `BP_AshPlayerCharacter_F` mit ihren Meshes, Geschlechts-Pfeile im Fenster, Kleidung an den Kleidung-Chat.
3. Offen danach: Fab-Motive für Tätowierungen, Koop mit zwei Rechnern von Hand, Push.

## Regeln aus diesem Chat (stehen auch in Anleitung §55 und im Gedächtnis)
- Nach Handgriffen von S7even an einem Blueprint erst `Tools/archiv-altes-ash/editor_neustart.sh`, dann Werkzeuge. Sonst können die Werkzeuge keine Knoten
  anlegen, `writeFn` leert die Funktion, und das Neustart-Skript speichert den kaputten Stand (26.10.: Ereignisgraph und Abgleich verloren).
- Python-Aufrufe von Ereignissen laufen im Editor örtlich; Server-Aufrufe nur über Blueprint-Logik prüfen (`check_figur_koop.py`).
- Bauteile brauchen „Component Replicates“ (`setup_figur.py replikation`).
- Variablen ohne Kategorie: `Variables|Default|Get…`; mit Kategorie Ash|Figur: `Variables|Ash|Figur|Get…`.
- `check_figur.py teile/respawn` auf `/Game/Ash/Dev/Maps/L_AshTests` oder L_AshValley; `check_figur_menu.py`, `figur_kontrollbild.py` laden L_AshMainMenu selbst.
- Kulisse ändern: Werte in `setup_figur.py kulisse` (Lichter auf EV100 0,5 geeicht), `kulisse_weg` entfernt alles.

## Offene Fragen an S7even
1. Passt `MH_Ash_F_K1` als Grundfigur der Frau, oder wird sie im Creator noch geändert?
2. Welche Gesichter für F2–F4?
3. Kleidung der Frau: Unterwäsche bis zur Passform aus dem Kleidung-Chat?
