# SDD ledger — plan: docs/superpowers/plans/2026-10-10-paket-7e-tod-grab.md
Ruling: Vorab-Prüfung (Task 1) vorab auf Zweig paket-7c, ohne Zwei-Spieler-Messungen (Rechner-Schonung 10.10.) — Kosten: Messung (f) folgt beim Bau.
Task 1 (Teil 1): Ruling: Vorab nur ohne Play – (c)(e)(f)(g)(i) und Zwei-Spieler-Messung beim Bau; Task 1 NICHT abgeschlossen — Kosten: Sitzung 1 des Baus beginnt mit dem Rest.
Task 1: Fund: ESRPG weckt über BPI_RespawnPoint (BP_Building_Bed) schon am eigenen Bett auf – Empfehlung CheckPlayerIsOwner_BPI überschreiben statt Figur zu versetzen.
Task 1: Fund: Grab-Zeitablauf = DestroyTime des BP_LootContainer; Austragen über Destroyed statt AshCheckEmpty.
Task 1: Ruling: Teil 2 ohne Handarbeit (S7even 10.10.: „Ich mache nix“) – Strahl/Ziel automatisch gelesen statt von Hand; Skill unreal-mcp nicht geladen (MCP-Weg über Tools/mcp_call.mjs bekannt) — Kosten: keine.
Task 1: Ruling: (c) ohne Wegwerf-Kind – Überschreiben per add_function_graph ist zweimal bewiesen (CheckBlocking, DoesIgnoreSaveLoad_BPI) — Kosten: falls eine der sechs Funktionen doch nicht geht, merkt es Task 2/4 beim Kompilieren.
Task 1: Weg A; Eigenbeschuss heute ja (100->90); Strahl trifft Schlafende nicht -> Plan-Rückfall in Task 4; DestroyTime 3 Tage = 10800 s; AfterRespawnDelay 0,0.
