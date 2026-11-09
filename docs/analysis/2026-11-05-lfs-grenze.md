# LFS-Grenze: Messung, Wege, Empfehlung (05.11.)

Nachtmodus-Auftrag vom Koordinator. Gemessen wurde nur lesend, es wurde nichts gepusht und keine Einstellung geändert.

## Gemessen

| Repo | Konto | LFS im aktuellen Stand | LFS im ganzen Verlauf | Ungepusht |
|---|---|---|---|---|
| H:\ASH | s7games/Ash | 0,49 GB (1.377 Dateien) | **1,18 GB** (3.648 Objekte) | nichts, `main` gleich `origin/main` |
| G:\Game | S7even86/Ash | 8,6 GB (Spitze von `origin/phase0-fundament`) | **rund 24 GB** (63.013 Objekte, alle Zweige) | 41 Commits, nur **29 MB** LFS (41 Dateien, davon 18,8 MB `L_AshTests_V2.umap`) |

Gemessen mit `git lfs ls-files -l -s --all`, nach Kennung entdoppelt. Ungepusht mit `git lfs push --dry-run`. Gepusht ist bis 05f1115b6.

**H:\ASH: Wer belegt den Platz?**
- Verlauf: `Content/Dreamrise_UMSE/Blueprints` 286 MB, `Content/Ash/Core` 238 MB, `Content/Ash/Items` 123 MB, `Content/Ash/UI` 113 MB, `Content/Dreamrise_UMSE/Levels` 84 MB, drei Plugin-Binärordner zusammen 203 MB (UMSEDialogueEditor 71, AdvancedSessions 68, UltimateLoadingScreen 64).
- Aktueller Stand: Items 86 MB, die drei Plugin-Binärordner 203 MB, UI 64 MB, Core 57 MB.
- Ursache der Verdopplung: Das Umbenennen von Dreamrise nach Ash (Regel „keine Paket-Spuren in Namen“) ändert den Inhalt jeder `.uasset`. So entsteht pro Datei ein neues LFS-Objekt, das alte bleibt im Verlauf. Rund 0,69 GB der 1,18 GB sind solche alten Stände.

**G:\Game:** 29 MB ungepusht sind wenig. Der Push hängt, weil das Konto als Ganzes über dem Kontingent liegt, nicht wegen der neuen Dateien.

## Preise (Stand der Recherche 05.11.)

- **GitHub** hat die Datenpakete abgeschafft und rechnet jetzt nach Verbrauch ab. Free und Pro bekommen **10 GiB Speicher und 10 GiB Download pro Monat**. Darüber kostet Speicher **0,07 $ pro GiB und Monat**, Download **0,0875 $ pro GiB**.
- Ohne Zahlungsmittel oder mit Budget 0 $ ist LFS gesperrt: Push geht nicht mehr, Klonen liefert nur Zeiger.
- Früher galt 1 GB mit Datenpaketen zu 5 $ für je 50 GB. Wenn auf der Abrechnungsseite noch „1 GB“ steht, ist das Konto noch nicht auf die neue Abrechnung umgestellt. Das muss S7even dort nachsehen.
- **Azure DevOps:** LFS zählt nicht zur Repo-Grenze von 5 GB. Ein festes LFS-Kontingent nennt Microsoft nicht. Dritte schreiben „kostenlos unbegrenzt“, das ist **nicht bestätigt**. Bis 5 Nutzer kostenlos.
- **Gitea** (eigener Server, auch unter Windows): kostenlos, kann LFS und Sperren von Dateien. Nötig ist so viel Plattenplatz wie der ganze Verlauf.

## Drei Wege

| Weg | Kosten pro Monat | Risiko |
|---|---|---|
| **1. GitHub bezahlen:** Zahlungsmittel hinterlegen, LFS-Budget setzen | S7even86: rund 24 GiB, also 14 GiB über dem Kontingent, ≈ **1 $**. Dazu Download über 10 GiB, nur wenn jemand neu klont (ein Klon ≈ 9 GB). s7games: **0 $**, solange unter 10 GiB. Mit Budget 5 $ gedeckelt. | Gering. Nichts zieht um. Kosten steigen mit jedem neuen Stand großer Dateien, rund 0,07 $ pro GB. |
| **2. Azure DevOps als zweites Remote** | 0 $ (nicht bestätigt) | Mittel: Einrichtung und Hochladen von 24 GB, Kontingent unklar, zwei Remotes müssen gleich bleiben. Neues Konto für S7even. |
| **3. Lokal: Gitea oder Bare-Repo auf zweiter Platte, Ordner nur sichern** | 0 $ (Strom, Platte) | Hoch: Keine Kopie außer Haus, bei Brand oder Diebstahl ist alles weg. Der Freund kommt nur ran, wenn der Server erreichbar ist. Pflege liegt bei S7even. |

## Empfehlung

**Weg 1.** Das ist der kleinste Eingriff, kostet etwa 1 $ im Monat, und die gewohnten Abläufe bleiben. Ein Budget von 5 $ pro Konto verhindert Überraschungen.

Nebenbei: G:\Game wird nach dem Umzug auf UMPS zum Archiv, dann wächst es kaum noch. H:\ASH liegt bei der neuen Abrechnung weit unter 10 GiB. Weg 3 lohnt sich zusätzlich als Sicherung, nicht als Ersatz.

## Handgriffe für S7even (morgen)

1. Auf github.com als **S7even86** anmelden. Unter Settings → Billing and licensing → Usage → Git LFS ablesen, wie viel belegt ist und ob dort 1 GB oder 10 GiB steht.
2. Unter Payment information ein Zahlungsmittel hinterlegen.
3. Unter Budgets and alerts ein Budget für **Git LFS** von **5 $** anlegen, mit Hinweis bei 75 %.
4. Schritt 1 bis 3 als **s7games** wiederholen. Wenn dort schon 10 GiB stehen, reicht nachsehen.
5. Im Chat Bescheid geben. Dann wird G:\Game `phase0-fundament` gepusht (41 Commits, 29 MB LFS).

Zahlungen macht nur S7even.

## Quellen

- [GitHub Docs: Git LFS billing](https://docs.github.com/en/billing/concepts/product-billing/git-lfs)
- [GitHub Docs: About billing for Git LFS](https://docs.github.com/en/billing/using-the-new-billing-platform/about-billing-for-git-large-file-storage)
- [Microsoft: Git limits (Azure DevOps)](https://learn.microsoft.com/en-us/vsts/git/limits?view=vsts)
- [Anchorpoint: Gitea unter Windows](https://anchorpoint.app/blog/how-to-set-up-a-local-git-server-on-windows-in-10-minutes-using-gitea)
- [Steve Streeting: Unreal mit Gitea, LFS und Sperren](https://www.stevestreeting.com/2020/08/09/my-unreal-engine-vcs-setup-gitea--git--lfs--locking/)

## Aus STAND übernommen (09.11.2026)

- **Nachtmodus 04./05.11. (Chat „Anweisungen“, Aufträge des Koordinators, ohne Editor):** [LFS-Grenze](analysis/2026-11-05-lfs-grenze.md) (GitHub gibt jetzt 10 GiB frei, G:\Game liegt bei rund 24 GB, ungepusht nur 29 MB; Empfehlung Budget 5 $ je Konto, Handgriffe für S7even), [STAND-Sichtung für den Umzug](analysis/2026-11-05-stand-sichtung-umzug.md) (177 Punkte: A 74, B 54, C 4, D 34, ? 11), [Steam-Seite](analysis/2026-11-05-steam-seite.md) (Texte, Tags, Bilder, Weg zum Branch „freunde“, 100 $ Steam Direct), [U3b-Schritte](superpowers/plans/2026-11-05-u3b-bauen-schritte.md) mit Zuordnung `Tools/ash_tables/u3b_bauteile.csv` (197 Bauteile), [U4a-Schritte](superpowers/plans/2026-11-05-u4a-schritte.md) mit `u4a_fenster.csv` (alle 66 Ash-Fenster), [U4b-Schritte](superpowers/plans/2026-11-05-u4b-schritte.md) mit `u4b_menues.csv`. Wartet auf S7even: Handgriffe LFS und Steam, Fragen ESRPG-Deko, Wurzel der Fenster (6), Startkarte (7), Ladebildschirm (8), alle auf der Morgen-Seite des U2-Chats. Dazu am 04.11.: sieben Skills aus awesome-gamedev-agent-skills in `.claude/skills/` (Vorrang-Regel in CLAUDE.md), Regel „Save Content“ beim Editor-Beenden.
