# Prüfung: Crimson-Desert-Stat-Modell und Einbau in Ash

Stand 15.11.2026. Gegenstand: `G:/ReaAnalyse/rea-analyse/spezifikation.md` (642 Zeilen, Revision 15.11.). Artefakt: `CrimsonDesert.exe`, 326.872.984 Bytes, SHA-256 `c94ad6c3ea54970a6d2da7a2719753210a7728a91698ed3405dd9125470ed98f` (beides selbst nachgerechnet), ImageBase `0x140000000`, EP-RVA `0x10288d60`. Werkzeuge: Python 3.14 mit `-I`, capstone 5.0.7, eigene Leseskripte im Scratch-Ordner (nur lesen, EXE unverändert, kein Ghidra, nichts entschlüsselt). Adressen = `0x140000000 + RVA`.

Beweisklassen: **[BELEGT]** Adresse und Rohbytes liegen vor (selbst gelesen, wenn nicht anders gesagt) · **[ABGELEITET]** begründeter Schluss · **[OFFEN]** nicht belegbar, Prüfweg genannt · **[DESIGN]** Ash-Entscheidung, geht über den Befund hinaus.

Prompt-Injection: Im Bericht und in den gelesenen EXE-Strings (u. a. koreanische Entwickler-Meldungen bei `0x5b0eb78`, `0x5ce1ff8`) stehen **keine** Anweisungen an den Prüfer. Nichts gemeldet.

---

## 1. Management-Summary

1. Der Kern stimmt: Im Slot-Pfad `0x1418e7dd0` werden Deltas **additiv** in eine Summe geschrieben, Festkomma ×1000, ohne Multiplikation, und das Ergebnis wird geklemmt [BELEGT].
2. **Falsch:** Die „Stat-Codes“ `0xa/0xb/0x14/0x15/0x17` sind **Stringlängen** (`IncreaseCriticalRate` = 20 Zeichen = `0x14`), übergeben an eine String-Anhänge-Funktion `0x1403e45c0`. Derselbe Fehler, den der Bericht bei `edx = 0xd` schon selbst widerrufen hat. O12, D23 und alle Krit-Folgerungen daraus fallen weg.
3. **Falsch:** „Alle Stat-Änderungen laufen durch eine Funktion.“ Es gibt mindestens vier weitere Schreiber: Sonderpfad `0x1418e5a00`, Record-Anwender `0x14b619ba0` (im `.tls$`, direkt von 3 Stellen gerufen), Record-Schreiber `0x14b61bc10` (3 Stellen) und das Laden `0x1418e3b20`.
4. **Falsch:** Buff-Typ 8 (`VaryStatRate`) erreicht nie `0x1418e7dd0`, sondern immer den Sonderpfad `0x1418e5a00`. Sein Ziel ist immer der Stat aus Tabelleneintrag 0.
5. **Überclaim:** Geklemmt wird nur **richtungsabhängig**: Bei einer Erhöhung zählt nur Max, bei einer Senkung nur Min. Ein Wert außerhalb der Grenzen bleibt draußen. Außerdem gibt es Float-Rechnung (`double`) und Multiplikation in der Regenerations-Hochrechnung `0x1418edd20`.
6. Für Ash ist das kein Hindernis: Übernommen wird die **Regel** (additiv stapeln, am Ende klemmen, ganzzahlig ×1000, nur der Server rechnet, Meldung bei Änderung), nicht die CD-Zahlen.
7. **Empfehlung:** Variante C schlank als `AC_AshVorteile` (Quellenliste → Summen → `AshWert`), mit Variante B (Python-Referenz) als Testorakel. Aufwand M, Risiko niedrig bis mittel. Keine der CD-Lücken blockiert den Bau.

---

## 2. Audit-Tabelle

Ergebnis: ok / Überclaim / falsch / unklar. „unklar (n. g.)“ = nicht nachgeprüft (außerhalb der Stichprobe oder der Regeln) und für den Einbau ohne Bedeutung.

| § | Aussage | Klasse im Dokument | Meine Prüfung | Ergebnis | Begründung |
|---|---|---|---|---|---|
| 1 | Größe 326.872.984, SHA-256 `c94a…ed98f` | D1 | Datei gehasht | ok | identisch |
| 1 | ImageBase `0x140000000`, EP-RVA `0x10288d60`, 12 Sektionen `.text1 … .shared` | D1 | PE-Kopf gelesen | ok | identisch; `.tls$` RVA `0x7a44000`, Merkmale `0xe0000020` (Code, lesen, schreiben, ausführen) |
| 0/1 | „RVA-Befunde gelten nur für den alten Build“ | Hinweis | D14–D23 am aktuellen Build disassembliert | Überclaim (veraltet) | gilt nur für E1–E8; alle Adressen aus §6.1/§6.5/§6.6 stimmen mit dem **aktuellen** Build überein |
| 2 | Ghidra-Import scheitert | Methodik | nicht wiederholt (Regel) | unklar (n. g.) | — |
| 0.1/0.2 | `DamageComponent(Server)`, Kanäle `DamageToMe/…/BuffDamage` | D2/D3 | Stichprobe `DamageGuard` `0x5b5a640`, `BuffDamage` `0x5b5e120` | ok | Strings vorhanden |
| 0.3/7.1 | `CriticalRate`, `CriticalDamage`, `AttackedDamageReduction`, `AttackedDamageRate` @ `0x5d79138/48/58/70` | D7/E2–E4 | String-Suche | ok | alle an den genannten Offsets, je einmal |
| 0.3/7.2 | `CriticalRate` = Chance, `CriticalDamage` = Multiplikator | belegt (E2/E3) | — | Überclaim | belegt sind nur die **Namen**; die Rolle ist aus dem Namen geschlossen (abgeleitet) |
| 0.4/6.1/7.1 | Dispatcher `0x141094560` bildet Namen auf Codes ab, `IncreaseCriticalRate → 0x14` | D14 | `0x1410946b3` `41b814000000`; Ziel `0x1403e45c0` gelesen | **falsch** | `0x1403e45c0` hängt `r8d` Bytes von `rdx` an einen Puffer an (Länge `[rcx+0x114]`, Kapazität `[rcx+0x110]`, Kopie `call 0x144baaeee`, Null-Ende `0x1403e4637`). Alle 6 lesbaren Fälle: `r8d` = `strlen` des Namens (DDD/DPV 11, CriticalRate 20, AttackSpeedRate 23, MoveSpeedRate 21, SK 10). Das sind **keine** Stat-Codes. |
| 6.1 | „DDD und DPV teilen sich `0xb`; Codes spärlich“ | D14 | wie oben | falsch | gleiche Länge (11), sonst nichts |
| 6.1 | `edx` = Stringlänge (13 = `CriticalRate`) | D15 | `0x140238226` `b90c000000`, `0x14023823a` `4c8d05f71ab405` → `0x145d79d38` „CriticalRate“, `0x140238241` `ba0d000000` | ok (ungenau) | `CriticalRate` hat 12 Zeichen; 13 = mit Null-Ende. Kernaussage „kein Index“ stimmt |
| 6.1 | Stat-Global liegt im Nullanhang von `.rodata` (RVA `0x7155bb0` > Roh-Ende `0x703de00`) | D15 | Sektionstabelle | ok (Rechenweg falsch) | `0x703de00` ist ein **Datei-Offset**; Roh-Ende als RVA ist `0x703ea00`. Schluss bleibt richtig |
| 6.1 | Registrar `0x1404f2cf0`: `edx` = Id, `r8` = Name | D14 | `0x1417f25cf` `4c8d053afd3604` → „VaryStatRate“, `0x1417f25d6` `ba08000000`, `0x1417f25e2` call | ok | Muster bestätigt |
| 6.5 | 4.364 Paare `(Id, Name)` | D14 | `reg_rows2.txt` gegen Code | Überclaim (unvollständig) | Ids 7 (`VaryStaticStatRate`) und 8 (`VaryStatRate`) fehlen in `reg_rows2.txt`, stehen aber im Code (`0x1417f25b7`, `0x1417f25cf`) |
| 6.5 | Buff-Typen 0 Damage, 1, 2 VaryCollectDropRate, 5, 6, 9, 11 Loot, 15 | D14 | `reg_rows2.txt` Zeilen 2649–2657 | ok | — |
| 6.5 | Todesursachen, Zielauswahl `0x1d/0x1e` JustGuard/JustEvade | D14/D16 | Strings `JustGuard` `0x5b5fbe0`, `JustEvade` `0x5b5fbd0` | ok (Strings) / unklar (Ids n. g.) | — |
| 6.6 | **Alle** Stat-Änderungen laufen durch **eine** Funktion `0x1418e7dd0` | D18 | Aufrufer-Suche E8/E9/RIP/abs64 auf fünf Ziele | **falsch** | Weitere Schreiber: `0x1418e5a00` (6 Aufrufer), Record-Anwender `0x14b619ba0` über Thunks `0x1418ecea0` (5 Aufrufer, davon 3 außerhalb von 7dd0: `0x1418cf958`, `0x142bb89a8`, `0x142bb90c0`) und `0x1418edae0`, Record-Schreiber `0x14b61bc10` (`0x14b5f56c3`, `0x14b5f570a`, Thunk `0x1418ede90`), Laden `0x1418e3b20` |
| 6.6 | 15 Aufrufstellen von `0x1418e7dd0` | D18 | E8: 15; E9: 0; RIP-relativ: 0; 8-Byte-Zeiger in allen Sektionen: 0 | ok | Liste: `0x1418e703f 0x1418e7a9f 0x1418eb5dd 0x1418ebf8d 0x1418ec5c4 0x1419703d3 0x14197042c 0x141970469 0x142b11ba0 0x142bc377b 0x142bc386b 0x142bc394c 0x142be7bab 0x14e3b2a92 0x14e3b2c15`. Aufrufe über ein Register (`call r10`) lassen sich so nicht ausschließen |
| 6.6 | „ein zweiter Pfad, der **Slot**-Werte schreibt, wurde nicht gefunden“ | D18 | — | ok (eng gelesen) | für Kind-0-Slots außer dem Laden keinen gefunden; für Records falsch (siehe oben) |
| 6.6 | Kind `[info+0x1a]` 0 → 0x20-Slot, sonst 0x90-Record „mit Verfall/Caps (§6.4)“ | D18 | `0x1418e7e04` `80781a00`, `0x1418e7e08` `0f85e2010000` | ok / Verweis falsch | §6.4 ist die Skript-Schnittstelle. Der Record-Pfad liegt **nicht** in 7dd0: `0x1418e8084` `e8174e0000` → `0x1418ecea0` `e9cb67d209` (jmp `.tls$`) → `0x14b6136a1` → `0x14b619ba0`. Verfall gibt es nur bei Kind 2 (`0x1418edd49` `80781a02`) |
| 6.6 | Index-Kette `characterinfo+0x3a6 → 0x1406fb9c0 → statusinfo+0x2c → manager[0x40]`, `-1` bricht ab | D18 | `0x1418e7e1a`…`0x1418e7e3f` | ok | identisch |
| 6.6 | Disassemblat Slot-Pfad `0x1418e7e32…0x1418e7e97` | D18 | byteweise verglichen | ok | identisch |
| 6.6 | `lea rax,[rcx+rdi]` @ `0x1418e7ee6` = „neuer Wert = curve + base + deltaSum(nachher)“ | D18 | Datenfluss nachgerechnet | **falsch** | `rax = (curve − value) + (base + sum_vorher) + delta` = **Ziel − aktueller Wert** (diff). Der Zielwert entsteht erst bei `0x1418e7ef7` `488d0c07` (`rcx = value + diff`) |
| 6.6 | `total = curve(level) + base + Σ deltas` | D18 | wie oben | ok (nur Kind 0) | Summe **nach** dem Delta-Schreiben (`r12` = Summe vorher, + `rdi`). Gilt nicht für Records: dort `neu = Hochrechnung + delta`, ohne Summe |
| 6.6 | Kurve aus `statusinfo[+0x60][level]`, Level geklemmt auf `0…[info+0x68]−1` | D18 | `0x1418e7ea4`…`0x1418e7ed3` | ok + Ergänzung | leere Kurve (`[info+0x68]=0`) → 0; Level ≤ 0 → Eintrag 0; Vergleich byteweise, vorzeichenbehaftet |
| 6.6 | `add qword ptr [rax+rsi*8], rdi` @ `0x1418e7ee2`, additiv | D18 | `48013cf0` | ok + Ergänzung | wird **immer** ausgeführt, auch wenn danach geklemmt wird oder gar nichts geschrieben wird → die Summe wächst über das Max hinaus (unsichtbarer Vorrat). Kein Überlaufschutz |
| 6.6 | keine Multiplikation im Aggregationspfad | D18 | Funktionsdurchlauf `0x1418e7dd0…0x1418e8192`, `0x14b619ba0…0x14b619cb5` | ok (eng) / Überclaim (als „Stats multiplizieren nie“) | in beiden Anwendern keine mul/imul/div. Aber: Kind-2-Hochrechnung `0x1418eddf1` `490faff3` (`imul rsi, r11` Zeit × Rate), Typ 8 `0x1409fd090` (Festkomma-Multiplikation), Sonderpfad `0x1418e65e0` |
| 6.6 | Klemmung hart auf `[min, max]`, beide Richtungen | D18 | `0x1418e7eed…0x1418e7f2b` | **Überclaim** | Richtung kommt aus `diff`, nicht aus `delta`. diff > 0: wenn `max ≤ value` → kein Schreiben, sonst `min(max, ziel)`. diff < 0: wenn `value ≤ min` → kein Schreiben, sonst `max(min, ziel)`. diff = 0 → kein Schreiben. Ein Wert über einem nachträglich gesenkten Max bleibt bei einer Senkung **über Max** (Testvektor „44 > 40“). `min ≤ value ≤ max` ist also keine Invariante der Funktion |
| 6.6 | Version++ nur bei Schreiben | D18 | `0x1418e7f32` `49ff4718` nur nach `0x1418e7f2f` | ok + Ergänzung | danach `call 0x1418ec620` und virtuelle Aufrufe `[vt+0x330]` (mit altem Wert in `r9`) und `[vt+0x320]` = Änderungsmeldung [ABGELEITET] |
| 6.6/D20 | Wrapper `0x1418e79c0`: `cmp bx,[rcx+0xa0]` → `0x1418e5a00`, sonst `0x1418e7dd0` | D20 | `0x1418e7a1a` `663b99a0000000`, `0x1418e7a82`, `0x1418e7a9f` | ok + Ergänzung | vorher `0x1418e79e0` `4d85c9` / `0f841c010000`: **delta = 0 → sofort zurück** |
| 6.6/D19 | Typ 8 = `VaryStatRate` (zwischen 6 und 9) | D19 | Registrar `0x1417f25cf` | ok (Begründung schwach) | Name steht im Code; die Herleitung „liegt zwischen 6 und 9“ war nur ein Indiz |
| 6.6/D19 | `cmp byte [rax+8],8` @ `0x142261492`, `imul r9,rsi,0x3e8` @ `0x1422618a9`, `call 0x1418e79c0` @ `0x14226190f` | D19 | `80780808`, `4c69cee8030000`, `e8ac6068ff` | ok | Bytes identisch |
| 6.6/D19 | „… → `0x1418e7dd0`“ (Typ 8 läuft durch den Slot-Pfad) | D19 | `0x142261905` `0fb792a0000000` | **falsch** | Ziel-Stat = `word [tab+0xa0]` = Tabelleneintrag 0 aus demselben Global (`0x1471c0498`, Auswahl über `gs:[0x58]+0x1eb`) wie im Wrapper → Vergleich immer gleich → **immer `0x1418e5a00`** |
| 6.6/0.1 | „Prozent-Buffs werden vorher in absolute Festkomma-Werte umgerechnet“ | D19 | `0x142261744…0x1422618a9`, `0x1409fd090` | Überclaim | Belegt nur für Typ 8: Ausgangswert = Stat `[buff+0x90]` je Untermodus `[buff+0x91]` (0 Getter `0x1418e71c0`, 1 Getter `0x1418e7060`, 2 Differenz), `÷1000` (`0x142261775` Magic `0x20c49ba5e353f7cf`, `sar 7`), Festkomma-Multiplikation mit `|rate|` (`0x1409fd090`, Skala 10⁶ [ABGELEITET]), Vorzeichen, `×1000`. „Jeder Prozent-Buff“ ist nicht belegt |
| 6.6 | Statwerte sind Festkomma-Int64, **keine Floats** | D19 | `0x1418edd7d…0x1418eddb9` | Überclaim | Speicher: Int64 ja. Rechnung: Kind-2-Rate über `double` (`vcvtsi2sd`, `vdivsd`, `vmulsd`, Konstante 1000.0 @ `0x1461422f8`), abgeschnitten mit `vcvttsd2si` |
| 6.6 | Skala 1000 überall | — | `0x3e8` (`0x1422618a9`, `0x1418e65e0`), ÷1000 (`0x142261775`, `0x1418e6529`), ÷100 (`0x1418edde2` `0xa3d70a3d70a3d70b`, `sar 6`), Festkomma-Multiplikation 10⁵ × 10 (`0x146eadb80` = 100000, `0x146eadb90` = 10), Kennwert 10⁶ (`0x1409fd27a` `41bf40420f00`) | Überclaim | mindestens vier Skalen: Wert ×1000, Regen-Rest ÷100, Prozentsatz ×10⁶, Regen-Rate über `double`. Gefahr der Verwechslung bei ÷100 (Prozent oder Zeitschritt?) und bei 10⁵ |
| 6.6 | Min/Max-Quelle offen; `0x1418d8a50` ist Float-Code | D21 | — | unklar (n. g.) | neuer Hinweis für Records: `0x1418e65ff` `488903` schreibt `rec+0x28` (Untergrenze) = `max(1000, x·1000)` (`0x1418e65e0`/`0x1418e65f1`) |
| 6.6/D22 | Laden `0x1418e3b20` schreibt Wert/Max/Version/Min @ `…4165/416c/4173/417d`, dann Basis, Summe, Level | D22 | `498911`, `49894910`, `4d894118`, `49894108`; `0x1418e41a5`, `0x1418e41d0`, `0x1418e41f5` | ok + Ergänzung | direkter Speicherzugriff, **ohne** Klemmung, ohne Versionszählung durch 7dd0 und ohne Meldung |
| 6.6/7.2 | +10 % + 10 % Krit = +20 % | abgeleitet | — | Überclaim | weder Krit-Stat noch Code `0x14` sind mit einem der Pfade verknüpft (Codes widerlegt) |
| 6.6/D23 | kein `0x14/0xb/0xa` an 414 Aufrufstellen | D23 | Voraussetzung geprüft | gegenstandslos | gesucht wurden Stringlängen. Dass Stat-Typen aus Daten kommen, stimmt trotzdem: `0x142261591` liest `word [tab+idx*2+0xa0]` |
| 7.1 | `" (Critical)"` @ `0x59f6170`, `IncreaseCriticalRate` @ `0x5a49ce8`, `SubCriticalStatElement` @ `0x5a5cc08`, `CriticalHit` @ `0x5b5a9f0` | D7 | String-Suche | ok | — |
| 7.1 | `_onGuardDamageReductionPercent` @ `0x5b0eb80` | D2 | gefunden @ `0x5b0eb81` | ok (Hinweis) | steht in einer koreanischen Meldung („…TypeInfo의 _onGuardDamageReductionPercent를 …“), nicht als eigener Eigenschafts-String |
| 8.1 | `HpElementDamage` @ `0x5ce2000` = „eigener Schadenskanal“ | D10 | Bytes gelesen | Überclaim | Text ist „HpElementDamage 검증에 실패했습니다“ (Prüfung fehlgeschlagen), also eine Fehlermeldung |
| 8.1 | `eErrInvalidHpElementDamageCheckFail` @ `0x5ce1f80`, `eErrNoCantDamageProcess` @ `0x5ceebc8` | D10 | String-Suche | ok | — |
| 7.1/0.1 | `AddCritiacalRateByMaterialKey…`, `EquipDropRate` `0x5d791e0`, `AddMoneyDropRate` `0x5d791c8`, `VaryStatRate` `0x5b61710`, `TribeAdditionalDamageRate`, `AddBossDamagePercent`, `AddDamageBonusFromCombo`, `DockingParentDamageRatio` | D2/D7/D17 | String-Suche | ok | Material-Krit nur als `.?AV`-Typname (`0x6f024da`, `0x6fbd784`) |
| 7.3 | Formel ausdrücklich Hypothese | — | — | ok | korrekt gekennzeichnet |
| 7.3/D9 | `CriticalRate` hat 3 Code-Referenzen, alle in `0x1402381b0` | D9 | 2 × `lea r8` + 1 × `cmp` im gelesenen Abschnitt | ok | — |
| 0.1 | `Weight` 11 Code-Referenzen | D17 | — | unklar (n. g.) | — |
| 3/4/5/6.2/6.3/6.4/9 | Imports, RTTI fehlt, Ablauf, Spielerdaten, PAZ-Format, Skript-Schnittstelle, Decompiler-Ausschnitt (alter Build) | D1–D6, D13, E1–E8 | nicht geprüft (PAZ und Speicherstand nach Regel tabu; alter Build nicht vorhanden) | unklar (n. g.) | für den Einbau ohne Bedeutung |
| 12 | „RVA = Offset + 0x1000 für `.text1`“ | Anhang | Sektionstabelle, Gegenprobe | **falsch** | `.text1` RVA `0x1000`, Datei `0x400` → **+0xc00**; für `.arch` (alle Strings des Anhangs) ebenfalls +0xc00. Die VAs im Text (z. B. `0x145d79d38`) sind richtig gerechnet, nur die Fußnote nicht |
| 0.4/13 | „Stat-Verrechnung ist entschlüsselt“ | Fazit | Summe der Befunde oben | Überclaim | Kind-0-Slot ja; Record, Sonderpfad, Regen, Typ-8-Ziel und Codes waren falsch oder fehlten |
| 10 | O12 „Bedeutung der Codes 0xa…0x17“ | offen | — | gegenstandslos | Stringlängen; neue Frage: wofür der zusammengesetzte String im Dispatcher dient |

### 2.1 Selbst geprüfte Stichproben (Adresse, Rohbytes)

| Nr. | Adresse | Rohbytes | Befehl | Aussage |
|---|---|---|---|---|
| 1 | `0x1418e7ee2` | `48 01 3c f0` | `add qword ptr [rax+rsi*8], rdi` | Summe += delta, ohne Bedingung |
| 2 | `0x1418e7ee6` | `48 8d 04 39` | `lea rax, [rcx+rdi]` | diff = Ziel − Wert (nicht der neue Wert) |
| 3 | `0x1418e7f11` / `0x1418e7f2b` / `0x1418e7f32` | `48 0f 4f c1` / `48 0f 4e c2` / `49 ff 47 18` | `cmovg` / `cmovle` / `inc [r15+0x18]` | Klemmung je Richtung, Version++ nur beim Schreiben |
| 4 | `0x1418e8084` → `0x1418ecea0` → `0x14b6136a1` | `e8 17 4e 00 00` → `e9 cb 67 d2 09` → `e8 fa 64 00 00` | call → jmp → call `0x14b619ba0` | Record-Pfad liegt im `.tls$` |
| 5 | `0x1418e79e0` / `0x1418e7a1a` | `4d 85 c9` + `0f 84 1c 01 00 00` / `66 3b 99 a0 00 00 00` | `test r9,r9; je` / `cmp bx,[rcx+0xa0]` | delta 0 → Abbruch; Sonderstat → `0x1418e5a00` |
| 6 | `0x142261905` / `0x14226190f` | `0f b7 92 a0 00 00 00` / `e8 ac 60 68 ff` | `movzx edx, word [rdx+0xa0]` / call Wrapper | Typ 8 schreibt immer Tabelleneintrag 0 → Sonderpfad |
| 7 | `0x1418e4165/416c/4173/417d` | `49 89 11` / `49 89 49 10` / `4d 89 41 18` / `49 89 41 08` | Stores | Laden schreibt Wert/Max/Version/Min direkt |
| 8 | `0x1410946b3` + `0x1403e462a…4637` | `41 b8 14 00 00 00` + `45 8b c0 … e8 b7 68 7c 04 … c6 04 3b 00` | `mov r8d,0x14` → Kopie + Null-Ende | „Code 0x14“ = Länge von „IncreaseCriticalRate“ |
| 9 | `0x14023823a` / `0x140238241` | `4c 8d 05 f7 1a b4 05` / `ba 0d 00 00 00` | `lea r8,"CriticalRate"` / `mov edx,13` | Länge + Null-Ende |
| 10 | `0x1418edd49` / `0x1418edd96` / `0x1418eddf1` / `0x1418edde2` | `80 78 1a 02` / `c4 e1 fb 2a 43 10` / `49 0f af f3` / `48 bd 0b d7 a3 70 3d 0a d7 a3` | Kind 2? / `vcvtsi2sd` / `imul rsi,r11` / ÷100-Magic | Regen-Hochrechnung mit `double` und Multiplikation |
| 11 | `0x1418e65e0` / `0x1418e65f1` / `0x1418e65ff` / `0x1418e6637` | `48 69 44 24 50 e8 03 00 00` / `48 0f 4c c1` / `48 89 03` / `49 89 01` | `imul ×1000` / `cmovl` / Store `rec+0x28` / Store `rec+0x08` | zweiter Schreiber mit Untergrenze ≥ 1,000 |
| 12 | `0x1417f25cf` / `0x1417f25d6` | `4c 8d 05 3a fd 36 04` / `ba 08 00 00 00` | Registrar Id 8 | Name „VaryStatRate“ @ VA `0x145b62310` |
| 13 | `0x146eadb70` / `0x146eadb80` / `0x146eadb90` (Daten) | Int64 `3037000499` / `100000` / `10` | Konstanten von `0x1409fd090` | ⌊√2⁶³⌋ als Überlauf-Vorprüfung, Teiler 10⁵ und 10 |

**Nicht selbst geprüft:** D1-Importe, D2–D4 (RTTI/Bindings), D5/D11 Spielerdateien, D9-Zählung, D13 PAZ, D16/D17, D20 (Teil `0x1418e6ea0`), D21, D23 vollständig, E1–E8 (alter Build), der Dispatcher-Fall 0–2 (HP/MP/SP, gemeinsamer Ausgang), der Record-Schreiber `0x14b61bc10`, das Verhalten über indirekte Register-Aufrufe.

---

## 3. Formales Modell

### 3.1 Datentypen

| Typ | Crimson Desert (Befund) | Ash (Umsetzung) |
|---|---|---|
| `StatId` | `u16`, als Funktionsargument `dx` (`0x1418e7dda`) [BELEGT]; Typen kommen aus Datentabellen `word [tab+0xa0+idx*2]` [BELEGT] | `Name` (Attribut aus `ash_attribute.csv`) [DESIGN] |
| `StatKind` | Byte `statusinfo+0x1a`: 0 Slot, ≠0 Record, 2 = Record mit Zeit-Regeneration [BELEGT] | nur ein Typ „Summe“; Regeneration bleibt bei UMPS [DESIGN] |
| `FixedPoint` | Int64, Skala 1000 [BELEGT]; Division Richtung null (Magic + Vorzeichenkorrektur, `idiv`, `vcvttsd2si`) [BELEGT]; **kein** Überlaufschutz bei `add` [BELEGT 0x1418e7ee2]; Festkomma-Multiplikation mit Überlaufprüfung über ⌊√2⁶³⌋ [BELEGT 0x1409fd0d4], Fehlerweg in Typ 8 (`0x1422617b4`) | Integer64 im Blueprint, Skala 1000, Division Richtung null, Summen mit Grenzprüfung (Abbruch + Log) [DESIGN] |
| `Slot` | `{value +0x00, min +0x08, max +0x10, version +0x18}` (0x20 Byte) + parallel `base[]` (`comp+0x28`), `sum[]` (`comp+0x38`), `level[]` (`comp+0x48`) [BELEGT] | keine Slots gespeichert; Endwert wird aus Quellen berechnet [DESIGN] |
| `Record` | 0x90 Byte: `value +0x08`, `rate +0x10`, `maxBase +0x18`, `maxBonus +0x20`, `lower +0x28`, `last +0x38`, `timer +0x40`, `rest +0x50 (i16)`, `pause +0x53` [BELEGT als Zugriffe; Feldnamen ABGELEITET] | entfällt [DESIGN] |
| `Delta-Quelle` | Buff-Prozessoren (Typ 8 belegt), Skill-/Effekt-Anwender `0x142bc3500`, Laden [BELEGT]; Ausrüstung [OFFEN] | `S_AshVorteilQuelle {QuelleId, Attribut, Format, WertMilli}` mit Arten Fähigkeit, Ausrüstung, Zustand, Beruf [DESIGN] |

### 3.2 Invarianten

| Invariante | CD | Ash |
|---|---|---|
| `min ≤ value ≤ max` | **nicht** garantiert: gilt nur, wenn sie vorher galt (richtungsabhängige Klemmung) [BELEGT] | garantiert, weil bei jedem Lesen aus Quellen neu geklemmt wird [DESIGN] |
| Δ wird vor dem Klemmen addiert | ja, und die Summe behält auch den abgeklemmten Teil [BELEGT] | ja: Summen ungeklemmt, Klemmung erst im Endwert [DESIGN] |
| Version nur bei echter Änderung | ja [BELEGT 0x1418e7f32] | Meldung `OnAshWertGeaendert` nur, wenn sich die Summe ändert [DESIGN] |
| Kind 0 / Kind ≠ 0 getrennt | ja, getrennte Speicher und Regeln (Slot: Ziel aus Summe; Record: Wert + Δ) [BELEGT] | ein Weg [DESIGN] |
| Reihenfolge der Quellen egal | Slot: ja, solange Min/Max fest; Record: nein (hängt an Zeit und Zwischenständen) [ABGELEITET] | ja, geprüft per Eigenschaftstest [DESIGN] |
| delta = 0 ändert nichts | im Wrapper ja [BELEGT]; direkter Aufruf von 7dd0 mit 0 gleicht den Wert an geänderte Basis/Stufe an [ABGELEITET] | Quelle mit Wert 0 wird nicht gespeichert [DESIGN] |

### 3.3 Pseudocode (Befund CD)

```text
computeTotal(slot) = curveAt(curve, level) + base[i] + sum[i]                 -- [BELEGT] nur Kind 0
curveAt(c, L)      = 0 wenn |c| = 0; c[0] wenn L ≤ 0; sonst c[min(L, |c|-1)]  -- [BELEGT] 0x1418e7ea4

applyDelta_Slot(i, delta):                                                    -- 0x1418e7dd0 [BELEGT]
    zielMinusWert = curveAt() - value + base[i] + sum[i]
    sum[i] += delta                         -- immer, ohne Überlaufprüfung
    diff = zielMinusWert + delta
    if diff == 0: return false
    ziel = value + diff
    if diff > 0:  if max <= value: return false;  neu = min(max, ziel)
    else:         if value <= min: return false;  neu = max(min, ziel)
    value = neu; version += 1; melde(StatChanged, alt)                        -- Meldung [ABGELEITET]
    return true

applyDelta_Record(rec, now, delta):                                           -- 0x14b619ba0 [BELEGT]
    if delta == 0: return false
    cur = decayPath(rec, now); neu = cur + delta
    if delta < 0: if cur <= rec.lower and rec.lower == rec.value: return false; neu = max(neu, rec.lower)
    else: hi = rec.maxBase + rec.maxBonus
          if hi <= cur and hi == rec.value: return false; neu = min(neu, hi)
    write(rec, neu)                                                           -- 0x14b61bc10 [OFFEN: Inhalt]
    if info.delay > 0 and rec.value == rec.lower: rec.timer = sättigend(now + delay)   -- 0x14b619c6a [BELEGT]

decayPath(rec, now):                                                          -- 0x1418edd20 [BELEGT, vereinfacht]
    if kind != 2 or now <= rec.last or rec.pause > 0: return rec.value
    if rec.value <= rec.lower and now <= rec.timer: return rec.value
    r = trunc_double(rec.rate/1000.0 / (G/1000.0) * 1000.0)                   -- G = Laufzeit-Global 0x147155ea0 [OFFEN]
    start = rec.timer wenn (timer != 0 und timer < now und last < timer) sonst rec.last
    v = rec.value + tdiv((now - start) * r + rec.rest, 100)
    return clamp(v, rec.lower, rec.maxBase + rec.maxBonus)                    -- Rest-Feld: Semantik [OFFEN]

convertPercentToAbsolute(buff):                                               -- Typ 8, 0x142261744…8a9 [BELEGT]
    x = statWert(buff.statIdx, buff.modus)    -- 0: Getter 71c0, 1: Getter 7060, 2: Differenz
    einheiten = tdiv(x, 1000)
    p = festMul(einheiten, |buff.rate|)        -- 0x1409fd090, Skala 10^6 = 100 % [ABGELEITET]
    delta = sign(buff.rate) * p * 1000
    applyDelta(tabelle[0], delta)              -- immer Sonderpfad 0x1418e5a00 [BELEGT]
```

### 3.4 Pseudocode (Ash) [DESIGN]

```text
summen(attr)     = (Σ Prozent-Quellen, Σ Absolut-Quellen)   -- Prozente addieren sich, kein Zinseszins
ashWert(attr, g) = clamp(g + abs + tdiv(g * pct, 100_000), Min(attr), Max(attr))   -- Werte ×1000, pct in 1/1000 %
kritWurf(chance) = Zufall(0..99_999) < chance              -- chance in 1/1000 %, Zufall vom Server
```

Prozente wirken nur auf den Grundwert, nicht auf Absolut-Boni. Das ist eine Ash-Festlegung ohne CD-Beleg. Sie macht das Ergebnis unabhängig von der Reihenfolge und entspricht „Prozent je Attribut summieren, Absolutes getrennt“ im Plan.

### 3.5 Fehlerfälle

| Fall | CD | Ash |
|---|---|---|
| Index −1 | Abbruch, Rückgabe 0 (`0x1418e7e3f` → `0x1418e8000`) [BELEGT] | unbekanntes Attribut → Log „Attribut fehlt“, Rückgabe Grundwert [DESIGN] |
| Min/Max ungesetzt | Slot-Speicher nullinitialisiert? [OFFEN]; bei min = max = 0 blieben alle Erhöhungen stecken | Zeile ohne Min/Max ist ein Fehler im Prüfskript, kein Lauf [DESIGN] |
| Überlauf der Summe | Zweierkomplement-Umlauf (`add` ohne Prüfung) [BELEGT] | Grenzprüfung ±9·10¹⁵, Abbruch mit Log [DESIGN] |
| Doppelte Anwendung beim Laden | Summe wird restauriert (`0x1418e41d0`); ob aktive Buffs danach erneut `+delta` schreiben, ist [OFFEN] | Summen werden nie gespeichert, nur Quellen; beim Laden alles neu [DESIGN] |
| Buff abbauen gegen Basis ändern | Typ 8 friert das Delta beim Anwenden ein; wie der Abbau es zurückrechnet, ist [OFFEN] → nach einer Basisänderung droht Drift | Prozent wird bei jeder Abfrage aus dem aktuellen Grundwert gerechnet, es gibt kein eingefrorenes Delta [DESIGN] |
| Cap nachträglich gesenkt | Wert bleibt darüber, bis er sinkt [BELEGT] | sofort richtig (Klemmung beim Lesen) [DESIGN] |

### 3.6 Testvektoren (alle im Referenzrechner, Lauf unten)

| Nr. | Fall | Eingabe | Erwartet | Klasse |
|---|---|---|---|---|
| 1 | Basis | base 50, min 0, max 100 | 50 | BELEGT (Modell) |
| 2 | +10 + 10 | zwei Deltas +10 | 70 (additiv) | BELEGT |
| 3 | Klemmung am Max | base 95, +10 | Wert 100, Summe 10 | BELEGT |
| 4 | am Max nochmals +10 | | Wert 100, Summe 20, Version 1 | BELEGT |
| 5 | Abbau −15 | | 100 (Vorrat wird zuerst verbraucht) | BELEGT |
| 6 | Abbau −10 | | 90 | BELEGT |
| 7 | Debuff am Min | base 5, −10 | 0 | BELEGT |
| 8 | unter Min nochmals −10 | | 0, Version unverändert | BELEGT |
| 9 | Delta 0 | | keine Änderung | BELEGT |
| 10 | negatives Delta | −7,500 | 42,500 | BELEGT |
| 11–13 | Kurve | Stufe 5 bei 3 Einträgen / Stufe −3 / leere Kurve | letzter / erster / 0 | BELEGT |
| 14–16 | Max nachträglich 40 | +5, −1, −10 | 50, 50, **44 (> Max)** | BELEGT |
| 17–19 | Typ 8 | 10 % von 250,000 / von 259,999 / −10 % | 25,000 / 25,000 / −25,000 | ABGELEITET (Skala) |
| 20 | Record-Obergrenze | 80 + 50, Max 100 + 20 | 120 | BELEGT |
| 21 | Regen | 100 Ticks, Rate 5,000, G = 1000 | 15,000 | ABGELEITET (G) |
| 22 | Umlauf | Int64-Max + 1 | Int64-Min | BELEGT |
| 23 | Ash +10 % + 10 % | Grund 100 | 120 (nicht 121) | DESIGN |
| 24 | Ash Prozent nur auf Grund | +20 absolut, +10 % | 130 | DESIGN |
| 25 | Ash Klemmung | Krit 5 + 90, Max 75 | 75 (roh 95) | DESIGN |
| 26 | Ash Debuff am Min | −150 % von 40 | 0 | DESIGN |
| 27–29 | Ash Rundung, Krit-Wurf-Grenze | ±0,333 % von 10; Wurf 4.999/5.000 bei 5 % | 10,033 / 9,967; Treffer / kein Treffer | DESIGN |
| 30 | Ash Überlauf | Int64-Max + 1 | Fehler erkannt | DESIGN |
| 31 | Eigenschaften | 300 Zufallsfälle: Reihenfolge, Hinzu+Weg, Grenzen | stets gleich / neutral / in Grenzen | DESIGN |

### 3.7 Python-Referenzrechner

Ausgeführt am 15.11. mit `python -I ref.py`: **„alle 32 Prüfungen ok“** (31 Einzelvektoren + Eigenschaftslauf mit Startwert 15112026).

```python
"""Referenzrechner Stat-Modell (Festkomma x1000). Teil 1 bildet den Befund in Crimson Desert nach,
Teil 2 ist der Ash-Entwurf fuer AC_AshVorteile. Nur Standardbibliothek. Start: python -I ref.py"""
import itertools, random

S = 1000                                   # Festkomma-Faktor 0x3e8 [BELEGT 0x1422618a9, 0x1418e65e0]
I64_MIN, I64_MAX = -2**63, 2**63 - 1

def i64(x):                                # Zweierkomplement-Umlauf wie 'add qword' ohne Pruefung [BELEGT 0x1418e7ee2]
    return (x + 2**63) % 2**64 - 2**63

def tdiv(a, b):                            # Ganzzahl-Division Richtung null (idiv / Magic-Konstanten) [BELEGT]
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q

# ---------- Teil 1: Befund Crimson Desert ----------
def curve_at(curve, level):                # 0x1418e7ea4..0x1418e7ed3 [BELEGT]
    if not curve:
        return 0
    if level <= 0:
        return curve[0]
    return curve[min(level, len(curve) - 1)]

def cd_slot_apply(slot, delta):
    """Kind 0, 0x1418e7dd0. slot: dict value,min,max,version,base,sum,curve,level. Rueckgabe: geaendert?"""
    target_minus_value = curve_at(slot["curve"], slot["level"]) - slot["value"] + slot["base"] + slot["sum"]
    slot["sum"] = i64(slot["sum"] + delta)              # Summe wird IMMER geschrieben, auch wenn geklemmt
    diff = i64(target_minus_value + delta)
    old = slot["value"]
    if diff == 0:
        return False
    target = i64(old + diff)
    if diff > 0:
        if slot["max"] <= old:                          # 0x1418e7f04..f09: nur gegen Max geprueft
            return False
        new = min(slot["max"], target)
    else:
        if old <= slot["min"]:                          # 0x1418e7f1b..f20: nur gegen Min geprueft
            return False
        new = max(slot["min"], target)
    slot["value"] = new
    slot["version"] += 1                                # 0x1418e7f32
    return True

def cd_wrapper_apply(slot, delta):                     # 0x1418e79c0: delta 0 -> sofort zurueck [BELEGT 0x1418e79e0]
    return False if delta == 0 else cd_slot_apply(slot, delta)

def cd_record_apply(rec, cur, delta):
    """Kind != 0, 0x14b619ba0. cur = projizierter Wert aus 0x1418edd20. Schreibt nur rec['value']."""
    if delta == 0:
        return False
    new = cur + delta
    if delta < 0:
        lo = rec["lower"]
        if cur <= lo and lo == rec["value"]:
            return False
        new = max(new, lo)
    else:
        hi = rec["max_base"] + rec["max_bonus"]
        if hi <= cur and hi == rec["value"]:
            return False
        new = min(new, hi)
    rec["value"] = new                                  # eigentlicher Schreiber 0x14b61bc10 nicht gelesen [OFFEN]
    return True

def cd_regen_rate(rate_field, g):                      # 0x1418edd7d..edb9: double, dann abschneiden [BELEGT]
    return int((rate_field / 1000.0) / (g / 1000.0) * 1000.0)

def cd_project(rec, now, g):
    """Kind 2, 0x1418edd20 (vereinfacht: Pausen-Byte und Zeitgeber ausgelassen)."""
    if now <= rec["last"]:
        return rec["value"]
    r = cd_regen_rate(rec["rate"], g)
    gain = tdiv((now - rec["last"]) * r + rec["rest"], 100)    # /100 per 0xa3d70a3d70a3d70b, sar 6 [BELEGT]
    v = rec["value"] + gain
    return max(rec["lower"], min(v, rec["max_base"] + rec["max_bonus"]))

def cd_percent_delta(stat_value, rate):
    """Buff-Typ 8 (VaryStatRate), 0x142261744..0x1422618a9. rate: 1e6 = 100 % [ABGELEITET 0x1409fd27a]."""
    units = tdiv(stat_value, S)                        # /1000 per 0x20c49ba5e353f7cf, sar 7 [BELEGT 0x142261775]
    prod = tdiv(units * abs(rate), 1_000_000)          # 0x1409fd090, Modus 2 = abschneiden [ABGELEITET]
    return (1 if rate >= 0 else -1) * prod * S         # imul r9,rsi,0x3e8 [BELEGT]

# ---------- Teil 2: Ash-Entwurf AC_AshVorteile [DESIGN] ----------
def ash_sum(sources, attr):
    """sources: Liste (quelle, attribut, format, wert_milli). Prozent: 1000 = 1 %."""
    pct = sum(w for q, a, f, w in sources if a == attr and f == "Prozent")
    ab = sum(w for q, a, f, w in sources if a == attr and f == "Absolut")
    for x in (pct, ab):
        if not I64_MIN <= x <= I64_MAX:
            raise OverflowError(attr)
    return pct, ab

def ash_wert(sources, attr, grund_milli, lo_milli, hi_milli):
    """Endwert = clamp(Grund + Absolut + Grund*Prozent/100 000). Prozente addieren sich, kein Zinseszins."""
    pct, ab = ash_sum(sources, attr)
    roh = grund_milli + ab + tdiv(grund_milli * pct, 100 * S)
    return max(lo_milli, min(roh, hi_milli)), roh

def ash_krit_wurf(chance_milli_prozent, zufall_0_bis_99999):
    """chance in 1/1000 %, Wurf ganzzahlig 0..99 999 -> deterministisch testbar."""
    return zufall_0_bis_99999 < chance_milli_prozent

# ---------- Testvektoren ----------
def slot(value=0, mn=0, mx=100 * S, base=50 * S, curve=(), level=0):
    s = dict(value=value, min=mn, max=mx, version=0, base=base, sum=0, curve=list(curve), level=level)
    cd_slot_apply(s, 0)                                 # erste Synchronisierung (Wert = Basis)
    s["version"] = 0
    return s

def run():
    res = []
    def check(name, got, want):
        ok = got == want
        res.append((name, ok, got, want))
        assert ok, (name, got, want)

    # Befund CD
    s = slot(); check("CD Basis 50", s["value"], 50 * S)
    s = slot(); cd_wrapper_apply(s, 10 * S); cd_wrapper_apply(s, 10 * S)
    check("CD +10 +10 additiv = 70", s["value"], 70 * S)
    s = slot(base=95 * S); cd_wrapper_apply(s, 10 * S)
    check("CD Klemmung am Max", (s["value"], s["sum"]), (100 * S, 10 * S))
    cd_wrapper_apply(s, 10 * S)
    check("CD am Max: keine Aenderung, Summe waechst", (s["value"], s["sum"], s["version"]), (100 * S, 20 * S, 1))
    cd_wrapper_apply(s, -15 * S)
    check("CD Abbau nach Ueberlauf: 95+5", s["value"], 100 * S)
    cd_wrapper_apply(s, -10 * S)
    check("CD Abbau weiter: 95+(-5)", s["value"], 90 * S)
    s = slot(base=5 * S); cd_wrapper_apply(s, -10 * S)
    check("CD Debuff am Min", s["value"], 0)
    cd_wrapper_apply(s, -10 * S)
    check("CD unter Min: keine Aenderung", (s["value"], s["version"]), (0, 1))
    s = slot(); v0 = s["version"]; cd_wrapper_apply(s, 0)
    check("CD Delta 0: nichts", (s["value"], s["version"]), (50 * S, v0))
    s = slot(); cd_wrapper_apply(s, -7_500)
    check("CD negatives Delta -7,5", s["value"], 42_500)
    s = slot(base=0, curve=(10 * S, 20 * S, 30 * S), level=5)
    check("CD Kurve Stufe ueber Ende -> letzter Eintrag", s["value"], 30 * S)
    s = slot(base=0, curve=(10 * S, 20 * S, 30 * S), level=-3)
    check("CD Kurve Stufe <= 0 -> Eintrag 0", s["value"], 10 * S)
    s = slot(base=0, curve=(), level=2)
    check("CD leere Kurve -> 0", s["value"], 0)
    s = slot(value=0, mn=0, mx=100 * S, base=50 * S); s["max"] = 40 * S; cd_wrapper_apply(s, 5 * S)
    check("CD Wert ueber neuem Max bleibt bei Erhoehung stehen", s["value"], 50 * S)
    cd_wrapper_apply(s, -1 * S)
    check("CD Richtung kommt aus diff, nicht aus delta", s["value"], 50 * S)
    cd_wrapper_apply(s, -10 * S)
    check("CD Senkung landet ueber Max (44 > 40)", s["value"], 44 * S)
    check("CD Prozent 10 % von 250,0", cd_percent_delta(250 * S, 100_000), 25 * S)
    check("CD Prozent schneidet Tausendstel ab", cd_percent_delta(259_999, 100_000), 25 * S)
    check("CD Prozent negativ", cd_percent_delta(250 * S, -100_000), -25 * S)
    rec = dict(value=80 * S, lower=0, max_base=100 * S, max_bonus=20 * S)
    cd_record_apply(rec, rec["value"], 50 * S)
    check("CD Record Obergrenze = Basis+Bonus", rec["value"], 120 * S)
    rec2 = dict(value=10 * S, last=0, rate=5 * S, rest=0, lower=0, max_base=100 * S, max_bonus=0)
    check("CD Regen Projektion", cd_project(rec2, now=100, g=1000), 10 * S + tdiv(100 * 5000, 100))
    check("CD Umlauf ohne Pruefung", i64(I64_MAX + 1), I64_MIN)

    # Ash-Entwurf
    q = [("A", "CritChance", "Prozent", 10 * S), ("B", "CritChance", "Prozent", 10 * S)]
    check("Ash +10 % +10 % = +20 % (nicht 21 %)", ash_wert(q, "CritChance", 100 * S, 0, 10**9)[0], 120 * S)
    q = [("A", "Leben", "Absolut", 20 * S), ("B", "Leben", "Prozent", 10 * S)]
    check("Ash Prozent nur auf Grundwert", ash_wert(q, "Leben", 100 * S, 1 * S, 500 * S)[0], 130 * S)
    q = [("A", "KritChance", "Absolut", 90 * S)]
    check("Ash Klemmung Max 75 %", ash_wert(q, "KritChance", 5 * S, 0, 75 * S), (75 * S, 95 * S))
    q = [("A", "Ruestung", "Prozent", -150 * S)]
    check("Ash Debuff am Min", ash_wert(q, "Ruestung", 40 * S, 0, 1000 * S)[0], 0)
    check("Ash ohne Quellen = Grund", ash_wert([], "X", 7 * S, 0, 100 * S)[0], 7 * S)
    check("Ash Rundung Richtung null", ash_wert([("A", "X", "Prozent", 333)], "X", 10 * S, -10**9, 10**9)[1], 10 * S + 33)
    check("Ash Rundung negativ Richtung null", ash_wert([("A", "X", "Prozent", -333)], "X", 10 * S, -10**9, 10**9)[1], 10 * S - 33)
    check("Ash Krit-Wurf Grenze", (ash_krit_wurf(5 * S, 4_999), ash_krit_wurf(5 * S, 5_000)), (True, False))
    try:
        ash_sum([("A", "X", "Absolut", I64_MAX), ("B", "X", "Absolut", 1)], "X"); check("Ash Ueberlauf erkannt", False, True)
    except OverflowError:
        check("Ash Ueberlauf erkannt", True, True)

    # Eigenschaften (Property): Reihenfolge egal, Hinzu+Weg = neutral, Klemmung idempotent
    rnd = random.Random(15112026)
    for _ in range(300):
        qs = [("Q%d" % i, "X", rnd.choice(("Prozent", "Absolut")), rnd.randint(-50 * S, 50 * S)) for i in range(rnd.randint(0, 6))]
        g = rnd.randint(0, 200 * S)
        base = ash_wert(qs, "X", g, 0, 150 * S)
        for p in itertools.islice(itertools.permutations(qs), 6):
            assert ash_wert(list(p), "X", g, 0, 150 * S) == base
        extra = ("Z", "X", "Prozent", rnd.randint(-50 * S, 50 * S))
        assert ash_wert(qs + [extra], "X", g, 0, 150 * S) is not None
        assert ash_wert([x for x in qs + [extra] if x[0] != "Z"], "X", g, 0, 150 * S) == base
        assert 0 <= base[0] <= 150 * S
    res.append(("Eigenschaften 300 Zufallsfaelle", True, "", ""))
    for name, ok, got, want in res:
        print("%-55s %s" % (name, "ok" if ok else "FEHLER %r != %r" % (got, want)))
    print("alle %d Pruefungen ok" % len(res))

if __name__ == "__main__":
    run()
```

---

## 4. Einbauvarianten und Empfehlung

| | A Wissensbasis | B Offline-Rechner | C Produktiv `AC_AshVorteile` | D Analyse-Pipeline |
|---|---|---|---|---|
| Nutzen | Regeln nachlesbar, Fehldeutungen dokumentiert | Testorakel, Balance ohne Editor rechenbar | Fähigkeiten, Krit und Boni wirken im Spiel | neue CD-Builds automatisch gegenprüfen |
| Aufwand | S (dieser Bericht ist sie zu 90 %) | S (Rechner steht, nur ins Repo und an CSV koppeln) | M (Structs, Komponente, 2 Haken, Replikation, Testkarte) | M–L |
| Risiko | niedrig; veraltet mit jedem Patch | niedrig | mittel: Blueprint-Int64, Struct-Anlage per Werkzeug (Lehre U5), Koop | mittel: Obfuskation im `.tls$`, Rechenzeit (84 s je Aufrufer-Suche) |
| Abhängigkeiten | keine | `ash_attribute.csv`, `ash_faehigkeiten.csv` | S4 als Bau-Kapitel, Handtest des Vorgängers, Plan-Aufgaben 2/3 (erledigt) | Hilfsskripte, Spieldatei |
| Was fehlt | Drift-Marker | Golden-Abgleich mit Blueprint-Log | Min/Max-Spalten, Krit-Grundwerte, Verbraucher in „Schaden an einer Stelle“ | Signaturliste, Wildcard-Suche |
| Bedeutung für Ash | gering | hoch (als Prüfung) | **hoch** | gering |

**Empfehlung: C schlank, abgesichert durch B. A nur als dieser Bericht, D nicht.**
Begründung: Ash braucht nicht die CD-Bits, sondern eine robuste Stapelregel. Die belegten CD-Eigenschaften (additiv, ganzzahlig ×1000, Klemmung, Server rechnet, Meldung) sind gute Regeln. Die belegten CD-Schwächen (richtungsabhängige Klemmung, unsichtbarer Vorrat, eingefrorene Prozent-Deltas, gespeicherte Caps) werden bewusst **nicht** übernommen. Aufwand M, Risiko niedrig bis mittel. Keine offene CD-Frage blockiert C, weil Ash eigene Zahlen nutzt.

**Erste drei Aufgaben:**
1. Referenzrechner als `Tools/ash_tables/ash_vorteile_rechner.py` ins Repo (Inhalt §3.7, Teil 2 und Tests; Teil 1 als Anhang oder weglassen). Prüfung: `python -I` → „ok“. Ohne Editor.
2. `ash_attribute.csv` um `Min,Max` ergänzen; Zeilen `CritChance_Adder` (Prozentpunkte, Min 0, Max 75 [DESIGN]) und `CritDamageMod` (Min 0) anlegen. `ash_faehigkeiten_pruefen.py` prüft Min ≤ Max und dass jedes Attribut Grenzen hat. Ohne Editor.
3. `AC_AshVorteile` im Editor als Gerüst (Plan-Aufgabe 4): Structs, `QuelleSetzen/QuelleEntfernen/AlleNeu/AshWert`, Log, RepNotify. Prüfung: Golden-Abgleich Log gegen Rechner.

---

## 5. Umsetzungsplan (Variante C + B)

### 5.1 Architektur [DESIGN]

```text
UnlockSkill / Ausrüsten / Zustand / Berufsstufe        (Server)
        │ QuelleSetzen(QuelleId, Attribut, Format, WertMilli)
        ▼
AC_AshVorteile (am Spieler, Server rechnet)
  Quellen: Array<S_AshVorteilQuelle>        – nicht repliziert, nicht gespeichert
  Summen:  Array<S_AshVorteilSumme>         – repliziert an den Besitzer, RepNotify
  Cache:   Map Name → Index                 – lokal, aus Summen gebaut (Maps replizieren nicht)
  OnAshWertGeaendert(Attribut, Alt, Neu, Quelle)   – Event-Dispatcher
        │ AshWert(Attribut, GrundMilli) → Endwert, Roh, Geklemmt
        ▼
Schaden an einer Stelle (Krit-Wurf, Waffenart) · Ausdauer · Leben · Werkzeug …
```

UMPS bleibt unverändert, auch `S_CurrentSkills` mit seinen vier Wirkungen. Grundwerte stehen genau einmal: Kampfwerte in `ash_schaden.csv` (`spieler,*,KritChance` usw.; Schaden-Entwurf §5.2), Grenzen in `ash_attribute.csv`.

### 5.2 Datenmodell [DESIGN]

- `ash_attribute.csv`: bestehend `Attribut,Format,Text_EN,Text_DE,Verbraucher`, neu `Min,Max` in Spieleinheiten (lesbar für S7even). Das Skript rechnet ×1000. Leer = ohne Grenze nur mit ausdrücklichem `-`.
- `ash_faehigkeiten.csv`: bleibt (`Wert`, `Format`). `QuelleId` = `Skill:<Id>#<Rang>`.
- Structs: `S_AshVorteilQuelle {QuelleId: Name, Attribut: Name, Format: E_AshWertFormat (Prozent/Absolut/Schalter), WertMilli: Integer64}`, `S_AshVorteilSumme {Attribut: Name, ProzentMilli: Integer64, AbsolutMilli: Integer64}`, DataTable-Zeile `S_AshAttributInfo {MinMilli, MaxMilli: Integer64, Format}`. Falls die Struct-Anlage per Werkzeug scheitert (Lehre U5): S7even legt die drei Structs von Hand an; Ausweichweg sind parallele Arrays.

### 5.3 Algorithmen (Blueprint-Knotenfolge) [DESIGN]

```text
QuelleSetzen (Server, Has Authority):
  ForEach Quellen → gleiche QuelleId+Attribut? → Remove Index
  WertMilli == 0 → Return
  Quellen.Add(neu) → Neuberechnen(Attribut, QuelleId)

Neuberechnen(Attribut, Quelle):
  pct=0, abs=0 (Integer64)
  ForEach Quellen where Attribut== → Branch Format: Prozent → pct += Wert ; Absolut → abs += Wert
  Abs(pct) > 9e15 oder Abs(abs) > 9e15 → Log "AshVorteile|ueberlauf|…" → Return
  alt = Summen[Attribut]; Summen[Attribut] = {pct, abs}
  alt != neu → Log "AshVorteile|delta|Attr|Quelle|pct alt→neu|abs alt→neu" → Call OnAshWertGeaendert

AlleNeu (beim Laden, nach Respec):  Quellen leeren → aus S_PlayerSave-Fähigkeiten + Ausrüstung neu füllen → je Attribut Neuberechnen

AshWert(Attribut, GrundMilli) [pure]:
  {pct, abs} = Cache-Lookup (fehlt → 0,0)
  roh  = GrundMilli + abs + (GrundMilli * pct) / 100000      (Integer64-Division, Richtung null)
  info = DT_AshAttribute[Attribut] (fehlt → Log "attribut_fehlt", Return GrundMilli)
  end  = Clamp(roh, info.MinMilli, info.MaxMilli)
  end != roh → Log "AshVorteile|geklemmt|Attr|roh|Grenze"
  Return end, roh, end != roh

Krit (in Schaden an einer Stelle, nur Server):
  chance = AshWert(CritChance_Adder, Grund_KritChance)       (1/1000 %)
  RandomIntegerInRangeFromStream(0, 99999) < chance → Schaden * (1000 + AshWert(CritDamageMod, Grund)) / 1000
```

Die Krit-Formel ist reines Ash-Design; die CD-Formel ist unbekannt (O1).

### 5.4 Integration Points

| Stelle | Haken |
|---|---|
| `BPC_SkillTreeComponent.UnlockSkill` / Zurücknehmen / Neu ordnen | `QuelleSetzen` / `QuelleEntfernen` / `AlleNeu` |
| Laden des Spielerstands (`S_PlayerSave`) | `AlleNeu` nach dem Laden, nie Summen speichern |
| Schaden an einer Stelle (`ash_schaden.csv`, Entwurf 02.11.) | Krit, Waffenart, Hinterhalt, Durchschlag über `AshWert` |
| `AC_AshBerufe` | Stufenbonus als Quelle `Beruf:<Name>#<Stufe>` |
| Koop | nur der Server schreibt; `GetPlayerController 0` in UMPS vorher prüfen (S4-Entwurf §6) |

### 5.5 Migrationsplan (testbare Schritte)

| Schritt | Inhalt | Prüfung | Rückweg |
|---|---|---|---|
| M0 | Rechner + Vektoren ins Repo (ohne Editor) | `python -I Tools/ash_tables/ash_vorteile_rechner.py` → ok | Datei löschen (mit Freigabe) |
| M1 | `Min,Max` + Krit-Zeilen in `ash_attribute.csv`, Prüfskript erweitert | `ash_faehigkeiten_pruefen.py` „ok“ | Spalten leer lassen |
| M2 | Structs + `DT_AshAttribute` per Apply-Skript | Prüfskript vergleicht DT mit CSV, Exit 0 | DT neu erzeugen |
| M3 | `AC_AshVorteile` am Spieler, Testknoten lernen | Log `delta`-Zeilen = Rechner (Golden) | Komponente abhängen |
| M4 | Haken Unlock/Laden/Respec | Speichern → Laden → identische Summen (keine Verdopplung) | Haken entfernen |
| M5 | Krit und erste Verbraucher | Testpuppe, fester Zufalls-Stream, 1000 Hiebe: Trefferzahl = Rechner | Verbraucher auf alten Wert |
| M6 | Koop | Zwei-Rechner-Test: Gast sieht nur eigene Summen, Host rechnet | — |

Jeder Schritt bekommt einen eigenen Commit. Testkarte: Hof „Fähigkeiten“ mit Schild und Prüfpunkt „Summen im Log“.

### 5.6 Teststrategie

- **Unit:** Vektoren 23–30 (Rechner) und je Format ein Blueprint-Fall.
- **Property:** Reihenfolge der Quellen egal; Hinzu + Weg = neutral; Ergebnis immer in [Min, Max] (300 Fälle, fester Startwert).
- **Golden:** Das Blueprint loggt `AshVorteile|wert|Attr|Grund|pct|abs|end`. Ein kleines Skript liest `Ash.log` (Zeit in UTC) und vergleicht mit dem Rechner.
- **Regression:** Rechner und Prüfskript laufen bei jeder Änderung an `ash_attribute.csv` und `ash_faehigkeiten.csv`.

### 5.7 Patch-Drift-Schutz (nur A/D)

Dieser Bericht gilt für SHA-256 `c94a…ed98f` und PE-Zeit 06.11.2026 01:33:57 UTC. Drift-Marker: die 13 Byte-Folgen aus §2.1 (rel32 als Platzhalter). Bei einem neuen Build zuerst Hash vergleichen; bei Abweichung die Folgen suchen. Fehlt eine, gilt der zugehörige Befund als ungeprüft. Für C nicht nötig, weil Ash nicht vom CD-Build abhängt.

### 5.8 Beobachtbarkeit

Log-Zeilen (Kategorie `AshVorteile`, nur auf dem Server, im Versand-Build aus): `delta` (Attribut, Quelle, Summen alt→neu), `geklemmt` (roh, Grenze), `attribut_fehlt`, `ueberlauf`, `alleneu` (Anzahl Quellen). So bleibt im Koop sichtbar, woher ein Wert kommt (vgl. Schaden-Entwurf §5.5 „benannter Ablehnungsgrund“).

### 5.9 Was ausdrücklich nicht eingebaut wird

| Nicht | Warum | Wie das Feature trotzdem geht |
|---|---|---|
| Zeit-Regeneration (Kind 2), Regen-Rest ÷100 | UMPS hat eigene Regeneration; CD rechnet sie über `double` | Regen-Boni als Attribut, UMPS liest `AshWert` |
| eingefrorene Prozent-Deltas (Typ 8) | Drift bei Basisänderung | Prozent bei jeder Abfrage neu |
| richtungsabhängige Klemmung, unsichtbarer Vorrat | Werte außerhalb der Grenzen möglich | Klemmung beim Lesen |
| Caps und Version im Spielstand | veraltete Caps nach einem Patch | Grenzen aus der CSV, Summen neu berechnet |
| Material-Krit, CD-Krit-Formel, CD-Zahlen | unbelegt | eigene Werte in `ash_schaden.csv` |
| Festkomma-Multiplikation 10⁶ mit Überlaufprüfung | unnötig bei Ash-Größen | Int64 reicht, Grenzprüfung bei den Summen |

---

## 6. Risiko- und Lückenregister

| Lücke | Auswirkung auf den Einbau | Wahrscheinlichkeit | Gegenmaßnahme | Prüfweg |
|---|---|---|---|---|
| Krit-Formel in CD unbekannt | keine; Ash-Formel ist eigenes Design | sicher (offen) | Formel als [DESIGN] markiert, Werte in CSV | Schritt 5 in §7 |
| Zahlenwerte (Basis/Min/Max) unbekannt | keine; Ash nutzt eigene Werte | sicher | Enshrouded-Ablesung + eigene Werte | — (PAZ tabu) |
| Min/Max-Init (Slots) unbekannt | keine für Ash; für das CD-Verständnis: Slot mit min = max = 0 sperrt alle Erhöhungen | mittel | Ash: Grenzen Pflicht im Prüfskript | Schritt 4 in §7 |
| Build-Drift | betrifft nur A/D | hoch (Patches) | Hash + Byte-Signaturen (§5.7) | Signatursuche |
| Festkomma-Rundung | Abweichung ±0,001 je Prozentrechnung; CD schneidet ab | mittel | überall Division Richtung null, Vektoren 28/29 | Golden-Test |
| Indirekte Aufrufe unentdeckt | CD-Aussage „einziger Pfad“ war schon falsch; für Ash egal | hoch | Aussagen nur für E8/E9/RIP/abs64 treffen | Register-Calls über `[vt+0x330]`-Ziele verfolgen |
| Obfuskation im `.tls$` (Schrottfolgen ab `0x14b613731`, `0x14b619cb7`) | lineare Scans übersehen Code | mittel | nur von bekannten Sprungzielen aus lesen | — |
| Save-Restore-Reihenfolge (CD: Summe restauriert, Buffs ggf. neu angewendet) | Ash: keine, da nur Quellen gespeichert | Ash niedrig | `AlleNeu` nach dem Laden; Test M4 | Speichern/Laden zweimal hintereinander |
| Fehldeutung der „Codes“ (behoben) | Folgefehler in Einplanung/Entwurf („Krit in zwei Werten genauer ansehen“) | — | Einplanung bei Gelegenheit berichtigen | — |
| Blueprint: Maps replizieren nicht | Summen kämen beim Client nicht an | sicher, wenn Map genutzt | Array + lokaler Cache | Zwei-Rechner-Test |
| Struct-Anlage per Werkzeug (Lehre U5) | Bau blockiert | mittel | Handanlage durch S7even oder parallele Arrays | M2 |
| `GetPlayerController 0` in UMPS | Gast bekommt Host-Werte | mittel | eigener Controller | S4 §6, M6 |

**Was die Lücken wirklich blockieren:** nur einen „CD-genauen“ Nachbau (Krit, Zahlen, Min/Max). Den Ash-Einbau blockiert keine davon.

---

## 7. Die 5 wichtigsten nächsten Schritte am Artefakt

| Nr. | Ziel | Anker | Erwartetes Ergebnis |
|---|---|---|---|
| 1 | Dispatcher neu deuten: Wozu dient der zusammengesetzte String? | `0x141094769` (`mov rcx,[r14+0x180]` nach dem Anhängen), String `IncreaseCriticalRate` @ VA `0x145a4a8e8` | Der String ist ein Schlüssel für eine Hash-/Namenssuche; der Rückgabewert dort ist die echte Stat-Kennung. Damit wäre O12 neu und richtig lösbar |
| 2 | Tabellen-Stat 0 bestimmen (Ziel von Typ 8 und Sonderpfad) | Global `0x1471c0498` / `0x1471c04a0` (Auswahl über `gs:[0x58]+0x1eb`), Feld `+0x10 → +0xa0`; Schreiber per RIP-Xref auf `0x1471c0498` | Eintrag 0 = HP-Stat (`Hp` steht vorn in beiden Key-Listen @ `0x5cb4920/60`); bestätigt `0x1418e5a00` als Leben-Pfad mit Untergrenze ≥ 1,000 |
| 3 | Record-Schreiber lesen (nur ab bekannten Einstiegen) | `0x14b61bc10` (Aufrufer `0x14b619c40`, `0x14b5f56c3`, `0x14b5f570a`) | schreibt `rec+0x08`, setzt `rec+0x38` (letzte Zeit) und meldet; keine Multiplikation |
| 4 | Min/Max-Initialisierung der Slots | Muster „Index `shl 5`, `add reg,[comp+0x18]`, dann Store auf `+0x08`/`+0x10`“ im Bereich `0x1418e0000–0x1418f0000` und `.tls$`; Vergleich mit `0x1418e3b20` | eine Init-Funktion beim Komponentenaufbau, die Min/Max aus `statusinfo` setzt (O13) |
| 5 | Krit-Konsument von der Anzeige her | `" (Critical)"` @ VA `0x1459f6d70` (Datei `0x59f6170`) → RIP-Xrefs → Feld in `OutDataFromDamageProcess` → dessen Schreiber | ein Bool/Byte im Ergebnis-Objekt; der Schreiber enthält den Zufallswurf und liefert die echte Krit-Rechnung (O1) |
