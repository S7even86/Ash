# Einmalig (30.10.): Abschnitt zucht in Tools/add_wolf.mjs und Daten für die Zuchtstellen. Mehrfach ausführbar.
p = "G:/Game/Tools/add_wolf.mjs"
s = open(p, encoding="utf-8", newline="").read()
if "async function zucht()" not in s:
    neu = r'''// Zucht (30.10.): AC_AshZucht an der Zuchtstelle (Futtertrog). Server, alle 5 s: täglich 1 Futter aus dem Behälter -> mit Weibchen und Männchen alle BreedDays ein Jungtier,
// Jungtier nach GrowDays erwachsen (Zufall männlich/weiblich), täglich ein Erzeugnis. Tiere stehen nur nahe am Spieler, die Zahlen liegen hier; tote Tiere zählen ab.
const ZU = "/Game/Ash/Systems/Farming/AC_AshZucht.AC_AshZucht";
const DT_ITEMS_Z = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items";
const CONT_Z = "/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent.BP_ContainerComponent_C";
const BLD_Z = "Utilities|Casting|CastToBP_Building_BaseObject";
async function zucht() {
  await writeFn(AW, "SetTame", [], `(fn SetTame ()
  ; Zuchttier: flieht nicht, greift nicht an
  (Variables|Default|SetBehavior 3))`);
  await call("compile_blueprint", { blueprint: { refPath: AW }, warnings_as_errors: false });
  await ensureVars(ZU, [["Females", "int"], ["Males", "int"], ["Young", "int"], ["MaxAnimals", "int"], ["BreedDays", "int"], ["GrowDays", "int"], ["LastFedDay", "int"], ["LastBirthDay", "int"], ["NextGrowDay", "int"], ["LastProductDay", "int"],
    ["FoodRow", "name"], ["ProductRow", "name"], ["HasProduct", "bool"], ["ActivateRadius", "float"], ["DeactivateRadius", "float"], ["Active", "bool"], ["MinDist", "float"],
    ["SpawnF", ACTOR, { container: "ARRAY" }], ["SpawnM", ACTOR, { container: "ARRAY" }], ["SpawnK", ACTOR, { container: "ARRAY" }], ["Temp", ACTOR, { container: "ARRAY" }]]);
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: false });
  const ITEM = (row, n) => `(Utilities|Struct|MakeSTRItem (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${row}) ${n} -1 -1.0 -1.0)`;
  const CONT = `(Utilities|Casting|CastToBP_ContainerComponent :Object (Actor|GetComponentbyClass :self (Components|GetOwner) :ComponentClass "${CONT_Z}"))`;
  await writeFn(ZU, "SpawnAnimal", [["Which", "int"]], `(fn SpawnAnimal (Which)
  ; 0 Weibchen, 1 Männchen, 2 Jungtier: neben dem Trog, zahm, mit KI-Controller
  (bind off (Math|Vector|MakeVector :X (Math|Random|RandomFloatinRange :Min -500.0 :Max 500.0) :Y (Math|Random|RandomFloatinRange :Min -500.0 :Max 500.0) :Z 0.0))
  (bind (p onnav) (AI|Navigation|ProjectPointtoNavigation :Point (+ (Transformation|GetActorLocation :self (Components|GetOwner)) off) :QueryExtent (Math|Vector|MakeVector :X 300.0 :Y 300.0 :Z 500.0)))
  (bind a (Game|SpawnActorfromClass :Class (select (== Which 0) ${D("FemaleClass")} (select (== Which 1) ${D("MaleClass")} ${D("ChildClass")}))
    :SpawnTransform (Math|Transform|MakeTransform :Location (+ (select onnav p (+ (Transformation|GetActorLocation :self (Components|GetOwner)) off)) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z 160.0)))
    :CollisionHandlingOverride "AdjustIfPossibleButAlwaysSpawn"))
  (if (== Which 0) (Utilities|Array|AddUnique ${D("SpawnF")} a))
  (if (== Which 1) (Utilities|Array|AddUnique ${D("SpawnM")} a))
  (if (== Which 2) (Utilities|Array|AddUnique ${D("SpawnK")} a))
  (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a
    (:then
      (bind w (Utilities|Casting|CastToBP_AshEnemy_Wolf :Object a))
      (Class|ACAshWolf|SetTame :self (Class|BPAshEnemyWolf|GetAshWolf :self w))
      (Pawn|SpawnDefaultController :self w))
    (:CastFailed)))`);
  const PRUNE = (arr, zahl) => `(Utilities|Array|Clear ${D("Temp")})
  (for a ${D(arr)}
    (Utilities|Casting|CastToBP_Character_Base :Object a
      (:then (if (Class|BPCharacterBase|GetIsAlive :self (Utilities|Casting|CastToBP_Character_Base :Object a))
          (Utilities|Array|Add ${D("Temp")} a)))
      (:CastFailed)))
  (Variables|Default|Set${arr} ${D("Temp")})
  (Variables|Default|Set${zahl} (Utilities|Array|Length ${D(arr)}))`;
  await writeFn(ZU, "Prune", [], `(fn Prune ()
  ; tote oder fehlende Tiere zählen ab (nur wenn die Tiere gerade stehen)
  ${PRUNE("SpawnF", "Females")}
  ${PRUNE("SpawnM", "Males")}
  ${PRUNE("SpawnK", "Young")})`);
  await writeFn(ZU, "Fill", [], `(fn Fill ()
  ; so viele Tiere aufstellen, wie die Zahlen sagen (höchstens eins je Art pro Takt)
  (if (< (Utilities|Array|Length ${D("SpawnF")}) ${D("Females")}) (CallFunction|SpawnAnimal :Which 0))
  (if (< (Utilities|Array|Length ${D("SpawnM")}) ${D("Males")}) (CallFunction|SpawnAnimal :Which 1))
  (if (< (Utilities|Array|Length ${D("SpawnK")}) ${D("Young")}) (CallFunction|SpawnAnimal :Which 2)))`);
  const DROP = arr => `(for a ${D(arr)}
    (Utilities|Casting|CastToPawn :Object a
      (:then
        (bind c (Pawn|GetController :self (Utilities|Casting|CastToPawn :Object a)))
        (Utilities|IsValid c
          (:"Is Valid" (Actor|DestroyActor :self c) (Actor|DestroyActor :self a))
          (:"Is Not Valid" (Actor|DestroyActor :self a))))
      (:CastFailed)))
  (Utilities|Array|Clear ${D(arr)})`;
  await writeFn(ZU, "SleepAll", [], `(fn SleepAll ()
  ${DROP("SpawnF")}
  ${DROP("SpawnM")}
  ${DROP("SpawnK")})`);
  await writeFn(ZU, "OneChildGrows", [], `(fn OneChildGrows ()
  ; ältestes Jungtier wird erwachsen: stehendes entfernen, Zufall Weibchen/Männchen
  (Variables|Default|SetYoung (- ${D("Young")} 1))
  (if (> (Utilities|Array|Length ${D("SpawnK")}) 0)
    (bind a (Utilities|Array|Get ${D("SpawnK")} 0))
    (Utilities|Array|RemoveIndex ${D("SpawnK")} 0)
    (Actor|DestroyActor :self a))
  (if (Math|Random|RandomBool)
    (Variables|Default|SetFemales (+ ${D("Females")} 1))
    (else
      (Variables|Default|SetMales (+ ${D("Males")} 1)))))`);
  await writeFn(ZU, "DayStep", [["Day", "int"]], `(fn DayStep (Day)
  ; Füttern, Geburt, Wachsen, Erzeugnis
  ${CONT.replace(/^\(/, "(").slice(0, -1)}
    (:then
      (bind c ${CONT})
      (if (> Day ${D("LastFedDay")})
        (bind futter (Utilities|Array|MakeArray ${ITEM(D("FoodRow"), 1)}))
        (if (Container|Items|CheckRequiredItems :self c :RequiredItems futter)
          (Container|Items|RemoveRequiredItems :self c :RequiredItems futter)
          (Variables|Default|SetLastFedDay Day)))
      (bind gefuettert (== ${D("LastFedDay")} Day))
      (if (and gefuettert (and (and (> ${D("Females")} 0) (> ${D("Males")} 0))
            (and (< (+ (+ ${D("Females")} ${D("Males")}) ${D("Young")}) ${D("MaxAnimals")}) (>= (- Day ${D("LastBirthDay")}) ${D("BreedDays")}))))
        (Variables|Default|SetLastBirthDay Day)
        (if (<= ${D("Young")} 0)
          (Variables|Default|SetNextGrowDay (+ Day ${D("GrowDays")})))
        (Variables|Default|SetYoung (+ ${D("Young")} 1)))
      (if (and (> ${D("Young")} 0) (>= Day ${D("NextGrowDay")}))
        (CallFunction|OneChildGrows)
        (Variables|Default|SetNextGrowDay (+ Day ${D("GrowDays")})))
      (if (and ${D("HasProduct")} (and gefuettert (> Day ${D("LastProductDay")})))
        (if (> ${D("Females")} 0)
          (Variables|Default|SetLastProductDay Day)
          (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("ProductRow")}) :Amount 1 :Charges -1 :Durability -1 :Decay -1))))))
    (:CastFailed)))`);
  await writeFn(ZU, "ZuchtTick", [], `(fn ZuchtTick ()
  (${BLD_Z} :Object (Components|GetOwner)
    (:then
      (bind b (${BLD_Z} :Object (Components|GetOwner)))
      (if (Class|BPBuildingBaseObject|GetBuilt :self b)
        (Variables|Default|SetMinDist 1000000000.0)
        (for p (Actor|GetAllActorsOfClass :ActorClass "${PLAYER}")
          (bind d (Math|Vector|Distance(Vector) (Transformation|GetActorLocation :self p) (Transformation|GetActorLocation :self b)))
          (if (< d ${D("MinDist")})
            (Variables|Default|SetMinDist d)))
        (if ${D("Active")}
          (CallFunction|Prune))
        (bind manager (Class|BFLAshWorld|GetWeatherManager))
        (Utilities|IsValid manager
          (:"Is Valid"
            (CallFunction|DayStep :Day (Class|BPAshWeatherManager|GetDayCount :self manager))
            (if ${D("Active")}
              (if (> ${D("MinDist")} ${D("DeactivateRadius")})
                (CallFunction|SleepAll)
                (Variables|Default|SetActive false)
                (else
                  (CallFunction|Fill)))
              (else
                (if (< ${D("MinDist")} ${D("ActivateRadius")})
                  (Variables|Default|SetActive true)
                  (CallFunction|Fill))))))))
    (:CastFailed)))`);
  await writeFn(ZU, "TestFutter", [["Amount", "int"]], `(fn TestFutter (Amount)
  ; nur Prüfskripte: Futter in den Trog
  ${CONT.slice(0, -1)}
    (:then
      (bind c ${CONT})
      (bind ok (Container|Items|TryAddItem :self c :Item (ItemsLibrary|Utility|MakeItems|MakeItembyHandle :ItemHandle (Utilities|Struct|MakeDataTableRowHandle :DataTable "${DT_ITEMS_Z}" :RowName ${D("FoodRow")}) :Amount Amount :Charges -1 :Durability -1 :Decay -1))))
    (:CastFailed)))`);
  {
    const graph = { refPath: `${ZU}:EventGraph` };
    for (const n of await call("find_nodes", { graph, title: "" })) await call("delete_node", { node: n });
    await call("write_graph_dsl", { graph, code: `(event EventBeginPlay
  (if (Networking|HasAuthority :self (Components|GetOwner))
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "ZuchtTick" :Time 5.0 :bLooping true)))` });
  }
  await call("compile_blueprint", { blueprint: { refPath: ZU }, warnings_as_errors: true });
  console.log("ASH-ZUCHT Logik fertig");
}

const SECTIONS = { figur, kampf, rudel, kadaver, revier, tiere, abp, ambient, zucht };'''
    s = s.replace("const SECTIONS = { figur, kampf, rudel, kadaver, revier, tiere, abp, ambient };", neu)
    s = s.replace('if (which !== "abp" && which !== "ambient") await beginPlay();', 'if (which !== "abp" && which !== "ambient" && which !== "zucht") await beginPlay();')
    open(p, "w", encoding="utf-8", newline="").write(s)
def anh(p, zeilen):
    s = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    for key, z in zeilen:
        if key + "," not in s:
            s = s.rstrip("\r\n") + nl + z + nl
    open(p, "w", encoding="utf-8", newline="").write(s)
T = "G:/Game/Tools/ash_tables/"
NAMEN = {"Huhn": "Hühnertrog", "Schwein": "Schweinetrog", "Rind": "Rindertrog", "Schaf": "Schaftrog", "Ziege": "Ziegentrog"}
F = {"Huhn": "Mais", "Schwein": "Rüben", "Rind": "Stroh", "Schaf": "Stroh", "Ziege": "Stroh"}
anh(T + "ash_items_slice.csv", [(f"Ash_Build_Zucht_{a}", f'Ash_Build_Zucht_{a},Building_Campfire,{n},"Zuchtstelle mit einem Tierpaar. Mit {F[a]} gefüttert kommen Jungtiere.",/Game/Ash/UI/Icons/T_AshIcon_Ash_Build_Larder,1,15,,,,,,,Ash_Zucht_{a},,/Game/EasySurvivalRPG/Meshes/Props/Items/SM_Drop_BP_001') for a, n in NAMEN.items()])
anh(T + "ash_recipes_slice.csv", [(f"Ash_Recipe_Zucht_{a}", f"Ash_Recipe_Zucht_{a},Workbench,Ash_Build_Zucht_{a},1,Component_Wood:20;Component_Fiber:10;Usable_RawMeat:2,20,15,") for a in NAMEN])
anh(T + "ash_recipe_extra.csv", [(f"Ash_Recipe_Zucht_{a}", f"Ash_Recipe_Zucht_{a},g13,Workbench") for a in NAMEN])
anh(T + "ash_recipe_info.csv", [(f"Ash_Recipe_Zucht_{a}", f"Ash_Recipe_Zucht_{a},1,Holz,1,Start,5.0,Einfach,Workbench,g13") for a in NAMEN])
anh(T + "ash_loot_slice.csv", [("Ash_V2_Zucht", "Ash_V2_Zucht,Ash_Wheat:1:20-20;Component_Beet:1:20-20;Ash_Straw:1:40-40;" + ";".join(f"Ash_Build_Zucht_{a}:1:1-1" for a in NAMEN))])
print("ok")
