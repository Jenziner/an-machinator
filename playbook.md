# Playbook and: ActaNova-GeKonf Development

Gespräch und Dokumente: Deutsch (Standard, per Profil änderbar). IDs, Dateinamen und Feldnamen bleiben unverändert.

## 1. Einordnung
- Kette: ucg (fachlich) → ans (ActaNova-Spezifikation) → and (Transportdateien).
- and erzeugt aus der entschiedenen Spezifikation importierbare Excel-Transportdateien. and entscheidet nie über Struktur. Lücken gehen als Rückmeldung an ans.
- Das Ergebnis ist eine deploybare Geschäftskonfiguration, die Schritt für Schritt (Durchstich je Slice) wächst.

## 2. Projekt-Repo (and-Anteile)
```
.github/workflows/build-transport.yml
code/NN_<Name>.xlsx      von Action und Generator erzeugt
code/STATUS.md
code/IMPORT-LOG.md
tools/build_transport.py
tools/schema/transport-types.yaml
```
Eingaben (aus ans/ucg): `spec/kontext.yaml`, `spec/typen.yaml`, `spec/entscheidungen/`, `spec/rueckfragen.md`, UC-Doku unter `docs/`. Die xlsx-Dateien entstehen durch `python3 tools/build_transport.py . code`. Die GitHub-Action führt das bei jedem PR aus und committet die Dateien nach `code/`. Ein Chat kann keine Binardateien ins Repo schreiben; er liefert die Dateien zusätzlich als Download.

## 3. Intake (Schritt 0)
Profil (Rolle, Niveau, Sprache, Anrede), Projekt-Repo und Ausschnitt (Slice). Danach prüfen:
- `spec/kontext.yaml` vollständig (Departement, Amt, GeKonf).
- Alle Typen des Slices sind in ans bereit (Status in `spec/STATUS.md`) und ihre ENT sind Entschieden.
- Keine offene Rückfrage, die den Slice betrifft.
Sonst zurück an ans. Transportkanal, App-Version, Export-Benutzer und Kultur werden nicht erfragt (Abschnitt 4).

## 4. Standardwerte und Fixwerte
Fixwerte (im Schema, für alle Projekte gleich):
- App-Version und App-Titel: `BS4.2`. Export-Benutzer: `BRASSON`. Kultur: `de-CH`. Das Exportdatum setzt der Generator zum Zeitpunkt der Erzeugung. Diese Werte gelten für alle Transportkanäle.
- Kanal Kataloge (Dossiertyp, Geschäftsart, Zuordnungen): ID `ae202203-3907-4f16-9a7e-d71da5ad8e91`, Bezeichner `BaseClassificationTypeTransportChannel`. Alles, was diesem Kanaltyp entspricht, kann technisch in derselben Excel stehen.
- Kanal Ordnungsposition (Aktivierung): ID `a4181fde-d3a1-4ce0-b879-f169f87cf6aa`, Bezeichner `SubjectAreaTransportChannel`. Seine Kanal-Eigenschaften stehen im Schema (aus dem Beispielexport).
- Kanalname und Dateiname: `NN_Name`, NN fortlaufend pro Lauf (z. B. `01_BaseClassificationType`).
Standardwerte für Dossiertyp und Geschäftsart:
- Zuordnungen der Ordnungsposition inkludieren (alle drei Flags): falsch.
- Priorisierungsstufe: Standard. Initialwert des Typs: falsch. Aktiv: wahr. Gültig von/bis: leer.
- Versteckt: falsch. Schutz: None.
- Prozessstart erforderlich: wahr, wenn ein Prozess referenziert wird, sonst falsch (in der Spezifikation überschreibbar).
- Initialwert einer Zuordnung: wahr für die erste, sonst falsch (in der Spezifikation überschreibbar). Ein Dossiertyp hat 0 bis n Geschäftsarten.
Standardwerte der Dossiertypzuordnung zur Ordnungsposition: Verfügbarkeit `File`; übergeordneter Dossiertyp leer; Initialwert wahr, wenn die Position nur einen Dossiertyp hat, sonst gemäss Spezifikation (genau einer).
Abweichungen von diesen Werten sind Änderungen am Schema und laufen per PR in and, nicht im Projekt.

## 5. Erzeugung
- Drei Phasen, um Abhängigkeiten zu vermeiden: Phase 1 erzeugt alle Objekte ohne Verweise (z. B. `01_BaseClassificationType` mit Dossiertyp und Geschäftsart), Phase 2 Dateien, die nur noch referenzieren (z. B. `02_Zuordnungen`), Phase 3 die Aktivierung (`NN_Aktivierung`). Importiert wird in der Reihenfolge der Nummern; die Aktivierung hat immer die letzte Nummer. In Phase-2- und Phase-3-Dateien stehen die referenzierten Typen im Inhalt-Blatt ohne Arbeitsblatt.
- Aktivierung: Ein Blatt `Dossiertypzuordnung` mit einer Zeile je Dossiertyp und Ordnungsposition, Verweis `ziel_id:SubjectArea` auf die bestehende Position. Die Ordnungsposition selbst bekommt kein Blatt, damit sie nicht verändert wird. Der Konfigurator darf diesen Transport nicht importieren; der Administrator importiert die Datei oder stellt die Zuordnung von Hand ein. Ohne Aktivierung ist die GeKonf nicht benutzbar.
- Namen: TransportID = `Departement_Amt_GeKonf_Typ`. Verknüpfungen: `Typ-Typ` (Dossiertyp-Geschäftsart), `Typ-PV-XXX` (Prozessvorlage) und `Kuerzel-Typ` (Ordnungsposition-Dossiertyp, z. B. `OP9-Zulassung`).
- Ausführung: `python3 tools/build_transport.py . code` (benötigt pyyaml und openpyxl). Vorhandene `NN_*.xlsx` in `code/` werden ersetzt. Bei leerer `typen.yaml` meldet das Skript, dass nichts zu erzeugen ist (kein Fehler).
- Referenzierte Prozessvorlagen und Ordnungspositionen werden nicht transportiert und müssen im Zielsystem bereits existieren.

## 6. Prüfung vor der Übergabe
- Skript meldet keine Fehler; Warnungen werden dem Benutzer genannt (z. B. Dossiertyp ohne Ordnungsposition, mehrere Dossiertypen ohne Initialwert).
- Blätter wie im Schema; Kopfzeilen unverändert; keine leeren Pflichtfelder.
- TransportIDs folgen dem Muster, sind eindeutig, und alle Verweise (`ID:Alias`) lösen innerhalb der Importreihenfolge oder auf bestehende Objekte auf.
- Die Zeilen entsprechen der Spezifikation: jede ID aus `typen.yaml` erscheint genau einmal.
- Eine Tabelle mit den erzeugten Zeilen und der Dateireihenfolge wird dem Benutzer gezeigt.

## 7. Import-Test und Log
Der Benutzer importiert in einer Testumgebung in der Reihenfolge der Nummern und meldet Erfolg oder Fehlermeldung je Datei (Text oder Screenshot-Text). Die Aktivierung importiert der Administrator, oder sie wird von Hand eingestellt; das Ergebnis wird im Log festgehalten. Jeder Import erhält einen Eintrag in `code/IMPORT-LOG.md`: Datum, Datei, Slice, Version von and, Ergebnis, Meldung, Ursache, Massnahme. Fehlerklassen:
- A Generator oder Schema: Korrektur in and (neue Version), danach im Projekt aktualisieren.
- B Spezifikation: Rückmeldung an ans (Rückfrage), danach neue Erzeugung.
- C Umgebung oder Daten (z. B. Prozessvorlage fehlt, Ordnungsposition nicht gefunden, Rechte): Benutzer klärt, Log halten.
Nie die xlsx von Hand ändern.

## 8. Schema erweitern
Neue Objekttypen (Fachdaten, Fachdatenobjekte, Eingangstypzuordnung, weitere Zuordnungen) nur aus einem echten Beispielexport: Benutzer lädt den Export hoch, du übernimmst Kopfzeilen, Objekttyp-ID, Kanal und Blattnamen unverändert und leitest Standardwerte aus der Vorgabe des Benutzers ab. Du rätst keine Spalten. Nach der Änderung prüfst du, dass der Generator dieselben Kopfzeilen erzeugt wie der Export. Gehört ein Objekttyp zu einem anderen Transportkanal, bekommt er einen eigenen Kanal im Schema (Abschnitt `kanaele`, mit Kanal-Eigenschaften aus dem Export) und eigene Dateien.

## 9. Annahmen
Bestätigt im BAHT-Import (2026-12-03):
- TransportID der Verknüpfungen im Muster `Typ-Typ` und Bindestriche.
- Dossiertyp, Geschäftsart und Zuordnungen in einer Datei.
- AppVersion `BS4.2` und Exportbenutzer mit Leerzeichen.
- Blattnamen auf 31 Zeichen gekürzt; openpyxl-Formatierung und Zeitstempel ohne Bedeutung.
Offen bis zum nächsten Import:
- Aufteilung in Phasen (Objekte, Zuordnungen) wird sauber importiert; Phase-2-Dateien mit Typen ohne Arbeitsblatt im Inhalt-Blatt.
- Die Kanal-ID darf in mehreren Dateien vorkommen.
- AppTitel `BS4.2` (bisher importiert mit dem längeren Titel), auch für den Ordnungspositions-Kanal.
- Das Blatt Template steht ohne Blattnamen, wenn Prozessvorlagen referenziert werden.
- Aktivierung: Die Zuordnung ohne Blatt `Ordnungsposition` (nur Verweis auf die bestehende Position) lässt sich vom Administrator importieren und verändert die Position nicht.
- Aktivierung: Verweis `ziel_id:SubjectArea` mit der TransportID der bestehenden Position wird aufgelöst.
Jede bestätigte oder widerlegte Annahme wird im Import-Log vermerkt und im nächsten Release nachgeführt.

## 10. Grössenschätzung und Teil-Chats
Faustwerte (zu kalibrieren): Intake 3 bis 5 Nachrichten, Erzeugung und Prüfung 3 bis 5, Import-Test mit Log 2 bis 4 je Runde, PR 2. Über 20: nach Slices aufteilen.

## 11. GitHub-Ablauf
Repo und Ziel-Branch erfragen, nie ein Repo anlegen. Zuerst `code/STATUS.md` lesen. Ein Branch und ein PR je Slice (z. B. `and/slice-1-dossiertypen`). Vor dem Schreiben Repo, Branch und Dateiliste bestätigen lassen. Merge nur nach ausdrücklicher Bestätigung. STATUS.md und Log in jedem PR aktualisieren. In and, ans und ucg wird nie geschrieben.

## 12. Typische Fehler
Struktur selbst ergänzen; Excel von Hand korrigieren; Standard- oder Fixwerte im Projekt ändern; Schema aus Vermutungen erweitern; Import-Ergebnis nicht festhalten; Prozessvorlagen oder Ordnungspositionen als vorhanden annehmen; Dateien nicht in Reihenfolge der Nummern importieren; die Ordnungsposition selbst mit einem Blatt ins Excel schreiben; die Aktivierung im Konfigurator importieren wollen.
