# Fachdaten und Stammdaten fuer den ActaNova-Generator (an-machinator): Registerkarte, Fachdaten-Katalog, Fachdatum, Fachdatenobjekttyp,
# Aggregatsklasse, Verknuepfungsart. Wird von build_transport.py geladen. Zusatzschema: tools/schema/fachdaten.yaml.
# Laedt zusaetzlich vorlagen.py (Komponentenkonfiguration, Geschaeftsobjektvorlagen).
import pathlib
import yaml
import vorlagen

HERE = pathlib.Path(__file__).resolve().parent
LANG = ('de', 'en', 'it', 'fr')
TR = 'TypeReference|%s|System.Guid:TypeReference'
STDTAB = '!SpecialdataTabClassificationType!SpecialdataDefaultTab:SpecialdataTabClassificationType'
KL = {'dossier': 'File', 'geschaeftsvorfall': 'FileCase', 'fachdatenobjekt': 'SpecialdataHostingBaseDataObject'}


def merge(schema):
    p = HERE / 'schema' / 'fachdaten.yaml'
    if p.exists():
        x = yaml.safe_load(p.read_text(encoding='utf-8'))
        for k in ('kanaele', 'praefixe', 'spaltengruppen', 'referenz_nur', 'aliases'):
            schema[k].update(x[k])
        schema['reihenfolge'] += list(x['aliases'])
        i = schema['phasen'].index('objekte') + 1
        schema['phasen'][i:i] = x['phasen']
        schema['fachdaten'] = x
    vorlagen.merge(schema)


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
    vorlagen.compute(schema, pre, spec, tids, rows, errors, warnings, gid, seg)
    x = schema.get('fachdaten')
    tabs, fks, fds = spec.get('registerkarten') or [], spec.get('fachdatenkataloge') or [], spec.get('fachdaten') or []
    fdots, aks, vas = spec.get('fachdatenobjekttypen') or [], spec.get('aggregatsklassen') or [], spec.get('verknuepfungsarten') or []
    if not (tabs or fks or fds or fdots or aks or vas):
        return
    if not x:
        errors.append('Fachdaten in typen.yaml, aber tools/schema/fachdaten.yaml fehlt')
        return
    known = {}
    for lst, pfx in ((tabs, 'RK-'), (fks, 'FK-'), (fds, 'FD-'), (fdots, 'FDOT-'), (aks, 'AK-'), (vas, 'VA-')):
        seen_typ = set()
        for it in lst:
            w = it['id']
            if w in known:
                errors.append(w + ': ID doppelt')
            known[w] = it
            if not w.startswith(pfx):
                errors.append(w + ': ID muss mit ' + pfx + ' beginnen')
            if not seg.match(str(it.get('typ', ''))):
                errors.append(w + ': typ nur Buchstaben und Ziffern')
            if it.get('typ') in seen_typ:
                errors.append(w + ': typ doppelt: ' + str(it.get('typ')))
            seen_typ.add(it.get('typ'))
    hosts = {}
    for t, v in tids.items():
        if str(t).startswith('DT'):
            hosts[t] = ('dossier', v + ':FileTypeClassificationType')
        elif str(t).startswith('GA'):
            hosts[t] = ('geschaeftsvorfall', v + ':FileCaseTypeClassificationType')
    fdotref, akref = {}, {}
    for it in fdots:
        w = it['id']
        t = gid(pre, 'FDOT/' + str(it.get('typ')))
        fdotref[w] = t + ':SpecialdataObjectType'
        hosts[w] = ('fachdatenobjekt', fdotref[w])
        r = {'transport_id': t, 'recipient': bool(it.get('empfaenger', False))}
        r.update(_names(it.get('bezeichnung'), errors, w))
        rows['SpecialdataObjectType'].append(r)
    for it in aks:
        w = it['id']
        t = gid(pre, 'AK/' + str(it.get('typ')))
        akref[w] = t + ':SpecialdataAggregateType'
        hosts[w] = ('aggregat', akref[w])
        r = {'transport_id': t}
        r.update(_names(it.get('bezeichnung'), errors, w))
        rows['SpecialdataAggregateType'].append(r)
    vtid = {v['id']: gid(pre, 'VA/' + str(v.get('typ'))) for v in vas}
    vidx = {v['id']: v for v in vas}
    for v in vas:
        w = v['id']
        q, z = v.get('quelle'), v.get('ziel')
        kind = None
        if q not in KL or z not in KL:
            errors.append(w + ': quelle und ziel muessen dossier, geschaeftsvorfall oder fachdatenobjekt sein')
        elif (q == 'fachdatenobjekt') != (z == 'fachdatenobjekt'):
            kind = 'FileHandlingObjectBaseDataObjectRelation'
        else:
            errors.append(w + ': Kombination ' + str(q) + ' -> ' + str(z) + ' noch nicht unterstuetzt (dossier oder geschaeftsvorfall <-> fachdatenobjekt)')
        opp = None
        g = v.get('gegenueber')
        if g:
            o = vidx.get(g)
            if not o:
                errors.append(w + ': gegenueber ' + str(g) + ' unbekannt (VA-)')
            else:
                opp = vtid[g] + ':RelationClassificationType'
                if o.get('gegenueber') != w or o.get('quelle') != z or o.get('ziel') != q:
                    errors.append(w + ': gegenueber ' + g + ' muss zurueckverweisen und Quelle und Ziel vertauschen')
        r = {'transport_id': vtid[w], 'opposite': opp, 'source': KL.get(q), 'dest': KL.get(z), 'kind': kind,
             'inverse': bool(v.get('gegenrichtung', True))}
        r.update(_names(v.get('bezeichnung'), errors, w))
        rows['RelationClassificationType'].append(r)
    tabref = {}
    for i, t in enumerate(tabs):
        w = t['id']
        tid = gid(pre, 'RK/' + str(t.get('typ')))
        tabref[w] = tid + ':SpecialdataTabClassificationType'
        r = {'transport_id': tid, 'index': i}
        r.update(_names(t.get('bezeichnung'), errors, w))
        r.update(_names(t.get('registerkartenname'), errors, w + ' registerkartenname', 'tab_'))
        rows['SpecialdataTabClassificationType'].append(r)
    fkref = {}
    for k in fks:
        w = k['id']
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
    cnt = {}
    for f in fds:
        w = f['id']
        typ = f.get('typ')
        dt = f.get('datentyp')
        alias = x['datentypen'].get(dt)
        if not alias:
            errors.append(w + ': datentyp ' + str(dt) + ' unbekannt (' + ', '.join(x['datentypen']) + ')')
            continue
        tid = gid(pre, 'FD/' + str(typ))
        ref = tid + ':' + alias
        use = f.get('verwendung') or []
        only_agg = bool(use) and all(str(u.get('ref')).startswith('AK') for u in use)
        tab = tabref.get(f.get('registerkarte'))
        if tab is None:
            if only_agg:
                tab = STDTAB
            else:
                errors.append(w + ': registerkarte fehlt oder unbekannt (RK-)')
        r = {'transport_id': tid, 'identifier': pre + '_' + str(typ), 'default_tab': tab,
             'description': f.get('beschreibung'), 'required': bool(f.get('erforderlich', dt == 'janein')),
             'trigger_update': bool(f.get('aktualisierung_ausloesen', False)), 'is_list': bool(f.get('liste', dt == 'aggregat'))}
        r.update(_names(f.get('bezeichnung'), errors, w))
        if f.get('erforderlich') and dt not in ('janein', 'aggregat'):
            warnings.append(w + ': Pflichtfeld nur setzen, wenn technisch zwingend (Speichern wird blockiert)')
        if f.get('erforderlich') and dt == 'aggregat':
            warnings.append(w + ': Aggregat als Pflichtfeld verlangt mindestens einen Eintrag; nur setzen, wenn ein Prozess die Liste auswertet')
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
            r.update({'host_type': _type(x, 'objekttypen', f.get('objekttyp'), w, errors), 'expression': f.get('ausdruck'),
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
            if f.get('zeigertyp') == 'fachdatenobjekt':
                if f.get('fdo_typ') and f['fdo_typ'] not in fdotref:
                    errors.append(w + ': fdo_typ ' + str(f['fdo_typ']) + ' unbekannt (FDOT-)')
                vk = f.get('verknuepfung')
                if vk and vk not in vtid:
                    errors.append(w + ': verknuepfung ' + str(vk) + ' unbekannt (VA-)')
                if not vk:
                    warnings.append(w + ': Objektzeiger auf Fachdatenobjekt ohne Stammdatenverknuepfung; die Beziehung ist vom Stammdatenobjekt aus nicht sichtbar')
            if f.get('entwicklungsbedarf'):
                warnings.append(w + ': Entwicklungsbedarf: ' + str(f['entwicklungsbedarf']))
        elif dt == 'aggregat':
            a = akref.get(f.get('aggregatsklasse'))
            if not a:
                errors.append(w + ': aggregatsklasse fehlt oder unbekannt (AK-)')
            r['aggregate_type'] = a
            if not r['is_list']:
                warnings.append(w + ': Aggregat ohne Liste erlaubt nur einen Eintrag und ist im GUI nicht erkennbar')
            if any(str(u.get('ref')).startswith('AK') for u in use):
                warnings.append(w + ': Aggregat in Aggregat ist nicht verifiziert')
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
        if not use:
            warnings.append(w + ': Fachdatum ohne Verwendung (keinem Typ zugeordnet)')
        for u in use:
            t = u.get('ref')
            h = hosts.get(t)
            if not h:
                errors.append(w + ': Verwendung ' + str(t) + ' unbekannt (DT-, GA-, FDOT- oder AK-)')
                continue
            ob, href = h
            if ob == 'aggregat' and u.get('registerkarte'):
                warnings.append(w + ': Registerkarte bei Aggregat nicht moeglich, wird ignoriert')
            idx = cnt.get(t, 0)
            cnt[t] = idx + 1
            fl = {}
            for key, col in (('erforderlich', 'required'), ('aktiv', 'active'), ('schreibgeschuetzt', 'readonly'),
                             ('in_suche', 'in_search'), ('export', 'in_export')):
                if key in u:
                    fl[col] = 'Yes' if u[key] else 'No'
            rr = {'transport_id': gid(pre, 'FD/' + str(typ) + '/U/' + str(t)), 'index': idx, 'assigned_to': href,
                  'host_type': _type(x, 'objekttypen', ob, w, errors), 'property': ref}
            if u.get('registerkarte') and ob != 'aggregat':
                rr['tab'] = tabref.get(u['registerkarte'])
            rr.update(fl)
            rows['SpecialdataPropertyUsage'].append(rr)
