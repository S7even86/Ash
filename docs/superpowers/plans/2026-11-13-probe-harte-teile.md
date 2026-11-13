# Plan: Probe der harten Teile, Teil Nahkampf (H:\ASH)

Datum: 13.11.2026, nachts, ohne Editor (Planer-Chat, Punkt 6) · Bezug: [Roadmap „Kämpfen“](../../ROADMAP.md), [Übergabe Probe 08.11.](../../analysis/2026-11-08-uebergabe-probe-harte-teile.md), [Plan U6 g11–g13](2026-11-05-u6-ash-eigenes.md), [Schaden-Entwurf](../specs/2026-11-02-schaden-eine-stelle-design.md)

## Ziel
Ein bis höchstens zwei Bautage belegen, dass der Ash-Nahkampf auf der UMPS-Figur mit `MH_Ash_M` läuft, ohne den UMPS-Kern umzubauen. Schwert allein: leichte Kombo (3 Schläge), schwere Kombo (3 Schläge), Block, Parade, Kamerastoß beim Treffer, im Koop bei beiden Spielern.

**Bestanden:** alles oben läuft mit zwei Fenstern (Listen Server), eingehängt über wenige `Ash*`-Funktionen und die neue Komponente `AC_AshKampf`. **Durchgefallen:** Figur, Schaden oder Inventar müssten neu gebaut werden. Dann aufhören und S7even berichten, nicht weiterbiegen (Übergabe 08.11.).

Der Kleidungs-Teil der alten Probe ist erledigt: U5 hat Kleidung am MetaHuman (33 Zeilen, Leinen in der Clothing chest, Hof 4), Laden belegt. Er fällt hier weg. GASP hat einen eigenen Plan ([Probe GASP-Puppe](2026-11-09-probe-gasp-puppe.md), Gruppe „Bewegen“).

## Voraussetzungen
- **Tor (Regel 0010):** Handtest U5 (Seite SgTFrrkkXQ5sgTzCgcfkUp) und U4b (22 Punkte) bestanden oder von S7even freigegeben. Vorher baut niemand.
- H:\ASH sauber committet, Probe auf Zweig `probe-nahkampf` (Rückweg: Zweig liegen lassen). Ein Editor, Bildschirm an, Editor Englisch, Editorsperre über die Ash-Wache.
- Vorhanden in H:\ASH (Dateiliste 13.11.): `BP_Holdable_MeleeWeapon`, `BP_HoldableMeleeWeapon_Sword`, `DA_HoldableAnimSettings_Melee_Sword`, Schadensarten `DT_Melee`, `DT_Melee_Sharp`, Schwert-Modelle `SM_AshSteelSword`, `SM_AshWoodSword`, `SM_AshLegendSword`. **Nicht vorhanden:** `AC_AshKampf`, Schwert-Clips.
- Vorlage im alten Projekt `G:\Game\Ash\Content`: `Ash/Systems/Combat/AC_AshKampf`, Clips unter `Vendor/BCD_Anims` (Hiebe), `Vendor/SwordAnimations9CG` (Block, Parade). Lehren: Gedächtnis „Kombo-System“, „Kampf-Wumms“, „Schwert-Kapitel“; Anleitung §43, §50.
- Fallen aus dem alten Bau: jede Angriffszeile braucht ihre eigene Animation; Montage anhalten nur mit Pause/Fortsetzen; `StopAllMontages` beendet die Kampfhaltung; MetaHuman vorn = +Y, rechts = −X; Clips auf `root` umrechnen (Gedächtnis „MetaHuman-Umrechnung“).
- Ausführen nur ein Sonnet-Bauer; der Planer prüft mit Bildern und Commits.

## Vorgaben aus der Vorarbeit (in jede Aufgabe mitnehmen)
Quellen: [Schaden-Entwurf §5](../specs/2026-11-02-schaden-eine-stelle-design.md), [Bauprinzipien §3.2a](../../reference/fremde-spiele-analyse.md), [Balance-Check](../../analysis/2026-11-11-balance-check-kampf.md), Gedächtnis kampf-wumms, no-shield-in-slice, kampf-geruest-frage.
- **Nur der Host rechnet Schaden.** Der Client meldet den Treffer per Server-RPC (Prinzip 1, Vorschlag 6). In Aufgabe 1 prüfen, ob der UMPS-Schadensweg das schon so macht.
- **Treffer nur aus der Animation** (Marke „Treffer“ als Fenster), nie vom Tastendruck (Prinzip 2).
- **Benannter Ablehnungsgrund:** verworfener Schaden schreibt `AshKampf Abgelehnt <Grund>` ins Log (Vorschlag 5).
- **Schadenszahlen nur zum Testen**, im Spiel keine Zahlen (Vorschlag 4, wenig UI).
- **Super-Rüstung:** die schwere Kombo wird durch Treffer nicht unterbrochen, Schaden zählt trotzdem (Prinzip 11).
- **Kein Trefferstopp** als Hauptmittel; Wucht kommt aus Reaktion, Kamera, Ton (Messung Crimson Desert 13.10.). Die alten abgenommenen Werte (Rückstoß 20/52/72/80 cm, Taumeln 0,6 s) gelten erst in g13.
- **Kein Schild**, nur Schwert. Jeder Baustein muss im Koop replizieren.
- Balance-Befunde (Axt/Stahlschwert Meister über der Ahnenklinge, Rüstung gleich) sind **nicht** Teil der Probe, sie gehören zu „Schaden an einer Stelle“.

## Aufgaben

### Aufgabe 1: Nur lesen (2 h)
- **Schritte:** Per Python/MCP im Editor auslesen, ohne zu speichern: Wie löst `BP_Holdable_MeleeWeapon` einen Schlag aus (Eingabe, Montage-Liste, Verzögerung, Treffer-Spur)? Wo kommt der Schaden an (Funktion an `ThirdPersonCharacter` bzw. `BP_AIBase`, Schadensart)? Welche Montage-Slots hat `ABP_Human` (`UpperBody`, `DefaultSlot`)? Skelett der UMPS-Gegner gegen `MH_Ash_M`.
- **Prüfung:** kurze Liste „Andockpunkte“ in `docs/analysis/2026-11-XX-probe-nahkampf-lesen.md`: je Punkt Klasse, Funktion, wo `AC_AshKampf` einhängt. Nichts gespeichert (Ash-Wache-Protokoll ohne Speichern).
- **Abbruch:** Treffer laufen nur über einen UMPS-Kernweg, der für Kombos umgebaut werden müsste → S7even berichten.
- **Commit:** nur die Liste in G:\Game.

### Aufgabe 2: Clips umziehen (2 h)
- **Schritte:** Aus dem alten Projekt nur die nötigen Clips. Quelle ist die zuletzt gewählte Schwert-Steuerung (S7even 25.10., Powerful Sword, [Plan](2026-10-25-schwert-ps-bewegung.md) Abschnitt „Clips“): leicht `Anim_PS_Combo_A1`–`A3_RM`, schwer `Anim_PS_Combo_C1`–`C3_RM`, Treffer klein/mittel als Taumeln, aus `Ash/Content/Vendor/CombatMasterAnimBundle/…/PowerfulSwordAnims/RM` (UE4-Mannequin, eigenes Skelett, also auf den MetaHuman umrechnen). Block und Parade aus `Vendor/SwordAnimations9CG` (Griff-Kurve `AshGriff9CG`, Anleitung §50). Kein Kaufnachweis für Combat Master, laut CLAUDE.md erlaubt, Herkunft steht schon in `lager-lizenzen.md` (Nachtrag 25.10.). Ganze Quellordner per Migrate, Sicherung nach `H:/ASH_Sicherung/Vendor/`, Liste in `u3_assets.py` ergänzen. Montagen `AM_Ash_Sword_*` mit Marken „KomboFenster“ und „Treffer“, auf `MH_Ash_M` (bzw. Träger-Skelett der Figur) umgerechnet, Root Motion auf `root`. Herkunft in `docs/reference/lager-lizenzen.md`.
- **Prüfung:** je Montage ein Vorschaubild im Montage-Editor am MetaHuman, Hände am Griff (Nahbild). Keine Paketnamen in neuen Asset-Namen.
- **Commit:** Clips getrennt vom Blueprint (`s7games/Ash`).

### Aufgabe 3: `AC_AshKampf` und Kombos (4 h)
- **Schritte:** Neue Komponente `AC_AshKampf` an `ThirdPersonCharacter` (nicht aus dem alten Projekt kopieren, dort hängt ESRPG daran; nur die Logik nachbauen). Linksklick leichte, Rechtsklick schwere Kombo; nächster Schlag nur im Kombo-Fenster, sonst wieder A1. Ablauf auf dem Server, Montage per Multicast. Treffer-Marke ruft den UMPS-Schadensweg aus Aufgabe 1 mit Schadensart `DT_Melee_Sharp`. Werte (Schaden je Schlag, Tempo, Fenster) vorläufig in einer Ash-Tabelle `Tools/ash_tables/ash_kampf_probe.csv` (geht später in `ash_schaden.csv` auf). Die Montagen-Liste von `DA_HoldableAnimSettings_Melee_Sword` zeigt auf die Ash-Komponente, UMPS-Kern bleibt unberührt.
- **Prüfung (im Play belegt):** drei Linksklicks im Takt → A1, A2, A3; zu spät → A1; schwere Kombo dreimal; Schaden an der Zielpuppe wie in der Tabelle (Log-Zeile `AshKampf Treffer <Schlag> <Schaden>`).
- **Koop-Prüfung:** Gast schlägt eine Kombo, Wirt sieht alle drei Schläge, Schaden zählt beim Server.
- **Commit:** `s7games/Ash`.

### Aufgabe 4: Block und Parade (3 h)
- **Schritte:** Strg halten blockt, Strg kurz vor dem Treffer (Fenster 0,2 s) pariert, Angreifer taumelt 1,5 s. Block kostet Ausdauer (UMPS-Ausdauer), bricht bei leerer Ausdauer. Zustand auf dem Server. Werte aus Anleitung §43.5/§43.15 in dieselbe Tabelle. Konter bleibt draußen (g12).
- **Prüfung:** Block hält einen Schlag der Zielpuppe mit Takt-Schlag ab, Parade lässt sie taumeln, leere Ausdauer bricht den Block.
- **Koop-Prüfung:** Gast pariert, beide sehen das Taumeln.
- **Commit:** `s7games/Ash`.

### Aufgabe 5: Kamerastoß (1 h)
- **Schritte:** Kamerastoß beim Schlagenden, Stärke nach Schaden (Vorlage `BP_AshTrefferStoss` aus dem alten Projekt nachbauen, Frequenz in rad/s). Schalter `AshWumms 0|1`. Kein Trefferstopp als Hauptmittel. Skill `game-feel` lesen. Blut/Funken und Zurückweichen bleiben in g13.
- **Prüfung:** Stoß sichtbar, mit `AshWumms 0` keiner; nur beim Schlagenden.
- **Commit:** `s7games/Ash`.

### Aufgabe 6: Testkarte und Handtest (2 h)
- **Schritte:** `L_AshTests`, Hof „Arena“: Tisch „Nahkampf“ mit `Weapon_Sword_Steel` (Sinn-Regel prüfen: `sinn_pruefung.py` „ok“), eine Zielpuppe, eine Puppe mit Takt-Schlag. Schild (blau), Prüfpunkte `AshT_<Nr>_Kombo_P`, `AshT_<Nr>_Parade_P`. `Tools/testkarte_v2/umzug.json` nachziehen. Fensterprüfung muss 52/52 bleiben.
- **Prüfung:** Rundgang mit zwei Fenstern, Bilder `H:/ASH/Saved/qa/probe_nk/pnk_NN_<name>.png` (echte Play-Bilder getrennt von nachgestellten).
- **Handtest:** Artifact-Seite mit Urteils-Knöpfen (deutscher Text, englische Spielnamen, genau welche Kiste/welcher Tisch), Liste `docs/tests/2026-11-XX-probe-nahkampf-handtest.md`.

## Abschluss
- Bericht `docs/analysis/2026-11-XX-probe-nahkampf-bericht.md` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen) mit dem Urteil **bestanden/durchgefallen** und den Andockpunkten.
- Bestanden: Zweig nach `main` in H:\ASH, Roadmap „Probe der harten Teile“ nach „Fertig“, weiter mit „Schaden an einer Stelle“ und g11–g13 (Faust, Axt, Speer mit denselben Bausteinen). Durchgefallen: Zweig stehen lassen, Entscheidungsvorlage an S7even (UMPS behalten oder neu entscheiden).
- Unabhängige Gegenprüfung am Ende (ein frischer Prüfer liest nur Diff und Bilder).
- STAND und Übergabe nachtragen. Höchstens 2 Bautage, danach Zwischenstand an S7even, auch wenn nicht fertig.

## Offene Fragen (nachts nicht gestellt, vorläufige Antwort)
1. Darf die Probe starten, solange U4b- und U5-Handtest offen sind? Vorläufig: nein (Regel 0010).
2. Ausdauer für Block: UMPS-Ausdauer nehmen? Vorläufig: ja, keine eigene.
3. Clips: Powerful Sword (Wahl S7even 25.10., Handtest FFHQHMJHmWpU9H897FymR9 damals offen) statt BCD CoolSword? Vorläufig: Powerful Sword, Kombo je drei Schläge (A4/C4 erst in g11).
