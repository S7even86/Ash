# Handtest Truhen (Kapitel 16, 31.10.)

Drei Truhen statt zwei (S7even 31.10.): klein aus Stöcken und Stroh für den Anfang (eigenes Blender-Modell `SM_AshChest_Small`, 10 Plätze, ohne Station, 12 Stöcke, 10 Stroh, 6 Fasern), mittel aus Holz (`SM_AshChest_Medium`, Warzone Nr. 138 ohne Metall, 20 Plätze, Werkbank, Holz 2, 20 Bretter, 4 Fasern), groß aus Hartholz und Eisen (Warzone `SM_Chest02` Nr. 139, 40 Plätze, Werkbank, Holz 4, 25 Hartholz, 6 Eisenbarren). Bau: `Tools/blender/make_truhe_klein.py`, `Tools/archiv-altes-ash/setup_truhen.py`. Plätze und Zutaten sind ein Vorschlag von Claude, S7even hat sie noch nicht festgelegt.

Außerdem in dieser Runde: Kleiderpuppe mit MetaHuman-Körper (`BP_AshMannequin`, `Tools/archiv-altes-ash/setup_kleiderpuppe.py`, S7even Variante B), Mörser-Stößel kreist beim Arbeiten (`AC_AshRuehren`), zweiter Topf auf demselben Feuer gesperrt, neue Symbole für Honig und Suppen (`Tools/archiv-altes-ash/build_essen_symbole.py`). Automatisch geprüft im Koop: `check_truhen`, `check_puppe`, `check_stoessel`, `check_topf_doppelt`.

Ort: Testkarte `L_AshTests_V2`, Hof „Bauen“: `V2_Truhe_Klein`, `V2_Truhe_Mittel`, `V2_Truhe_Gross` mit Schildern, Prüfpunkt `V2_bauen_Truhen_P`, Kiste `V2_Kiste_Truhen` mit allen drei Truhen und ihren Zutaten (`Tools/testkarte_v2/truhen.py`). Punkt 6 zu zweit.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Aussehen | Zu den drei Truhen gehen und um sie herumlaufen | Klein aus Stöcken mit Strohdeckel, mittel nur Holz ohne Metall, groß mit Eisenbeschlägen. Stehen auf dem Boden, nichts schwebt, keine Löcher |
| 2 | Plätze | Jede Truhe öffnen | Fenster öffnet sich ohne Fehler und ohne ESRPG-Deckel: klein 10, mittel 20, groß 40 Plätze |
| 3 | Lagern | Etwas hineinlegen, Fenster schließen, wieder öffnen | Inhalt liegt noch drin |
| 4 | Herstellen | Zutaten aus der Kiste nehmen. Kleine Truhe im Charakter-Fenster herstellen, mittlere und große an der Werkbank (Holz 2 und Holz 4 nötig) | Name, Symbol und Zutaten stimmen. Die mittlere fehlt ohne Holz 2, die große ohne Holz 4 |
| 5 | Bauen | Alle drei Truhen setzen, mit dem Hammer aufheben, eine zerstören | Vorschau zeigt das richtige Modell, Kollision passt zum Modell. Aufheben gibt die Truhe zurück, Zerstören die Zutaten, keine alten ESRPG-Trümmer |
| 6 | Koop | Zu zweit: einer legt etwas in die große Truhe, der andere öffnet sie | Beide sehen denselben Inhalt |
| 7 | Puppe von nah | Hof „Kleidung“, zur Puppe „Kleiderpuppe mit Wolle“ gehen, von vorn und von der Seite ansehen | Holzkörper ohne Kopf steht auf der Scheibe, Kleidung sitzt, Holz sticht nirgends durch die Kleidung |
| 8 | Puppe anziehen | Leere Puppe öffnen, Kleidung aus einer Kiste im Hof hineinlegen, dann wieder herausnehmen | Teil erscheint innerhalb einer Sekunde am Körper und verschwindet wieder |
| 9 | Puppe im Koop | Zu zweit: einer zieht die leere Puppe an | Beide sehen dieselbe Kleidung |
| 10 | Puppe bauen | Puppe aus Kiste `V2_Kiste_Puppe` setzen, aufheben, Werkbank-Rezept ansehen (Holz 3) | Name „Kleiderpuppe“, Symbol Holzkörper, Vorschau zeigt den Körper, keine alte ESRPG-Puppe |
| 11 | Stößel | Hof „Herstellen“, am Mörser etwas herstellen | Stößel kreist in der Schale, solange gearbeitet wird, danach steht er. Sieht es zu schnell oder zu mechanisch aus? |
| 12 | Topf-Sperre | Hof „Essen“: Zweiten Kochtopf auf das Feuer mit Topf richten, dann auf ein freies Feuer | Auf dem besetzten Feuer nicht baubar, auf dem freien rastet er ein |
| 13 | Symbole | Honig, Fleischeintopf, Gemüsesuppe und Fischsuppe im Inventar ansehen | Topf mit Honig, Schalen mit Inhalt statt leerer Schale |
