# ed64: Hilfs-Widgets (Gruende unter gesperrten Knoepfen) + Rueckfrage im Laden-Fenster: Cancel Hauptknopf, Loeschen schlicht.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
M = "/Game/Ash/UI/Menus/"
text_neu(M + "WBP_AshSaveWindow", "LaufGrund", "DetailDaten", "DZeile")
text_neu(M + "WBP_AshWorlds", "Grund", "ListeInhalt", "Leer", index=3)
text_neu(M + "WBP_AshCharacters", "Grund", "ListeInhalt", "Leer", index=3)
# Name-Grund im Aussehen: direkt hinter dem Namensfeld
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"
inh = w_(P, "Inhalt"); nf = w_(P, "NameFeld")
idx = list(inh.get_all_children()).index(nf) + 1
text_neu(P, "NameGrund", "Inhalt", "NameLabel", index=idx)
# Laden-Fenster: Rueckfrage tauscht die Stile (Cancel = Hauptknopf, Delete schlicht)
S = M + "WBP_AshSaveWindow"
ja, nein = w_(S, "FrageJa"), w_(S, "FrageNein")
jt, nt = w_(S, "FrageJaText"), w_(S, "FrageNeinText")
try:
    sj, sn = ja.get_editor_property("widget_style"), nein.get_editor_property("widget_style")
    ja.set_editor_property("widget_style", sn); nein.set_editor_property("widget_style", sj)
    print("Knopfstile getauscht")
except Exception as e:
    print("Stil-Tausch Fehler", e)
for pr in ("font", "color_and_opacity"):
    a, b = jt.get_editor_property(pr), nt.get_editor_property(pr)
    jt.set_editor_property(pr, b); nt.set_editor_property(pr, a)
print("Texte getauscht", w_(S, "FrageNeinText").get_editor_property("text"), w_(S, "FrageJaText").get_editor_property("text"))
for p in (S, M + "WBP_AshWorlds", M + "WBP_AshCharacters", P):
    print(p, BT.compile_blueprint(unreal.load_asset(p)) if False else "")
