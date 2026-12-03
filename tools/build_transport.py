#!/usr/bin/env python3
# ActaNova-Transportdateien (xlsx) aus der Spezifikation erzeugen.
# Aufruf: python3 tools/build_transport.py <projekt-root> <ausgabeordner>      Beispiel: python3 tools/build_transport.py . code
# Benoetigt: pyyaml, openpyxl. Liest spec/kontext.yaml und spec/typen.yaml.
# Phase 1 (objekte): Objekte ohne Verweise. Phase 2 (zuordnungen): Dateien, die nur noch referenzieren.
# Phase 3 (aktivierung): Zuordnung der Dossiertypen zur Ordnungsposition; vom Administrator zu importieren.
# Dateinamen: NN_Name.xlsx, NN fortlaufend pro Lauf. Fixwerte (Kanaele, App, Benutzer, Kultur) stehen im Schema.
import json, pathlib, re, sys, datetime
import yaml
import openpyxl
from openpyxl.styles import Font

HERE = pathlib.Path(__file__).resolve().parent
SCHEMA = yaml.safe_load((HERE / 'schema' / 'transport-types.yaml').read_text(encoding='utf-8'))
FIX = SCHEMA['fix']
FT, FC, LK, PT, SL = SCHEMA['reihenfolge']
SEG = re.compile(r'^[A-Za-z0-9]+$')
REFKEYS = ('file_type', 'file_case_type', 'classification_type', 'process_template', 'subject_area')
errors, warnings = [], []


def prefix(ctx):
    parts = [ctx['departement'], ctx['amt'], ctx['gekonf']]
    for p in parts:
        if not SEG.match(str(p)):
            errors.append('Kontext: Kuerzel nur aus Buchstaben und Ziffern: ' + str(p))
    return '_'.join(str(p) for p in parts)


def tid(pre, typ):
    if not SEG.match(str(typ).replace('-', '')):
        errors.append('Typ-Kuerzel ungueltig (nur Buchstaben/Ziffern): ' + str(typ))
    t = pre + '_' + str(typ)
    if len(t) > 80:
        warnings.append('TransportID sehr lang (' + str(len(t)) + '): ' + t)
    return t


def compute_rows(ctx, spec):
    pre = prefix(ctx)
    dts, gas, pvs = spec.get('dossiertypen') or [], spec.get('geschaeftsarten') or [], spec.get('prozessvorlagen') or []
    ops = spec.get('ordnungspositionen') or []
    ids = {}
    for it in dts + gas + pvs + ops:
        if it['id'] in ids:
            errors.append('ID doppelt: ' + it['id'])
        ids[it['id']] = it
    seen = set()
    for it in dts + gas:
        key = (it['id'][:2], it['typ'])
        if key in seen:
            errors.append('Typ-Kuerzel doppelt: ' + str(key))
        seen.add(key)
    tids = {it['id']: tid(pre, it['typ']) for it in dts + gas}
    rows = {FT: [], FC: [], LK: [], PT: [], SL: []}

    def names(it):
        n = it.get('bezeichnung') or {}
        if not n.get('de'):
            errors.append(it['id'] + ': Bezeichnung de fehlt')
        return {'name_' + l: n.get(l) for l in ('de', 'en', 'fr', 'it')}

    def pstart(it):
        has = bool(it.get('prozessvorlagen'))
        v = it.get('prozessstart_erforderlich', has)
        if has and not v:
            warnings.append(it['id'] + ': Prozess referenziert, aber Prozessstart nicht erforderlich')
        return bool(v)

    for it in dts:
        r = {'transport_id': tids[it['id']], 'process_start_required': pstart(it)}
        r.update(names(it)); rows[FT].append(r)
        for i, g in enumerate(it.get('geschaeftsarten') or []):
            if g['ref'] not in tids or not g['ref'].startswith('GA'):
                errors.append(it['id'] + ': unbekannte Geschaeftsart ' + g['ref']); continue
            rows[LK].append({'transport_id': tid(pre, it['typ'] + '-' + ids[g['ref']]['typ']),
                             'file_type': tids[it['id']] + ':' + FT,
                             'file_case_type': tids[g['ref']] + ':' + FC,
                             'is_initial': bool(g.get('initialwert', i == 0))})
    for it in gas:
        r = {'transport_id': tids[it['id']], 'process_start_required': pstart(it)}
        r.update(names(it)); rows[FC].append(r)
    for it in dts + gas:
        alias = FT if it['id'].startswith('DT') else FC
        for i, p in enumerate(it.get('prozessvorlagen') or []):
            if p['ref'] not in ids:
                errors.append(it['id'] + ': unbekannte Prozessvorlage ' + p['ref']); continue
            rows[PT].append({'transport_id': tid(pre, it['typ'] + '-' + p['ref']),
                             'classification_type': tids[it['id']] + ':' + alias,
                             'process_template': ids[p['ref']]['ziel_id'] + ':Template',
                             'is_initial': bool(p.get('initialwert', i == 0))})
    used = set()
    for op in ops:
        if not op.get('ziel_id') or not SEG.match(str(op.get('kuerzel', ''))):
            errors.append(op['id'] + ': ziel_id und kuerzel (nur Buchstaben und Ziffern) sind Pflicht')
            continue
        lst = op.get('dossiertypen') or []
        if sum(1 for d in lst if d.get('initialwert')) > 1:
            errors.append(op['id'] + ': mehr als ein Initialwert')
        if len(lst) > 1 and not any(d.get('initialwert') for d in lst):
            warnings.append(op['id'] + ': mehrere Dossiertypen, aber kein Initialwert festgelegt')
        for d in lst:
            if d['ref'] not in tids or not d['ref'].startswith('DT'):
                errors.append(op['id'] + ': unbekannter Dossiertyp ' + d['ref']); continue
            used.add(d['ref'])
            ini = d['initialwert'] if 'initialwert' in d else (len(lst) == 1)
            rows[SL].append({'transport_id': tid(pre, op['kuerzel'] + '-' + ids[d['ref']]['typ']),
                             'file_type': tids[d['ref']] + ':' + FT,
                             'subject_area': op['ziel_id'] + ':SubjectArea',
                             'is_initial': bool(ini)})
    if ops:
        for it in dts:
            if it['id'] not in used:
                warnings.append(it['id'] + ': keiner Ordnungsposition zugeordnet (GeKonf nicht benutzbar)')
    return rows


def write_file(path, name, kanal, aliases, rows):
    kn = SCHEMA['kanaele'][kanal]
    wb = openpyxl.Workbook(); inh = wb.active; inh.title = 'Inhalt'
    now = datetime.datetime.now().astimezone()
    props = dict(AppVersion=FIX['app_version'], AppTitle=FIX['app_title'], **kn['include'])
    props.update({'Name': name, 'ExportDateTime': now.isoformat(timespec='microseconds'),
                  'ExportingUserDisplayName': FIX['export_user'], 'CultureString': FIX['kultur']})
    bold = Font(bold=True)
    inh['A1'] = 'Transportkanal'; inh.merge_cells('A1:B1')
    for r, (a, b) in enumerate([('ID', kn['id']), ('Technischer Bezeichner des Transportkanals', kn['bezeichner']),
                                ('Transportkanal-Eigenschaften', json.dumps(props, ensure_ascii=False, separators=(',', ':')))], start=2):
        inh.cell(r, 1, a); inh.cell(r, 2, b)
    inh['A7'] = 'Arbeitsblatt-Zuordnungen'; inh.merge_cells('A7:C7')
    for c, t in enumerate(('Alias', 'Objekttyp-ID', 'Arbeitsblattname'), 1):
        inh.cell(8, c, t)
    for c in ('A1', 'A2', 'A3', 'A4', 'A7', 'A8', 'B8', 'C8'):
        inh[c].font = bold
    inh.column_dimensions['A'].width = 51; inh.column_dimensions['B'].width = 38; inh.column_dimensions['C'].width = 30
    line = 9
    referenced = set()
    for alias in aliases:
        a = SCHEMA['aliases'][alias]
        inh.cell(line, 1, alias); inh.cell(line, 2, a['object_type_id']); inh.cell(line, 3, a['sheet']); line += 1
        ws = wb.create_sheet(a['sheet'])
        for c, col in enumerate(a['columns'], 1):
            h = col['label'] + ('\n' + col['path'] if col.get('path') else '')
            ws.cell(1, c, h).font = bold
            ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = 40 if c == 1 else 30
        for r, row in enumerate(rows[alias], 2):
            for c, col in enumerate(a['columns'], 1):
                v = row.get(col['key'], col.get('default'))
                if v is not None and v != '':
                    ws.cell(r, c, v)
            for k in REFKEYS:
                if isinstance(row.get(k), str) and ':' in row[k]:
                    referenced.add(row[k].rsplit(':', 1)[1])
        ws.freeze_panes = 'A2'
    for alias in list(SCHEMA['reihenfolge']) + list(SCHEMA['referenz_nur']):
        if alias in referenced and alias not in aliases:
            oid = SCHEMA['aliases'][alias]['object_type_id'] if alias in SCHEMA['aliases'] else SCHEMA['referenz_nur'][alias]
            inh.cell(line, 1, alias); inh.cell(line, 2, oid); line += 1
    wb.save(path)


def build(root, outdir):
    root = pathlib.Path(root); outdir = pathlib.Path(outdir)
    ctx = yaml.safe_load((root / 'spec' / 'kontext.yaml').read_text(encoding='utf-8'))
    spec = yaml.safe_load((root / 'spec' / 'typen.yaml').read_text(encoding='utf-8')) or {}
    rows = compute_rows(ctx, spec)
    if errors:
        return []
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob('[0-9][0-9]_*.xlsx'):
        old.unlink()
    plan = []
    for phase in SCHEMA['phasen']:
        al = [a for a in SCHEMA['reihenfolge'] if SCHEMA['aliases'][a]['phase'] == phase and rows[a]]
        if not al:
            continue
        kanal = SCHEMA['aliases'][al[0]]['kanal']
        if len(al) == 1:
            base = SCHEMA['aliases'][al[0]]['kurzname']
        else:
            base = SCHEMA['kanaele'][kanal]['kurzname'] if phase == 'objekte' else 'Zuordnungen'
        plan.append((base, kanal, al))
    files = []
    for n, (base, kanal, al) in enumerate(plan, 1):
        name = '%02d_%s' % (n, base)
        write_file(outdir / (name + '.xlsx'), name, kanal, al, rows)
        files.append(name + '.xlsx')
    return files


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Aufruf: build_transport.py <projekt-root> <ausgabeordner>')
    res = build(sys.argv[1], sys.argv[2])
    for w in warnings:
        print('[WARNUNG] ' + w)
    for e in errors:
        print('[FEHLER] ' + e)
    if errors:
        print('Abbruch')
        sys.exit(1)
    if not res:
        print('Nichts zu erzeugen (keine Typen in spec/typen.yaml)')
        sys.exit(0)
    for f in res:
        print('OK: ' + sys.argv[2] + '/' + f)
