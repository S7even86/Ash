#!/bin/bash
# pt3: Standalone starten und aufs Startbild warten
cd /g/Game; bash Tools/ed60_sa_start.sh
sleep 15
until grep -a -q "Bringing World.*L_AshStart" /h/ASH/Saved/Logs/Ash_2.log 2>/dev/null && [ $(stat -c %Y /h/ASH/Saved/Logs/Ash_2.log) -ge $(date +%s -d '-30 seconds') ]; do sleep 3; done; sleep 12
