# Texte des Hauptmenü-Umbaus: Schlüssel hm.* (Englisch zuerst, Deutsch als Übersetzung). Wird von hm_menue.py (Abschnitt st) in
# ash_st_texte.csv eingetragen. {0} … = Platzhalter, ersetzt von BFL_AshMenuDaten.Fmt.
HM_TEXTE = [
    # Band
    ("hm.continue", "Continue", "Weiterspielen"),
    ("hm.worlds", "Worlds", "Welten"),
    ("hm.coop", "Join Co-op", "Koop beitreten"),
    ("hm.characters", "Characters", "Charaktere"),
    ("hm.config", "Configuration", "Einstellungen"),
    ("hm.quit", "Quit", "Beenden"),
    ("hm.continue_sub", "{0} · {1} · Day {2}, {3}", "{0} · {1} · Tag {2}, {3}"),
    ("hm.continue_none", "no saved game", "kein Spielstand"),
    ("hm.offline", "{0} is offline", "{0} ist nicht erreichbar"),
    ("hm.day_time", "Day {0}, {1}", "Tag {0}, {1}"),
    # gemeinsam
    ("hm.back", "Back", "Zurück"),
    ("hm.cancel", "Cancel", "Abbrechen"),
    ("hm.yes", "Yes", "Ja"),
    ("hm.no", "No", "Nein"),
    ("hm.settings", "Settings", "Einstellungen"),
    ("hm.backups", "Backups", "Sicherungen"),
    # Reise-Regel (drei Stufen) und Beitritt
    ("hm.travel.world", "World characters only", "Nur Welt-Charaktere"),
    ("hm.travel.gear", "Gear and skills", "Ausrüstung und Können"),
    ("hm.travel.all", "Everything", "Alles"),
    ("hm.travel.world_desc", "Everyone starts fresh here", "Hier fängt jeder neu an"),
    ("hm.travel.gear_desc", "Weapons, armor, tools and skills travel with a character. Supplies stay in the world where they were gathered.",
     "Waffen, Rüstung, Werkzeug und Können reisen mit dem Charakter. Vorräte bleiben in der Welt, in der sie gesammelt wurden."),
    ("hm.travel.all_desc", "For friends who trust each other", "Für Freunde, die einander vertrauen"),
    ("hm.who.nobody", "Nobody", "Niemand"),
    ("hm.who.friends", "Friends", "Freunde"),
    ("hm.who.everyone", "Everyone", "Alle"),
    ("hm.who.nobody_desc", "Solo play. You can open the world later.", "Allein spielen. Die Welt lässt sich später öffnen."),
    ("hm.who.friends_desc", "Only friends can join.", "Nur Freunde können beitreten."),
    ("hm.who.everyone_desc", "Anyone can join through Open Worlds.", "Jeder kann über Offene Welten beitreten."),
    ("hm.mark.solo", "Solo", "Allein"),
    ("hm.mark.friends", "Friends", "Freunde"),
    ("hm.mark.everyone", "Everyone", "Alle"),
    # Worlds
    ("hm.w.enter", "Enter", "Betreten"),
    ("hm.w.new", "New World", "Neue Welt"),
    ("hm.w.empty", "No world yet.", "Noch keine Welt."),
    ("hm.w.guests", "Guests may bring", "Gäste dürfen mitbringen"),
    ("hm.w.left", "{0} left here", "{0} ließ hier zurück"),
    ("hm.w.backup", "Last backup", "Letzte Sicherung"),
    ("hm.w.enter_as", "Enter as {0}", "Als {0} betreten"),
    ("hm.w.nothing", "nothing", "nichts"),
    ("hm.w.line", "Day {0} · played {1}", "Tag {0} · gespielt {1}"),
    # New World
    ("hm.nw.name", "World name", "Weltname"),
    ("hm.nw.who", "Who may join", "Wer beitreten darf"),
    ("hm.nw.other", "Other choices", "Andere Möglichkeiten"),
    ("hm.nw.create", "Create", "Anlegen"),
    ("hm.nw.hint", "Name of the new world", "Name der neuen Welt"),
    ("hm.nw.err_empty", "Give the world a name.", "Gib der Welt einen Namen."),
    ("hm.nw.err_dup", "A world with this name already exists.", "Eine Welt mit diesem Namen gibt es schon."),
    ("hm.nw.change", "World settings", "Welt-Einstellungen"),
    ("hm.nw.save", "Save", "Speichern"),
    # Backups
    ("hm.b.restore", "Restore", "Zurückholen"),
    ("hm.b.empty", "No backups yet.", "Noch keine Sicherung."),
    ("hm.b.auto", "Automatic", "Automatisch"),
    ("hm.b.named", "Named", "Benannt"),
    ("hm.b.char", "{0} in this backup", "{0} in dieser Sicherung"),
    ("hm.b.lost", "Lost in this world", "In dieser Welt verloren"),
    ("hm.b.lost_after", "Everything after {0}", "Alles nach {0}"),
    ("hm.b.ask_title", "Restore", "Zurückholen"),
    ("hm.b.ask", "World and {0} go back to this backup. Everything after {1} is lost.", "Welt und {0} gehen auf diese Sicherung zurück. Alles nach {1} geht verloren."),
    ("hm.b.line", "{0} · Day {1}, {2}", "{0} · Tag {1}, {2}"),
    # Join Co-op
    ("hm.c.join", "Join", "Beitreten"),
    ("hm.c.join_as", "Join as {0}", "Als {0} beitreten"),
    ("hm.c.you_bring", "You bring", "Du bringst mit"),
    ("hm.c.you_bring_gear", "Your gear, level and skills", "Deine Ausrüstung, Stufe und dein Können"),
    ("hm.c.you_bring_all", "Everything you carry", "Alles, was du trägst"),
    ("hm.c.stays", "Stays in {0}", "Bleibt in {0}"),
    ("hm.c.fresh", "You start with a new character in this world.", "Du beginnst in dieser Welt mit einem neuen Charakter."),
    ("hm.c.yours", "Your character in this world: Level {0}", "Dein Charakter in dieser Welt: Stufe {0}"),
    ("hm.c.warn", "{0} will not come with you. They stay in {1}. Store them in a chest first if you want them safe.",
     "{0} kommt nicht mit. Es bleibt in {1}. Lege es vorher in eine Kiste, wenn es sicher sein soll."),
    ("hm.c.warn_title", "Leaving things behind", "Etwas bleibt zurück"),
    ("hm.c.anyway", "Join anyway", "Trotzdem beitreten"),
    ("hm.c.more", "and {0} more", "und {0} weitere"),
    ("hm.c.empty", "No friend is online.", "Kein Freund ist online."),
    ("hm.c.host_line", "Host {0} · Day {1}", "Gastgeber {0} · Tag {1}"),
    ("hm.c.title", "Join a World", "Welt beitreten"),
    ("hm.c.no_worlds", "No open world found.", "Keine offene Welt gefunden."),
    ("hm.nw.name_desc", "Shown in your world list and to everyone who joins.", "Steht in deiner Weltliste und bei allen, die beitreten."),
    ("hm.c.row_line", "Host {0} · {1} of {2} players", "Gastgeber {0} · {1} von {2} Spielern"),
    ("hm.c.row_inv", "Invitation from {0} · {1} of {2} players", "Einladung von {0} · {1} von {2} Spielern"),
    ("hm.c.pick", "Pick a world on the left to see what comes with you.", "Wähle links eine Welt, dann siehst du, was mitkommt."),
    ("hm.c.stays_none", "Nothing stays behind", "Nichts bleibt zurück"),
    ("hm.c.stays_label", "Stays behind", "Bleibt zurück"),
    ("hm.c.bring_none", "Nothing", "Nichts"),
    # Characters
    ("hm.ch.one", "Character", "Charakter"),
    ("hm.ch.new", "New Character", "Neuer Charakter"),
    ("hm.ch.delete", "Delete", "Löschen"),
    ("hm.ch.appearance", "Appearance", "Aussehen"),
    ("hm.ch.choose", "Choose", "Wählen"),
    ("hm.ch.skills", "Skills", "Können"),
    ("hm.ch.carries", "Carries", "Trägt"),
    ("hm.ch.lastworld", "Last world", "Letzte Welt"),
    ("hm.ch.empty", "No character yet.", "Noch kein Charakter."),
    ("hm.ch.last", "Last in {0} · {1} h played", "Zuletzt in {0} · {1} h gespielt"),
    ("hm.ch.level", "Level {0}", "Stufe {0}"),
    ("hm.ch.level_played", "Level {0} · {1} h played", "Stufe {0} · {1} h gespielt"),
    ("hm.ch.del_title", "Delete", "Löschen"),
    ("hm.ch.del_ask", "Delete {0}? The file is set aside, not erased.", "{0} löschen? Die Datei wird beiseitegelegt, nicht gelöscht."),
    ("hm.ch.unnamed", "New character", "Neuer Charakter"),
    # Appearance
    ("hm.ap.name", "Name", "Name"),
    ("hm.ap.name_hint", "Character name", "Name des Charakters"),
    # Lager
    ("hm.cp.not_ready", "not ready yet", "noch nicht bereit"),
]
HM_TEXTE += [
    ("hm.b.today", "Today {0}", "Heute {0}"),
    ("hm.b.yesterday", "Yesterday {0}", "Gestern {0}"),
]
HM_TEXTE += [
    ("hm.w.nobackup", "No backup yet.", "Noch keine Sicherung."),
    ("hm.ch.noskills", "No skills yet.", "Noch kein Können."),
    ("hm.ch.nogear", "Nothing worn or carried.", "Nichts am Körper."),
]
HM_TEXTE += [
    ("hm.ch.skills_line", "Survivor {0} · Agility {1} · Power {2}", "Überleben {0} · Gewandtheit {1} · Kraft {2}"),
]
HM_TEXTE += [
    ("hm.ch.noworld", "Not played yet.", "Noch nicht gespielt."),
]
HM_TEXTE += [
    ("fig.hide_clothing", "Hide clothing", "Kleidung ausblenden"),
    ("fig.show_clothing", "Show clothing", "Kleidung einblenden"),
]
HM_TEXTE += [
    ("hm.no_char", "Choose a character first.", "Wähle zuerst einen Charakter."),
    ("hm.continue_sub_nochar", "{1} · Day {2}, {3}", "{1} · Tag {2}, {3}"),
]
HM_TEXTE += [
    ("hm.w.line2", "Day {0} · {2} · played {1}", "Tag {0} · {2} · gespielt {1}"),
    ("hm.w.playtime", "Playtime", "Spielzeit"),
]

HM_TEXTE += [
    ("hm.w.max", "You can keep up to {0} worlds. Delete one first.", "Du kannst höchstens {0} Welten behalten. Lösche zuerst eine."),
    ("hm.ch.max", "You can keep up to {0} characters. Delete one first.", "Du kannst höchstens {0} Charaktere behalten. Lösche zuerst einen."),
]

HM_TEXTE += [
    ("hm.who.code", "Code", "Code"),
    ("hm.who.code_desc", "Hidden from Open Worlds. Join only with the world's code.", "Nicht in den Offenen Welten. Beitritt nur mit dem Code der Welt."),
    ("hm.mark.code", "Code", "Code"),
]

HM_TEXTE += [
    ("hm.landing.title", "ASH", "ASH"),
    ("hm.landing.continue", "Click to continue", "Klicke, um fortzufahren"),
]

HM_TEXTE += [
    ("hm.version.title", "Game version", "Spielversion"),
    ("hm.version.mismatch", "This world runs a different version of the game. Update both games to the same version.",
     "Diese Welt läuft mit einer anderen Spielversion. Aktualisiert beide Spiele auf dieselbe Version."),
]
