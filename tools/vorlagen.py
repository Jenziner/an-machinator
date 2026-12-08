# Komponentenkonfiguration und Geschaeftsobjektvorlagen fuer den ActaNova-Generator (an-machinator).
# Wird ueber fachdaten.merge() und fachdaten.compute() von build_transport.py geladen. Zusatzschema: tools/schema/vorlagen.yaml.
import pathlib
import re
import yaml

HERE = pathlib.Path(__file__).resolve().parent
LANG = ('de', 'en', 'fr', 'it')
GUID = re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$')
PH = re.compile(r'\{\{\s*(fd|kw|id)\s*:\s*([^}]*?)\s*\}\}')
SECRET = re.compile(r'passw|secret|token|apikey|privatekey|kennwort', re.I)
IDPFX = (('VA-', 'VA/'), ('FDOT-', 'FDOT/'), ('AK-', 'AK/'))


def merge(schema):
    p = HERE / 'schema' / 'vorlagen.yaml'
    if not p.exists():
        return
    x = yaml.safe_load(p.read_text(encoding='utf-8'))
    schema['kanaele'].update(x['kanaele'])
    schema['aliases'].update(x['aliases'])
    schema['reihenfolge'] += list(x['aliases'])
    for nach, ph in x['phasen_nach'].items():
        schema['phasen'].insert(schema['phasen'].index(nach) + 1, ph)
    schema['vorlagen'] = x


def _name(it):
    n = it.get('bezeichnung')
    if isinstance(n, str):
        n = {'de': n}
    return n or {}


def _val(v):
    if isinstance(v, bool):
        return 'True' if v else 'False'
    return str(v)


def compute(schema, pre, spec, tids, rows, errors, warnings, gid, seg):
    kks = spec.get('komponentenkonfigurationen') or []
    gvs = spec.get('geschaeftsobjektvorlagen') or []
    if not (kks or gvs):
        return
    if 'vorlagen' not in schema:
        errors.append('Komponentenkonfiguration oder Geschaeftsobjektvorlage in typen.yaml, aber tools/schema/vorlagen.yaml fehlt')
        return
    known, typs = set(), set()
    for lst, pfx in ((kks, 'KK-'), (gvs, 'GV-')):
        for it in lst:
            w = it.get('id', '?')
            if w in known:
                errors.append(w + ': ID doppelt')
            known.add(w)
            if not str(w).startswith(pfx):
                errors.append(str(w) + ': ID muss mit ' + pfx + ' beginnen')
            if not seg.match(str(it.get('typ', ''))):
                errors.append(str(w) + ': typ nur Buchstaben und Ziffern')
            if (pfx, it.get('typ')) in typs:
                errors.append(str(w) + ': typ doppelt: ' + str(it.get('typ')))
            typs.add((pfx, it.get('typ')))
    for k in kks:
        w, typ = k['id'], k.get('typ')
        name = _name(k).get('de')
        if not name:
            errors.append(w + ': bezeichnung.de fehlt (wird zum Namen der Konfiguration)')
        gt = str(k.get('konfigurationstyp_id', ''))
        if not GUID.match(gt):
            errors.append(w + ': konfigurationstyp_id fehlt oder ist keine GUID (kommt von der Komponente)')
        t = gid(pre, 'KK/' + str(typ))
        rows['SystemWideComponentConfiguration'].append({'transport_id': t, 'type_guid': gt.lower(), 'name': name})
        werte = k.get('werte') or []
        if not werte:
            warnings.append(w + ': Komponentenkonfiguration ohne Werte')
        seen = set()
        for v in werte:
            prop = str(v.get('eigenschaft', ''))
            if not re.match(r'^\w+$', prop):
                errors.append(w + ': eigenschaft fehlt oder ungueltig: ' + prop)
                continue
            if prop in seen:
                errors.append(w + ': eigenschaft doppelt: ' + prop)
            seen.add(prop)
            if v.get('wert') is None:
                errors.append(w + ' ' + prop + ': wert fehlt')
                continue
            if SECRET.search(prop):
                warnings.append(w + ' ' + prop + ': Der Wert steht im Klartext in Spezifikation, Repo und Excel; Geheimnisse gehoeren in den Vault, hier nur dessen Namen')
            rows['ComponentConfigurationValue'].append({'transport_id': gid(pre, 'KK/' + str(typ) + '/' + prop),
                                                        'config': t + ':SystemWideComponentConfiguration', 'value': _val(v['wert']), 'property': prop})
    if not gvs:
        return
    fds = {f['id']: f for f in spec.get('fachdaten') or []}
    fks = {f['id']: f for f in spec.get('fachdatenkataloge') or []}
    refs = {}
    for key in ('verknuepfungsarten', 'fachdatenobjekttypen', 'aggregatsklassen'):
        for it in spec.get(key) or []:
            refs[it['id']] = it
    prs = {p['id']: p for p in spec.get('prozesse') or []}
    pvs = {p['id']: p for p in spec.get('prozessvorlagen') or []}
    for g in gvs:
        w = g['id']
        typ = g.get('typ')

        def rep(m, w=w):
            kind, arg = m.group(1), m.group(2)
            if kind == 'fd':
                f = fds.get(arg)
                if not f:
                    errors.append(w + ': Platzhalter ' + m.group(0) + ' unbekannt (FD-)')
                    return m.group(0)
                return pre + '_' + str(f['typ'])
            if kind == 'kw':
                ref, _, wert = arg.partition('/')
                k = fks.get(ref)
                if not k or wert not in [v.get('typ') for v in k.get('werte') or []]:
                    errors.append(w + ': Platzhalter ' + m.group(0) + ' unbekannt (FK-xxx/Wert)')
                    return m.group(0)
                return pre + '_' + str(k['typ']) + '_' + wert
            for pf, path in IDPFX:
                if arg.startswith(pf) and arg in refs:
                    return gid(pre, path + str(refs[arg]['typ']))
            errors.append(w + ': Platzhalter ' + m.group(0) + ' unbekannt (VA-, FDOT- oder AK-)')
            return m.group(0)

        def script(key):
            s = g.get(key)
            return PH.sub(rep, str(s)) if s else None

        name = _name(g)
        if not name.get('de'):
            errors.append(w + ': bezeichnung.de fehlt (Name der Vorlage)')
        dt = g.get('dossiertyp')
        if dt not in tids or not str(dt).startswith('DT'):
            errors.append(w + ': dossiertyp fehlt oder unbekannt (DT-)')
            continue
        proc = None
        pr = g.get('prozess')
        if pr:
            if pr in prs:
                proc = pre + '_PV-' + str(prs[pr]['typ'])
            elif pr in pvs:
                proc = pvs[pr].get('ziel_id')
            else:
                errors.append(w + ': prozess ' + str(pr) + ' unbekannt (PR- oder PV-)')
        mode = g.get('geschaeftszeichen_subdossier', 'Numerator')
        if mode != 'Numerator':
            warnings.append(w + ': Geschaeftszeichenbildung Subdossier ' + str(mode) + ' ist nicht verifiziert (nur Numerator stammt aus einem Export)')
        sv, sn = script('skript_vor'), script('skript_nach')
        if not (proc or sv or sn):
            warnings.append(w + ': Vorlage ohne Prozess und ohne Skript hat ausser dem Namen keine Wirkung')
        t = gid(pre, 'GV/' + str(typ))
        rt = gid(pre, 'GV/' + str(typ) + '/R')
        r = {'transport_id': t, 'file_type': tids[dt] + ':FileTypeClassificationType', 'ref_mode': mode,
             'init_process': bool(proc), 'script_before': sv, 'script_after': sn,
             'process': (proc + ':Template') if proc else None, 'root': rt + ':FileHandlingObjectTemplateRootFolderTemplate'}
        r.update({'name_' + l: name.get(l) for l in LANG})
        rows['FileTemplate'].append(r)
        rows['FileHandlingObjectTemplateRootFolderTemplate'].append(
            {'transport_id': rt, 'template': t + ':FileTemplate', 'root': rt + ':FileHandlingObjectTemplateRootFolderTemplate'})
