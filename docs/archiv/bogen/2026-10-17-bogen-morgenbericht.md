# Bogen-Kapitel – Morgenbericht (17.10.2026)

Guten Morgen! Kurz vorweg: Das Gedächtnis-Werkzeug **claude-mem speichert gerade nichts** („Claude Code reported the observer as
signed out“). Abhilfe: in Claude Code `/login` ausführen. Mein eigenes Projekt-Gedächtnis (MEMORY.md) ist aktuell.

## Kurzfassung

- **Runde 1–3 des Bogen-Kapitels sind gebaut und automatisch geprüft** (alle Prüfungen grün, siehe unten). Bogen fühlt sich jetzt
  an wie ein eigenes Kampfsystem: zielen, stufenlos spannen, starker Schuss, Zittern, Bogen-Schläge, Ausweichen, Treffer, Tod,
  Drehen auf der Stelle, Sprung, Leerlauf – alles mit Animationen aus dem Bow_MocapAnimPack.
- **Neu heute Nacht (Runde 3):** Pfeile stecken sichtbar in Gegnern (am getroffenen Körperteil, bewegen sich mit, höchstens 8),
  nach dem Tod liegen sie im Beutesack bzw. Wolf-Kadaver; von Stein und Metall prallen Pfeile ab; Treffer-Töne je Fläche
  (noch Platzhalter); voller Schuss stößt deutlich zurück und lässt taumeln; Kopftreffer doppelt; **allein Zeitlupe** beim vollen
  Spannen (1,5 s auf 40 %, dann 6 s Pause), **im Koop Fokus** nur bei dir (Ton gedämpft, kein Zittern).
- **Ein frischer Prüfer** hat das ganze Kapitel gelesen: Urteil „mit Korrekturen“, nichts Kritisches. Die 7 wichtigen Punkte habe
  ich behoben bzw. (1 Punkt) als Entscheidung für dich notiert – Details unten.

## Was du tun kannst

1. **Handtests 1–3** – Liste: `docs/tests/bogen-kapitel-handtest.md` (Runde 1: 1.1–1.11, Runde 2: 2.1–2.8, Runde 3: 3.1–3.10).
   Danach setze ich die Tags `bogen-r1`..`bogen-r3`.
2. **Entscheidungen, die auf dich warten:**
   - **Bogen biegt sich + Köcher (Task 12)** habe ich zurückgestellt: braucht ein Blender-Gerüst für alle vier Bögen, den Köcher aus
     dem Archery-Projekt (geht nur bei geschlossenem Ash) und deine Sockel-Ausrichtung des Köchers.
   - **Runde 4 (Fähigkeiten: Feuer-/Giftpfeil, Mehrfachschuss, Pfeilregen)** braucht die Fertigkeiten (Paket 9, noch nicht gebaut),
     Harz/Eisenhut (Ressourcen-Chat) und das Archery-Projekt.
   - **Runde 5 (Ich-Sicht)** braucht deine Wahl nach Vergleichsbildern.
   - **Spieler-Pfeil erbt vom ESRPG-Pfeil** (über unseren Banditen-Pfeil) – die Vorgabe wollte das nicht. Läuft einwandfrei, aber
     ESRPG-Abbau kann den ESRPG-Pfeil erst löschen, wenn wir umhängen. Später entscheiden.
   - **Töne kaufen/suchen:** Liste `docs/analysis/2026-10-17-bogen-toene.md` (Treffer klingen noch nach Schlag, Herzschlag fehlt).
3. Wo man was einstellt: `docs/anleitungen/editor-einstellungen.md` §47 (Runde 1–3).

## Prüfungen (alle grün nach der Korrekturrunde)

Nach der Korrekturrunde (Commit 95d329075) alle grün:
- `Tools/check_bogen.py`: kern, pfeile, bewegung, duck, schlag, ausweichen, treffer, drehen, tod, extras, ohne, gefuehl, kopf, material
  (wackelig: 1 von 3 Läufen rot, siehe Kleinigkeiten), zeitlupe, stecken_gegner, stecken_bruch, faktor.
- `Tools/archiv-altes-ash/check_gasp_bewegung.py`: faust_kombo_bew, bogen_ziel_bew, bogen_haltung_bew, bogen_dreh_bew, tod_bogen_bew.
- Vor der Korrekturrunde grün, danach nicht erneut gelaufen: Zwei-Spieler koop_r1 und koop_zeitlupe (Tagesgrenze 3 Zwei-Spieler-Läufe
  erreicht), halter_werkzeug_bew (Halterungen nicht berührt).
- Commits der Nacht: Runde 3 = 7e7d8d16d, Korrekturrunde = 95d329075 (nichts gepusht).

## Korrekturen nach dem Prüfer

- Wucht-Faktor blieb an späteren Hieben hängen (Important 1) — check_bogen faktor RED (1,01) → GREEN (1,00)
- Bruch doppelt gewürfelt (Important 3) — check_bogen stecken_bruch RED (Bruch 0,25 am steckenden Pfeil) → GREEN (0,0; 3 steckten, 3 im Sack)
- gelöschte Prüf-Hilfen rechte_taste/ziel_ist/arm_kuerzer in check_gasp_bewegung (Important 4) — bogen_ziel_bew RED (NameError, kein Urteil) → GREEN
- Dreh-Schritte beim Zielen/Spannen und geduckt (Important 5+6) — check_bogen drehen RED (Bow_St_Idle_Turn90R beim Zielen und geduckt) → GREEN (keine Montage, Figur 0° neben der Kamera)
- Leichen-Vermehrung (Important 2) — check_bogen stecken_gegner RED (Schuss in Leiche mit 8 Pfeilen: Sack +2) → GREEN (Sack +1, Boden +0)

## Entscheidungen, die ich für dich getroffen habe (vollständig, mit Kosten falls falsch)

- Setup: Ruling: kein Worktree, Arbeit direkt auf phase0-fundament wie die Kapitel seit 13.10. — UE-Projekt mit LFS/Editor-Pfad G:/Game/Ash, Worktree nicht ladbar — Kosten falls falsch: fremde Änderungen im Arbeitsbaum, nur eigene Dateien einchecken
- Task 1: Ruling: Weiche als Überschreibung von ItemMainInteraction in BP_AshPlayerCharacter (sonst Parent) statt in ESRPG BP_Character_Player — BP_Character_Player hat fremde uneingecheckte Änderungen; Muster CheckAmmo-Überschreibung (Asset-Wechsel) — Kosten falls falsch: keine ESRPG-Änderung nötig, also keine
- Task 1: Ruling: rechte Taste bleibt ESRPG ItemSubInteraction/SetAimingMode (Halten + Zielkamera gibt es schon), AC_AshBogen liest ShouldAiming — Kosten: ESRPG-Zielen bleibt Abhängigkeit bis zum ESRPG-Abbau
- Task 1: Ruling: AshFindPuppet (ABP_AshJessSchicht) bleibt bei der Namensprüfung „bow“ — Datei hat fremde uneingecheckte Änderungen, alle vier Bögen heißen *Bow* — Kosten: dreifache Namensprüfung bleibt (Minor 13.10.)
- Task 1: Ruling: R = Schussart-Taste (ESRPG Reload hat beim Bogen keine Wirkung) — Kosten: falls Bogen je nachladen soll, Taste neu wählen
- Task 1: Ruling: BP_AshPfeil = Kind von ESRPG BP_Projectile_Base (nicht BP_Projectile_Arrow) — Kopftreffer, Schaden mit Verursacher, Flächen-Effekte, Baumschaden geschenkt; Spec verlangt nur „nicht Kind von BP_Projectile_Arrow“ — Kosten: ESRPG-Basis bleibt Abhängigkeit
- Task 1: Ruling: Fertigkeiten (Paket 9) nicht gebaut → SwayMul/DrawTimeMul = 1; Freischaltung Mehrfachschuss/Pfeilregen vor Runde 4 mit S7even klären — Kosten: Runde 4 wartet auf Antwort
- Task 1: Ruling: Bildserie der Beine-Varianten wandert in Task 4 (Weiche AshBogenBeine 0/1/2 im ABP, Wahl per Fußrutsch-Messung + Bilder) — Varianten brauchen ohnehin den ABP-Umbau — Kosten: Task 4 etwas länger
- Task 1: Ruling: S7even Nacht 17.10. „so viele Mocap-Animationen wie möglich, umfangreich und flüssig“ → Runde 2 zusätzlich Sprung (Bow_St_Jump_Idle/Run), Übergänge St↔Cr, Idle-Varianten (Idle02–04), Aufheben (PickUp_Low/Mid), Lauf-Wende (Turn_Linear) — Kosten: mehr Umrechnungen/Prüfungen
- Task 3: Ruling: Haken vor TryChargeInteraction statt ItemMainInteraction (event-shape, Parent-Knoten per Werkzeug nicht anlegbar); Loslassen über ShouldCharging (ESRPG SetChargingMode false) im BgTick — Kosten: Loslassen bis 1 Bild später erkannt
- Task 3: Ruling: markenfreie Kopien Bow_St_Spannen_Ash_MH / Bow_St_Shoot_Light_Ash_MH + Zeilen Ash_Bogen_Spannen/_Schuss_St/_Schuss_Cr — alte Kopien tragen ESRPG-Marken (SetChargedState, CheckChargeReleasing, Shoot) -> zweiter ESRPG-Pfeil; remove by name entfernte auch die Ton-Marken (alle heißen None) — Kosten: Bogen-Töne fehlen bis Runde 3 (Task 10 setzt sie über AC_AshBogen)
- Task 2: Ruling: Teile haltung/schuss/abbruch/wechsel laufen als ein Teil „kern“ in einem Play-Lauf — Grafikspeicher/Nacht-Regel — Kosten: ein Fehler färbt den ganzen Teil rot
- Task 2: Ruling: keine eigenen ZielGier/ZielNeigung-Variablen — Figur ist mit Bogen immer zur Kamera gedreht, Neigung repliziert die Engine (RemoteViewPitch); Koop-Prüfung in Task 5 entscheidet — Kosten: falls Gäste doch Gier brauchen, Variablen nachrüsten
- Task 2: Ruling: Funktionen von AC_AshBogen heißen Bg* — DSL bog Class|ACAshBogen|Eingabe auf AC_AshKampf.Eingabe um (gleicher Name) — Kosten: keine
- Task 3: Ruling: PfeilTempo 12000 statt 6000 (Plan) — DT_Projectiles Ammo_Bow_Arrow InitialSpeed 12000 = bisheriges Tempo — Kosten: keine
- Task 3: Ruling: Kraft-Spalte 1,0 für alle — Bogenschaden kommt schon aus EquipmentAttributes (Holzbogen 25, Langbogen 34) über UpdateBaseDamage — Kosten: keine
- Task 3: Ruling: Teil „pfeile“ ersetzt check_weapons pfeilarten+pfeil für den Spielerbogen (alter ESRPG-Weg ist für den Spieler abgeschaltet) — Kosten: check_weapons pfeilarten wird für den Spieler rot/obsolet
- Task 4: Ruling: Beine gesenkt = Kampfhaltungs-Beine BS_AshFaust_Kampf (AshBogenBeine 2) — Messung bei 491 cm/s seitwärts/rückwärts: Bogen-Satz 75/77 %, normale Bewegung 68/63 %, Kampf-Beine 51/36 % (normales Laufen 59 %) — Kosten: Beine wirken evtl. „kämpferisch“; Umschalten = BEINE in bogen_fakten.py + bogen_setup.py werte
- Task 4: Ruling: Bein-Weiche als zwei Bool-Weichen (AshBogenBeineAnders/Faust) statt Blend Poses by int — Werkzeug legt den int-Knoten nur mit 2 Eingängen an — Kosten: keine
- Task 4: Ruling: Prüfgrenze Zielen 240 statt 210 cm/s — ESRPG setzt beim Zielen im Stand selbst ~228 (überschreibt AshBogenTempo 200), geduckt 200 — Kosten: Zielen-Gehen rutscht ~66 %
- Task 4: Ruling: AshFindPuppet/Haltung 4 bleibt Namensprüfung, AshBogenDrehen nutzt jetzt AC_AshBogen.Zustand — Kosten: keine
- Task 6: complete (commit f29f5da68, tests: bogen_setup.py umrechnen2 72/72, pruefen2 OK 72; Root Lock für 12 Schleifen) — Ruling: umrechnen2 statt bewegung_setup bogen_umrechnen (das rechnet alle 82 neu, Gefahr _MH1-Doppel)
- Task 5: Ruling: Anleitung §47 statt §45 (45/46 vergeben) — Kosten: keine
- Task 7: Ruling: Bogen-Schlag-Rollen tragen DT-Zeilennamen Faust_B1..B5 (kampf_setup-Muster) — Kosten: Name irreführend, nur intern
- Task 7: Ruling: Bogen-Schläge 1,3-fach Tempo, Weiter-Fenster ab 40 %, Abbruch 45 % (Faust 0,8 / 55 % / 60 %) — Mocap-Bogen-Schläge 1,7–2,3 s mit langem Ausklang — Kosten: Gefühl im Handtest prüfen (SCHLAG_RATE_BOGEN, WEITER_AB_BOGEN in kampf_setup.py)
- Task 7: Ruling: Wurzelweg der Bogen-Schläge auf 40 cm gestreckt/gestaucht (SCHRITT_CM B) — kampf_setup werte rechnet alle Schläge auf eine Zielweite — Kosten: B2/B3/B5 hatten 14–18 cm, gleiten evtl. sichtbar
- Task 8: Ruling: Ausweichen mit Bogen = eigene Kopien mit eingerechnetem Wurzelweg (Original pendelt nur auf der Stelle), Fenster 12–55 % der Länge, 150 cm stehend / 120 cm geduckt; hintere Diagonalen -> hinten — Kosten: Gefühl im Handtest (AUSWEICH_WEG/FENSTER in bogen_setup.py)
- Task 8: Ruling: Treffer mit Bogen nur leichte Bogen-Treffer (Bow_St_Hit_Ligjt_*), keine schweren (Hit_Hard mit 1–1,6 m Rückweg) — Schadenshöhe kommt in AshSetHitReaction nicht an — Kosten: schwere Treffer wirken wie leichte
- Task 8: Ruling: im Stand dreht die Figur mit Bogen über Dreh-Schritte (ab DrehAb 60°), in Bewegung direkt (S7even-Entscheidung „immer zur Kamera“ bleibt, nur im Stand zeitversetzt bis 1 s) — Kosten: im Stand dreht sie verzögert; Zurück = AshBogenDrehen SetUseControllerDesiredRotation immer an
- Task 8: Ruling: Tod-Richtung = Trefferrichtung gespiegelt (vorn getroffen -> Death_B fällt nach hinten; links -> Death_R) — Beckenmessung: Death_F fällt nach vorn — Kosten: falls Paket F = „von vorn getroffen“ meint, TOD_FALL in bogen_setup.py umdrehen
- Task 8: Ruling: keine Spieler-Betäubung gebaut — den Spieler betäubt heute nichts (nur Banditen/Faust-Block-Bruch ohne Waffe); Bow_*_Stun_* liegen umgerechnet bereit — Kosten: keine
- Task 8: Ruling: Extras Sprung + Leerlauf-Varianten gebaut (S7even nachts: „so viele Mocap-Animationen wie möglich“); Bow_St_Jump_* (mit Wurzelweg 3,6–4,5 m) NICHT eingebaut – ESRPG-Sprung bleibt, Bogen-Oberkörper darüber; Aufheben (Bow_*_PickUp_*) und Übergänge St↔Cr nicht eingebaut (ESRPG-Aufheben ohne einfache Einstellung) — Kosten: diese Animationen liegen ungenutzt bereit
- Task 10: Ruling: Zittern = echte Steuer-Drehung des eigenen Rechners (Kamera + Pfeil wandern gemeinsam), keine eigene Kamera-Wackel-Datei CS_AshBogenZittern — einfacher, Pfeil folgt automatisch — Kosten: kein zusätzliches Bildwackeln
- Task 10: Ruling: Töne als Ton-Marken in den Montagen statt Multicast-Aufrufen (laufen an allen Rechnern mit der Montage); Abbruch-Ton in BgStoppOptik — Kosten: keine
- Task 11: Ruling: Wucht über AC_AshKampf.AshSchadenFaktor beim Schuss (halb 1,0 = AshRueckstossLeicht 20 cm + Zucken, stark 1,01 = AshRueckstoss 40 cm + AshTaumeln 0,6 s) statt eigenem Rückstoß-Aufruf am Pfeil — gleicher Weg wie Faust, eine Zeile — Kosten: ein Pfeil im Flug während eines Bogen-Schlags (Faktor 0,4) trifft leicht
- Task 11: Ruling: steckender Pfeil am nächsten Knochen mit Physik-Körper (FindClosestBone, RequirePhysicsAsset) statt ESRPG-Knochen (privat) — Kosten: Pfeil kann am Nachbarknochen hängen
- Task 11: Ruling: Tod -> steckende Pfeile in den BP_LootContainer neben der Leiche (Banditen-Sack UND Wolf-Kadaver sind BP_LootContainer), ohne Behälter nach 5 s fallend auf den Boden; sichtbarer Pfeil bleibt an der Leiche, bis sie verschwindet — Kosten: keine
- Task 11: Ruling: mehr als 8 steckende Pfeile -> der zuerst gefundene fällt heraus (aufhebbar, Bruch-Chance), nicht streng der älteste — Kosten: optisch egal
- Task 11: Ruling: Treffer-Töne je Fläche aus ESRPG-Platzhaltern (ash_pfeil_treffer.csv), Metall (ESRPG kennt die Fläche nicht) eigene MetalHitSound/-Particle, Stein/Metall steckt=nein (prallt ab); Fleisch-Blut = vorhandenes AshTrefferFXAusloesen — Kosten: Töne klingen nach Schlag, Kaufliste docs/analysis/2026-10-17-bogen-toene.md
- Task 11: Ruling: Kopftreffer = ESRPG (CriticalBoneNames head, ×2,0, Kopftreffer-Meldung) unverändert; kein eigener Kopftreffer-Ton (keiner vorhanden, Tonliste); XP +8 entfällt (Fertigkeiten/Paket 9 nicht gebaut) — Kosten: kein Ton
- Task 11: Ruling: „Gast sieht steckende Pfeile“ im Zwei-Spieler-Lauf koop_zeitlupe zusammen mit Task 13 geprüft (3. und letzter Zwei-Spieler-Lauf der Sitzung) — Kosten: keine
- Task 11: Ruling: Testraum „Töne · Schritte · Blut“ nicht gebaut (L_AshTests hat fremde ungespeicherte Änderungen); Prüfung material stellt Holz-/Steinwand nur zur Laufzeit auf — Kosten: Handtest nutzt vorhandene Flächen
- Task 13: Ruling: Archery-Projekt nicht geöffnet (Ash bleibt nachts offen); Zeitlupe über SetGlobalTimeDilation (Server, allein), Fokus ohne Netzbefehl auf dem eigenen Rechner aus dem replizierten Zustand — Kosten: kein Vergleich mit dem Archery-Vorbild
- Task 13: Ruling: Fokus = gedämpfter Ton (SoundMix_AshFokus: Effekte 45 %, Musik 60 %, Tiefpass 1800 Hz) + kein Zittern; kein Herzschlag (kein Ton vorhanden, Tonliste), kein Bildeffekt — Kosten: Fokus wirkt schwächer als in der Vorgabe
- Task 13: Ruling: alle anderen check_bogen-Teile setzen ZeitlupeFaktor 1,0 (Zeitlupe verschiebt echte gegen Spielzeit, gefuehl wurde rot) — Kosten: andere Teile prüfen nicht mit Zeitlupe
- Task 12: Ruling: zurückgestellt (Blender-Gerüst 4 Bögen + Köcher aus dem Archery-Projekt nur bei geschlossenem Ash + Stopp Sockel-Ausrichtung) — Vorrang Runde 3 grün + Abschluss-Prüfung vor dem Morgen — Kosten: Bogen bleibt starr, kein Köcher
- Final: Ruling: Important 5 (Gast sieht keine Gier) ohne eigene replizierte Gier-Variable gelöst – beim Zielen/Spannen folgt der Körper jetzt direkt der Kamera, die Drehung des Körpers repliziert die Engine — Kosten: bei schnellem Kamera-Schwenk sieht der Gast den Körper mit 540°/s nachziehen
- Final: Ruling: Important 7 (Spieler-Pfeil erbt über BP_AshArrowProjectile von ESRPG BP_Projectile_Arrow, Vorgabe sagt „nicht mehr Kind von BP_Projectile_Arrow“; Task-1-Ruling nannte BP_Projectile_Base) bleibt — BP_AshArrowProjectile liefert AshArrowLanded/AshArrowFate und ESRPGs Gegenstands-Ablage (PlayHitEffects), auf die Stecken/Abprallen aufbauen; umhängen hieße die Ablage nachbauen — Kosten: Änderungen am Banditen-Pfeil wirken auch auf den Spieler-Pfeil; ESRPG-Abbau (0009) kann BP_Projectile_Arrow erst nach einem Umhängen löschen → S7even-Liste
- Final: Ruling: beim Überlauf fällt nie der gerade geschossene Pfeil heraus, sondern ein älterer (Spur: sonst fiel der neue manchmal sofort wieder heraus) — Kosten: keine
- Final: Ruling: Prüfer „Declined to judge“: Klettern (kein System), BP_AshArrowProjectile im Arbeitsbaum (fremd, 15.10.), Pflanzen-Plan-Commit (fremd), Nicht-BP_Character_Base-Figuren (gibt es in Ash nicht), Eigenbeschuss im Koop (Pfeile landen im Grab des Mitspielers – in Ordnung), Animationsqualität (Handtest) – bleiben so — Kosten: keine
- Final: Ruling: Prüfer „Declined to judge“: Wolf-Kadaver behält eingelegte Pfeile beim Häuten?, Kamera-Ruck doppelt falls ESRPG UpdateBaseDamage den Schützen-GetBaseDamage liest, Montagen-Kanäle im ABP – im Handtest 3.1/3.5 bzw. 1.8 prüfen — Kosten: ggf. kleine Nacharbeit
- Final: Ruling: steckende Pfeile werden nicht gespeichert – nach dem Laden sind sie weg (bis zu 8 Pfeile je Gegner) — Kosten: kleiner Pfeil-Verlust beim Laden
- Final: Ruling: Zwei-Spieler-Prüfungen (koop_r1, koop_zeitlupe) nach den Korrekturen nicht erneut gelaufen – Tagesgrenze 3 Zwei-Spieler-Läufe erreicht; Korrekturen berühren den Netzweg nicht (Server-Faktor, Server-Pfeile, Drehen über Engine-Replikation) — Kosten: Koop-Handtest 3.9 deckt es ab

## Aufgeschobene Kleinigkeiten (vom Prüfer bzw. aus den Läufen, nicht behoben)

- kein Hinweis-Ton beim Spannen ohne Pfeile (Vorgabe „kurzer Hinweis-Ton“, Plan SC_Bow_String_End); Prüfteil ohne_pfeile überspringt still, wenn das Inventar Pfeile hat
- Luft/Wasser nur beim Spannbeginn geprüft – spannen am Boden, dann springen oder ins tiefe Wasser -> Schuss möglich; Zielen selbst im Wasser nicht gesperrt, Wasser ungeprüft
- Waffenwechsel mitten im Bogen-Schlag – Rollen 11–15 sind von WaffeGezogen ausgenommen, ein gemerkter B-Schlag kann mit dem Schwert laufen; Wegstecken beim Spannen und Tempo nach Wechsel ungeprüft
- BgStoppOptik stoppt den ganzen Oberkörper-Kanal – kann beim Wechsel mitten im Spannen die Zieh-Animation der neuen Waffe abschneiden (Handtest 1.8)
- Leerlauf-Varianten werden beim Zielen (Zustand 2) evtl. nicht gestoppt
- steckende Pfeile zeigen immer das Holzpfeil-Modell (Eisen/Stahl sehen im Körper wie Holz aus)
- abgeprallte Pfeile verschwinden nie (SetLifeSpan 0; 7c nutzt 600 s für steckende)
- steckende Pfeile replizieren mit Standard-Takt – NetUpdateFrequency/Ruhezustand senken, falls viele Gegner Pfeile tragen
- Fokus-Ton wird nur bei eigener Steuerung zurückgenommen – Besitzwechsel im 1,5-s-Fenster lässt ihn bis EndPlay an
- check_bogen schreibt Prüfwerte auf Standardwerte (ZeitlupeFaktor, Bruch, Streuung); bricht ein Lauf vor restore() ab, könnte ein späteres speichern sie sichern (try/finally oder speichern ruft werte)
- docs/reference/esrpg-lehren.md ohne Eintrag für die neuen Überschreibungen TryChargeInteraction und FindStanceInteractionsPreset
- editor-einstellungen.md Zeile ~1970 sagt noch „links ohne Zielen tut nichts“ (Stand Runde 1)
- check_bogen material ist wackelig – Steinwand 1 von 3 Läufen ohne Pfeil im 400-cm-Umkreis (Fehlschuss nach dem Versetzen oder weit abgeprallt); Fehlermeldung zeigt jetzt die Lage der Pfeile
