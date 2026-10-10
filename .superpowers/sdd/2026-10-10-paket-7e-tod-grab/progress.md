# SDD ledger — plan: docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md
Ruling: Vorab-Prüfung (Task 1) vorab auf Zweig paket-7c, ohne Zwei-Spieler-Messungen (Rechner-Schonung 10.10.) — Kosten: Messung (f) folgt beim Bau.
Task 1 (Teil 1): Ruling: Vorab nur ohne Play – (c)(e)(f)(g)(i) und Zwei-Spieler-Messung beim Bau; Task 1 NICHT abgeschlossen — Kosten: Sitzung 1 des Baus beginnt mit dem Rest.
Task 1: Fund: ESRPG weckt über BPI_RespawnPoint (BP_Building_Bed) schon am eigenen Bett auf – Empfehlung CheckPlayerIsOwner_BPI überschreiben statt Figur zu versetzen.
Task 1: Fund: Grab-Zeitablauf = DestroyTime des BP_LootContainer; Austragen über Destroyed statt AshCheckEmpty.
Task 1: Ruling: Teil 2 ohne Handarbeit (S7even 10.10.: „Ich mache nix“) – Strahl/Ziel automatisch gelesen statt von Hand; Skill unreal-mcp nicht geladen (MCP-Weg über Tools/mcp_call.mjs bekannt) — Kosten: keine.
Task 1: Ruling: (c) ohne Wegwerf-Kind – Überschreiben per add_function_graph ist zweimal bewiesen (CheckBlocking, DoesIgnoreSaveLoad_BPI) — Kosten: falls eine der sechs Funktionen doch nicht geht, merkt es Task 2/4 beim Kompilieren.
Task 1: Weg A; Eigenbeschuss heute ja (100->90); Strahl trifft Schlafende nicht -> Plan-Rückfall in Task 4; DestroyTime 3 Tage = 10800 s; AfterRespawnDelay 0,0.
Task 1: complete (commit a02bf4d7a, Messung ASH-SPIKE7E PASSED)
Task 2: Ruling: MakeDeathLoot ist ereignisförmig -> Inhalt in AshMakeDeathLoot, Ereignis MakeDeathLoot verdrahtet (wireEvent) — Kosten: keine.
Task 2: Ruling: kein DropUsableItem (DSL wählt die Human-Fassung; Ding in der Hand liegt in der Schnellleiste und kommt so ins Grab) — Kosten: Gegenstand in der Hand fällt nicht mehr lose neben die Leiche (gewollt).
Task 2: Ruling: Grab-Austragen über Ereignis Destroyed (AshUnregister) statt Dispatcher-Bindung (DSL kann CreateEvent nicht); ESRPG zerstört den leeren Sack beim Schließen selbst; deckt auch 3-Tage-Ablauf ab — Kosten: keine.
Task 2: Ruling: Grab ohne Physik, per Strahl auf den Boden unter der Figur (Sack flog 2,4 m weg) — Kosten: keine.
Task 2: Ruling: GraveDays 3 -> DestroyTime aus DayLengthMinutes (10800 s) beim Setup — Kosten: bei geänderter Tageslänge Setup erneut laufen lassen.
Task 2: Ruling: Ausrüstung zurück per TryAddItem je Stück (TryAddItems will STR_Item); Zwischen-Arrays AshTmpItems/AshDeathItems; Bool-Knoten ohne „b“ (SetAshHasGrave) — Kosten: keine.
Task 2: Hinweis: BP_AshPlayerCharacter hatte schon vor der Sitzung eine gespeicherte fremde Änderung – mit committet (im Commit vermerkt).
Task 2: complete (commits a02bf4d7a..61511f728, tests: check_tod_grab grab → PASSED, check_tod_zweimal → PASSED)
Task 3: Ruling: Plan-Weg (nach Wiedereinstieg versetzen) statt Vorab-Empfehlung CheckPlayerIsOwner_BPI – Plan ist erprobt formuliert, Prüfung gleich — Kosten: kurzer Sprung nach dem Aufwachen sichtbar möglich (Handtest).
Task 3: Ruling: CheckWakeSpot/RefreshNewestGrave mit IsValid statt IsValidClass(GetClass) – abgebaute Schlafrolle hatte noch gültige Klasse (RED: AshWakeKind 2 statt 0) — Kosten: keine.
Task 3: Ruling: check_sleep_fade stellt PlayNetMode ListenServer + 2 Spieler selbst und zurück (rot nur wegen S7evens Standalone) — Kosten: keine.
Task 3: Hinweis: Zwei-Spieler-Läufe dieser Sitzung jetzt 5 (Wolf koop, Spike, 3× Schlaf) – über der Regel 3; Grafikspeicher stabil 7,8 GB.
Task 3: complete (commits 61511f728..80332ff0e, tests: aufwachen → PASSED, grab → PASSED, check_sleep_fade → PASSED)
Task 4: Ruling: Bauteil AshDowned muss repliziert sein (set_is_replicated am Figur-Template) – sonst kam bDowned beim Mitspieler nie an (RED: Aufhelfen fehlte) — Kosten: keine.
Task 4: Ruling: Liegend-Zustand anderer Figuren über BP_AshPlayerCharacter.AshIsDowned (DSL kommt nicht an die Variable einer anderen Instanz derselben Klasse) — Kosten: keine.
Task 4: Ruling: Mesh-Sichtkanal-Zeile in OnRep_bDowned NICHT eingebaut – Messung im Vorab zielte über die liegende Figur (nicht aussagekräftig); Aufheben läuft über Abstand, nur der Hinweistext hängt am Strahl -> Handtest — Kosten: Hinweis „Aufhelfen (E halten)“ evtl. unsichtbar.
Task 4: Ruling: check_combat und check_sleep_fade stellen 2 verbundene Fenster selbst (S7evens Standalone ließ sie scheitern); check_combat 1× Zeit-Wackler (bekannt), 2. Lauf grün.
Task 4: complete (commits 80332ff0e..3581f0b2c, tests: boden (2 Spieler) → PASSED, check_tod_zweimal → PASSED, grab → PASSED, check_combat → PASSED (2. Lauf))
Task 5: Ruling: RED aus der Vorab-Messung (Eigenbeschuss 100->90) statt eigenem Lauf; boden nicht erneut (ChangeHealth-Weg ohne Spieler-Verursacher unverändert, eigenbeschuss-Gegenprobe zeigt ihn) — Kosten: ein 2-Spieler-Lauf gespart.
Task 5: complete (commits e8a05d514..839e2c841, tests: eigenbeschuss → PASSED (100->100, ohne Verursacher 100->80), grab → PASSED)
Task 6: Ruling: Funktionstexte NICHT doppelt – Änderungen direkt in add_windows2/add_hud/add_windows, add_tod_grab.mjs anzeige liest sie (PLAN_ONLY-JSON bzw. Template-Auswertung) und schreibt nur diese Funktionen — Kosten: Quellskripte müssen lesbar bleiben (Kopf-Marker).
Task 6: Ruling: Entsättigung (AddBlend an die Kameras) zurückgestellt – AddorUpdateBlendable ist in der DSL mehrdeutig (Sonderknoten), nur Optik — Kosten: Bild beim Tod evtl. weiter nicht grau (Handtest/Politur).
Task 6: Ruling: select mit 3 Zweigen gibt es nicht -> verschachtelt (== kind 0/1).
Task 6: Fund+Fix: SetWakeSpot griff bei Schlafen ohne Bett auf leeren Spot zu (check_hud „Accessed None … Spot“) -> IsValid; danach Schritte boden eigenbeschuss anzeige wiederholt.
Task 6: Ruling: check_hud/check_windows mit S7evens Standalone rot (keine verbundenen Fenster) – mit ListenServer (vorübergehend, zurückgestellt) grün; Skripte selbst nicht geändert — Kosten: keine.
Task 6: complete (commits 839e2c841..88e1855de, tests: anzeige → PASSED, aufwachen → PASSED, check_windows2 → PASSED, check_hud → PASSED (ListenServer), check_windows → PASSED (ListenServer), check_tod_zweimal → PASSED)
Task 7: Ruling: Netzprüfung auf dem Wolfsfeld (167 m, > 150 m Netz-Sichtweite) statt 300 m (dort kein Boden).
Task 7: Ruling: Tod des Gasts nicht per Python-Expire, sondern über den Blueprint-Zeitgeber (30 s) – Death(Client) aus Python-Aufrufen kommt nie an (gemessen: Death_Client lokal zeigt den Bildschirm) — Kosten: Prüfung 30 s länger.
Task 7: Ruling: Annahmen-Punkt 8 im Handtest entfällt (Annahmen am 10.10. auf der Annahmen-Seite bestätigt); dafür Punkte zu Entsättigung, Aufhelfen-Hinweis, Sprung beim Aufwachen, 3-Tage-Grab.
Task 7: Gesamtprüfung: grab, aufwachen, anzeige, boden, eigenbeschuss, netz, check_tod_zweimal (mit S7evens Einstellung), check_windows2, check_hud, check_windows, check_combat, check_survival, check_sleep_fade → PASSED.
Task 7: OFFEN: check_bandits ausholen rot – Bandit schlägt nur 1× in 10 s (Ziel = Spieler, 1,3 m, Spieler lebt); fuesse/pfeile einzeln grün (im Gesamtlauf rot = Lauflänge). Ursache ungeklärt (7d-Fraktion? 7e ChangeHealth-Kopie ist inhaltsgleich zum Original).
Task 7: complete (commits 681c7bca8..2fb2af273, tests siehe oben; ausholen offen)
Final review: Agent (frisch), 0 Critical, 5 Important, 8 Minor; Bandit-ausholen laut Prüfer zu ~10 % 7e, eher SpreadTick-Ring/Karte/Einstellung (offen).
Final: fixed Startpunkt-Knopf mit altem Ort — aufwachen screen_start RED („Startpunkt im Tal“) → GREEN. Commit da79a11fa
Final: fixed Handtest S7even: Schnellleiste doppelt (Leiste + Grab) — grab „Schnellleiste ohne die Grab-Sachen“ RED (Torch, Bandage) → GREEN
Final: fixed Aufwachen in der Wand — ESRPG GetRespawnTransform_BPI des Betts statt 1 m daneben; aufwachen GREEN (121/160 cm)
Final: fixed Aufhelfen bei Netz-Spitzen — PingTimeout 1,0 s; boden GREEN
Final: fixed setup-Skripte speichern fremde Änderungen — setup_bandits speichert die Spielerfigur nicht mehr
Final: Ruling: Ausrüstung bei Verbindungsabbruch zwischen Tod und Aufwachen — gehört zu Paket 8 (PlayerState speichern/laden) — Kosten: in der Zeit bis Paket 8 kann ein Gast bei Abbruch seine Ausrüstung verlieren.
Final: minor (fixed nebenbei): Expire nur aus dem Liegen; ServerTick ohne Accessed None; fromSource bricht bei fehlendem Anker ab.
Final: minor (deferred): Grab-Lebensdauer in Echtzeit (Schlafen verkürzt nicht); Helfer nach eigenem Tod kann pingen; PIE-Einstellungen nur bei sauberem Ende zurück; add_paket6 überschreibt StartSleep (nur Kommentar); Linetrace ohne Ignorierliste (bIgnoreSelf reicht).
Handtest S7even 10.10.: Am Boden steht die Figur (keine LogoutAnim für MetaHuman) -> Animations-Kapitel.
Handtest S7even 10./11.10.: Helfer-Balken, Aufgeben (Leertaste 1,5 s) + Balken, tiefere Pfeile, kleinerer Sack, kein Doppel-Schwert – alle mit Prüfung RED → GREEN. Offen aus Handtest: Gegner-Lebensbalken/Lock-on noch ESRPG-Stil (w7d-9, alle Gegner), Liegen-Animation (Animations-Kapitel), w7d-6/7 „später“.
