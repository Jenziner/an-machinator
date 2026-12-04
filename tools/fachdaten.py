# Fachdaten fuer den ActaNova-Generator (and): Registerkarte, Fachdaten-Katalog, Fachdatum.
# Wird von build_transport.py geladen. Zusatzschema: tools/schema/fachdaten.yaml.
import pathlib
import yaml

HERE = pathlib.Path(__file__).resolve().parent
LANG = ('de', 'en', 'it', 'fr')
TR = 'TypeReference|%s|System.Guid:TypeReference'


def merge(schema):
    p = HERE / 'schema' / 'fachdaten.yaml'
    if not p.exists():
        return
    x = yaml.safe_load(p.read_text(encoding='utf-8'))
    for k in ('kanaele', 'praefixe', 'spaltengruppen', 'referenz_nur', 'aliases'):
        schema[k].update(x[k])
    schema['reihenfolge'] += list(x['aliases'])
    i = schema['phasen'].index('objekte') + 1
    schema['phasen'][i:i] = x['phasen']
    schema['fachdaten'] = x


def _type(x, group, key, where, errors):
    if key not in x['typen'][group]:
        errors.append(where + ': ' + group + ' ' + str(key) + ' unbekannt')
        return None
    v = x['typen'][group][key]
    if not v:
        errors.append(where + ': Typ-ID fuer ' + group + ' ' + str(key) + ' noch nicht hinterlegt (offener Punkt im Playbook)')
        return None
    return TR % v


def _names(d, errors, where, prefix='name_'):
    d = d or {}
    if isinstance(d, str):
        d = {'de': d}
    if not d.get('de'):
        errors.append(where + ': Name de fehlt')
    return {prefix + l: d.get(l) for l in LANG}


def compute(schema, pre, spec, tids, rows, errors, warnings, gid, seg):
    x = schema.get('fachdaten')
    tabs, fks, fds = spec.get('registerkarten') or [], spec.get('fachdatenkataloge') or [], spec.get('fachdaten') or []
    if not (tabs or fks or fds):
        return
    if not x:
        errors.append('Fachdaten in typen.yaml, aber tools/schema/fachdaten.yaml fehlt')
        return
    tabref = {}
    for i, t in enumerate(tabs):
        w = t['id']
        if not seg.match(str(t.get('typ', ''))):
            errors.append(w + ': typ nur Buchstaben und Ziffern')
        tid = gid(pre, 'RK/' + str(t.get('typ')))
        tabref[w] = tid + ':SpecialdataTabClassificationType'
        r = {'transport_id': tid, 'index': i}
        r.update(_names(t.get('bezeichnung'), errors, w))
        r.update(_names(t.get('registerkartenname'), errors, w + ' registerkartenname', 'tab_'))
        rows['SpecialdataTabClassificationType'].append(r)
    fkref = {}
    for k in fks:
        w = k['id']
        if not seg.match(str(k.get('typ', ''))):
            errors.append(w + ': typ nur Buchstaben und Ziffern')
        tid = gid(pre, 'FK/' + str(k.get('typ')))
        n = k.get('bezeichnung') or {}
        n = {'de': n} if isinstance(n, str) else n
        if not n.get('de'):
            errors.append(w + ': bezeichnung.de fehlt')
        rows['SpecialdataCatalogType'].append({'transport_id': tid, 'name': n.get('de'), 'identifier': pre + '_' + str(k.get('typ'))})
        vals = {}
        for v in k.get('werte') or []:
            if not seg.match(str(v.get('typ', ''))):
                errors.append(w + ': Wert-typ nur Buchstaben und Ziffern: ' + str(v.get('typ')))
            vt = gid(pre, 'FK/' + str(k.get('typ')) + '/' + str(v.get('typ')))
            vals[v.get('typ')] = vt + ':SpecialdataCatalogValue'
            r = {'transport_id': vt, 'identifier': pre + '_' + str(k.get('typ')) + '_' + str(v.get('typ')), 'catalog': tid + ':SpecialdataCatalogType'}
            r.update(_names(v.get('name'), errors, w + ' ' + str(v.get('typ'))))
            rows['SpecialdataCatalogValue'].append(r)
        if not vals:
            warnings.append(w + ': Fachdaten-Katalog ohne Werte')
        fkref[w] = (tid + ':SpecialdataCatalogType', vals)
    seen, cnt = set(), {}
    for f in fds:
        w = f['id']
        typ = f.get('typ')
        if not seg.match(str(typ or '')):
            errors.append(w + ': typ nur Buchstaben und Ziffern')
        if typ in seen:
            errors.append(w + ': typ doppelt: ' + str(typ))
        seen.add(typ)
        dt = f.get('datentyp')
        alias = x['datentypen'].get(dt)
        if not alias:
            errors.append(w + ': datentyp ' + str(dt) + ' unbekannt (' + ', '.join(x['datentypen']) + ')')
            continue
        tid = gid(pre, 'FD/' + str(typ))
        ref = tid + ':' + alias
        if f.get('registerkarte') not in tabref:
            errors.append(w + ': registerkarte fehlt oder unbekannt (RK-)')
        r = {'transport_id': tid, 'identifier': pre + '_' + str(typ), 'default_tab': tabref.get(f.get('registerkarte')),
             'description': f.get('beschreibung'), 'required': bool(f.get('erforderlich', dt == 'janein')),
             'trigger_update': bool(f.get('aktualisierung_ausloesen', False)), 'is_list': bool(f.get('liste', False))}
        r.update(_names(f.get('bezeichnung'), errors, w))
        if f.get('erforderlich') and dt != 'janein':
            warnings.append(w + ': Pflichtfeld nur setzen, wenn technisch zwingend (Speichern wird blockiert)')
        ini = f.get('initialwert')
        if dt == 'text':
            r.update({'rows': f.get('zeilen'), 'initial': ini, 'max_len': f.get('maxlaenge', 255)})
        elif dt == 'url':
            r.update({'initial': ini, 'max_len': f.get('maxlaenge', 255)})
        elif dt == 'uhrzeit':
            r['initial'] = ini
        elif dt == 'janein':
            r['initial'] = ini if ini is not None else (False if r['required'] else None)
        elif dt in ('ganzzahl', 'festkomma', 'fliesskomma'):
            r.update({'initial': ini, 'negative': f.get('negativ', True), 'thousands': f.get('tausendertrenner', False)})
            if dt == 'festkomma':
                r['decimals'] = f.get('nachkommastellen', 2)
        elif dt in ('datum', 'datumzeit'):
            r.update({'only_date': dt == 'datum', 'init_now': bool(f.get('jetzt_initial', False))})
        elif dt == 'berechnet':
            ob = f.get('objekttyp')
            r.update({'host_type': _type(x, 'objekttypen', ob, w, errors), 'expression': f.get('ausdruck'),
                      'is_collection': bool(f.get('mehrwertig', False)), 'nullable': bool(f.get('nullable', False)),
                      'result_type': _type(x, 'ergebnistypen', f.get('ergebnistyp'), w, errors)})
            if not f.get('ausdruck'):
                errors.append(w + ': ausdruck fehlt')
        elif dt == 'katalog':
            k = fkref.get(f.get('katalog'))
            if not k:
                errors.append(w + ': katalog fehlt oder unbekannt (FK-)')
            else:
                r['catalog'] = k[0]
                if ini is not None:
                    if ini not in k[1]:
                        errors.append(w + ': initialwert ' + str(ini) + ' ist kein Wert des Katalogs')
                    else:
                        r['initial'] = k[1][ini]
        elif dt == 'objektzeiger':
            r.update({'pointer_type': _type(x, 'zeigertypen', f.get('zeigertyp'), w, errors), 'search_mode': 'Resolved'})
        rows[alias].append(r)
        a = f.get('aktivierung')
        if a:
            if a.get('modus', 'Editable') == 'Visible':
                warnings.append(w + ': Aktivierungsbedingung mit Visible blendet aus; Editable (schreibgeschuetzt) ist der Standard')
            rows['SpecialdataPropertyActiveCondition'].append(
                {'transport_id': gid(pre, 'FD/' + str(typ) + '/AB'), 'affected': ref, 'host_type': _type(x, 'objekttypen', a.get('objekttyp'), w, errors),
                 'display_mode': a.get('modus', 'Editable'), 'description': a.get('beschreibung'), 'expression': a.get('ausdruck'),
                 'result_type': _type(x, 'ergebnistypen', 'janein', w, errors)})
            if not a.get('ausdruck'):
                errors.append(w + ': aktivierung braucht ausdruck')
        if f.get('validierung'):
            warnings.append(w + ': Validierungsregeln werden noch nicht erzeugt (spaetere Ausbaustufe)')
        use = f.get('verwendung') or []
        if not use:
            warnings.append(w + ': Fachdatum ohne Verwendung (keinem Typ zugeordnet)')
        for u in use:
            t = u.get('ref')
            if t not in tids:
                errors.append(w + ': Verwendung ' + str(t) + ' unbekannt (DT- oder GA-)')
                continue
            ob = 'dossier' if str(t).startswith('DT') else 'geschaeftsvorfall'
            tal = 'FileTypeClassificationType' if ob == 'dossier' else 'FileCaseTypeClassificationType'
            idx = cnt.get(t, 0)
            cnt[t] = idx + 1
            fl = {}
            for key, col in (('erforderlich', 'required'), ('aktiv', 'active'), ('schreibgeschuetzt', 'readonly'),
                             ('in_suche', 'in_search'), ('export', 'in_export')):
                if key in u:
                    fl[col] = 'Yes' if u[key] else 'No'
            rr = {'transport_id': gid(pre, 'FD/' + str(typ) + '/U/' + str(t)), 'index': idx, 'assigned_to': tids[t] + ':' + tal,
                  'host_type': _type(x, 'objekttypen', ob, w, errors), 'property': ref}
            if u.get('registerkarte'):
                rr['tab'] = tabref.get(u['registerkarte'])
            rr.update(fl)
            rows['SpecialdataPropertyUsage'].append(rr)
