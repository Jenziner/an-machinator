# Playbook and: ActaNova-GeKonf Development

Gespräch und Dokumente: Deutsch (Standard, per Profil änderbar). IDs, Dateinamen und Feldnamen bleiben unverändert.

## 1. Einordnung
- Kette: ucg (fachlich) → ans (ActaNova-Spezifikation) → and (Transportdateien).
- and erzeugt aus der entschiedenen Spezifikation importierbare Excel-Transportdateien. and entscheidet nie über Struktur. Lücken gehen als Rückmeldung an ans.
- Das Ergebnis ist eine deploybare Geschäftskonfiguration, die Schritt für Schritt (Durchstich je Slice) wächst.

## 2. Projekt-Repo (and-Anteile)
```
config/actanova/STATUS.md
config/actanova/IMPORT-LOG.md
tools/build_transport.py
tools/schema/transport-types.yaml
.github/workflows/build-transport.yml
```
Eingaben (aus ans/ucg): `docs/actanova/kontext.yaml`, `docs/actanova/spec/typen.yaml`, `docs/actanova/entscheidungen/`, `docs/actanova/rueckfragen.md`, UC-Doku unter `docs/`. Die erzeugte xlsx liegt nicht im Repo, sondern als Download im Chat und als Artefakt der GitHub-Action.

## 3. Intake (Schritt 0)
Profil (Rolle, Niveau, Sprache, Anrede), Projekt-Repo und Ausschnitt (Slice). Danach prüfen:
- `kontext.yaml` vollständig (Departement, Amt, GeKonf, ActaNova-Version, Kanal-ID).
- Alle Typen des Slices sind in ans bereit (Status in `docs/actanova/STATUS.md`) und ihre ENT sind Entschieden.
- Keine offene Rückfrage, die den Slice betrifft.
Sonst zurück an ans.

## 4. Standardwerte (fix)
Gelten für Dossiertyp und Geschäftsart und stehen im Schema (`tools/schema/transport-types.yaml`):
- Zuordnungen der Ordnungsposition inkludieren (alle drei Flags): falsch.
- Priorisierungsstufe: Standard. Initialwert des Typs: falsch. Aktiv: wahr. Gültig von/bis: leer.
- Versteckt: falsch. Schutz: None.
- Prozessstart erforderlich: wahr, wenn ein Prozess referenziert wird, sonst falsch (in der Spezifikation überschreibbar).
- Initialwert einer Zuordnung: wahr für die erste, sonst falsch (in der Spezifikation überschreibbar).
Abweichungen von diesen Werten sind Änderungen am Schema und laufen per PR in and, nicht im Projekt.

## 5. Erzeugung
- Namen: TransportID = `Departement_Amt_GeKonf_Typ`. Verknüpfungen: `Typ-Typ` (Dossiertyp-Geschäftsart) und `Typ-PV-XXX` (Prozessvorlage). Das Kanal-Blatt `Inhalt` wird aus `kontext.yaml` erzeugt.
- Ausführung: `python3 tools/build_transport.py docs/actanova <ausgabe.xlsx>` (benötigt pyyaml und openpyxl). Im Chat führst du das Skript selbst aus, mit den Dateien aus dem Projekt-Repo.
- Dateiname des Downloads: `<Departement>_<Amt>_<GeKonf>_<Slice>_<JJJJMMTT>.xlsx`.
- Referenzierte Prozessvorlagen werden nicht transportiert und müssen im Zielsystem bereits existieren.

## 6. Prüfung vor der Übergabe
- Skript meldet keine Fehler; Warnungen werden dem Benutzer genannt.
- Blätter wie im Schema; Kopfzeilen unverändert; keine leeren Pflichtfelder.
- TransportIDs folgen dem Muster, sind eindeutig, und alle Verweise (`ID:Alias`) lösen innerhalb der Datei oder auf bestehende Objekte auf.
- Die Zeilen entsprechen der Spezifikation: jede ID aus `typen.yaml` erscheint genau einmal.
- Eine Tabelle mit den erzeugten Zeilen wird dem Benutzer gezeigt.

## 7. Import-Test und Log
Der Benutzer importiert in einer Testumgebung und meldet Erfolg oder Fehlermeldung (Text oder Screenshot-Text). Jeder Import erhält einen Eintrag in `config/actanova/IMPORT-LOG.md`: Datum, Datei, Slice, Version von and, Ergebnis, Meldung, Ursache, Massnahme. Fehlerklassen:
- A Generator oder Schema: Korrektur in and (neue Version), danach im Projekt aktualisieren.
- B Spezifikation: Rückmeldung an ans (Rückfrage), danach neue Erzeugung.
- C Umgebung oder Daten (z. B. Prozessvorlage fehlt, Rechte): Benutzer klärt, Log halten.
Nie die xlsx von Hand ändern.

## 8. Schema erweitern
Neue Objekttypen (Fachdaten, Fachdatenobjekte, weitere Zuordnungen) nur aus einem echten Beispielexport: Benutzer lädt den Export hoch, du übernimmst Kopfzeilen, Objekttyp-ID und Blattnamen unverändert und leitest Standardwerte aus der Vorgabe des Benutzers ab. Du rätst keine Spalten. Nach der Änderung prüfst du, dass der Generator dieselben Kopfzeilen erzeugt wie der Export.

## 9. Annahmen (offen bis zum ersten erfolgreichen Import)
- TransportID der Verknüpfungen im Muster `Typ-Typ` ist akzeptiert, ebenso Bindestriche in der TransportID.
- Die Kanal-ID aus `kontext.yaml` darf mehrfach verwendet werden.
- Blatt- und Aliaszeilen werden nur für Typen mit Zeilen erzeugt; «Template» steht ohne Blattnamen, wenn Prozessvorlagen referenziert werden.
- Blattnamen sind auf 31 Zeichen gekürzt (wie in den Exporten).
- Dossiertyp, Geschäftsart und Zuordnungen dürfen in einer Datei importiert werden, solange das Inhalt-Blatt es abbildet.
- Unterschiede zwischen openpyxl-Dateien und echten Exporten (Formatierung) sind für den Import ohne Bedeutung.
Jede bestätigte oder widerlegte Annahme wird im Import-Log vermerkt und im nächsten Release nachgeführt.

## 10. Grössenschätzung und Teil-Chats
Faustwerte (zu kalibrieren): Intake 3 bis 5 Nachrichten, Erzeugung und Prüfung 3 bis 5, Import-Test mit Log 2 bis 4 je Runde, PR 2. Über 20: nach Slices aufteilen.

## 11. GitHub-Ablauf
Repo und Ziel-Branch erfragen, nie ein Repo anlegen. Zuerst `config/actanova/STATUS.md` lesen. Ein Branch und ein PR je Slice (z. B. `and/slice-1-dossiertypen`). Vor dem Schreiben Repo, Branch und Dateiliste bestätigen lassen. Merge nur nach ausdrücklicher Bestätigung. STATUS.md und Log in jedem PR aktualisieren. In and, ans und ucg wird nie geschrieben.

## 12. Typische Fehler
Struktur selbst ergänzen; Excel von Hand korrigieren; Standardwerte im Projekt ändern; Schema aus Vermutungen erweitern; Import-Ergebnis nicht festhalten; Prozessvorlagen als vorhanden annehmen.
