# Übergabe Chat „Animationen“ → neuer Chat „Grundbewegungen“ (13.10.2026 abends)

S7even: „Speichere alles ab, was du gelernt und geändert hast. Wir fangen nochmal in einem anderen Chat bei den Grundbewegungen an.“
Alles liegt auf `phase0-fundament`, nichts gepusht. Letzter Commit dieses Chats: `791d5ccbd`.

## Was an diesem Tag gebaut wurde (Reihenfolge)

1. **Halterungen** (Waffen am Körper): `AC_AshHolster`, Gegenstands-Sockel `AshHalter_L_/R_/Ruecken_<Name>` (48) am Körpermodell, Werkzeuge
   mit dem Stiel nach oben (`KOPF_OBEN = False`), Haltung kippen im Ducken/Sitzen. Anleitung `docs/anleitungen/editor-einstellungen.md` §41/§42.
2. **Testgelände:** Waffen-Tische Hüfte/Rücken (`Tools/archiv-altes-ash/place_waffen_tisch.py`), Bogen-Tisch.
3. **Zieh-Animationen gesucht:** 52 Kandidaten aus 9 Paketen im Lager vermessen (`Tools/archiv-altes-ash/lager_zieh_vermessen.py`), Sichtungskarte
   `Lager: /Game/Sichtung/L_Sichtung_Ziehen` (Filmstreifen + Schleifen-Figur, `Tools/archiv-altes-ash/lager_zieh_karte.py`), Übersicht-Seite
   https://claude.ai/artifact/CwSbpr4qKtq6J2myrvTQb7, Quellen `docs/reference/zieh-animationen-quellen.md`. **Noch nicht ausgewählt/eingebaut.**
   Beste Quer-Zieher linke Hüfte: Essential Sword & Shield `SSH_Sword_Unsheathe_Hip` (Nr. 26), Kubold SnS `Sword_Equip` (03).
4. **Bogen-Satz** (Plan `docs/superpowers/plans/2026-10-13-bogen-animationen.md`, Entwurf `…/specs/2026-10-13-bogen-animationen-design.md`,
   Ledger `.superpowers/sdd/2026-10-13-bogen-animationen/progress.md`, Dateiliste `docs/reference/bogen-dateien.md`, Einbau
   `docs/reference/bewegung-einbau.md` Abschnitt Bogen).

## Bogen – Stand

Funktioniert (Prüfungen grün): Haltung 4, Drehung zur Kamera (außer Sprint), Tempo 200, Zielen nur mit gehaltener rechter Taste
(Linksklick zoomt nicht mehr – ESRPG-Änderung `UpdateCamera`), Spannen/Schuss leicht, Pfeil an den Händen (`AshBogenPfeil`), Rolle mit
Bogen sichtbar, Finger nicht mehr „gebrochen“, Laufen mit Root Lock (Rutschen 203 % → 47 %). S7even: „das Rennen sieht gut aus“.

**Offen (Rückmeldung S7even zum Video):**
- **Ziehen sieht nicht gut aus:** (1) greift falsch – das Paket greift auf Kopfhöhe, unser Rücken-Bogen hängt 75–90 cm daneben;
  (2) hoch und wieder runter – `Bow_St_TakeUp` spannt am Ende voll, danach senken wir; (3) zu schnell (Rate 1,2).
  Vorschlag (noch nicht freigegeben): linke Hand per IK zum Rücken-Bogen im Griff-Moment (0,47 s), Ziehen bei ~0,93 s beenden und in die
  Bereit-Haltung blenden, Bogen-Rate 1,0. Messwerkzeug `bewegung_setup.py bogen_ruecken` (ohne `--setzen` nur messen; `--setzen` legte den
  Bogen über den Kopf – nicht benutzen).
- „Pfeil wird nicht richtig angezeigt“ – nach dem Fix nicht noch einmal von S7even bestätigt.
- Schleichen mit Bogen – nach Root Lock nicht noch einmal bestätigt.
- Starker/geduckter Schuss, geduckt zielt mit `AO_AshBogen_St`, Schrift „SKY MATERIAL“ am Bogen-Modell (Herkunft unbekannt).

## Lehren (auch im Gedächtnis)

- **Neue Animationspakete immer auf Wurzelweg prüfen** (`wurzel_weg` in `bewegung_setup.py`): Bow-Pack-Laufanimationen sind nicht in place
  → Force Root Lock, sonst läuft das Modell aus der Kapsel (S7evens Hinweis). Mischraum-Tempo aus dem Wurzelweg, nicht aus dem Standfuß.
- **Umrechner UE4-Skelett → MetaHuman:** Fuzzy-Zuordnung legt die Finger-Kette auch auf die MH-Mittelhand → Finger doppelt gekrümmt.
  Ketten mit „Metacarpal“ ohne Quelle.
- Mischraum-Zweig im ABP **vor** einem Montage-Kanal einhängen oder eigenen `DefaultSlot` mitgeben (sonst sind Rolle/Sitzen unsichtbar).
- ESRPG-Pfeil hängt an `SK_Bow`/`Bow_Arrow` mit eigener Jess-Spann-Animation.
- ESRPG-Zielkamera = ShouldAiming ∨ OverriddenAiming (Spannen setzt Overridden).
- Editor: `delete_asset` auf referenzierte Assets hängte Ash → überschreiben statt löschen; EventGraph eines ABP nicht neu schreiben
  (AnimNotify-Ereignisse) → nur anhängen; Python-Fehlercast behält alten Wert; `==` in der DSL ist Zahlvergleich (Text: `EqualExactly(String)`).
- Prüfungen: Bildserien in Zeitlupe (`zieh_serie_bew`, `slomo` über den Spieler-Controller, Abstand in Spielzeit), Nahaufnahmen über
  `_Halter_Cam`, freie Bahn mit `frei_on`/`seit_frei` (sonst läuft die Figur in Banditen).

## Nachtrag
S7even: Epic liefert einen eigenen MetaHuman-Umrechner: `/MetaHumanCharacter/Animation/Retargeting/RTG_MH_IKRig` (neben `IK_MH_IKRig`, das wir nur als Ziel benutzt haben). Im neuen Chat zuerst diesen prüfen und nach Möglichkeit statt der eigenen Umrechner (`RTG_AshManny_To_MH`, `RTG_AshBogen_To_MH`) verwenden.
- Vergleich Umrechner (Epic/Anleitung gegen unseren): docs/reference/umrechner-vergleich.md – RTG_MH_IKRig ist MetaHuman→MetaHuman; unserem Bogen-Quell-Rig fehlen die 4 IK-Ziele; Epics Schritte Speed Planting/Stride Warping/Pole Vector fehlen uns; Retarget-Pose nie verglichen; automatischen Umrechner im neuen Chat gegentesten.

## ERSTER SCHRITT im neuen Chat (mit S7even vereinbart 13.10.)
Bevor an Grundbewegungen gebaut wird: dieselbe Gehen-Animation dreimal umrechnen – (1) jetziger Umrechner, (2) automatisch erzeugter (Retarget Animations), (3) unserer + Epics Schritte (Speed Planting, Stride Warping, Align Pole Vector) + 4 IK-Ziele + angeglichene Pose – Fußrutschen und Nahaufnahmen vergleichen, Gewinner wird Standard. Details: docs/reference/umrechner-vergleich.md.

## Nachtrag 14.10.: Free100Animations
S7even hat `Free100Animations` (105 Handlungs-Animationen auf dem UE5-Mannequin: Feuer anzünden, Kochen, Werkbank, Schärfen, Pflücken, Säen, Graben, Abbauen, Holz sägen, Angeln, Essen/Trinken, Aufheben, Truhe/Tür, Magie …) ins Lager geben lassen: `AshLager /Game/Vendor/Free100Animations`. Entscheidung S7even: „wir nehmen die, die sind gut“ → Quelle für die Überlebens-Handlungen (Teilprojekt B) und Magie; vor dem Einbau Root Lock prüfen und mit dem Standard-Umrechner auf den MetaHuman bringen.
