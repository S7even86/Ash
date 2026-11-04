# Handtest U2 „Aufräumen und übernehmen“

Projekt `H:\ASH`, Editor-Startkarte `L_AshTests`. Bericht: [U2](../analysis/2026-11-04-umps-u2-bericht.md). Urteile: passt / falsch / später.

Vorweg: Beim Play fragt Unreal jedes Mal nach, weil `BP_AIBase` einen Fehler aus dem Original-UMPS hat. Dann **„Play in Editor“** klicken.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Editor-Start | Editor öffnen. | `L_AshTests` ist offen, die Wüste ist da. Es stehen keine Autos, Strommasten oder Militärzelte herum. |
| 2 | Play, ein Spieler | Play drücken und „Play in Editor“ klicken. | Kein Willkommens-Fenster, unten kein „Developed by Dreamrise Studios“, keine roten Fehler im Bild. |
| 3 | Platz 1 Timber Wall | Vom Start nach vorn zum blauen Schild „1 Timber Wall“ laufen. | Schild und Werkbank stehen da. |
| 4 | Werkbank | An der Werkbank E drücken. | Die Werkbank öffnet sich, das Rezept „Timber Wall“ ist in der Liste. |
| 5 | Aufheben | Einen Stock oder ein Holzstück am Boden anschauen und mit E aufheben. | Der Hinweis erscheint, der Gegenstand landet im Inventar. Das prüft die umbenannte Interaktion. |
| 6 | NPC Joe | Zu Joe gehen und ihn mit E ansprechen. | Der Dialog öffnet sich mit Kamera und Text. Das prüft die umbenannten Dialog-Bauteile. |
| 7 | Pause | Esc drücken. | Das Pausenmenü öffnet sich ohne UMPS-Logo und ohne Werbung („PURCHASE UMSE“, Discord). |
| 8 | Koop | Play mit 2 Spielern, Net Mode „Play As Listen Server“. | Beide Spieler stehen in der Welt und sehen sich. Ein Stock, den der eine aufhebt, ist beim anderen weg. |
| 9 | Standalone | Play-Menü › „Standalone Game“. | Das Startbild zeigt Ash, der Fenstertitel heißt „Ash“. Die Lobby lädt, Start lädt die Spielwelt. Der Ladebildschirm zeigt keine Dreamrise-Tipps. |
| 10 | Kartennamen | Nur bestätigen: Die Karten heißen weiter `L_Lobby` und `L_Redirector` und liegen in `Ash/World/Maps`. Umbenennen erst mit den neuen Menüs in U4. | passt oder falsch |
