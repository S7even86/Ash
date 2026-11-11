# Aufgabe 4: Seite New World (Muster Einstellungen: links Zeilen mit ‹ Wert ›, rechts Erklärung zur gewählten Zeile).
# Wird von hm_menue.py per exec geladen (teilt dessen Globals). Abschnitte: neuewelt_designer | neuewelt_erkunden | neuewelt_logik
P_NW = f"{MENUS}/WBP_AshNewWorld"
VN = "Variables|WBP_AshNewWorld|Get"
REISE_K = ["hm.travel.all", "hm.travel.gear", "hm.travel.world"]   # Stufe wie im Speicher-Umbau: 0 alles reist, 1 Ausrüstung und Können, 2 nur Welt-Charaktere (korrigiert 11.11.)
WER_K = ["hm.who.nobody", "hm.who.friends", "hm.who.everyone"]


def opt_text(keys, idx, suffix=""):
    """DSL: Text aus ST_AshUI je Index 0/1/2 (idx = DSL-Ausdruck)."""
    k = [x + suffix for x in keys]
    return (f'(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key '
            f'(select (== {idx} 0) "{k[0]}" (select (== {idx} 1) "{k[1]}" "{k[2]}")))')


def nw_zeile(bp, i, label_key, eingabe_feld):
    """Zeile i der linken Liste: Grund, Goldrand (nur gewählt sichtbar), Beschriftung links, rechts Eingabefeld oder ‹ Wert ›."""
    r = add(bp, C["Overlay"], f"Z{i}", "ListeInhalt")
    slot(r, pad=(0, 0, 0, 6), h="FILL")
    vis(r, "VISIBLE")
    for n, tint, ol in ((f"Z{i}Normal", lin("#121216", 0.5), (1, lin("#FFFFFF", 0.08))), (f"Z{i}Wahl", lin("#D9A84A", 0.08), (1, lin("#D9A84A")))):
        im = add(bp, C["Image"], n, f"Z{i}")
        image(im, brush(draw="ROUNDED_BOX", tint=tint, outline=ol))
        slot(im, h="FILL", v="FILL")
        vis(im, "HIT_TEST_INVISIBLE")
    vis(w_(bp, f"Z{i}Wahl"), "COLLAPSED")
    h = add(bp, C["HorizontalBox"], f"Z{i}H", f"Z{i}")
    slot(h, pad=(14, 11, 14, 11), h="FILL", v="CENTER")
    vis(h, "SELF_HIT_TEST_INVISIBLE")
    lb = htext(bp, f"Z{i}Label", f"Z{i}H", G_EINST)
    lb.set_editor_property("text", st(label_key))
    slot(lb, fill=True, v="CENTER")
    if eingabe_feld:
        sb = add(bp, C["SizeBox"], "EingabeBox", f"Z{i}H")
        sb.set_width_override(380.0)
        e = eingabe(bp, "Eingabe", "EingabeBox", st("hm.nw.hint"))
        fs = e.get_editor_property("widget_style")
        t_ = fs.get_editor_property("text_style")
        t_.set_editor_property("font", hfont(G_EINST_WERT))
        fs.set_editor_property("text_style", t_)
        fs.set_editor_property("padding", unreal.Margin(10, 5, 10, 5))
        e.set_editor_property("widget_style", fs)
        slot(sb, v="CENTER")
        return
    pl = htext(bp, f"Z{i}Pl", f"Z{i}H", G_EINST_WERT, "‹")
    slot(pl, pad=(0, 0, 14, 0), v="CENTER")
    vis(pl, "VISIBLE")
    wt = htext(bp, f"Z{i}Wert", f"Z{i}H", G_EINST_WERT, "")
    slot(wt, v="CENTER")
    pr = htext(bp, f"Z{i}Pr", f"Z{i}H", G_EINST_WERT, "›")
    slot(pr, pad=(14, 0, 0, 0), v="CENTER")
    vis(pr, "VISIBLE")


if ABSCHNITT_HM == "neuewelt_designer":
    bp = P_NW
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.80)))
    slot(ab, h="FILL", v="FILL")
    sbx = add(bp, C["SizeBox"], "Mitte169", "Wurzel")
    sbx.set_width_override(1920.0)
    slot(sbx, h="CENTER", v="FILL")
    add(bp, C["Overlay"], "Mitte169O", "Mitte169")
    lr = add(bp, FRAME_C, "ListeRahmen", "Mitte169O")
    slot(lr, pad=(96, 130, 864, 108), h="FILL", v="FILL")
    lr.set_editor_property("Titel", st("hm.w.new"))
    dr = add(bp, FRAME_C, "DetailRahmen", "Mitte169O")
    slot(dr, pad=(1094, 130, 96, 108), h="FILL", v="FILL")
    dr.set_editor_property("Titel", st("hm.w.guests"))
    for host, inhalt in (("ListeRahmen", "ListeInhalt"), ("DetailRahmen", "DetailInhalt")):
        if not w_(bp, inhalt):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{host}"),
                slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName=inhalt)
    nw_zeile(bp, 0, "hm.nw.name", True)
    nw_zeile(bp, 1, "hm.w.guests", False)
    nw_zeile(bp, 2, "hm.nw.who", False)
    gr = htext(bp, "Grund", "ListeInhalt", G_INFO, wrap=True, farbe=G_MARKE_GOLD)
    slot(gr, pad=(14, 2, 0, 0), h="FILL")
    vis(gr, "COLLAPSED")
    # rechts: gewählter Wert groß, ein Satz Zusatzinfo, darunter die anderen Möglichkeiten als Wertzeilen
    dg = htext(bp, "DGross", "DetailInhalt", G_NAME, upper=True, shadow=SCHATTEN, wrap=True)
    slot(dg, pad=(0, 4, 0, 0), h="FILL")
    dt = htext(bp, "DText", "DetailInhalt", G_INFO, wrap=True)
    slot(dt, pad=(0, 8, 0, 14), h="FILL")
    da = htext(bp, "DAnders", "DetailInhalt", G_MARKE, upper=True)
    da.set_editor_property("text", st("hm.nw.other"))
    slot(da, pad=(0, 6, 0, 2))
    hwert(bp, "DetailInhalt", "WA")
    hwert(bp, "DetailInhalt", "WB")
    fl = add(bp, C["SizeBox"], "Fueller", "DetailInhalt")
    slot(fl, fill=True)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "DetailInhalt")
    slot(kn, pad=(0, 17, 0, 0), h="RIGHT")
    for j, (n, key, haupt) in enumerate((("KnopfZurueck", "hm.back", False), ("KnopfAnlegen", "hm.nw.create", True))):
        k = hknopf(bp, n, "Knoepfe", key, haupt)
        slot(k, pad=(0 if j == 0 else 8, 0, 0, 0))
    namen = (["Z0", "Z1", "Z2", "Z0Wahl", "Z1Wahl", "Z2Wahl", "Eingabe", "Z1Wert", "Z2Wert", "Z1Pl", "Z1Pr", "Z2Pl", "Z2Pr", "Grund", "DGross", "DText", "DAnders",
              "WA", "WALabel", "WB", "WBLabel", "WAZeile", "WBZeile", "ListeRahmen", "DetailRahmen", "KnopfZurueck", "KnopfAnlegen", "KnopfAnlegenText"])
    print(TAG, "Variablen neu gesetzt:", variablen(bp, namen))
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("Auswahl", "int", {}), ("Reise", "int", {}), ("Wer", "int", {}), ("Fehler", "string", {}), ("Modus", "int", {}),
                           ("Schluessel", "string", {}), ("LetzterName", "string", {}), ("Lobby", unreal.load_asset(LOBBY).generated_class(), {})])
    meine.append(bp)
    print(TAG, "Seite", kompilieren(bp))
    speichern()


if ABSCHNITT_HM == "neuewelt_erkunden":   # Knoten-Kennungen suchen: Teile als Argumente
    b = unreal.load_asset(P_NW)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, [x for x in typen(g, t) if "ServerData" in x or "SaveGame|" in x or "Widget|" in x or "Utilities|" in x][:10])
exec(open("G:/Game/Tools/hm_neuewelt2.py", encoding="utf-8").read())
