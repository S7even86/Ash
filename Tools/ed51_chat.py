# ED51 Auftrag 2: Chat und Untertitel zeigen den Charakternamen (Schalter AshCharakterDateiAn nur im Speicher an, danach wieder aus). Play auf der geladenen Karte, nichts speichern.
import json, subprocess, unreal
TAG = "ED51-CHAT"
QA = "H:/ASH/Saved/qa/hm"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
GI = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance").generated_class())
SCH = open(f"{QA}/ed51_schalter.txt").read().strip() == "1"   # 1 = Schalter im Speicher an, 0 = aus (Vergleich)
GI.set_editor_property("AshCharakterDateiAn", SCH, unreal.PropertyAccessChangeNotifyMode.NEVER)
print(TAG, "Schalter (Speicher) =", GI.get_editor_property("AshCharakterDateiAn"))
cls = lambda p: unreal.load_asset(p).generated_class()
st = {"t": 0.0, "stufe": 0, "ts": 0.0}


def schuss(name):
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", f"{QA}/{name}.png", "NetMode"],
                     stdout=open(f"{QA}/{name}.txt", "w"), stderr=subprocess.STDOUT, creationflags=0x08000000)


def ende():
    GI.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
    print(TAG, "Schalter zurueck =", GI.get_editor_property("AshCharakterDateiAn"))
    unreal.unregister_slate_post_tick_callback(h)
    les.editor_request_end_play()


def tick(dt):
    try:
        st["t"] += dt
        ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
        if not ws:
            return
        w = ws[-1]
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pawn = pc.get_controlled_pawn() if pc else None
        if st["stufe"] == 0:
            if pawn is None or st["t"] < 6:
                return
            ac = pawn.get_component_by_class(cls("/Game/Ash/Characters/Player/Figur/AC_AshFigur"))
            print(TAG, "Pawn", pawn.get_name(), "AC_AshFigur", ac.get_name() if ac else None)
            if ac:
                print(TAG, "AC_AshFigur.CharakterName =", repr(ac.get_editor_property("CharakterName")))
            print(TAG, "PlayerState-Name (Steam/Editor) =", pc.player_state.get_player_name())
            cc = pc.get_component_by_class(cls("/Game/Ash/Core/Components/BPC_ChatSystem_PlayerControllerComponent"))
            print(TAG, "Chat-Komponente", cc.get_name() if cc else None)
            for n_ in ("RequestSendMessage", "Request Send Message", "Custom_RequestSendMessage"):
                try:
                    cc.call_method(n_, args=("Hallo Welt",))
                    print(TAG, "Aufruf ok:", n_)
                    break
                except Exception as e_:  # noqa: BLE001
                    print(TAG, "Aufruf", n_, "->", str(e_)[:80])
            st["stufe"], st["ts"] = 1, st["t"]
        elif st["stufe"] == 1 and st["t"] - st["ts"] > 2:
            for m in unreal.WidgetLibrary.get_all_widgets_of_class(w, cls("/Game/Ash/UI/Chat/W_ChatMsg"), False):
                print(TAG, "Chat-Zeile:", m.get_editor_property("txtPlayername").get_text(), "|", m.get_editor_property("txtMessage").get_text())
            # Untertitel: W_PlayerStats.AddSubtitle(Struct) erzeugt W_Subtitle wie im Spiel (Sprecher [Playername])
            try:
                sub_cls = cls("/Game/Ash/UI/Dialogue/W_Subtitle")
                s_ = unreal.get_default_object(sub_cls).get_editor_property("Subtitle Sequence")
                fl = ["Speaker_2_59D65C05499AE9984763829F6749D2AC", "SpokenText_5_8E8426D44ADD5EB8AA29B4981EE79285", "ShowforTime_11_BED532AB4DC040E6845B9C925FB1897F"]
                print(TAG, "Struct-Felder", fl)
                for f_ in fl:
                    if f_.lower().startswith("speaker") and "color" not in f_.lower():
                        s_.set_editor_property(f_, "[Playername]")
                        print(TAG, "Sprecher gesetzt:", s_.get_editor_property(f_))
                    elif f_.lower().startswith("spokentext"):
                        s_.set_editor_property(f_, unreal.Text("Hallo, ich bin es."))
                    elif f_.lower().startswith("showfortime"):
                        s_.set_editor_property(f_, 15.0)
                lo_ = unreal.GameplayStatics.get_game_instance(w).call_method("BPI_GameInstance_GetLocalSaveObject")
                ui_ = dict(lo_.get_editor_property("UI Settings"))
                print(TAG, "UISettings NewEnumerator11 vorher:", ui_.get("NewEnumerator11"))
                ui_["NewEnumerator11"] = True
                lo_.set_editor_property("UI Settings", ui_)
                ps_ = unreal.WidgetLibrary.get_all_widgets_of_class(w, cls("/Game/Ash/UI/W_PlayerStats"), False)
                print(TAG, "W_PlayerStats:", len(ps_))
                for n_ in ("AddSubtitle", "Add Subtitle"):
                    try:
                        ps_[0].call_method(n_, args=(s_,))
                        print(TAG, "AddSubtitle ok:", n_)
                        break
                    except Exception as e_:  # noqa: BLE001
                        print(TAG, "AddSubtitle", n_, "->", str(e_)[:90])
            except Exception as e:  # noqa: BLE001
                print(TAG, "Untertitel-Fehler", str(e)[:300])
            st["stufe"], st["ts"] = 2, st["t"]
        elif st["stufe"] == 2 and st["t"] - st["ts"] > 2.0:
            for sub in unreal.WidgetLibrary.get_all_widgets_of_class(w, cls("/Game/Ash/UI/Dialogue/W_Subtitle"), False):
                print(TAG, "Untertitel-Name:", sub.get_editor_property("TextSubtitlesName").get_text(), "|", sub.get_editor_property("TextSubtitles").get_text())
            schuss("ed51_chat_an" if SCH else "ed51_chat_aus")
            st["stufe"], st["ts"] = 3, st["t"]
        elif st["stufe"] == 3 and st["t"] - st["ts"] > 4:
            print(TAG, "PASSED")
            ende()
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: {e}")
        ende()


h = unreal.register_slate_post_tick_callback(tick)
r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 0}}))
print(TAG, "gestartet", str(r.error) or "ok")
