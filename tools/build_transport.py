#!/usr/bin/env python3
# ActaNova-Transportdateien (xlsx) aus der Spezifikation erzeugen.
# Aufruf: python3 tools/build_transport.py <projekt-root> <ausgabeordner>      Beispiel: python3 tools/build_transport.py . code
# Benoetigt: pyyaml, openpyxl. Liest spec/kontext.yaml und spec/typen.yaml.
# Phasen (Importreihenfolge): gruppen, objekte (Kataloge inkl. Registerkarte), fdkatalog, fdeigenschaft, prozess, zuordnungen, aktivierung (immer zuletzt, Administrator).
# Dateinamen: NN_Name.xlsx, NN fortlaufend pro Lauf. Fixwerte, Kanaele, Kataloge und Spalten stehen im Schema (transport-types.yaml, fachdaten.yaml).
import datetime, json, pathlib, re, sys, uuid
import yaml
import openpyxl
from openpyxl.styles import Font

HERE = pathlib.Path(__file__).resolve().parent
SCHEMA = yaml.safe_load((HERE / 'schema' / 'transport-types.yaml').read_text(encoding='utf-8'))
sys.path.insert(0, str(HERE))
import fachdaten
fachdaten.merge(SCHEMA)
FIX = SCHEMA['fix']
SEG = re.compile(r'^[A-Za-z0-9]+$')
NS = uuid.uuid5(uuid.NAMESPACE_URL, 'https://github.com/Jenziner/an-machinator')
PRAE = SCHEMA['praefixe']
ALIASES = SCHEMA['aliases']
errors, warnings = [], []
FT, FC, LK, PT, SL, GRP = ('FileTypeClassificationType', 'FileCaseTypeClassificationType', 'FileTypeClassificationTypeFileCaseTypeLink',
                          'FileHandlingObjectClassificationTypeProcessTemplateLink', 'SubjectAreaFileTypeLink', 'Group')


def columns(alias):
    out = []
    for c in ALIASES[alias]['columns']:
        if isinstance(c, str):
            out += SCHEMA['spaltengruppen'][c[1:]]
        else:
            out.append(c)
    return out


def full_path(p):
    m = re.match(r'^(\w)\|(.*)$', p)
    return PRAE[m.group(1)] + m.group(2) if m else p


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


def gid(pre, path):
    return str(uuid.uuid5(NS, pre + '/' + path)).upper()


def names(it, errs=True):
    n = it.get('bezeichnung') or {}
    if isinstance(n, str):
        n = {'de': n}
    if errs and not n.get('de'):
        errors.append(str(it.get('id')) + ': Bezeichnung de fehlt')
    return {'name_' + l: n.get(l) for l in ('de', 'en', 'fr', 'it')}


class Process:
    def __init__(self, pre, pr, groups, ids, rows):
        self.pre, self.pr, self.groups, self.ids, self.rows = pre, pr, groups, ids, rows
        self.typ = pr['typ']

    def add(self, alias, row):
        self.rows[alias].append(row)

    def base(self, t, name, seq, parent, palias, requires=False):
        r = {'transport_id': t, 'sequence': seq, 'ro': True, 'requires_active': requires,
             'parent': (parent + ':' + palias) if parent else None}
        if isinstance(name, str):
            name = {'de': name}
        for l in ('de', 'en', 'fr', 'it'):
            r['name_' + l] = (name or {}).get(l)
        return r

    def recipient(self, path, e):
        if not e:
            errors.append(self.pr['id'] + ' ' + path + ': empfaenger fehlt')
            return None
        r = {'transport_id': gid(self.pre, path + '/E')}
        if 'dynamisch' in e:
            if e['dynamisch'] not in SCHEMA['dynamische_empfaenger']:
                errors.append(self.pr['id'] + ' ' + path + ': unbekannter dynamischer Empfaenger ' + str(e['dynamisch']))
            else:
                r['dynamic'] = SCHEMA['dynamische_empfaenger'][e['dynamisch']]
        if 'gruppe' in e:
            if e['gruppe'] not in self.groups:
                errors.append(self.pr['id'] + ' ' + path + ': unbekannte Gruppe ' + str(e['gruppe']))
            else:
                r['group'] = self.groups[e['gruppe']]['tid'] + ':TenantGroup'
        if 'stelle' in e:
            if e['stelle'] not in SCHEMA['stellen']:
                errors.append(self.pr['id'] + ' ' + path + ': unbekannte Stelle ' + str(e['stelle']))
            else:
                r['position'] = SCHEMA['stellen'][e['stelle']] + ':TenantPosition'
                if 'gruppe' not in e and 'dynamisch' not in e:
                    errors.append(self.pr['id'] + ' ' + path + ': Stelle immer mit Gruppe')
        self.add('SecurityManagerRecipient', r)
        return r['transport_id'] + ':SecurityManagerRecipient'

    def activity(self, n, t, path, seq, parent, palias, fallback):
        std = SCHEMA['standardaktivitaeten'].get(n['standard']) if 'standard' in n else None
        if 'standard' in n and std is None:
            errors.append(self.pr['id'] + ' ' + path + ': unbekannte Standardaktivitaet ' + str(n['standard']))
            return
        note = (std['typ'] == 'benachrichtigung') if std else ('benachrichtigung' in n)
        alias = 'NotificationActivity' if note else 'Activity'
        name = std['name'] if std else n.get('benachrichtigung' if note else 'aktivitaet')
        r = self.base(t, name, seq, parent, palias, requires=(std['requires_active'] if std else not note))
        r.update({'edit_rights': 'ReadOnly', 'resolve_mode': 'ParallelAllBranches', 'keep_in_group': bool(std and std.get('keep_in_group')),
                  'notification_email': 'Standard', 'duration_days': 0, 'margin_percent': 0})
        if note:
            r['run_disconnected'] = True
            r['requires_active'] = False
        if std:
            r['work_step_set'] = SCHEMA['arbeitsschrittlisten'][std['wss']] + ':StandardWorkStepSetClassificationType'
        e = n.get('empfaenger')
        if fallback:
            if e:
                warnings.append(self.pr['id'] + ' ' + path + ': Empfaenger nach SetRecipient wird durch ProzesseigentuemerOhneGruppe ersetzt')
            e = {'dynamisch': 'ProzesseigentuemerOhneGruppe'}
        r['recipient'] = self.recipient(path, e)
        self.add(alias, r)
        for i, s in enumerate((std or {}).get('steps') or []):
            self.add('WorkStep', {'transport_id': gid(self.pre, path + '/S' + str(i)), 'name': s['name'], 'sequence': 0,
                                  'activity': t + ':Activity', 'definition_id': s['definition_id'], 'completes': s['completes'],
                                  'ignore_concurrent': s['ignore_concurrent'], 'must': s['must']})
        for i, c in enumerate((std or {}).get('commands') or []):
            self.add('ActivityCommand', {'transport_id': gid(self.pre, path + '/C' + str(i)), 'activity': t + ':Activity',
                                         'form_command': c['form_command'], 'completes': c['completes'],
                                         'only_when_complete': c['only_when_complete'], 'must': c['must']})

    def nodes(self, parent, palias, lst, path):
        fallback = False
        for i, n in enumerate(lst or []):
            p = path + '/' + str(i)
            t = gid(self.pre, p)
            if 'standard' in n or 'aktivitaet' in n or 'benachrichtigung' in n:
                self.activity(n, t, p, i, parent, palias, fallback)
                fallback = False
            elif 'befehl' in n:
                if n['befehl'] != 'SetRecipient':
                    errors.append(self.pr['id'] + ' ' + p + ': nur SetRecipient wird unterstuetzt')
                    continue
                g = self.groups.get(n.get('gruppe'))
                if not g:
                    errors.append(self.pr['id'] + ' ' + p + ': unbekannte Gruppe ' + str(n.get('gruppe')))
                    continue
                r = self.base(t, n.get('name', 'Empfänger setzen'), i, parent, palias, requires=True)
                r.update({'command': 'SetRecipient:+ActivityCommandClassificationType', 'autocomplete': True, 'duration_days': 0,
                          'margin_percent': 0,
                          'parameter': 'Group = (from g in TenantGroup where g.ActualGroup.ReferenceID == "' + g['kurz'] + '" select g).FirstOrDefault()'})
                self.add('CommandActivity', r)
                fallback = True
                continue
            elif 'parallel' in n:
                r = self.base(t, n['parallel'], i, parent, palias)
                r['completion_mode'] = 'AllBranches'
                self.add('ParallelActivity', r)
                for j, z in enumerate(n.get('zweige') or []):
                    zp = p + '/Z' + str(j)
                    st, bt, ct = gid(self.pre, zp), gid(self.pre, zp + '/B'), gid(self.pre, zp + '/K')
                    self.add('SequentialActivity', self.seqrow(st, z['name'], j, t, 'ParallelActivity'))
                    self.add('BranchInfo', {'transport_id': bt, 'parallel': t + ':ParallelActivity', 'end_process': False, 'sequence': j,
                                            'condition': ct + ':BaseBranchInfoCondition'})
                    self.add('BaseBranchInfoCondition', {'transport_id': ct, 'name': z['name'], 'expression': z.get('bedingung'),
                                                         'base_branch_info': bt + ':BranchInfo'})
                    self.nodes(st, 'SequentialActivity', z.get('knoten'), zp)
            elif 'auswahl' in n:
                if not SEG.match(str(n.get('kuerzel', ''))):
                    errors.append(self.pr['id'] + ' ' + p + ': auswahl braucht kuerzel (Buchstaben und Ziffern)')
                var = self.typ + '_' + str(n.get('kuerzel'))
                r = self.base(t, n['auswahl'], i, parent, palias)
                r.update({'title': n.get('titel', n['auswahl']), 'question': n.get('frage'), 'flow_var': var})
                self.add('UserChoiceActivity', r)
                for j, o in enumerate(n.get('optionen') or []):
                    op = p + '/O' + str(j)
                    st, ot, ct = gid(self.pre, op), gid(self.pre, op + '/B'), gid(self.pre, op + '/K')
                    self.add('SequentialActivity', self.seqrow(st, o['name'], j, t, 'UserChoiceActivity'))
                    self.add('OptionInfo', {'transport_id': ot, 'option_name': o['name'], 'user_choice': t + ':UserChoiceActivity',
                                            'sequence': j, 'condition': ct + ':BaseBranchInfoCondition'})
                    self.add('BaseBranchInfoCondition', {'transport_id': ct, 'name': o['name'],
                                                         'expression': 'activity.GetFlowVariable("' + var + '").Value == "' + o['name'] + '"',
                                                         'base_branch_info': ot + ':OptionInfo'})
                    self.nodes(st, 'SequentialActivity', o.get('knoten'), op)
            else:
                errors.append(self.pr['id'] + ' ' + p + ': unbekannter Knoten ' + str(list(n)))
            fallback = False

    def seqrow(self, t, name, seq, parent, palias):
        r = self.base(t, name, seq, parent, palias)
        r.update({'repetition': 1, 'expected_loops': 1})
        return r

    def run(self):
        pr = self.pr
        pt, vt = tid(self.pre, 'PR-' + self.typ), tid(self.pre, 'PV-' + self.typ)
        obj = SCHEMA['aktivitaetsobjekte'].get(pr.get('aktivitaetsobjekt'))
        if not obj:
            errors.append(pr['id'] + ': aktivitaetsobjekt muss dossier, geschaeftsvorfall oder eingang sein')
        n = names(pr)
        r = self.base(pt, {l: n['name_' + l] for l in ('de', 'en', 'fr', 'it')}, 0, None, None)
        r.update({'last_activity_mode': 'DenyCompletionOnActiveWorkItem', 'usage': 'MainProcess', 'repetition': 1, 'expected_loops': 1,
                  'work_item_type': obj})
        self.add('ProcessActivity', r)
        pra = self.ctx_praefix
        v = {'transport_id': vt, 'ignore_subject_area': False, 'activity': pt + ':ProcessActivity'}
        for l in ('de', 'en', 'fr', 'it'):
            v['name_' + l] = (pra + n['name_' + l]) if n['name_' + l] else None
        self.add('Template', v)
        for i, (key, label) in enumerate((('eingang', 'Eingang'), ('verarbeitung', 'Verarbeitung'), ('ausgang', 'Ausgang'))):
            p = 'T' + str(i)
            st = gid(self.pre, self.typ + '/' + p)
            self.add('SequentialActivity', self.seqrow(st, label, i, pt, 'ProcessActivity'))
            self.nodes(st, 'SequentialActivity', pr.get(key), self.typ + '/' + p)


def compute_rows(ctx, spec):
    pre = prefix(ctx)
    dts, gas, pvs = spec.get('dossiertypen') or [], spec.get('geschaeftsarten') or [], spec.get('prozessvorlagen') or []
    ops, grs, prs = spec.get('ordnungspositionen') or [], spec.get('gruppen') or [], spec.get('prozesse') or []
    fdl = (spec.get('registerkarten') or []) + (spec.get('fachdatenkataloge') or []) + (spec.get('fachdaten') or [])
    ids = {}
    for it in dts + gas + pvs + ops + grs + prs + fdl:
        if it['id'] in ids:
            errors.append('ID doppelt: ' + it['id'])
        ids[it['id']] = it
    seen = set()
    for it in dts + gas + grs + prs:
        key = (it['id'][:2], it['typ'])
        if key in seen:
            errors.append('Typ-Kuerzel doppelt: ' + str(key))
        seen.add(key)
    tids = {it['id']: tid(pre, it['typ']) for it in dts + gas}
    rows = {a: [] for a in ALIASES}

    groups = {}
    for g in grs:
        n = names(g)
        sn = g.get('kurzbezeichnung') or {}
        if not sn.get('de'):
            errors.append(g['id'] + ': kurzbezeichnung.de fehlt')
        t = tid(pre, 'GR-' + g['typ'])
        groups[g['id']] = {'tid': t, 'kurz': sn.get('de')}
        r = {'transport_id': t}
        r.update(n)
        for l in ('de', 'en', 'fr', 'it'):
            r['short_' + l] = sn.get(l)
        rows[GRP].append(r)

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
                             'file_type': tids[it['id']] + ':' + FT, 'file_case_type': tids[g['ref']] + ':' + FC,
                             'is_initial': bool(g.get('initialwert', i == 0))})
    for it in gas:
        r = {'transport_id': tids[it['id']], 'process_start_required': pstart(it)}
        r.update(names(it)); rows[FC].append(r)
    for it in dts + gas:
        alias = FT if it['id'].startswith('DT') else FC
        for i, p in enumerate(it.get('prozessvorlagen') or []):
            if p['ref'] not in ids:
                errors.append(it['id'] + ': unbekannte Prozessvorlage ' + p['ref']); continue
            if p['ref'].startswith('PR'):
                vorlage = tid(pre, 'PV-' + ids[p['ref']]['typ'])
            else:
                vorlage = ids[p['ref']]['ziel_id']
            rows[PT].append({'transport_id': tid(pre, it['typ'] + '-' + p['ref']), 'classification_type': tids[it['id']] + ':' + alias,
                             'process_template': vorlage + ':Template', 'is_initial': bool(p.get('initialwert', i == 0))})
    praefix = ctx.get('vorlage_praefix', SCHEMA['vorlage_praefix'])
    for pr in prs:
        p = Process(pre, pr, groups, ids, rows)
        p.ctx_praefix = praefix
        p.run()
    fachdaten.compute(SCHEMA, pre, spec, tids, rows, errors, warnings, gid, SEG)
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
                             'file_type': tids[d['ref']] + ':' + FT, 'subject_area': op['ziel_id'] + ':SubjectArea', 'is_initial': bool(ini)})
    if ops:
        for it in dts:
            if it['id'] not in used:
                warnings.append(it['id'] + ': keiner Ordnungsposition zugeordnet (GeKonf nicht benutzbar)')
    return rows


def ref_alias(v):
    if isinstance(v, str) and ':' in v:
        a = v.rsplit(':', 1)[1].lstrip('+')
        if a in ALIASES or a in SCHEMA['referenz_nur']:
            return a
    return None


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
        a = ALIASES[alias]
        inh.cell(line, 1, alias); inh.cell(line, 2, a['object_type_id']); inh.cell(line, 3, a['sheet']); line += 1
        ws = wb.create_sheet(a['sheet'])
        cols = columns(alias)
        for c, col in enumerate(cols, 1):
            h = col['label'] + ('\n' + full_path(col['path']) if col.get('path') else '')
            ws.cell(1, c, h).font = bold
            ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = 40 if c == 1 else 30
        for r, row in enumerate(rows[alias], 2):
            for c, col in enumerate(cols, 1):
                v = row.get(col['key'], col.get('default'))
                if v is not None and v != '':
                    ws.cell(r, c, v)
                    ra = ref_alias(v)
                    if ra:
                        referenced.add(ra)
        ws.freeze_panes = 'A2'
    for alias in list(SCHEMA['reihenfolge']) + list(SCHEMA['referenz_nur']):
        if alias in referenced and alias not in aliases:
            oid = ALIASES[alias]['object_type_id'] if alias in ALIASES else SCHEMA['referenz_nur'][alias]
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
        al = [a for a in SCHEMA['reihenfolge'] if ALIASES[a]['phase'] == phase and rows[a]]
        if not al:
            continue
        kanal = ALIASES[al[0]]['kanal']
        if len(al) == 1:
            base = ALIASES[al[0]]['kurzname']
        elif phase == 'prozess':
            base = 'Prozess'
        else:
            base = 'Zuordnungen' if phase == 'zuordnungen' else SCHEMA['kanaele'][kanal]['kurzname']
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
