# Nacharbeit Menüs – Anmerkungen S7even 08.10. (Nachmittag) zu den Nachtbildern

**U4b auf UMPS (S7even 05.11.2026):** Hauptmenü bleibt wie unten (Band links, Siegelbild, ganzes Bild ohne Zoom). Die Figur der UMPS-Lobby entfällt im Hauptmenü, Sitzungs- und Steam-Logik bleiben hinter der Hülle `W_LobbyMenu` (U4b-Schritte, Schritt 3); das gemeinsame Starten kommt als Lobby nach „Start“ (Koop unten).
**Koop für U4b (S7even 05.11.2026):** Beitreten (Reiter Freunde · Offene Welten · Code) und Eröffnen nebeneinander, danach die Lobby „Lager vor dem Aufbruch“ zum gemeinsamen Starten; Einzelheiten in den U4b-Schritten, Schritt 7. Ersetzt den leeren Koop-Kasten vom Oktober.
**Einstellungen für U4b (S7even 05.11.2026):** Vollbild wie die Spiel-Fenster statt Kasten über dem Siegelbild, Reiter oben wie der Fenster-Ring, Erklärung mit Vorschaubild, Tasten an den Knöpfen, neue Zeile „Lebensanzeige“; Einzelheiten in den U4b-Schritten, Schritt 6.
**Pause für U4b (S7even 05.11.2026):** altes Ash aufgeräumt (Band mit Liste und Gruppe, Tasten an den Einträgen, „Spiel läuft weiter“); U4b-Schritte, Schritt 5.
**Spielstände für U4b (S7even 05.11.2026):** Vollbild, Reiter Laden · Speichern, Liste links, großes Bild und Einzelheiten rechts; U4b-Schritte, Schritt 4.
**Ladebildschirm für U4b (S7even 05.11.2026):** Bild voll, Tipp unten mittig, drehendes Siegel statt „Loading“; U4b-Schritte, Schritt 8. Damit sind alle Menüs für U4b entschieden.

## Hauptmenü – „passt so, aber“
- **Siegelbild nicht herangezoomt:** Das Bild `T_AshMenu_Siegel` (1672×941) muss wie in der Vorlage `docs/concept-art/ash-startmenue-siegel-A-v1.png`
  vollständig zu sehen sein (ganzes Siegel mit Umgebung), kein Beschnitt/kein Zoom. Skalierung: Bild auf volle Höhe (1080 → Faktor 1,148,
  Breite 1919) einpassen; die Drift (Panner) so klein, dass nie ein Rand sichtbar wird (höchstens ±8 px, Scale 1,01 statt Crop), sonst Drift
  weglassen. Vignette bleibt. Band links 518 px liegt über dem dunklen linken Drittel des Bildes (so gestaltet).

## Stand 08.10. ~14:40 (S7even: „lass das alles erstmal bis hierhin, wir fixen erstmal alles“)
- Figurwahl: unverändert lassen („skip“). Pause: passt. Einstellungen, Koop, Slice-Ende: noch nicht gesichtet.
