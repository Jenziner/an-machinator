#!/usr/bin/env python3
# ActaNova-Transportdatei (xlsx) aus der Spezifikation erzeugen.
# Aufruf: python3 tools/build_transport.py <projekt>/docs/actanova <ausgabe.xlsx>
# Benoetigt: pyyaml, openpyxl. Liest kontext.yaml und spec/typen.yaml (Format siehe ans-Repo).
import json, pathlib, re, sys, datetime
import yaml
import openpyxl
from openpyxl.styles import Font

HERE = pathlib.Path(__file__).resolve().parent
SCHEMA = yaml.safe_load((HERE / 'schema' / 'transport-types.yaml').read_text(encoding='utf-8'))
FT, FC, LK, PT = SCHEMA['reihenfolge']
SEG = re.compile(r'^[A-Za-z0-9]+$')
errors, warnings = [], []


def load(root):
    ctx = yaml.safe_load((root / 'kontext.yaml').read_text(encoding='utf-8'))
    spec = yaml.safe_load((root / 'spec' / 'typen.yaml').read_text(encoding='utf-8'))
    return ctx, spec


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


def build(root, out):
    ctx, spec = load(pathlib.Path(root))
    pre = prefix(ctx)
    dts, gas, pvs = spec.get('dossiertypen') or [], spec.get('geschaeftsarten') or [], spec.get('prozessvorlagen') or []
    ids = {}
    for kind, items in (('DT', dts), ('GA', gas), ('PV', pvs)):
        for it in items:
            if it['id'] in ids:
                errors.append('ID doppelt: ' + it['id'])
            ids[it['id']] = it
    typs = {}
    for it in dts + gas:
        key = ('DT' if it['id'].startswith('DT') else 'GA', it['typ'])
        if key in typs:
            errors.append('Typ-Kuerzel doppelt: ' + str(key))
        typs[key] = it
    tids = {}
    for it in dts + gas:
        tids[it['id']] = tid(pre, it['typ'])
    for pv in pvs:
        pv['_ref'] = pv['ziel_id'] + ':Template'

    rows = {FT: [], FC: [], LK: [], PT: []}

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
            if g['ref'] not in tids:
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
                             'process_template': ids[p['ref']]['_ref'],
                             'is_initial': bool(p.get('initialwert', i == 0))})
    if errors:
        return False

    wb = openpyxl.Workbook(); inh = wb.active; inh.title = 'Inhalt'
    now = datetime.datetime.now().astimezone()
    kn = ctx['actanova']
    props = {'AppVersion': kn['app_version'], 'AppTitle': kn['app_title'],
             'IncludeProcessTemplateAssignments': 1, 'IncludeFileCaseTypeAssignments': 1, 'IncludeCaseFileTypeAssignments': 0,
             'Name': ctx['gekonf_name'] + '_' + now.strftime('%d%m%Y_%H%M%S'),
             'ExportDateTime': now.isoformat(timespec='microseconds'),
             'ExportingUserDisplayName': kn.get('export_user', 'ans/and Generator'), 'CultureString': kn.get('kultur', 'de-CH')}
    bold = Font(bold=True)
    inh['A1'] = 'Transportkanal'; inh.merge_cells('A1:B1')
    for r, (a, b) in enumerate([('ID', kn['kanal_id']), ('Technischer Bezeichner des Transportkanals', 'BaseClassificationTypeTransportChannel'),
                                ('Transportkanal-Eigenschaften', json.dumps(props, ensure_ascii=False, separators=(',', ':')))], start=2):
        inh.cell(r, 1, a); inh.cell(r, 2, b)
    inh['A7'] = 'Arbeitsblatt-Zuordnungen'; inh.merge_cells('A7:C7')
    for c, t in enumerate(('Alias', 'Objekttyp-ID', 'Arbeitsblattname'), 1):
        inh.cell(8, c, t)
    for c in ('A1', 'A2', 'A3', 'A4', 'A7', 'A8', 'B8', 'C8'):
        inh[c].font = bold
    inh.column_dimensions['A'].width = 51; inh.column_dimensions['B'].width = 38; inh.column_dimensions['C'].width = 30
    line = 9
    for alias in (FT, FC, LK, PT):
        if not rows[alias]:
            continue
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
        ws.freeze_panes = 'A2'
    if rows[PT]:
        inh.cell(line, 1, 'Template'); inh.cell(line, 2, SCHEMA['referenz_nur']['Template'])
    wb.save(out)
    return True


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Aufruf: build_transport.py <docs/actanova> <ausgabe.xlsx>')
    ok = build(sys.argv[1], sys.argv[2])
    for w in warnings:
        print('[WARNUNG] ' + w)
    for e in errors:
        print('[FEHLER] ' + e)
    print('OK: ' + sys.argv[2] if ok else 'Abbruch')
    sys.exit(0 if ok else 1)
