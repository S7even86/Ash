"""Baut docs/reference/Ash_Rezept_Uebersicht.xlsx aus den Tabellen in Tools/ash_tables.
Aufruf: python -I Tools/build_rezept_uebersicht.py [Ausgabedatei]
Quellen: DT_Blueprints/DT_CraftingLists (Editor-Export), ash_recipes_slice/extra (neuere Ash-Rezepte),
ash_recipe_info (Stufe/Beruf), DT_Items + ash_items_slice (Namen)."""
import csv, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rezept_namen_de import NAMEN
from collections import defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import ColorScaleRule

T = 'G:/Game/Tools/ash_tables/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'G:/Game/docs/reference/Ash_Rezept_Uebersicht.xlsx'
rd = lambda f: list(csv.DictReader(open(T + f, encoding='utf-8')))
last = lambda s: (re.findall(r'"([^"]*)"\)\s*$', s) or [''])[0]
pairs = lambda s: [(a, int(b)) for a, b in re.findall(r'RowName="([^"]+)"\),Amount=(\d+)', s)]

# --- Namen
iname = {}
for r in rd('DT_Items.csv'):
    iname[r['---']] = last(r['Name'])
for r in rd('ash_items_slice.csv'):
    if r['name_de']: iname[r['row']] = r['name_de']
iname.update(NAMEN)
for r in rd('ash_building_slice.csv'):
    if r['name_de']: iname[r['row']] = r['name_de']
DE = {'Wood': 'Weichholz', 'Fiber': 'Faser', 'Stone': 'Stein', 'Plank': 'Brett', 'Clay': 'Lehm', 'Iron ingot': 'Eisenbarren',
      'Shredded Corn': 'Geschroteter Mais', 'Sharp Stone': 'Scharfer Stein', 'Cloth Bag': 'Stoffbeutel', 'Sword': 'Schwert',
      'Flint': 'Feuerstein', 'Glass': 'Glas', 'Cloth': 'Stoff', 'Straw': 'Stroh', 'Bone': 'Knochen', 'Leather': 'Leder', 'Fur': 'Fell'}
nm0 = lambda k: iname.get(k) or k.replace('_', ' ')
nm = lambda k: DE.get(nm0(k), nm0(k))

# --- Rezepte
rec = {}
for r in rd('DT_Blueprints.csv'):
    res = pairs(r['ResultItems']); req = pairs(r['RequiredItems'])
    rec[r['ID']] = dict(id=r['ID'], name=last(r['Name']), res=res, req=req,
                        time=float(r['RequiredTime'] or 0), xp=float(r['Experience'] or 0))
stations = {}
for r in rd('DT_CraftingLists.csv'):
    stations[r['ID']] = re.findall(r'RowName="([^"]+)"', r['Blueprints'])
newer = 0
for r in rd('ash_recipes_slice.csv'):  # neuere Quelle, überschreibt / ergänzt
    req = [(a, int(b)) for a, b in (x.split(':') for x in r['required'].split(';') if x)]
    old = rec.get(r['row'])
    if not old: newer += 1
    rec[r['row']] = dict(id=r['row'], name=(old or {}).get('name') or nm(r['result']),
                         res=[(r['result'], int(r['amount'] or 1))], req=req,
                         time=float(r['time'] or 0), xp=float(r['xp'] or 0))
    st = stations.setdefault(r['station'], [])
    if r['row'] not in st and not old: st.append(r['row'])
for r in rd('ash_recipe_extra.csv'):
    for s in r['List'].split('/'):
        st = stations.setdefault(s, [])
        if r['Row'] not in st and r['Row'] in rec: st.append(r['Row'])
info = {r['Row']: r for r in rd('ash_recipe_info.csv')}

UNL = {'Start': 'von Anfang an', 'Beruf': 'Berufsstufe', 'Fund': 'Fund / Bauplan', 'Fest': 'fest (Bauteil)', 'Raus': 'entfernt'}
STN = {'Character': 'Hand (ohne Station)', 'Workbench': 'Werkbank', 'Mortar': 'Mörser', 'Furnace': 'Ofen', 'Furnace2': 'Ofen 2',
       'Campfire': 'Lagerfeuer', 'MillStone': 'Mühlstein', 'AlchemicalCauldron': 'Alchemiekessel', 'PressBarrel': 'Pressfass',
       'ResearchTable': 'Forschungstisch', 'Well': 'Brunnen', 'WaterStorage': 'Wasserspeicher', 'Anvil': 'Amboss 1',
       'Anvil2': 'Amboss 2', 'Anvil3': 'Amboss 3'}
order = list(STN)
listed = {x for v in stations.values() for x in v}
for rid, i in info.items():
    if rid in listed or rid not in rec or i['Unlock'] == 'Raus': continue
    for t in (i['List'].split('/') if i['List'] else ['Bauteil']):
        stations.setdefault(t, []).append(rid)
STN['Bauteil'] = 'Baumenü (Bauteile)'; order.append('Bauteil')
rows = []  # eine Zeile je Rezept x Station
for s in sorted(stations, key=lambda x: order.index(x) if x in order else 99):
    for rid in dict.fromkeys(stations[s]):
        r = rec.get(rid)
        if not r: continue
        i = info.get(rid, {})
        if i.get('Unlock') == 'Raus': continue
        rows.append((s, r, i))

# --- Styles
F = 'Arial'
hdr_fill = PatternFill('solid', fgColor='2F3E46'); hdr_font = Font(name=F, bold=True, color='FFFFFF')
base = Font(name=F, size=10); thin = Side(style='thin', color='D0D0D0')
band = PatternFill('solid', fgColor='F3F6F4')
stcol = {'Character': 'DDE7C7', 'Workbench': 'F2D7A6', 'Mortar': 'E3D5CA', 'Furnace': 'F4B6A0', 'Furnace2': 'F4B6A0', 'Campfire': 'F9C784',
         'Anvil': 'B8C4D0', 'Anvil2': 'A3B2C2', 'Anvil3': '8FA1B5', 'MillStone': 'E0D8C0', 'AlchemicalCauldron': 'CDB4DB',
         'ResearchTable': 'BDE0FE', 'Well': 'A2D2FF', 'WaterStorage': 'A2D2FF', 'PressBarrel': 'D8E2DC'}

def header(ws, cols, widths, row=1):
    for c, (t, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row, c, t); x.fill = hdr_fill; x.font = hdr_font
        x.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        ws.column_dimensions[L(c)].width = w
    ws.row_dimensions[row].height = 28
    ws.freeze_panes = ws.cell(row + 1, 1)

wb = Workbook()

# --- Blatt: Alle Rezepte
ws = wb.active; ws.title = 'Alle Rezepte'
MAXZ = max(len(r['req']) for _, r, _ in rows)
cols = ['Station', 'Rezept', 'Ergebnis', 'Anz.', 'Stufe', 'Beruf', 'Berufs-Lv', 'Freischaltung', 'Zeit (s)'] + [f'Zutat {i}' for i in range(1, MAXZ + 1)] + ['Rezept-ID']
header(ws, cols, [20, 30, 28, 6, 7, 11, 9, 16, 8] + [24] * MAXZ + [32])
for n, (s, r, i) in enumerate(rows, 2):
    res, amt = r['res'][0] if r['res'] else ('', 0)
    vals = [STN.get(s, s), DE.get(r['name'], r['name']) or nm(res), nm(res) if res else '(Bauteil)', amt, int(i['Tier']) if i.get('Tier') else None,
            i.get('Profession') or None, int(i['ProfessionLevel']) if i.get('ProfessionLevel') else None,
            UNL.get(i.get('Unlock'), i.get('Unlock')), r['time']]
    vals += [f'{a}× {nm(k)}' for k, a in r['req']] + [None] * (MAXZ - len(r['req'])) + [r['id']]
    for c, v in enumerate(vals, 1):
        x = ws.cell(n, c, v); x.font = base
        if c in (4, 5, 7, 9): x.alignment = Alignment(horizontal='center')
    ws.cell(n, 1).fill = PatternFill('solid', fgColor=stcol.get(s, 'EEEEEE'))
ws.auto_filter.ref = f'A1:{L(len(cols))}{len(rows) + 1}'

# --- Blatt: Zutaten (lang, Quelle für Auswertung)
wz = wb.create_sheet('Zutaten (lang)')
header(wz, ['Station', 'Rezept', 'Ressource', 'Menge'], [20, 30, 28, 8])
n = 2
for s, r, i in rows:
    for k, a in r['req']:
        for c, v in enumerate([STN.get(s, s), r['name'] or nm(r['res'][0][0]), nm(k), a], 1):
            wz.cell(n, c, v).font = base
        n += 1
zl = n - 1
wz.auto_filter.ref = f'A1:D{zl}'

# --- Blatt: Ressourcen
res_tot = defaultdict(int)
for _, r, _ in rows:
    for k, a in r['req']: res_tot[nm(k)] += a
cnt = defaultdict(int)
for _, r, _ in rows:
    for k, a in r['req']: cnt[nm(k)] += 1
reslist = sorted(res_tot, key=lambda k: -res_tot[k])
wr = wb.create_sheet('Ressourcen')
header(wr, ['Ressource', 'Rezepte (Anzahl)', 'Gesamtmenge in allen Rezepten', 'Ø Menge je Rezept'], [30, 16, 22, 16])
for n, k in enumerate(reslist, 2):
    wr.cell(n, 1, k).font = base
    wr.cell(n, 2, cnt[k]); wr.cell(n, 3, res_tot[k]); wr.cell(n, 4, round(res_tot[k] / cnt[k], 1))
    wr.cell(n, 4).number_format = '0.0'
    for c in (2, 3, 4): wr.cell(n, c).font = base
wr.auto_filter.ref = f'A1:D{len(reslist) + 1}'
wr.conditional_formatting.add(f'B2:B{len(reslist) + 1}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='E76F51'))

# --- Blatt: Matrix Station x Ressource (Top 40 Ressourcen)
top = reslist[:40]
used = [s for s in order if any(x[0] == s for x in rows)] + [s for s in stations if s not in order and any(x[0] == s for x in rows)]
wm = wb.create_sheet('Matrix Station-Ressource')
header(wm, ['Ressource (Top 40)'] + [STN.get(s, s) for s in used], [28] + [13] * len(used))
for n, k in enumerate(top, 2):
    wm.cell(n, 1, k).font = base
    for c, s in enumerate(used, 2):
        x = wm.cell(n, c, sum(a for t, r, _ in rows if t == s for k, a in r['req'] if nm(k) == top[n - 2]))
        x.font = base; x.number_format = '0;-0;""'; x.alignment = Alignment(horizontal='center')
wm.conditional_formatting.add(f'B2:{L(len(used) + 1)}{len(top) + 1}', ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', end_type='max', end_color='2A9D8F'))
wm.cell(len(top) + 3, 1, 'Summe = Gesamtmenge der Ressource in allen Rezepten dieser Station.').font = Font(name=F, italic=True, size=9)

# --- Blatt: Übersicht (vorn)
wo = wb.create_sheet('Übersicht', 0)
wo.sheet_view.showGridLines = False
wo['B2'] = 'Ash – Rezepte, Stationen, Ressourcen'; wo['B2'].font = Font(name=F, size=18, bold=True, color='2F3E46')
wo['B3'] = 'Stand der Tabellen im Projekt (Editor-Export 16.10. + Ash-Rezepte 17.10.). Blätter: Alle Rezepte (filterbar) · Ressourcen · Matrix · Zutaten (lang).'
wo['B3'].font = Font(name=F, size=9, italic=True)
header(wo, ['', 'Station', 'Rezepte', 'Ressourcen-Arten', 'Gesamtmenge Zutaten', 'Ø Zeit (s)'], [3, 26, 11, 16, 20, 11], row=5)
wo.freeze_panes = None
ust = [s for s in used]
for n, s in enumerate(ust, 6):
    nmS = STN.get(s, s)
    wo.cell(n, 2, nmS).font = Font(name=F, bold=True); wo.cell(n, 2).fill = PatternFill('solid', fgColor=stcol.get(s, 'EEEEEE'))
    sr = [r for t, r, _ in rows if t == s]
    wo.cell(n, 3, len(sr))
    kinds = len({nm(k) for x in rows if x[0] == s for k, _ in x[1]['req']})
    wo.cell(n, 4, kinds)
    wo.cell(n, 5, sum(a for r in sr for _, a in r['req']))
    wo.cell(n, 6, round(sum(r['time'] for r in sr) / len(sr), 1))
    wo.cell(n, 6).number_format = '0.0'
    for c in (3, 4, 5, 6): wo.cell(n, c).font = base; wo.cell(n, c).alignment = Alignment(horizontal='center')
e = 6 + len(ust)
wo.cell(e, 2, 'Summe').font = Font(name=F, bold=True)
wo.cell(e, 3, len(rows)); wo.cell(e, 5, sum(a for _, r, _ in rows for _, a in r['req']))
for c in (3, 5): wo.cell(e, c).font = Font(name=F, bold=True); wo.cell(e, c).alignment = Alignment(horizontal='center')
wo.conditional_formatting.add(f'C6:C{e - 1}', ColorScaleRule(start_type='min', start_color='FFFFFF', end_type='max', end_color='F4A261'))
wo.cell(e + 2, 2, 'Häufigste Ressourcen').font = Font(name=F, bold=True, size=12)
header(wo, ['', 'Ressource', 'Rezepte', 'Gesamtmenge'], [3, 26, 11, 20], row=e + 3)
wo.freeze_panes = None
for j in range(10):
    n = e + 4 + j
    k = reslist[j]; wo.cell(n, 2, k); wo.cell(n, 3, cnt[k]); wo.cell(n, 4, res_tot[k])
    for c in (2, 3, 4): wo.cell(n, c).font = base
    for c in (3, 4): wo.cell(n, c).alignment = Alignment(horizontal='center')
wo.column_dimensions['D'].width = 20
for ws_ in wb: ws_.sheet_properties.tabColor = '2F3E46'
wb.save(OUT)
print(OUT, len(rows), 'Rezeptzeilen,', len(reslist), 'Ressourcen,', newer, 'neue Rezepte aus slice,', ' | '.join(f'{STN.get(s, s)}={sum(1 for x in rows if x[0] == s)}' for s in used))

# --- Daten für die HTML-Seite (Tools/rezept_seite_template.html)
import json
def cat(rid, res):
    x = res or ''
    if rid.startswith('Modular') or x.startswith(('Building_', 'Ash_Build')): return 'Bauen und Einrichten'
    if x.startswith('Tool_') or x.startswith('Ash_Knife'): return 'Werkzeug'
    if x.startswith(('Weapon_', 'Ash_Bow')) or x in ('Equipment_RoughIronSword', 'Equipment_ElegantCutlass', 'Equipment_BigClub'): return 'Waffen'
    if x.startswith('Ammo_'): return 'Munition'
    if x.startswith(('Equipment_', 'Ash_Cloth')): return 'Kleidung und Rüstung'
    if x.startswith(('Usable_', 'Ash_Bandage', 'Ash_Waterskin', 'RepairKit')): return 'Essen, Trank und Hilfsmittel'
    return 'Material und Zwischenprodukte'
if os.environ.get('REZEPT_JSON'):
    ids = {}
    def it(k):
        ids[k] = nm(k); return k
    isvar = lambda r: re.search(r'_(Gut|Meister)$', r['id'])
    byid = {(s, r['id']): r for s, r, _ in rows}
    out = []
    for s, r, i in rows:
        if isvar(r): continue
        v = {}
        for q in ('Gut', 'Meister'):
            vr = byid.get((s, r['id'] + '_' + q))
            if vr: v[q] = [[it(k), a] for k, a in vr['req']]
        res = r['res'][0][0] if r['res'] else None
        out.append(dict(s=s, id=r['id'], n=(DE.get(r['name'], r['name']) or nm(res)) if not res else nm(res), r=it(res) if res else None,
                        a=r['res'][0][1] if res else 0, t=int(i['Tier']) if i.get('Tier') else 0, p=i.get('Profession') or '',
                        pl=int(i['ProfessionLevel'] or 0) if i.get('ProfessionLevel') else 0, u=UNL.get(i.get('Unlock'), ''),
                        tm=r['time'], c=cat(r['id'], res), v=v, z=[[it(k), a] for k, a in r['req']]))
    data = dict(stations=[dict(k=s, n=STN.get(s, s)) for s in used], recipes=out, items=ids)
    json.dump(data, open(os.environ['REZEPT_JSON'], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('Seite:', len(out), 'Rezepte ohne Güte-Varianten')
