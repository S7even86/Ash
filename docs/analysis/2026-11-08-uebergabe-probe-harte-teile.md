# Übergabe: Probe der harten Teile (H:\ASH)

Datum: 08.11.2026 · Entschieden von S7even am 08.11.: Die Probe kommt vor U4b · Bezug: [Streitgespräch](2026-11-08-umps-gegen-esrpg-streitgespraech.md), [Übergabe U4b](2026-11-07-uebergabe-u4b-menues.md)

## Worum es geht
Das Streitgespräch hat ergeben: Was Ash ausmacht, ist in H:\ASH noch nicht belegt, nämlich der wuchtige Nahkampf und die Kleidung, die sich am MetaHuman sichtbar ändert. Die Probe zeigt in 1–2 Tagen, ob beides ohne Neubau auf die UMPS-Grundlage umzieht. Fällt sie durch, entscheidet S7even neu, ob Ash bei UMPS bleibt. Beide Wege sind dann offen, ein Mischbetrieb nicht.

## Stand
- H:\ASH bis 416e71d. Die Handtests von U4a ([Seite](https://claude.ai/artifact/RX8K2QyLhPUvAp8MRy7r3Y)) und der QA-Nachbesserung (`docs/tests/2026-11-07-qa-handtest.md`) müssen bestanden sein. Vorher startet die Probe nicht (Regel: kein neues Bau-Kapitel ohne Handtest).
- Nahkampf in G:\Game: `Ash/Content/Ash/Systems/Combat/AC_AshKampf.uasset`, Aufbau `Tools/archiv-altes-ash/add_kampf.mjs`, `Tools/archiv-altes-ash/kampf_setup.py`, `Tools/archiv-altes-ash/schwert_kampf.py`. Berichte: [Schwert Teil 2](../archiv/vor-umps/analysis/2026-10-23-schwert-teil2-nachtbericht.md), [Powerful Sword](../archiv/vor-umps/analysis/2026-10-25-schwert-ps-bericht.md).
- Kleidung in G:\Game: `Tools/archiv-altes-ash/kleidung_setup.py`, `Tools/archiv-altes-ash/add_kleidung.mjs`, `Tools/archiv-altes-ash/check_kleidung.py`, Umbinden in Blender `Tools/blender/kleidung_umbinden.py`. Gedächtnis: kleidung-kapitel.
- UMPS-Figur: `ABP_Human` mit State Machines, kein Motion Matching. Der UMPS-Nahkampf und die Kleidung laufen über das UMPS-Inventar.

## Was der nächste Chat zuerst tut
1. STAND und diese Übergabe lesen. Prüfen, ob die Handtests von U4a und der QA-Runde bestanden sind. Wenn nicht: S7even fragen.
2. **Nur lesen (halber Tag):** Wo hängen in H:\ASH Schwert, Treffer, Schaden und das Anziehen von Kleidung? Wo würde `AC_AshKampf` andocken? Ergebnis als kurze Liste.
3. **Nahkampf:** `AC_AshKampf` mit den nötigen Animationen nach H:\ASH holen und an die UMPS-Figur und den UMPS-Schaden hängen. Ziel der Probe: Kombo, schwerer Schlag, Block und Parade mit dem Schwert, Kamerastoß beim Treffer.
4. **Kleidung:** ein Leinenstück und die Unterhose am UMPS-MetaHuman, beim Anlegen sichtbar gewechselt, nach Laden noch da.
5. **GASP nur ansehen:** Aufwand schätzen, ob Motion Matching auf `ABP_Human` geht. Nichts bauen. GASP kommt vor M2 (S7even 08.11.), die Schätzung geht in die Roadmap.
6. Koop mit zwei Fenstern (Listen Server), Platz auf der Testkarte, Handtest-Seite mit Urteils-Knöpfen.

## Regeln
- Bestanden heißt: Nahkampf und Kleidung laufen bei beiden Spielern ohne Umbau des UMPS-Kerns außerhalb weniger eingehängter `Ash*`-Funktionen (wie in U4a).
- Durchgefallen heißt: Es braucht einen Neubau von Figur, Schaden oder Inventar. Dann aufhören und S7even berichten, nicht weiterbiegen.
- Höchstens 2 Bautage. Danach Zwischenstand an S7even, auch wenn nicht fertig.
- Fallen aus U1–U4a beachten (Gedächtnis umps-wechsel). Keine Paket-Namen im Projekt.

## Offene Fragen an S7even
Keine. Entschieden 08.11.: Tor M1 nach rund 21 Bautagen ab M0, GASP vor M2.

## Aus STAND übernommen (09.11.2026)

- **Streitgespräch UMPS gegen ESRPG (08.11., ohne Editor):** UMPS bleibt, G:\Game bis M2 Rückfall. **Probe der harten Teile (Nahkampf, Kleidung, 1–2 T) kommt vor U4b (S7even 08.11.)**, [Übergabe](analysis/2026-11-08-uebergabe-probe-harte-teile.md). GASP kommt vor M2, Tor M1 nach rund 21 Bautagen ab M0, ohne nachträgliche Umstellungen (beides S7even 08.11.) ([Bericht](analysis/2026-11-08-umps-gegen-esrpg-streitgespraech.md)).
