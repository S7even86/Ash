# Animationen – Zuordnung alt → neu (Namensordnung 20.10.2026)

Schema `A_Ash_<Bereich>_<Aktion>_<Zusatz>` (englisch wie die Sockel). Bereiche: Bow (Essential, Zielen/Spannen/Schuss/Kombo/Nahkampf), BowMove (Archer, Bewegung mit Bogen), BowMocap (Mocap-Bow-Reste), Fist, Tool, Enemy, Base. Zusätze `_Crouch`, `_Upper` (Oberkörper-Kopie, vorher `_Oben`), `_Aim`, `_Edit` (bearbeitete Kopie neben dem Original). Blend Spaces `BS_Ash_…`, Zielversätze `AO_Ash_…`, Montagen `AM_Ash_…`. Grundbewegung (MH/AS_*, GASP_MH, Retargeted = Motion Matching) behält die Quellnamen.
Werkzeuge: `Tools/archiv-altes-ash/anim_ordnung.py` (Plan aus dem Inventar), `anim_ordnung_editor.py` (Umbenennen/Archiv/Umleitungen im Editor), `anim_namen_ersetzen.py` (Skripte und Docs), `Tools/archiv-altes-ash/anim_namen.json` (alt → neu, von den Skripten nachgeschlagen).
Verlaufsdokumente (docs/superpowers, docs/analysis, docs/tests) tragen weiter die alten Namen – diese Tabelle übersetzt.

## Umbenannt

| Alt | Neu | Ordner | Quelle | Benutzt von | Änderungen am Clip |
|---|---|---|---|---|---|
| AM_AshTod | **AM_Ash_Death** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | Tabelle |  |
| AO_AshBogen_Cr | **AO_Ash_BowMocap_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| AO_AshBogen_St | **AO_Ash_BowMocap_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| AO_AshArcher_Cr | **AO_Ash_BowMove_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AO_AshArcher_CrZiel | **AO_Ash_BowMove_Crouch_Aim** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| AO_AshArcher_St | **AO_Ash_BowMove_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AO_AshArcher_StZiel | **AO_Ash_BowMove_Stand_Aim** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| AO_AshEssential_Aim_Cr | **AO_Ash_Bow_Aim_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AO_AshEssential_Aim_St | **AO_Ash_Bow_Aim_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AO_AshEssential_Draw_Cr | **AO_Ash_Bow_Draw_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AO_AshEssential_Draw_St | **AO_Ash_Bow_Draw_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS1D_AshGASP_Neigung | **BS1D_Ash_Base_Lean** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshDucken_1H | **BS_Ash_Base_Crouch_1H** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshDucken_2H | **BS_Ash_Base_Crouch_2H** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshDucken_BH | **BS_Ash_Base_Crouch_BH** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshGASP_Bewegung | **BS_Ash_Base_Move** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshGASP_Schleichen | **BS_Ash_Base_Sneak** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshBogen_Cr | **BS_Ash_BowMocap_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| BS_AshBogen_Patrouille | **BS_Ash_BowMocap_Patrol** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| BS_AshBogen_St | **BS_Ash_BowMocap_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) |  |  |
| BS_AshArcher_Cr | **BS_Ash_BowMove_Crouch** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshArcher_CrZiel | **BS_Ash_BowMove_Crouch_Aim** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshArcher_St | **BS_Ash_BowMove_Stand** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| BS_AshArcher_StZiel | **BS_Ash_BowMove_Stand_Aim** | Bewegung | eigen (Blend Space / Zielversatz / Montage) | ABP |  |
| AM_AS_2H_Enemy_01_Jess | **AM_Ash_Enemy_Attack_2H_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AM_AS_2H_Enemy_02_Jess | **AM_Ash_Enemy_Attack_2H_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AM_AS_1H_Enemy_Execution_01_Jess | **AM_Ash_Enemy_Execution_1H_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AM_AS_1H_Enemy_Execution_02_Jess | **AM_Ash_Enemy_Execution_1H_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AM_AS_BH_Enemy_Execution_01_Jess | **AM_Ash_Enemy_Execution_BH_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AM_AS_BH_Enemy_Execution_02_Jess | **AM_Ash_Enemy_Execution_BH_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle |  |
| AS_2H_Enemy_01_Seq_Jess | **A_Ash_Enemy_Attack_2H_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_2H_Enemy_02_Seq_Jess | **A_Ash_Enemy_Attack_2H_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_1H_Enemy_Execution_01_Seq_Jess | **A_Ash_Enemy_Execution_1H_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_1H_Enemy_Execution_02_Seq_Jess | **A_Ash_Enemy_Execution_1H_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_BH_Enemy_Execution_01_Seq_Jess | **A_Ash_Enemy_Execution_BH_1** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_BH_Enemy_Execution_02_Seq_Jess | **A_Ash_Enemy_Execution_BH_2** | Bewegung/Jess | ESRPG-Animationen auf Jess | Montage, Tabelle | Root Motion |
| AS_BH_Hurt_Light_F_Seq_Jess | **A_Ash_Enemy_Hurt_F** | Bewegung/Jess | ESRPG-Animationen auf Jess | Gegner_Treffer_F | Root Motion |
| AS_BH_Stun_End_01_Seq_Jess | **A_Ash_Enemy_Stun_End** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle | Root Motion |
| AS_BH_Stun_Loop_01_Seq_Jess | **A_Ash_Enemy_Stun_Loop** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle | Root Motion |
| AS_BH_Stun_Start_01_Seq_Jess | **A_Ash_Enemy_Stun_Start** | Bewegung/Jess | ESRPG-Animationen auf Jess | Tabelle | Root Motion |
| Bow_Crouch_Bwd_Start_MH | **A_Ash_BowMove_Crouch_Bwd_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Bwd_Start | Root Motion |
| Bow_Crouch_Bwd_Start_Aim_MH | **A_Ash_BowMove_Crouch_Bwd_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Bwd_Start_Aim | Root Motion |
| Bow_Crouch_Bwd_Stop_LU_MH | **A_Ash_BowMove_Crouch_Bwd_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_LU | Root Motion |
| Bow_Crouch_Bwd_Stop_LU_Aim_MH | **A_Ash_BowMove_Crouch_Bwd_Stop_LU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_LU_Aim | Root Motion |
| Bow_Crouch_Bwd_Stop_RU_MH | **A_Ash_BowMove_Crouch_Bwd_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_RU | Root Motion |
| Bow_Crouch_Bwd_Stop_RU_Aim_MH | **A_Ash_BowMove_Crouch_Bwd_Stop_RU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Bwd_Stop_RU_Aim | Root Motion |
| Bow_Crouch_Fwd_Start_MH | **A_Ash_BowMove_Crouch_Fwd_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Fwd_Start | Root Motion |
| Bow_Crouch_Fwd_Start_Aim_MH | **A_Ash_BowMove_Crouch_Fwd_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Fwd_Start_Aim | Root Motion |
| Bow_Crouch_Fwd_Stop_LU_MH | **A_Ash_BowMove_Crouch_Fwd_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Fwd_Stop_LU | Root Motion |
| Bow_Crouch_Fwd_Stop_LU_Aim_MH | **A_Ash_BowMove_Crouch_Fwd_Stop_LU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Fwd_Stop_LU_Aim | Root Motion |
| Bow_Crouch_Fwd_Stop_RU_MH | **A_Ash_BowMove_Crouch_Fwd_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Fwd_Stop_RU | Root Motion |
| Bow_Crouch_Fwd_Stop_RU_Aim_MH | **A_Ash_BowMove_Crouch_Fwd_Stop_RU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Fwd_Stop_RU_Aim | Root Motion |
| Bow_Crouch_Hit_Reaction_InPlace_01_MH | **A_Ash_BowMove_Crouch_Hit_Reaction_IP_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_Cr_0, Ash_Bogen_Archer_Treffer_Cr_2, Ash_Boge | Root Motion |
| Bow_Crouch_Hit_Reaction_InPlace_01_Aim_MH | **A_Ash_BowMove_Crouch_Hit_Reaction_IP_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_Cr_0_Ziel, Ash_Bogen_Archer_Treffer_Cr_2_Ziel | Root Motion |
| Bow_Crouch_Hit_Reaction_InPlace_02_MH | **A_Ash_BowMove_Crouch_Hit_Reaction_IP_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_Cr_1 | Root Motion |
| Bow_Crouch_Hit_Reaction_InPlace_02_Aim_MH | **A_Ash_BowMove_Crouch_Hit_Reaction_IP_02_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_Cr_1_Ziel | Root Motion |
| Bow_Crouch_Idle_LookAt_C_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_C** | Bewegung/MH/Archer | Archer Animset Pro | Anim/Sonst, BlendSpace |  |
| Bow_Crouch_Idle_LookAt_D_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_D** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_L_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_LD_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_LD** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_LU_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_LU** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_R_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_RD_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_RD** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_RU_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_RU** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Idle_LookAt_U_MH | **A_Ash_BowMove_Crouch_Idle_LookAt_U** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Crouch_Left_Start_MH | **A_Ash_BowMove_Crouch_Left_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Left_Start | Root Motion |
| Bow_Crouch_Left_Start_Aim_MH | **A_Ash_BowMove_Crouch_Left_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Left_Start_Aim | Root Motion |
| Bow_Crouch_Left_Stop_LU_MH | **A_Ash_BowMove_Crouch_Left_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Left_Stop_LU | Root Motion |
| Bow_Crouch_Left_Stop_LU_Aim_MH | **A_Ash_BowMove_Crouch_Left_Stop_LU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Left_Stop_LU_Aim | Root Motion |
| Bow_Crouch_Left_Stop_RU_MH | **A_Ash_BowMove_Crouch_Left_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Left_Stop_RU | Root Motion |
| Bow_Crouch_Left_Stop_RU_Aim_MH | **A_Ash_BowMove_Crouch_Left_Stop_RU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Left_Stop_RU_Aim | Root Motion |
| Bow_Crouch_Right_Start_MH | **A_Ash_BowMove_Crouch_Right_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Right_Start | Root Motion |
| Bow_Crouch_Right_Start_Aim_MH | **A_Ash_BowMove_Crouch_Right_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Crouch_Right_Start_Aim | Root Motion |
| Bow_Crouch_Right_Stop_LU_MH | **A_Ash_BowMove_Crouch_Right_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Right_Stop_LU | Root Motion |
| Bow_Crouch_Right_Stop_LU_Aim_MH | **A_Ash_BowMove_Crouch_Right_Stop_LU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Right_Stop_LU_Aim | Root Motion |
| Bow_Crouch_Right_Stop_RU_MH | **A_Ash_BowMove_Crouch_Right_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Right_Stop_RU | Root Motion |
| Bow_Crouch_Right_Stop_RU_Aim_MH | **A_Ash_BowMove_Crouch_Right_Stop_RU_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Crouch_Right_Stop_RU_Aim | Root Motion |
| Bow_Crouch_Turn_180_L_MH | **A_Ash_BowMove_Crouch_Turn_180_L** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_CrL180 | Root Motion |
| Bow_Crouch_Trun_180_R_MH | **A_Ash_BowMove_Crouch_Turn_180_R** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_CrR180 | Root Motion |
| Bow_Crouch_Turn_90_L_MH | **A_Ash_BowMove_Crouch_Turn_90_L** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_CrL90 | Root Motion |
| Bow_Crouch_Turn_90_R_MH | **A_Ash_BowMove_Crouch_Turn_90_R** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_CrR90 | Root Motion |
| Bow_Death_01_MH | **A_Ash_BowMove_Death_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_1 | Root Motion |
| Bow_Death_01_Aim_MH | **A_Ash_BowMove_Death_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_1_Ziel | Root Motion |
| Bow_Death_03_MH | **A_Ash_BowMove_Death_03** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_2 | Root Motion |
| Bow_Death_03_Aim_MH | **A_Ash_BowMove_Death_03_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_2_Ziel | Root Motion |
| Bow_Death_04_MH | **A_Ash_BowMove_Death_04** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_3 | Root Motion |
| Bow_Death_04_Aim_MH | **A_Ash_BowMove_Death_04_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_3_Ziel | Root Motion |
| Bow_Death_05_MH | **A_Ash_BowMove_Death_05** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_0 | Root Motion |
| Bow_Death_05_Aim_MH | **A_Ash_BowMove_Death_05_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_St_0_Ziel | Root Motion |
| Bow_Death_Crouch_01_MH | **A_Ash_BowMove_Death_Crouch_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_1 | Root Motion |
| Bow_Death_Crouch_01_Aim_MH | **A_Ash_BowMove_Death_Crouch_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_1_Ziel | Root Motion |
| Bow_Death_Crouch_02_MH | **A_Ash_BowMove_Death_Crouch_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_2 | Root Motion |
| Bow_Death_Crouch_02_Aim_MH | **A_Ash_BowMove_Death_Crouch_02_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_2_Ziel | Root Motion |
| Bow_Death_Crouch_03_MH | **A_Ash_BowMove_Death_Crouch_03** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_3 | Root Motion |
| Bow_Death_Crouch_03_Aim_MH | **A_Ash_BowMove_Death_Crouch_03_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_3_Ziel | Root Motion |
| Bow_Death_Crouch_04_MH | **A_Ash_BowMove_Death_Crouch_04** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_0 | Root Motion |
| Bow_Death_Crouch_04_Aim_MH | **A_Ash_BowMove_Death_Crouch_04_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Tod_Cr_0_Ziel | Root Motion |
| Bow_Dodge_B_01_MH | **A_Ash_BowMove_Dodge_B_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_B | Root Motion |
| Bow_Dodge_B_01_Aim_MH | **A_Ash_BowMove_Dodge_B_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_B_Ziel | Root Motion |
| Bow_Dodge_F_01_MH | **A_Ash_BowMove_Dodge_F_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_F | Root Motion |
| Bow_Dodge_F_01_Aim_MH | **A_Ash_BowMove_Dodge_F_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_F_Ziel | Root Motion |
| Bow_Dodge_L_01_MH | **A_Ash_BowMove_Dodge_L_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_L | Root Motion |
| Bow_Dodge_L_01_Aim_MH | **A_Ash_BowMove_Dodge_L_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_L_Ziel | Root Motion |
| Bow_Dodge_R_01_MH | **A_Ash_BowMove_Dodge_R_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_R | Root Motion |
| Bow_Dodge_R_01_Aim_MH | **A_Ash_BowMove_Dodge_R_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Ausweichen_R_Ziel | Root Motion |
| Bow_Falling_Loop_MH | **A_Ash_BowMove_Falling_Loop** | Bewegung/MH/Archer | Archer Animset Pro |  | Root Motion |
| Bow_Falling_Loop_Ash_MH | **A_Ash_BowMove_Falling_Loop_Edit** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Fallen |  |
| Bow_Hit_Reaction_B_01_MH | **A_Ash_BowMove_Hit_Reaction_B_01** | Bewegung/MH/Archer | Archer Animset Pro |  | Root Motion |
| Bow_Hit_Reaction_F_01_MH | **A_Ash_BowMove_Hit_Reaction_F_01** | Bewegung/MH/Archer | Archer Animset Pro |  | Root Motion |
| Bow_Hit_Reaction_InPlace_B_01_MH | **A_Ash_BowMove_Hit_Reaction_IP_B_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_1 | Root Motion |
| Bow_Hit_Reaction_InPlace_B_01_Aim_MH | **A_Ash_BowMove_Hit_Reaction_IP_B_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_1_Ziel | Root Motion |
| Bow_Hit_Reaction_InPlace_F_01_MH | **A_Ash_BowMove_Hit_Reaction_IP_F_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_0, Ash_Bogen_Archer_Treffer_St_Vorn0 | Root Motion |
| Bow_Hit_Reaction_InPlace_F_01_Aim_MH | **A_Ash_BowMove_Hit_Reaction_IP_F_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_0_Ziel | Root Motion |
| Bow_Hit_Reaction_InPlace_F_02_MH | **A_Ash_BowMove_Hit_Reaction_IP_F_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_Vorn1 | Root Motion |
| Bow_Hit_Reaction_InPlace_F_03_MH | **A_Ash_BowMove_Hit_Reaction_IP_F_03** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_Vorn2 | Root Motion |
| Bow_Hit_Reaction_InPlace_L_01_MH | **A_Ash_BowMove_Hit_Reaction_IP_L_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_2 | Root Motion |
| Bow_Hit_Reaction_InPlace_L_01_Aim_MH | **A_Ash_BowMove_Hit_Reaction_IP_L_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_2_Ziel | Root Motion |
| Bow_Hit_Reaction_InPlace_R_01_MH | **A_Ash_BowMove_Hit_Reaction_IP_R_01** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_3 | Root Motion |
| Bow_Hit_Reaction_InPlace_R_01_Aim_MH | **A_Ash_BowMove_Hit_Reaction_IP_R_01_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Treffer_St_3_Ziel | Root Motion |
| Bow_InPlace_Aim_2_Idle_MH | **A_Ash_BowMove_IP_Aim_2_Idle** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_ZielAus |  |
| Bow_InPlace_Aim_Pull_MH | **A_Ash_BowMove_IP_Aim_Pull** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Spannen, Ash_Bogen_Archer_Halten | 1 Marken (1, AshTon) |
| Bow_InPlace_Aim_Pull_Halten_MH | **A_Ash_BowMove_IP_Aim_Pull_Halten** | Bewegung/MH/Archer | Archer Animset Pro |  | 1 Marken (1, AshTon) |
| Bow_InPlace_Crouch_Aim_MH | **A_Ash_BowMove_IP_Crouch_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Aim_Pull_MH | **A_Ash_BowMove_IP_Crouch_Aim_Pull** | Bewegung/MH/Archer | Archer Animset Pro |  |  |
| Bow_InPlace_Crouch_Bwd_MH | **A_Ash_BowMove_IP_Crouch_Bwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Bwd_45_L_MH | **A_Ash_BowMove_IP_Crouch_Bwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Bwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Crouch_Bwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Bwd_45_R_MH | **A_Ash_BowMove_IP_Crouch_Bwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Bwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Crouch_Bwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Bwd_Aim_MH | **A_Ash_BowMove_IP_Crouch_Bwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_MH | **A_Ash_BowMove_IP_Crouch_Fwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_45_L_MH | **A_Ash_BowMove_IP_Crouch_Fwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Crouch_Fwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_45_R_MH | **A_Ash_BowMove_IP_Crouch_Fwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Crouch_Fwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Fwd_Aim_MH | **A_Ash_BowMove_IP_Crouch_Fwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Idle_MH | **A_Ash_BowMove_IP_Crouch_Idle** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Idle_2_Aim_Fast_MH | **A_Ash_BowMove_IP_Crouch_Idle_2_Aim_Fast** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_ZielAn_Cr |  |
| Bow_InPlace_Crouch_Left_MH | **A_Ash_BowMove_IP_Crouch_Left** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Left_Aim_MH | **A_Ash_BowMove_IP_Crouch_Left_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Right_MH | **A_Ash_BowMove_IP_Crouch_Right** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Right_Aim_MH | **A_Ash_BowMove_IP_Crouch_Right_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Crouch_Shoot_2_Aim_MH | **A_Ash_BowMove_IP_Crouch_Shoot_2_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Schuss_Cr | 1 Marken (1, AshTon) |
| Bow_InPlace_Crouch_Shoot_2_Aim_02_MH | **A_Ash_BowMove_IP_Crouch_Shoot_2_Aim_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Schuss_Hart_Cr | 2 Marken (1, AshTon) |
| Bow_InPlace_Equip_Quick_MH | **A_Ash_BowMove_IP_Equip_Quick** | Bewegung/MH/Archer | Archer Animset Pro | BP | 2 Marken (1, AshZiehen, Bogen_Ruecken_aus_Hand_an) |
| Bow_InPlace_Idle_01_MH | **A_Ash_BowMove_IP_Idle_01** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Idle_02_MH | **A_Ash_BowMove_IP_Idle_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Leerlauf |  |
| Bow_InPlace_Idle_2_Aim_MH | **A_Ash_BowMove_IP_Idle_2_Aim** | Bewegung/MH/Archer | Archer Animset Pro |  |  |
| Bow_InPlace_Idle_2_Aim_Fast_MH | **A_Ash_BowMove_IP_Idle_2_Aim_Fast** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_ZielAn_St |  |
| Bow_InPlace_Idle_Aim_01_MH | **A_Ash_BowMove_IP_Idle_Aim_01** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_MH | **A_Ash_BowMove_IP_Run_Bwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_45_L_MH | **A_Ash_BowMove_IP_Run_Bwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Run_Bwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_45_R_MH | **A_Ash_BowMove_IP_Run_Bwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Run_Bwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Bwd_Aim_MH | **A_Ash_BowMove_IP_Run_Bwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_MH | **A_Ash_BowMove_IP_Run_Fwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_45_L_MH | **A_Ash_BowMove_IP_Run_Fwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Run_Fwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_45_R_MH | **A_Ash_BowMove_IP_Run_Fwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Run_Fwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Fwd_Aim_MH | **A_Ash_BowMove_IP_Run_Fwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Left_Aim_LF_MH | **A_Ash_BowMove_IP_Run_Left_Aim_LF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Left_LF_MH | **A_Ash_BowMove_IP_Run_Left_LF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Right_Aim_RF_MH | **A_Ash_BowMove_IP_Run_Right_Aim_RF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Run_Right_RF_MH | **A_Ash_BowMove_IP_Run_Right_RF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Shoot_2_Aim_MH | **A_Ash_BowMove_IP_Shoot_2_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Schuss_St | 1 Marken (1, AshTon) |
| Bow_InPlace_Shoot_2_Aim_02_MH | **A_Ash_BowMove_IP_Shoot_2_Aim_02** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Schuss_Hart_St | 2 Marken (1, AshTon) |
| Bow_InPlace_Unequip_Quick_MH | **A_Ash_BowMove_IP_Unequip_Quick** | Bewegung/MH/Archer | Archer Animset Pro | BP | 2 Marken (1, AshZiehen, Bogen_Hand_aus_Ruecken_an) |
| Bow_InPlace_Walk_Bwd_MH | **A_Ash_BowMove_IP_Walk_Bwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Bwd_45_L_MH | **A_Ash_BowMove_IP_Walk_Bwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Bwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Walk_Bwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Bwd_45_R_MH | **A_Ash_BowMove_IP_Walk_Bwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Bwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Walk_Bwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Bwd_Aim_MH | **A_Ash_BowMove_IP_Walk_Bwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_MH | **A_Ash_BowMove_IP_Walk_Fwd** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_45_L_MH | **A_Ash_BowMove_IP_Walk_Fwd_45_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_45_L_Aim_MH | **A_Ash_BowMove_IP_Walk_Fwd_45_L_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_45_R_MH | **A_Ash_BowMove_IP_Walk_Fwd_45_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_45_R_Aim_MH | **A_Ash_BowMove_IP_Walk_Fwd_45_R_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Fwd_Aim_MH | **A_Ash_BowMove_IP_Walk_Fwd_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Left_LF_MH | **A_Ash_BowMove_IP_Walk_Left_LF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Left_LF_Aim_MH | **A_Ash_BowMove_IP_Walk_Left_LF_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Right_RF_MH | **A_Ash_BowMove_IP_Walk_Right_RF** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_InPlace_Walk_Right_RF_Aim_MH | **A_Ash_BowMove_IP_Walk_Right_RF_Aim** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_C_MH | **A_Ash_BowMove_Idle_LookAt_C** | Bewegung/MH/Archer | Archer Animset Pro | Anim/Sonst, BlendSpace |  |
| Bow_Idle_LookAt_D_MH | **A_Ash_BowMove_Idle_LookAt_D** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_L_MH | **A_Ash_BowMove_Idle_LookAt_L** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_LD_MH | **A_Ash_BowMove_Idle_LookAt_LD** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_LU_MH | **A_Ash_BowMove_Idle_LookAt_LU** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_R_MH | **A_Ash_BowMove_Idle_LookAt_R** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_RD_MH | **A_Ash_BowMove_Idle_LookAt_RD** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_RU_MH | **A_Ash_BowMove_Idle_LookAt_RU** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Idle_LookAt_U_MH | **A_Ash_BowMove_Idle_LookAt_U** | Bewegung/MH/Archer | Archer Animset Pro | BlendSpace |  |
| Bow_Landing_MH | **A_Ash_BowMove_Landing** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Landung | Root Motion |
| Bow_Rotate_180_L_MH | **A_Ash_BowMove_Rotate_180_L** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_L180 | Root Motion |
| Bow_Rotate_180_R_MH | **A_Ash_BowMove_Rotate_180_R** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_R180 | Root Motion |
| Bow_Rotate_90_L_MH | **A_Ash_BowMove_Rotate_90_L** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_L90 | Root Motion |
| Bow_Rotate_90_R_MH | **A_Ash_BowMove_Rotate_90_R** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Drehen_R90 | Root Motion |
| Bow_Run_Bwd_Start_MH | **A_Ash_BowMove_Run_Bwd_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Run_Bwd_Start | Root Motion |
| Bow_Run_Bwd_Stop_LU_MH | **A_Ash_BowMove_Run_Bwd_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Bwd_Stop_LU | Root Motion |
| Bow_Run_Bwd_Stop_RU_MH | **A_Ash_BowMove_Run_Bwd_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Bwd_Stop_RU | Root Motion |
| Bow_Run_Fwd_Start_MH | **A_Ash_BowMove_Run_Fwd_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Run_Fwd_Start | Root Motion |
| Bow_Run_Fwd_Stop_LU_MH | **A_Ash_BowMove_Run_Fwd_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Fwd_Stop_LU | Root Motion |
| Bow_Run_Fwd_Stop_RU_MH | **A_Ash_BowMove_Run_Fwd_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Fwd_Stop_RU | Root Motion |
| Bow_Run_Left_LF_Start_MH | **A_Ash_BowMove_Run_Left_LF_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Run_Left_LF_Start | Root Motion |
| Bow_Run_Left_Stop_LU_MH | **A_Ash_BowMove_Run_Left_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Left_Stop_LU | Root Motion |
| Bow_Run_Left_Stop_RU_MH | **A_Ash_BowMove_Run_Left_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Left_Stop_RU | Root Motion |
| Bow_Run_Right_RF_Start_MH | **A_Ash_BowMove_Run_Right_RF_Start** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Run_Right_RF_Start | Root Motion |
| Bow_Run_Right_Stop_LU_MH | **A_Ash_BowMove_Run_Right_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Right_Stop_LU | Root Motion |
| Bow_Run_Right_Stop_RU_MH | **A_Ash_BowMove_Run_Right_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Run_Right_Stop_RU | Root Motion |
| Bow_Walk_Bwd_Aim_Stop_LU_MH | **A_Ash_BowMove_Walk_Bwd_Aim_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Bwd_Aim_Stop_LU | Root Motion |
| Bow_Walk_Bwd_Aim_Stop_RU_MH | **A_Ash_BowMove_Walk_Bwd_Aim_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Bwd_Aim_Stop_RU | Root Motion |
| Bow_Walk_Bwd_Start_Aim_MH | **A_Ash_BowMove_Walk_Bwd_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Walk_Bwd_Start_Aim | Root Motion |
| Bow_Walk_Fwd_Aim_Stop_LU_MH | **A_Ash_BowMove_Walk_Fwd_Aim_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Fwd_Aim_Stop_LU | Root Motion |
| Bow_Walk_Fwd_Aim_Stop_RU_MH | **A_Ash_BowMove_Walk_Fwd_Aim_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Fwd_Aim_Stop_RU | Root Motion |
| Bow_Walk_Fwd_Start_Aim_MH | **A_Ash_BowMove_Walk_Fwd_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Walk_Fwd_Start_Aim | Root Motion |
| Bow_Walk_Left_Aim_Stop_LU_MH | **A_Ash_BowMove_Walk_Left_Aim_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Left_Aim_Stop_LU | Root Motion |
| Bow_Walk_Left_Aim_Stop_RU_MH | **A_Ash_BowMove_Walk_Left_Aim_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Left_Aim_Stop_RU | Root Motion |
| Bow_Walk_Left_LF_Start_Aim_MH | **A_Ash_BowMove_Walk_Left_LF_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Walk_Left_LF_Start_Aim | Root Motion |
| Bow_Walk_Right_Aim_Stop_LU_MH | **A_Ash_BowMove_Walk_Right_Aim_Stop_LU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Right_Aim_Stop_LU | Root Motion |
| Bow_Walk_Right_Aim_Stop_RU_MH | **A_Ash_BowMove_Walk_Right_Aim_Stop_RU** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Stopp_Walk_Right_Aim_Stop_RU | Root Motion |
| Bow_Walk_Right_RF_Start_Aim_MH | **A_Ash_BowMove_Walk_Right_RF_Start_Aim** | Bewegung/MH/Archer | Archer Animset Pro | Ash_Bogen_Archer_Anlauf_Walk_Right_RF_Start_Aim | Root Motion |
| Bow_Cr_Dodge_B_Ash_MH | **A_Ash_BowMocap_Dodge_B_Crouch** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Ausweichen_Cr_B | Root Motion |
| Bow_Cr_Dodge_L_Ash_MH | **A_Ash_BowMocap_Dodge_L_Crouch** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Ausweichen_Cr_L | Root Motion |
| Bow_Cr_Dodge_R_Ash_MH | **A_Ash_BowMocap_Dodge_R_Crouch** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Ausweichen_Cr_R | Root Motion |
| Bow_St_Spannen_Ash_MH | **A_Ash_BowMocap_Draw** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Spannen | 2 Marken (1, AshBogen, 2, 4, 5, 6, AshTon) |
| Bow_St_Spannen_MH | **A_Ash_BowMocap_Draw_ESRPG** | Bewegung/MH/Bogen | Mocap Bow | Charge_Start_Bow | 7 Marken (1, AshBogen, 2, 4, 5, 6) |
| Bow_St_TakeUp_MH | **A_Ash_BowMocap_Equip** | Bewegung/MH/Bogen | Mocap Bow |  |  |
| Bow_Cr_TakeUp_MH | **A_Ash_BowMocap_Equip_Crouch** | Bewegung/MH/Bogen | Mocap Bow |  |  |
| Bow_St_Hit_Ligjt_F_MH | **A_Ash_BowMocap_Hit_F** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Treffer_St_F |  |
| Bow_MeleeHit06_MH | **A_Ash_BowMocap_Hit_F_2** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Treffer_St_F2 |  |
| Bow_MeleeHit08_MH | **A_Ash_BowMocap_Hit_F_3** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Treffer_St_F3 |  |
| Bow_St_Idle01_MH | **A_Ash_BowMocap_Idle** | Bewegung/MH/Bogen | Mocap Bow | BlendSpace |  |
| Bow_Cr_Idle01_MH | **A_Ash_BowMocap_Idle_Crouch** | Bewegung/MH/Bogen | Mocap Bow | BlendSpace |  |
| Bow_St_Jump_Idle_Ash_MH | **A_Ash_BowMocap_Jump_Idle** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Sprung_Idle, Ash_Bogen_Landung_Idle, Ash_Bogen_Fallen |  |
| Bow_St_Jump_Run_Ash_MH | **A_Ash_BowMocap_Jump_Run** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Sprung_Run, Ash_Bogen_Landung_Run |  |
| Bow_St_Jump_Walk_Ash_MH | **A_Ash_BowMocap_Jump_Walk** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Sprung_Walk, Ash_Bogen_Landung_Walk |  |
| Bow_Melee01_MH | **A_Ash_BowMocap_Melee_1** | Bewegung/MH/Bogen | Mocap Bow |  | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| Bow_Melee02_Light_MH | **A_Ash_BowMocap_Melee_2_Light** | Bewegung/MH/Bogen | Mocap Bow |  | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| Bow_Melee04_Hard_MH | **A_Ash_BowMocap_Melee_4_Hard** | Bewegung/MH/Bogen | Mocap Bow |  | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| Bow_Melee04_Light_MH | **A_Ash_BowMocap_Melee_4_Light** | Bewegung/MH/Bogen | Mocap Bow |  | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| Bow_Melee05_Hard_MH | **A_Ash_BowMocap_Melee_5_Hard** | Bewegung/MH/Bogen | Mocap Bow |  | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| Bow_Patrol_Act_Idle01_MH | **A_Ash_BowMocap_Patrol_Idle** | Bewegung/MH/Bogen | Mocap Bow | BlendSpace |  |
| Bow_St_Shoot_Light_Ash_MH | **A_Ash_BowMocap_Shoot** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Schuss_St | 1 Marken (1, AshBogen, 4, 2, 5, 6, 7, AshTon) |
| Bow_Cr_Shoot_Light_MH | **A_Ash_BowMocap_Shoot_Crouch** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Schuss_Cr | 1 Marken (1, AshTon) |
| Bow_St_Shoot_Light_MH | **A_Ash_BowMocap_Shoot_ESRPG** | Bewegung/MH/Bogen | Mocap Bow | Charge_Release_Bow | 7 Marken (1, AshBogen, 4, 2, 5, 6, 7) |
| Bow_St_Shoot_Hard_MH | **A_Ash_BowMocap_Shoot_Hard** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Schuss_Hart_St | 2 Marken (1, AshTon) |
| Bow_Cr_Shoot_Hard_MH | **A_Ash_BowMocap_Shoot_Hard_Crouch** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Schuss_Hart_Cr | 2 Marken (1, AshTon) |
| Bow_Sprint_MH | **A_Ash_BowMocap_Sprint** | Bewegung/MH/Bogen | Mocap Bow | ABP | Tempo 0.8999999761581421 |
| Bow_St_Idle_Turn90L_Ash_MH | **A_Ash_BowMocap_Turn_L90** | Bewegung/MH/Bogen | Mocap Bow | Ash_Bogen_Drehen_L90 | Root Motion |
| Bow_St_HideUp_MH | **A_Ash_BowMocap_Unequip** | Bewegung/MH/Bogen | Mocap Bow |  |  |
| Bow_Cr_HideUp_MH | **A_Ash_BowMocap_Unequip_Crouch** | Bewegung/MH/Bogen | Mocap Bow |  |  |
| UE5_AimOffset_Aim_A_FC_Seq_MH | **A_Ash_Bow_AO_Aim_C** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_FC_Seq_MH | **A_Ash_Bow_AO_Aim_C_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_FD_Seq_MH | **A_Ash_Bow_AO_Aim_D** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_FD_Seq_MH | **A_Ash_Bow_AO_Aim_D_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_LC_Seq_MH | **A_Ash_Bow_AO_Aim_L** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_LD_Seq_MH | **A_Ash_Bow_AO_Aim_LD** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_LD_Seq_MH | **A_Ash_Bow_AO_Aim_LD_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_LU_Seq_MH | **A_Ash_Bow_AO_Aim_LU** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_LU_Seq_MH | **A_Ash_Bow_AO_Aim_LU_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_LC_Seq_MH | **A_Ash_Bow_AO_Aim_L_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_RC_Seq_MH | **A_Ash_Bow_AO_Aim_R** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_RD_Seq_MH | **A_Ash_Bow_AO_Aim_RD** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_RD_Seq_MH | **A_Ash_Bow_AO_Aim_RD_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_RU_Seq_MH | **A_Ash_Bow_AO_Aim_RU** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_RU_Seq_MH | **A_Ash_Bow_AO_Aim_RU_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_RC_Seq_MH | **A_Ash_Bow_AO_Aim_R_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_A_FU_Seq_MH | **A_Ash_Bow_AO_Aim_U** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Aim_Crouch_A_FU_Seq_MH | **A_Ash_Bow_AO_Aim_U_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_FC_Seq_MH | **A_Ash_Bow_AO_Draw_C** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_FC_Seq_MH | **A_Ash_Bow_AO_Draw_C_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_FD_Seq_MH | **A_Ash_Bow_AO_Draw_D** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_FD_Seq_MH | **A_Ash_Bow_AO_Draw_D_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_LC_Seq_MH | **A_Ash_Bow_AO_Draw_L** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_LD_Seq_MH | **A_Ash_Bow_AO_Draw_LD** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_LD_Seq_MH | **A_Ash_Bow_AO_Draw_LD_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_LU_Seq_MH | **A_Ash_Bow_AO_Draw_LU** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_LU_Seq_MH | **A_Ash_Bow_AO_Draw_LU_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_LC_Seq_MH | **A_Ash_Bow_AO_Draw_L_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_RC_Seq_MH | **A_Ash_Bow_AO_Draw_R** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_RD_Seq_MH | **A_Ash_Bow_AO_Draw_RD** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_RD_Seq_MH | **A_Ash_Bow_AO_Draw_RD_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_RU_Seq_MH | **A_Ash_Bow_AO_Draw_RU** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_RU_Seq_MH | **A_Ash_Bow_AO_Draw_RU_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_RC_Seq_MH | **A_Ash_Bow_AO_Draw_R_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_A_FU_Seq_MH | **A_Ash_Bow_AO_Draw_U** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_AimOffset_Draw_Crouch_A_FU_Seq_MH | **A_Ash_Bow_AO_Draw_U_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | BlendSpace |  |
| UE5_Aim_A_Begin_Seq_MH | **A_Ash_Bow_Aim_Begin** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_ZielAn_St, Ash_Bogen_Ess_ZielAus_St |  |
| UE5_Aim_Crouch_A_Begin_Seq_MH | **A_Ash_Bow_Aim_Begin_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_ZielAn_Cr, Ash_Bogen_Ess_ZielAus_Cr |  |
| UE5_Aim_A_Loop_Seq_MH | **A_Ash_Bow_Aim_Loop** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Ziel_St |  |
| UE5_Aim_Crouch_A_Loop_Seq_MH | **A_Ash_Bow_Aim_Loop_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Ziel_Cr |  |
| UE5_Attack_10_Seq_MH | **A_Ash_Bow_Combo_1** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S1 | 4 Marken (1, AshTon); Root Motion |
| UE5_Attack_10_Seq_MH_Oben | **A_Ash_Bow_Combo_1_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S1_Oben | 1 Marken (1) |
| UE5_Attack_13_Seq_MH | **A_Ash_Bow_Combo_2** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S2 | 4 Marken (1, AshTon); Root Motion |
| UE5_Attack_13_Seq_MH_Oben | **A_Ash_Bow_Combo_2_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S2_Oben | 1 Marken (1) |
| UE5_Attack_14_Seq_MH | **A_Ash_Bow_Combo_3** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S3 | 4 Marken (1, AshTon); Root Motion |
| UE5_Attack_14_Seq_MH_Oben | **A_Ash_Bow_Combo_3_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_S3_Oben | 1 Marken (1) |
| UE5_Draw_A_Begin_Seq_MH | **A_Ash_Bow_Draw_Begin** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Spannen_St | 1 Marken (1, AshTon); Tempo 0.5 |
| UE5_Draw_Crouch_A_Begin_Seq_MH | **A_Ash_Bow_Draw_Begin_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Spannen_Cr | 1 Marken (1, AshTon); Tempo 0.5 |
| UE5_Draw_A_Loop_Seq_MH | **A_Ash_Bow_Draw_Loop** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Halten_St |  |
| UE5_Draw_Crouch_A_Loop_Seq_MH | **A_Ash_Bow_Draw_Loop_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Halten_Cr |  |
| UE5_Draw_C_Begin_Seq_MH | **A_Ash_Bow_HipDraw_Begin** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Schnell_Spannen | 1 Marken (1, AshTon) |
| UE5_Draw_C_Loop_Seq_MH | **A_Ash_Bow_HipDraw_Loop** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Schnell_Halten |  |
| UE5_Release_C_Seq_MH | **A_Ash_Bow_HipShoot** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Schnell_Schuss | 2 Marken (1, AshTon) |
| UE5_A_Idle_Seq_MH | **A_Ash_Bow_Idle** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) |  |  |
| UE5_Attack_01_Seq_MH | **A_Ash_Bow_Melee_1** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B1 | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| UE5_Attack_01_Seq_MH_Oben | **A_Ash_Bow_Melee_1_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B1_Oben | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11) |
| UE5_Attack_02_Seq_MH | **A_Ash_Bow_Melee_2** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B2 | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| UE5_Attack_02_Seq_MH_Oben | **A_Ash_Bow_Melee_2_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B2_Oben | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11) |
| UE5_Attack_05_Seq_MH | **A_Ash_Bow_Melee_3** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B3 | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| UE5_Attack_05_Seq_MH_Oben | **A_Ash_Bow_Melee_3_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B3_Oben | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11) |
| UE5_Attack_07_Seq_MH | **A_Ash_Bow_Melee_4** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B4 | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| UE5_Attack_07_Seq_MH_Oben | **A_Ash_Bow_Melee_4_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B4_Oben |  |
| UE5_Attack_09_RM2_Seq_MH | **A_Ash_Bow_Melee_5** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B5 | 12 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11); Root Motion |
| UE5_Attack_09_RM2_Seq_MH_Oben | **A_Ash_Bow_Melee_5_Upper** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Faust_B5_Oben |  |
| UE5_Reload_Back_Seq_MH | **A_Ash_Bow_Reload** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Nachladen_St |  |
| UE5_Reload_Crouch_Back_Seq_MH | **A_Ash_Bow_Reload_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Nachladen_Cr |  |
| UE5_Release_A_Seq_MH | **A_Ash_Bow_Shoot** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Schuss_St | 2 Marken (1, AshTon) |
| UE5_Release_Crouch_A_Seq_MH | **A_Ash_Bow_Shoot_Crouch** | Bewegung/MH/EssentialBow | Essential Bow and Arrow (space.bar.anim) | Ash_Bogen_Ess_Schuss_Cr | 2 Marken (1, AshTon) |
| A_BlockHit_F_IP_MH | **A_Ash_Fist_BlockHit** | Kampf/Faust | Fight Animations Pack | Faust_BlockTreffer |  |
| A_Block_Idle_MH | **A_Ash_Fist_Block_Idle** | Kampf/Faust | Fight Animations Pack | BP |  |
| A_UppercutHead_L_IP_MH | **A_Ash_Fist_Counter** | Kampf/Faust | Fight Animations Pack | Faust_Konter | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_UppercutHead_L_IP_MH_Oben | **A_Ash_Fist_Counter_Upper** | Kampf/Faust | Fight Animations Pack | Faust_Konter_Oben | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon) |
| A_FrontKick_Havy_MH | **A_Ash_Fist_Heavy_0** | Kampf/Faust | Fight Animations Pack | Faust_H0 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_MiddleKick_R_MH | **A_Ash_Fist_Heavy_1** | Kampf/Faust | Fight Animations Pack | Faust_H1 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_HightKick_L_MH | **A_Ash_Fist_Heavy_2** | Kampf/Faust | Fight Animations Pack | Faust_H2 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_SideKick_Havy_MH | **A_Ash_Fist_Heavy_3** | Kampf/Faust | Fight Animations Pack | Faust_H3 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_Idle_Active_MH | **A_Ash_Fist_Idle** | Kampf/Faust | Fight Animations Pack | BP | Tempo 0.800000011920929 |
| A_Idle_Active_Aufrecht_MH | **A_Ash_Fist_Idle_Upright** | Kampf/Faust | Fight Animations Pack | BlendSpace | Tempo 0.800000011920929 |
| A_JabHead_L_M_MH | **A_Ash_Fist_Light_1** | Kampf/Faust | Fight Animations Pack | Faust_L1 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_JabHead_L_M_MH_Oben | **A_Ash_Fist_Light_1_Upper** | Kampf/Faust | Fight Animations Pack | Faust_L1_Oben | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon) |
| A_PunchHead_R_M_MH | **A_Ash_Fist_Light_2** | Kampf/Faust | Fight Animations Pack | Faust_L2 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_PunchHead_R_M_MH_Oben | **A_Ash_Fist_Light_2_Upper** | Kampf/Faust | Fight Animations Pack | Faust_L2_Oben | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon) |
| A_HookHead_L_M_MH | **A_Ash_Fist_Light_3** | Kampf/Faust | Fight Animations Pack | Faust_L3 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_HookHead_L_M_MH_Oben | **A_Ash_Fist_Light_3_Upper** | Kampf/Faust | Fight Animations Pack | Faust_L3_Oben | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon) |
| A_UppercutHead_R_IP_MH | **A_Ash_Fist_Light_4** | Kampf/Faust | Fight Animations Pack | Faust_L4 | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_UppercutHead_R_IP_MH_Oben | **A_Ash_Fist_Light_4_Upper** | Kampf/Faust | Fight Animations Pack | Faust_L4_Oben | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon) |
| A_Move_B_MH | **A_Ash_Fist_Move_B** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_B_L_MH | **A_Ash_Fist_Move_B_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_B_R_MH | **A_Ash_Fist_Move_B_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_F_MH | **A_Ash_Fist_Move_F** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_F_L_MH | **A_Ash_Fist_Move_F_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_F_R_MH | **A_Ash_Fist_Move_F_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_L_MH | **A_Ash_Fist_Move_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Move_R_MH | **A_Ash_Fist_Move_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_SuperMan_Punch_R_MH | **A_Ash_Fist_Run** | Kampf/Faust | Fight Animations Pack | Faust_Lauf | 13 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshTon); Root Motion |
| A_Run_B_MH | **A_Ash_Fist_Run_B** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_B_L_MH | **A_Ash_Fist_Run_B_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_B_R_MH | **A_Ash_Fist_Run_B_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_F_MH | **A_Ash_Fist_Run_F** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_F_L_MH | **A_Ash_Fist_Run_F_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_F_R_MH | **A_Ash_Fist_Run_F_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_L_MH | **A_Ash_Fist_Run_L** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Run_R_MH | **A_Ash_Fist_Run_R** | Kampf/Faust | Fight Animations Pack | BlendSpace |  |
| A_Rotate180_R_MH | **A_Ash_Fist_Turn_180** | Kampf/Faust | Fight Animations Pack | Faust_Drehen_180 | Root Motion |
| A_Rotate45_L_MH | **A_Ash_Fist_Turn_L45** | Kampf/Faust | Fight Animations Pack | Faust_Drehen_L45 | Root Motion |
| A_Rotate90_L_MH | **A_Ash_Fist_Turn_L90** | Kampf/Faust | Fight Animations Pack | Faust_Drehen_L90 | Root Motion |
| A_Rotate45_R_MH | **A_Ash_Fist_Turn_R45** | Kampf/Faust | Fight Animations Pack | Faust_Drehen_R45 | Root Motion |
| A_Rotate90_R_MH | **A_Ash_Fist_Turn_R90** | Kampf/Faust | Fight Animations Pack | Faust_Drehen_R90 | Root Motion |
| BS_AshFaust_Kampf | **BS_Ash_Fist_Combat** | Kampf/Faust | Fight Animations Pack | ABP |  |
| AS_1H_Crouch_Attack_01_Seq_Beil_MH | **A_Ash_Tool_Axe_Crouch** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Geduckt | 2 Marken (1, AshWerkzeug, AshTon, 4, 5); Root Motion |
| AS_1H_Attack_01_Seq_Beil_MH | **A_Ash_Tool_Axe_High_1** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Hoch1 | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_1H_Attack_02_Seq_Beil_MH | **A_Ash_Tool_Axe_High_2** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Hoch2 | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_BH_Wood-Chopping_End_Seq_Beil_MH | **A_Ash_Tool_Axe_Hold_End** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Halten_End |  |
| AS_BH_Wood-Chopping_Loop_Seq_Beil_MH | **A_Ash_Tool_Axe_Hold_Loop** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Halten_Loop | 2 Marken (1, AshWerkzeug, AshTon, 4, 5) |
| AS_BH_Wood-Chopping_Start_Seq_Beil_MH | **A_Ash_Tool_Axe_Hold_Start** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Halten_Start |  |
| AS_1H_Attack_03_Seq_Beil_MH | **A_Ash_Tool_Axe_Low** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Beil_Tief | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_1H_Crouch_Attack_01_Seq_Messer_MH | **A_Ash_Tool_Knife_Crouch** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Messer_Geduckt | 2 Marken (1, AshWerkzeug, AshTon, 4, 5); Root Motion |
| AS_1H_Attack_01_Seq_Messer_MH | **A_Ash_Tool_Knife_Stab** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Messer_Stich | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_2H_Crouch_Attack_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_Crouch** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Geduckt | 2 Marken (1, AshWerkzeug, AshTon, 4, 5) |
| AS_2H_Attack_01_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_High_1** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Hoch1 | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_2H_Attack_02_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_High_2** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Hoch2 | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_BH_Mining_Idle_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_Hold_End** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Halten_End |  |
| AS_BH_Mining_Loop_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_Hold_Loop** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Halten_Loop | 2 Marken (1, AshWerkzeug, AshTon, 4, 5) |
| AS_2H_Attack_03_Seq_Hacke_MH | **A_Ash_Tool_Pickaxe_Low** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Werkzeug_Hacke_Tief | 2 Marken (1, AshKampf, 3, 4, 5, 6, 7, 8, 9, 10, 11, AshWerkzeug, AshTon); Root Motion |
| AS_BH_Skinning_Seq_Haeuten_MH | **A_Ash_Tool_Skinning** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Haeuten | 8 Marken (1, AshWerkzeug, AshTon, AshHaeuten, AshMesser) |
| AS_BH_Crouch_Skinning_Seq_Haeuten_MH | **A_Ash_Tool_Skinning_Crouch** | Werkzeug | ESRPG-Animationen (Kopie je Werkzeug) | Haeuten_Geduckt | 8 Marken (1, AshSchritte, AshWerkzeug, AshTon, AshHaeuten, AshMesser) |

## Unverändert (Grundbewegung, Motion Matching)

697 Clips/Blend Spaces unter Bewegung/MH, Bewegung/GASP_MH und Retargeted – Namen wie die Quelle (ESRPG-Animationen auf dem MetaHuman, GASP). Liste: `Tools/ash_tables/anim_plan_20261020.json` → unverändert.

## Archiv (unbenutzt, verschoben nach /Game/Ash/_Archiv/Animations/…)

| Ordner | Anzahl | davon nur über unbenutzte Tabellenzeilen |
|---|---|---|
| Bewegung/GASP_MH | 63 | 0 |
| Bewegung/Jess | 3 | 3 |
| Bewegung/MH | 540 | 30 |
| Bewegung/MH/Archer | 186 | 0 |
| Bewegung/MH/Bogen | 170 | 27 |
| Bewegung/MH/EssentialBow | 61 | 0 |
| Dev | 3 | 0 |
| Kampf/Faust | 1 | 0 |
| Retargeted | 103 | 79 |

Einzelliste: `Tools/ash_tables/anim_plan_20261020.json` → archiv (alt → neu je Clip).

## Gelöschte Tabellenzeilen (DT_AshAnimations_Player, 20.10., 27 von 414)

Zuerst waren 142 Zeilen gelöscht; 115 davon (ESRPG-Standardzeilen wie `Jump_Bow`, `HitReaction_*`, `Reload_*`, `Shoot_*`, `Emote_*`, dazu `Gegner_Treffer_B/L/R`) werden von ESRPG-Blueprints und `BFL_AshWorld` **per Namen im Graphen** angesprochen – das sieht man weder an Blueprint-Vorgaben noch an Tabellen. Gefunden per Binär-Suche nach dem Zeilennamen in allen `.uasset` außerhalb des Animations-Ordners; diese 115 Zeilen und ihre 112 Clips sind zurückgeholt (Zeilentext aus `Tools/ash_tables/backup/DT_AshAnimations_Player_*.csv`). Gelöscht bleiben nur die Archer-Zeilen ohne jeden Verweis:

`Ash_Bogen_Ausweichen_St_B`, `Ash_Bogen_Ausweichen_St_L`, `Ash_Bogen_Ausweichen_St_R`, `Ash_Bogen_Drehen_180`, `Ash_Bogen_Drehen_R90`, `Ash_Bogen_LeerlaufCr_1`, `Ash_Bogen_LeerlaufCr_2`, `Ash_Bogen_LeerlaufCr_3`, `Ash_Bogen_Leerlauf_1`, `Ash_Bogen_Leerlauf_2`, `Ash_Bogen_Leerlauf_3`, `Ash_Bogen_Leerlauf_4`, `Ash_Bogen_Tod_Cr_B`, `Ash_Bogen_Tod_Cr_F`, `Ash_Bogen_Tod_Cr_L`, `Ash_Bogen_Tod_Cr_R`, `Ash_Bogen_Tod_St_B`, `Ash_Bogen_Tod_St_F`, `Ash_Bogen_Tod_St_L`, `Ash_Bogen_Tod_St_R`, `Ash_Bogen_Treffer_Cr_B`, `Ash_Bogen_Treffer_Cr_F`, `Ash_Bogen_Treffer_Cr_L`, `Ash_Bogen_Treffer_Cr_R`, `Ash_Bogen_Treffer_St_B`, `Ash_Bogen_Treffer_St_L`, `Ash_Bogen_Treffer_St_R`

**Regel für künftige Aufräum-Läufe:** eine Zeile gilt erst als unbenutzt, wenn ihr Name in keiner `.uasset`-Datei (Blueprints, Tabellen, auch ESRPG) vorkommt – `anim_ordnung_editor.py zeilen` nur nach dieser Binär-Suche laufen lassen.
