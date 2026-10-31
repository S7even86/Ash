# Entwurf: Stall, Gehege, Trog und Anlocken

## Ziel
Die Zucht wird vom Trog gelöst. Züchten braucht künftig einen selbst gebauten Stall in einem eingezäunten Gehege. Der Trog füttert nur noch. Wilde Tiere holt man mit Futter in der Hand.

## Vorgaben von S7even (31.10.)
- Die Zuchttiere sollen das ESRPG-Verhalten abbilden: zum Trog gehen, zum Paaren in den Stall gehen. ESRPG wird trotzdem abgebaut, also keine ESRPG-Tierfiguren und keine ESRPG-KI.
- Der Trog füttert nur. Zum Paaren braucht man Stall und eingezäuntes Gehege.
- Stall und Zaunteile stellt der Spieler selbst her.
- Tiere im Gehege gehen nur an den Trog im eigenen Gehege, nie an einen anderen, auch wenn ihrer leer ist.
- Wilde Tiere folgen dem Spieler, wenn er das passende Futter in der Hand hält. So lockt man sie auch aus der Wildnis zu sich.
- So wenige Pakete wie möglich.

## Lösung
**Stall.** S7even: ein Stall für alle Tiere, die Größe des Geheges bestimmt die Anzahl. Es gibt nur `BP_AshStall`. Er trägt je Art ein `AC_AshZucht` mit Zahlen, Speichern, Jungtieren und dem Erscheinen nur nahe Spielern. Welche Art im Gehege lebt, entscheidet allein, was der Spieler hineinlockt, auch gemischt.

**Platz.** Die Fläche des Umrisses ist der Platz für alle Arten zusammen. Ein Tier braucht: Huhn 2 m², Schwein, Schaf und Ziege 6 m², Rind 12 m². Jungtiere zählen voll. Damit die Bildrate hält, stehen je Art höchstens 20 Tiere. Ist kein Platz frei, kommt kein Jungtier und kein neues Tier hinein.

**Gehege-Prüfung.** Der Stall sucht rundum in 72 Richtungen (alle 5 Grad) nach einem Zaunteil, höchstens 30 m weit. Fehlt in einer Richtung ein Zaunteil oder liegt dort ein offenes Tor, ist das Gehege offen. Die Trefferpunkte bilden den Umriss des Geheges. Geprüft wird beim Bauen und danach regelmäßig, ein zerstörter Zaun stoppt also die Zucht. Die Prüfung rechnet nur mit der Lage der Zaunteile, Hänge stören sie nicht.

**Zugehörigkeit.** Was im Umriss liegt, gehört zum Gehege. Der Stall merkt sich die Tröge in seinem Umriss und schickt seine Tiere nur dorthin. Neue Tiere erscheinen nur im Umriss.

**Trog.** Eine Klasse `BP_AshTrog` mit Behälter. Er nimmt Futter auf, sonst nichts. Der Stall nimmt je Tag ein Futter seiner Art aus seinen Trögen. Die Tiere laufen dann sichtbar hin und fressen.

**Paarung.** Satt, Weibchen und Männchen im Gehege, Platz frei und Zeit um: Beide gehen in den Stall und verschwinden kurz. Danach kommen sie zurück, das Jungtier steht daneben. Über dem Stall läuft eine Anzeige mit der Restzeit.

**Erzeugnisse.** Eier und Wolle liegen im Behälter des Stalls.

**Anlocken.** Hält ein Spieler das Futter der Art in der Hand, folgt ihm das wilde Tier im Umkreis von 15 m statt zu fliehen. Betritt es den Umriss eines Stalls seiner Art, zählt der Stall es als Weibchen, Männchen oder Jungtier. Ein folgendes Tier wird nicht von seiner Herde abgeräumt, wenn der Spieler sich entfernt.

**Bauen.** Zwei Ställe (`BP_AshStall` aus der Demokarte, `BP_AshStall_Holz` aus House Forge), `BP_AshTrog`, Zaun, Tor und Pfosten als Baupläne. Modelle aus Paketen, die schon in Ash liegen. Zaun und Tor nach Wahl von S7even (31.10.) aus House Forge in zwei Stufen: Holz (`SM_Wood_Railings`, `SM_Wood_Pillar_01`) an der Werkbank, Stein (`SM_Stone_Railings`, `SM_Stone_Pillar_02`) an der Steinmetzbank. Ein Feld ist 3 m lang. Felder rasten am Ende geradeaus oder im rechten Winkel ein, Pfosten sind ein eigenes, freiwilliges Teil.

## Was nicht dazugehört
- Zucht außerhalb der fünf Arten Huhn, Schwein, Rind, Schaf, Ziege.
- Milch und andere neue Erzeugnisse.
- Ein Startpaar: Die Tiere kommen nur noch durch Anlocken. Die Testkarte bekommt fertige Gehege mit Tieren zum Prüfen.

## Offene Fragen
- Ob die Windmills-Scheune wegen ihres löchrigen Dachs ein anderes Dach bekommt.
