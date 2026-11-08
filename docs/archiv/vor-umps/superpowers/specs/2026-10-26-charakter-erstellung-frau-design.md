# Entwurf: Charakter-Erstellung, die Frau (26.10.2026)

## Ziel
Die Geschlechts-Zeile im Fenster „Deine Figur“ bekommt die Frau: eigener weiblicher Körper, eigene Köpfe, Frisuren, Brauen und Wimpern,
dieselben Zeilen wie beim Mann (ohne Bart), dieselbe Figur-Datei und derselbe Weg ins Tal. Heute Abend nur Vorbereitung und Fragen;
der Bau ist ein eigener Abend (Entscheidung im Entwurf vom 25.10.: „Heute nur der Mann. Die Frau folgt als eigener Abend.“).

## Was es schon gibt
- `MH_Ash_F` (MetaHuman-Creator-Quelle, Commit aaa9ea2ce) neben `MH_Ash_M`; nie gebacken, Rig-Stand unbekannt. `BP_AshPlayerCharacter_F`
  ist die ESRPG-Spielerklasse 1 (`BP_AshGameInstance → Player Character Classes`), trägt aber noch die Gestalt des Mannes (Anleitung §30).
- Die Teile-Tabelle `ash_figur_teile.csv` hat die Spalte `geschlecht` (Mann/Frau/Beide); das Bauteil `AC_AshFigur` filtert bisher nicht danach.
- Das Fenster hat die Zeile GESCHLECHT (`FRowG`, Pfeile ohne Wirkung, Zeile 99 wird von `FigurWechsel` ignoriert); die ESRPG-Kacheln
  (`Tile0`/`Tile1`, `PickClass`) sind zu, die Klassenwahl läuft über `WBP_AshMainMenu.PickClass(Index)`.
- Kleidung: Bruche und Unterwäsche sitzen auf dem Körper des Mannes (Kleidung-Kapitel, Weg A). Für die Frau braucht es eigene Passformen.

## Lösung (Vorschlag)
1. **Körper und erster Kopf:** `MH_Ash_F` im Creator so backen wie `MH_Ash_M_K1` (Optimized/High, `figur_koepfe.py`-Weg), aber mit Körper:
   Ergebnis `Koepfe/MH_Ash_F_K1` mit `Unpacked/…/Body` und `Face`. Der Körper der Frau wird der gemeinsame Körper aller Frauenköpfe
   (wie K1 beim Mann); weitere Köpfe F2–F4 über den DNA-Weg (Gesichtsform auf eine Kopie von F_K1, Hals passt dann).
2. **Spielerklasse:** `BP_AshPlayerCharacter_F` bekommt Körper- und Gesichts-Mesh der Frau, `AC_AshFigur` (gleiches Bauteil) und die
   Kleidungs-Bauteile. ESRPG wählt die Klasse über den Klassen-Index, die Figur-Datei bekommt das Feld `Geschlecht`.
3. **Teile:** Frisuren/Brauen/Wimpern für F_K1 per `figur_grooms_build.py` (höchstens ~15 Builds je Editor-Sitzung), Tabellenzeilen mit
   `geschlecht=Frau`; `ListeVon` filtert nach dem Geschlecht der Figur; Bart-Zeile bei der Frau ausgeblendet. Narben/Tätowierungen/
   Sommersprossen/Alter/Schmutz: eigene Gesichts-Instanzen `MI_AshFace_F<n>` auf `M_AshFaceBaked` (Schalter der Quelle übernehmen!),
   Masken sind geteilt (gleiche UV-Regionen bei MetaHuman-Köpfen).
4. **Fenster:** Geschlechts-Pfeile schalten die Vorschau-Klasse (`PickClass 0/1`), setzen die Standardwahl des Geschlechts und blenden
   die Bart-Zeilen aus; Zufall je Geschlecht.
5. **Kleidung:** eigener Punkt für den Kleidung-Chat (Passform Frau), bis dahin Unterwäsche.

## Was nicht dazugehört
Körperbau-Regler, Stimme (ESRPG-Stimmen „Spielerin = Frau A“ sind schon zugeordnet), Figurtausch der Grundfigur.

## Offene Fragen an S7even
1. Ist `MH_Ash_F`, so wie sie im Creator steht, die Frau, die du willst (Gesicht und Körper), oder willst du sie vorher im Creator ansehen
   und anpassen? Erst danach backe ich sie als `MH_Ash_F_K1` (neue Dateien unter `Koepfe`, darum die Frage).
2. Welche vier Gesichter für F1–F4 (wie bei K2–K4 im Creator gewählt)?
3. Kleidung der Frau: Unterwäsche bis der Kleidung-Chat die Passform baut, oder zuerst die Kleidung?
