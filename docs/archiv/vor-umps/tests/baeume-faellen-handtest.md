# Handtest: Bäume fällen (16.10.2026)

Für S7even. Alles gebaut und von den automatischen Prüfungen bestätigt – jetzt geht es ums **Ansehen, Hören und das Gefühl**.
Bitte zu jedem Punkt kurz „passt“ oder was stört. Einstellungen dazu: Anleitung `docs/anleitungen/editor-einstellungen.md` Abschnitt 46.

## Vorbereitung

- Karte **`L_AshTests_V2`** öffnen, **Hof 4 Rohstoffe**. Dort stehen die Test-Eiche (`Ash_Test_Eiche`) und 9 m daneben die Test-Fichte
  (`Ash_Test_Fichte`).
- Steinbeil und Stahlbeil liegen auf dem Waffen-Tisch in Hof 2 Waffen. Erst mit dem **Steinbeil** fällen, beim zweiten Baum mit dem **Stahlbeil**.
- Buche ansehen: `Content/Ash/Items/Resources/BP_AshTree_Beech_02` in den Hof ziehen. **Karte danach nicht speichern** (oder die Buche
  vorher wieder löschen) – die Testkarte hat noch Änderungen aus anderen Chats.
- Neu seit heute: echte Modelle. Eiche und Fichte sehen aus wie vorher, aber mit neuen Stümpfen; die Buche hat ein neues Modell.

## 1. Hiebe am stehenden Baum

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 1.1 | Eiche mit dem Steinbeil schlagen | Kerbe im Stamm wird alle paar Hiebe tiefer (4 Stufen). **Bekannt:** die Kerbe wirkt flach und hell (aufgemaltes Bild, kein echtes Loch). Reicht das so? | |
| 1.2 | dabei hinsehen | Baum zittert kurz, Blätter rieseln, Späne, Holz-Ton, Kamera-Stoß | |
| 1.3 | Hiebe zählen | große Eiche ≈ 15 Hiebe, junger Baum ≈ 5, Fichte ≈ 10. Zu viele, zu wenige? | |
| 1.4 | kurz vor dem Fall | Knarzen/Ächzen des Baums. **Bitte hinhören:** das Programm meldet für den Ton die Länge 0 – hörst du ihn überhaupt? Lautstärke ok? | |

## 2. Der Fall

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 2.1 | letzten Hieb setzen | Baum kippt **von dir weg** | |
| 2.2 | zusehen | Gefühl der **Fallgeschwindigkeit** (heute 2,4 s): zu schnell, zu langsam, passt? | |
| 2.3 | Aufschlag | Staub, Krone zerfällt in einer Blätterwolke, Äste (Stöcke) bleiben liegen, Stamm bleibt liegen, Stumpf steht. **Bekannt:** es gibt noch keinen echten Baumfall-/Aufprall-Ton – du hörst einen Platzhalter (tiefer gestimmter Holz-Treffer). Lautstärke? | |
| 2.4 | zweiten Baum fällen und dich **unter den fallenden Baum** stellen | du verlierst etwa ein Viertel der Gesundheit und wirst weggeschleudert. **Bekannt:** es gibt noch keine Hinfall-Animation, nur das Wegschleudern (kommt im Animations-Kapitel) | |
| 2.5 | Krone nach dem Aufschlag ansehen, bei Eiche, Fichte und Buche | Blätter weg, keine schwebenden Reste. **Entschieden: Äste weg – gebaut (17.10.):** Eiche, Buche, Kiefer und Tanne zeigen beim Aufschlag (unter Staub und Blätterwolke) einen kahlen Stamm aus Stamm-Stücken statt des Baums – Eiche, Kiefer und Tanne einen Eichen-Stamm, die Buche einen glatten Stamm (von dir gewählt). Die Fichte hat ihre Äste auf einem eigenen Material und zeigt ihren eigenen Stamm. Sieht der Wechsel gut aus? Passen Dicke und Länge? (Kiefer und Tanne stehen nicht auf der Testkarte und gehören nicht zur Slice-Auswahl; ihr Eichen-Stamm ist nur an der Eiche im Spiel geprüft.) Dann **dorthin laufen, wo die Krone lag**: keine unsichtbare Wand, nur der Stamm selbst ist fest | |

## 3. Stamm zerlegen und aufsammeln

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 3.1 | liegenden Stamm mit dem Beil hacken | Stamm wird in Stücken abgebaut (junger Baum 2, mittlerer 3, großer 4), jedes fertige Stück wirft Holz auf den Boden. **Bekannt:** dünne liegende Stämme trifft man evtl. nur mit Blick steil nach unten. Bitte prüfen, ob es mit dem neuen tiefen Werkzeug-Hieb jetzt auch flacher geht | |
| 3.2 | Holz und Äste mit **E** aufheben | Eiche und Buche geben **Hartholz**, Fichte **Weichholz** | |
| 3.3 | einen Stamm mit dem Stahlbeil zerlegen | Stahlbeil gibt doppelt so viel Holz je Stück. **Frage:** Das Steinbeil gibt wegen der Schadensschwankung manchmal auch doppelt (selten). Soll das Steinbeil **nie** doppelt geben? Dann setzen wir `GrundHolzschaden` auf etwa 19 | |
| 3.4 | auf den Stumpf schlagen | Stumpf bleibt immer stehen | |

## 4. Koop (zwei Spieler)

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 4.1 | mit zwei Fenstern spielen, einer fällt | beide sehen Kerbe, Fall, liegenden Stamm, Stumpf | |
| 4.2 | der Gast hackt ein Stück | beide sehen das Holz am Boden, jeder kann es aufheben | |
| 4.3 | Gast tritt bei, **während ein Baum gerade fällt** | **nicht automatisch geprüft** – fällt der Baum beim Gast sauber zu Ende oder springt er? | |

## 5. Speichern, Nachwachsen, Verrotten

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 5.1 | Baum halb fällen bzw. liegend speichern, über das **Hauptmenü laden** | **nicht automatisch geprüft** (die Prüfung speichert/lädt direkt): Kerbe, liegender Stamm, Reststücke wieder da? | |
| 5.2 | (dauert) | Nachwachsen: nach 1,5 Spieltagen Setzling, nach 3 Spieltagen großer Baum – nur wenn niemand in der Nähe ist und dort nichts gebaut ist. 1 Spieltag = 60 Minuten | |
| 5.3 | (zur Info) | Holz und Äste am Boden verschwinden nach **30 echten Minuten** ohne Spieler in der Nähe (**entschieden 16.10.**, keine Frage mehr) | |
| 5.4 | (zur Info) | Ein angefangener Stamm verschwindet nach 1 Spieltag. **Bekannt:** die Liste der Reste wird nicht gespeichert – nach dem Laden verschwinden alte Reste nach ESRPGs Regel (5 Minuten) | |

## 6. Äste, Holz am Boden, Totholz (17.10.)

Ort: Testfläche **„Wald“** auf `L_AshTests_V2`, Hof 4 Rohstoffe. Vorne je Baumart/Größe ein Baum mit blauem
Schild, davor eine Reihe Totholz (Tanne, Kiefer, 2 Kirsch-Stücke) und drei Äste. Der gemalte Mischwald (30 Foliage-Instanzen, seit 01.11.) steht im selben Hof westlich der Baumreihe: Schild „Gemalter Mischwald (Foliage)“, Prüfpunkt `V2_rohstoffe_Wald_P`.

| Nr. | Was tun | Worauf achten | Ergebnis |
|---|---|---|---|
| 6.1 | Vor einem Ast **E** drücken | 1–2 Stöcke im Inventar, Ast weg. Sehen die Äste am Boden echt aus? Auch im gemalten Wald einen Ast aufheben | |
| 6.2 | Ein Stück vom Totholz hacken, dann Holz vom Stamm einer Eiche fallen lassen (Inventar → wegwerfen) | Am Boden liegen **Holzscheite**: Weichholz hell, Hartholz dunkel. Passen die Farben? | |
| 6.3 | Totholz-Tanne mit dem Steinbeil ganz zerlegen | 3 Stücke, je Stück Weichholz am Boden, danach ist der Stamm weg. Trifft der Hieb gut, ohne steil nach unten zu schauen? Läuft man plausibel gegen den Stamm (nicht durch ihn, keine unsichtbare Wand)? | |
| 6.4 | Kirsch-Stücke und Kiefer ansehen und anhacken | Größe/Optik passend für „Totholz“? (Kirsch-Stücke sind dünn, nur 15 cm) | |
| 6.5 | (dauert) | Neues Totholz kommt nach 3 Spieltagen an derselben Stelle – nur wenn niemand in der Nähe ist | |
| 6.6 | Im gemalten Mischwald einen Baum anschlagen | Wird aus der Instanz der fällbare Baum (gleiches Aussehen)? | |
| 6.7 | Am **sonnigen Waldrand** stehen und die Schatten am Boden nah an den Bäumen ansehen | Projekt-Einstellung seit 17.10.: Wind-Schatten nur in Kameranähe neu zeichnen (`r.Shadow.Virtual.Clipmap.WPODisableDistance.LodBias=1`, 15–23 % schneller). Flackern oder springen nahe Schatten? | |

## Bekannte Lücken (zur Info, kein Fehler)

- Kerbe sieht flach/hell aus (aufgemaltes Bild am Stamm).
- Knarz-Ton: Länge wird als 0 gemeldet – bitte hinhören.
- Kein echter Baumfall-/Aufprall-Ton (Platzhalter).
- Keine Hinfall-Animation, nur Wegschleudern.
- Dünne liegende Stämme brauchen evtl. einen steilen Blick nach unten.
- Spätbeitritt während eines Falls und echtes Laden über das Hauptmenü sind nicht automatisch geprüft.
- Die Reste-Liste wird nicht gespeichert.
- Im Wald (Foliage) stehen bei der Buche noch die alten Buchen-Modelle; erst beim Näherkommen wird daraus der neue Baum. Wird beim
  Neubau des Tals angeglichen.

## Befunde

(hier nach dem Test eintragen)
