# Playbook and: ActaNova-GeKonf Development

Gespräch und Dokumente: Deutsch (Standard, per Profil änderbar). IDs, Dateinamen und Feldnamen bleiben unverändert.

## 1. Einordnung
- Kette: ucg (fachlich) → ans (ActaNova-Spezifikation) → and (Transportdateien).
- and erzeugt aus der entschiedenen Spezifikation importierbare Excel-Transportdateien. and entscheidet nie über Struktur. Lücken gehen als Rückmeldung an ans.
- Das Ergebnis ist eine deploybare Geschäftskonfiguration, die Schritt für Schritt (Durchstich je Slice) wächst.
- In die Excel kommt nur, was zur GeKonf gehört. Standard-Einträge des Systems (Standard-Registerkarte, Standardaktivitäten, bestehende Kataloge, fremde Registerkarten) werden nie übernommen, nur referenziert.

## 2. Projekt-Repo (and-Anteile)
```
.github/workflows/build-transport.yml
code/NN_<Name>.xlsx      von Action und Generator erzeugt
code/STATUS.md
code/IMPORT-LOG.md
tools/build_transport.py
tools/fachdaten.py
tools/schema/transport-types.yaml
tools/schema/fachdaten.yaml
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
- Kanal Kataloge (Dossiertyp, Geschäftsart, Registerkarte, Zuordnungen): ID `ae202203-3907-4f16-9a7e-d71da5ad8e91`, Bezeichner `BaseClassificationTypeTransportChannel`. Alles, was diesem Kanaltyp entspricht, kann technisch in derselben Excel stehen.
- Kanal Ordnungsposition (Aktivierung): ID `a4181fde-d3a1-4ce0-b879-f169f87cf6aa`, Bezeichner `SubjectAreaTransportChannel`.
- Kanal Gruppen: ID `3ba4301b-8084-48c6-9f4a-3f8d1c4ea8b5`, Bezeichner `GroupTransportChannel`.
- Kanal Prozesse: ID `f440f947-b372-4abb-941d-b28fee38d71d`, Bezeichner `WorkflowTemplateTransportChannel`.
- Kanal Fachdaten-Kataloge: ID `2e3df740-181b-4b63-b9b7-458cd7fc8c13`, Bezeichner `SpecialdataCatalogTypeTransportChannel`.
- Kanal Fachdaten-Eigenschaften: ID `e5e126d0-a9f8-4e07-85d0-ad9c3c0ec1fd`, Bezeichner `BaseSpecialdataPropertyTransportChannel`.
- Die Kanal-Eigenschaften jedes Kanals stehen im Schema (aus den Beispielexporten).
- Kanalname und Dateiname: `NN_Name`, NN fortlaufend pro Lauf (z. B. `01_Gruppe`).
Standardwerte für Dossiertyp und Geschäftsart:
- Zuordnungen der Ordnungsposition inkludieren (alle drei Flags): falsch.
- Priorisierungsstufe: Standard. Initialwert des Typs: falsch. Aktiv: wahr. Gültig von/bis: leer.
- Versteckt: falsch. Schutz: None.
- Prozessstart erforderlich: wahr, wenn ein Prozess referenziert wird, sonst falsch (in der Spezifikation überschreibbar).
- Initialwert einer Zuordnung: wahr für die erste, sonst falsch (in der Spezifikation überschreibbar). Ein Dossiertyp hat 0 bis n Geschäftsarten.
Standardwerte der Dossiertypzuordnung zur Ordnungsposition: Verfügbarkeit `File`; übergeordneter Dossiertyp leer; Initialwert wahr, wenn die Position nur einen Dossiertyp hat, sonst gemäss Spezifikation (genau einer).
Standardwerte der Gruppe: Adressfelder `*`, Aktivitätsbenachrichtigungen Standard, aktiv wahr, verfahrensbereichsübergreifende Suche falsch, übrige Felder leer.
Standardwerte im Prozess: alle Objekte schreibgeschützt (`InstanceReadOnly` wahr, Bearbeitungsrecht `ReadOnly`); E-Mail-Benachrichtigung Standard; Durchlaufzeit 0; Verteiler auflösen `ParallelAllBranches`; Letzte Aktivität `DenyCompletionOnActiveWorkItem`; Verwendung `MainProcess`; Erledigungsmodus der Parallelität `AllBranches`; Zweigende falsch.
Standardwerte bei Fachdaten: Registerkarte aktiv wahr, nicht versteckt, Schutz None, nicht initial; Fachdatum aktiv wahr, erforderlich falsch (Ausnahme Ja/Nein: wahr, mit Initialwert Falsch), Aktualisierung auslösen falsch, Liste von Werten falsch, Dokumentfeld-Typ, Testwert und XML-Serialisierung leer; Text 255 Zeichen, eine Zeile; Ganzzahl, Festkomma und Fließkomma erlauben negative Werte, ohne Tausendertrenner, Festkomma mit 2 Nachkommastellen; Objektzeiger Suchmodus `Resolved`; Verwendung: alle Schalter `Inherited`, Position `Unchanged`, Registerkarte leer; Aktivierungsbedingung Anzeigemodus `Editable`; Katalogwert Priorisierungsstufe Standard, Initialwert falsch.
Abweichungen von diesen Werten sind Änderungen am Schema und laufen per PR in and, nicht im Projekt.

## 5. Erzeugung
- Phasen in der Reihenfolge des Imports: Gruppen (`01_Gruppe`, hat keine Abhängigkeit), Kataloge (Dossiertyp, Geschäftsart, Registerkarte), Fachdaten-Kataloge, Fachdaten-Eigenschaften (inkl. Verwendung), Prozess (`NN_Prozess`), Zuordnungen (Geschäftsart, Prozessvorlage), Aktivierung (`NN_Aktivierung`, immer zuletzt). Fachdaten folgen auf die Kataloge, weil die Verwendung auf Dossiertypen und Registerkarten verweist; Prozesse folgen auf die Fachdaten, weil Ausdrücke darauf zugreifen können; die Vorlage muss vor ihrer Zuordnung existieren. Dateien ohne Inhalt entfallen, die Nummern bleiben fortlaufend.
- Phase-2-, Fachdaten-, Prozess- und Aktivierungsdateien nennen referenzierte Typen im Inhalt-Blatt ohne Arbeitsblatt.
- Namen: TransportID = `Departement_Amt_GeKonf_Typ`. Verknüpfungen: `Typ-Typ` (Dossiertyp-Geschäftsart), `Typ-PR-XXX` (Prozessvorlage), `Kuerzel-Typ` (Ordnungsposition-Dossiertyp). Gruppen: `..._GR-<Typ>`. Prozess: Vorlage `..._PV-<Typ>` und ProcessActivity `..._PR-<Typ>` sprechend, alle anderen Prozessobjekte als GUID, die der Generator deterministisch aus dem Pfad im Prozess bildet.
- Fachdaten: Registerkarte, Fachdaten-Katalog, Katalogwert, Fachdatum und Verwendung haben eine GUID als TransportID (deterministisch aus dem Typ). Der Bezeichner von Fachdatum, Fachdaten-Katalog und Katalogwert folgt `Departement_Amt_GeKonf_Typ` (Katalogwert: `..._<Katalog>_<Wert>`). Fachdaten werden immer über den Bezeichner referenziert, auch in Ausdrücken (`hostObject.#Bezeichner`).
- Registerkarte: Index nach Reihenfolge in der Spezifikation ab 0, intern Bezeichnung, sichtbar Registerkartenname (de-CH, en-CH, it-CH, fr-CH). Jede GeKonf hat mindestens eine eigene Registerkarte, benannt nach der Hauptaufgabe. Jedes Fachdatum trägt sie als Standardregisterkarte; damit ist die Registerkarte in der Verwendung überflüssig und bleibt leer.
- Verwendung: ein Eintrag je Fachdatum und Zuordnungsobjekt (Dossiertyp oder Geschäftsart), Index ab 0 je Zuordnungsobjekt nach Reihenfolge der Fachdaten in der Spezifikation. Einzelne Schalter (erforderlich, schreibgeschützt, Suchergebnis, Export) nur auf ausdrückliche Angabe. Ein schreibgeschütztes Textfeld mit Initialwert dient als Überschrift oder Hilfetext.
- Pflichtfelder: Zurückhaltend, weil alle Pflichtfelder gefüllt sein müssen, bevor gespeichert werden kann. Nur setzen, wenn technisch zwingend (Berechnung, Prozessentscheid). Ausnahme Ja/Nein: erforderlich verhindert den dritten Zustand Unbestimmt.
- Aktivierungsbedingung: Standard `Editable` (schreibgeschützt statt ausgeblendet); `Visible` blendet aus, der gespeicherte Wert bleibt aber ausgewertet. Der Ausdruck muss wahr oder falsch ergeben.
- Validierungsregeln, Aggregate, Fachdatenobjekte und Dokumentfelder erzeugt der Generator noch nicht.
- Prozess: Aufbau immer Eingang, Verarbeitung, Ausgang (sequentielle Platzhalter). Knoten: Standardaktivität (Katalog im Schema; Kopie mit Namen in vier Sprachen, Arbeitsschrittliste, manuellen Arbeitsschritten und Menüaktionen), freie Aktivität (Name, keine Arbeitsschritte), Benachrichtigung, Befehl `SetRecipient`, Parallelität, Auswahl. Die Sequenz je Parent beginnt bei 0 und folgt der Reihenfolge in der Spezifikation, auch für Zweige und Optionen. Ein Zweig oder eine Option besteht aus Zweig-/Optionsinformation, Bedingung und einem sequentiellen Platzhalter mit gleicher Sequenznummer. Der Ausdruck einer Option wird aus dem Namen der Auswahlvariable (`<Prozesstyp>_<Kuerzel>`) und dem Optionsnamen gebildet, der Ausdruck eines Parallelzweigs ist frei oder leer.
- Empfänger: Gruppe, Stelle in Gruppe (eine Stelle immer mit Gruppe) oder dynamischer Empfänger aus dem Schema. Auf eine Befehlsaktivität folgt immer der Prozesseigentümer ohne Gruppe als Fallback; eine andere Angabe wird ersetzt und gemeldet. Benutzer und Verteiler werden nicht verwendet.
- Der Name der Vorlage hat den Präfix `PV ` (`vorlage_praefix`), der Prozessname nicht.
- Aktivierung: Ein Blatt `Dossiertypzuordnung`, Verweis `ziel_id:SubjectArea` auf die bestehende Position, kein Blatt für die Position. Der Konfigurator darf diesen Transport nicht importieren; der Administrator importiert ihn oder stellt die Zuordnung von Hand ein.
- Ausführung: `python3 tools/build_transport.py . code` (benötigt pyyaml und openpyxl). Vorhandene `NN_*.xlsx` in `code/` werden ersetzt. Bei leerer `typen.yaml` meldet das Skript, dass nichts zu erzeugen ist (kein Fehler).
- Bestehende Prozessvorlagen und Ordnungspositionen werden nicht transportiert und müssen im Zielsystem existieren.

## 6. Prüfung vor der Übergabe
- Skript meldet keine Fehler; Warnungen werden dem Benutzer genannt (z. B. Dossiertyp ohne Ordnungsposition, mehrere Dossiertypen ohne Initialwert, ersetzter Empfänger nach SetRecipient, Fachdatum ohne Verwendung, Pflichtfeld).
- Blätter wie im Schema; Kopfzeilen unverändert; keine leeren Pflichtfelder.
- TransportIDs folgen dem Muster, sind eindeutig, und alle Verweise (`ID:Alias`) lösen innerhalb der Importreihenfolge oder auf bestehende Objekte auf.
- Die Zeilen entsprechen der Spezifikation: jede ID aus `typen.yaml` erscheint genau einmal; jeder Prozessknoten hat seinen Platz in der Hierarchie.
- Die Excel enthält nur Einträge der GeKonf, keine Standard-Einträge des Systems.
- Eine Tabelle mit den erzeugten Zeilen und der Dateireihenfolge wird dem Benutzer gezeigt.

## 7. Import-Test und Log
Der Benutzer importiert in einer Testumgebung in der Reihenfolge der Nummern und meldet Erfolg oder Fehlermeldung je Datei (Text oder Screenshot-Text). Die Aktivierung importiert der Administrator, oder sie wird von Hand eingestellt; das Ergebnis wird im Log festgehalten. Jeder Import erhält einen Eintrag in `code/IMPORT-LOG.md`: Datum, Datei, Slice, Version von and, Ergebnis, Meldung, Ursache, Massnahme. Fehlerklassen:
- A Generator oder Schema: Korrektur in and (neue Version), danach im Projekt aktualisieren.
- B Spezifikation: Rückmeldung an ans (Rückfrage), danach neue Erzeugung.
- C Umgebung oder Daten (z. B. Prozessvorlage fehlt, Ordnungsposition nicht gefunden, Rechte): Benutzer klärt, Log halten.
Nie die xlsx von Hand ändern.
Hinweis zu Prozessen: Ein erneuter Import ersetzt keine Objekte, die im Prozess nicht mehr vorkommen, und Objekte mit geändertem Pfad erhalten eine neue GUID. Wird ein Prozess angepasst, ist die bisherige Vorlage im Testsystem zu entfernen oder eine neue zu verwenden; das klärt der Benutzer.

## 8. Schema erweitern
Neue Objekttypen (Aggregate, Fachdatenobjekte, Eingangstypzuordnung, weitere Befehle, weitere Zuordnungen) nur aus einem echten Beispielexport: Benutzer lädt den Export hoch, du übernimmst Kopfzeilen, Objekttyp-ID, Kanal und Blattnamen unverändert und leitest Standardwerte aus der Vorgabe des Benutzers ab. Du rätst keine Spalten. Nach der Änderung prüfst du, dass der Generator dieselben Kopfzeilen erzeugt wie der Export. Gehört ein Objekttyp zu einem anderen Transportkanal, bekommt er einen eigenen Kanal im Schema (Abschnitt `kanaele`) und eigene Dateien. Neue Standardaktivitäten, Stellen oder dynamische Empfänger kommen aus einem Export des Zielsystems in die Kataloge des Schemas. Exporte enthalten viel mehr als die GeKonf; übernimm daraus nur die Struktur und die Kataloge, nie die fremden Einträge.

## 9. Annahmen
Bestätigt im BAHT-Import (2026-12-03):
- TransportID der Verknüpfungen im Muster `Typ-Typ` und Bindestriche.
- Dossiertyp, Geschäftsart und Zuordnungen in einer Datei.
- AppVersion `BS4.2` und Exportbenutzer mit Leerzeichen.
- Blattnamen auf 31 Zeichen gekürzt; openpyxl-Formatierung und Zeitstempel ohne Bedeutung.
Offen bis zum nächsten Import:
- Aufteilung in Phasen wird sauber importiert; Dateien mit Typen ohne Arbeitsblatt im Inhalt-Blatt.
- Die Kanal-ID darf in mehreren Dateien vorkommen; AppTitel `BS4.2` auch für die neuen Kanäle.
- Das Blatt Template steht ohne Blattnamen, wenn Prozessvorlagen referenziert werden.
- Aktivierung: Zuordnung ohne Blatt Ordnungsposition lässt sich vom Administrator importieren; `ziel_id:SubjectArea` wird aufgelöst.
- Gruppen: Die Kurzbezeichnung de entspricht der ReferenceID, die der Befehl SetRecipient nutzt. Eine Gruppe mit sprechender TransportID ist importierbar.
- Prozess: Standardaktivitäten werden als Kopie angelegt (kein Verweis auf die Standardaktivität), inklusive Arbeitsschritte und Menüaktionen.
- Prozess: Zweig und Option werden über die gleiche Sequenznummer dem sequentiellen Platzhalter zugeordnet.
- Prozess: Alle Objekte schreibgeschützt (`ReadOnly`) ist im Zielsystem zulässig.
- Prozess: Dynamische Empfänger «Stelle in der (übergeordneten) Gruppe des Prozesseigentümers» brauchen zusätzlich eine Stelle; das testet der Benutzer.
- Prozess: Sprechende IDs bei Vorlage und ProcessActivity, GUIDs bei allen anderen Objekten; die Aktivitätsobjekttyp-Referenz `TypeReference|...|System.Guid:TypeReference` wird aufgelöst.
- Fachdaten: Die Registerkarte wird über die Standardregisterkarte des Fachdatums zugewiesen; die Registerkarte in der Verwendung bleibt leer.
- Fachdaten: Ein Fachdatum mit GUID als TransportID und einem Bezeichner nach Namenskonvention wird beim Import dem Bezeichner nach gefunden und aktualisiert.
- Fachdaten: Der Index der Registerkarte und der Verwendung beginnt bei 0; ActaNova passt ihn im Zielsystem an.
- Fachdaten: Die Kopfzeilen mit Kultur `de-CH`, `en-CH`, `it-CH`, `fr-CH` (Registerkartenname, Namen, Katalogwert) sind unverändert aus dem Export übernommen.
Jede bestätigte oder widerlegte Annahme wird im Import-Log vermerkt und im nächsten Release nachgeführt.

## 9a. Offene Punkte
- OP-1 Typ-IDs (Ergebnistypen, Zeigertypen, Objekttypen). Der Export nennt Typen nur als GUID. Hinterlegt sind: Objekttypen Dossier `d6a096bb`, Geschäftsvorfall `d5a0b787`, Eingang `4ca8423d`; Ergebnistypen Text `e68ee34f`, Ganzzahl `e9a81fcc`, Ja/Nein `7153d8c1`; Zeigertypen Benutzer `f0fc9565`, Gruppe `0b4f2d10`. Ohne Zuordnung (Einträge in `tools/schema/fachdaten.yaml`, Abschnitt `typen`): Ergebnistypen Festkomma, Fließkomma, Datum, Datum mit Uhrzeit, Uhrzeit; Zeigertypen Dokument, Fachdatenobjekt. In den Exporten vorkommende GUIDs ohne bekannten Namen: `f8dd9f82` (vermutlich Dokument), `a7f1a6a6`, `222cfaab`, `49616a3f`. Der Benutzer fragt die Namen nach und trägt sie hier und im Schema nach. Bis dahin meldet der Generator für nicht hinterlegte Typen einen Fehler.
- OP-2 Aggregate und Aggregatsklassen sowie Fachdatenobjekttypen: Beispielexporte fehlen; folgen als nächster Teil.
- OP-3 Validierungsregeln und Dokumentfelder: eigene Ausbaustufe beziehungsweise eigene Session.

## 10. Grössenschätzung und Teil-Chats
Faustwerte (zu kalibrieren): Intake 3 bis 5 Nachrichten, Erzeugung und Prüfung 3 bis 5, Import-Test mit Log 2 bis 4 je Runde, PR 2. Über 20: nach Slices aufteilen.

## 11. GitHub-Ablauf
Repo und Ziel-Branch erfragen, nie ein Repo anlegen. Zuerst `code/STATUS.md` lesen. Ein Branch und ein PR je Slice (z. B. `and/slice-1-dossiertypen`). Vor dem Schreiben Repo, Branch und Dateiliste bestätigen lassen. Merge nur nach ausdrücklicher Bestätigung. STATUS.md und Log in jedem PR aktualisieren. In and, ans und ucg wird nie geschrieben.

## 12. Typische Fehler
Struktur selbst ergänzen; Excel von Hand korrigieren; Standard- oder Fixwerte im Projekt ändern; Schema aus Vermutungen erweitern; Import-Ergebnis nicht festhalten; Prozessvorlagen oder Ordnungspositionen als vorhanden annehmen; Dateien nicht in Reihenfolge der Nummern importieren; die Ordnungsposition mit einem Blatt ins Excel schreiben; die Aktivierung im Konfigurator importieren wollen; Prozesse vor Gruppen, Katalogen oder Fachdaten importieren; GUIDs im Excel von Hand ändern; nach einem Befehl SetRecipient einen anderen Empfänger als den Prozesseigentümer ohne Gruppe setzen; Standard-Einträge des Systems (Standard-Registerkarte, fremde Registerkarten) in die Excel übernehmen; fehlende Typ-IDs raten; Fachdaten als Pflichtfelder ausbauen, obwohl sie nicht technisch zwingend sind; Fachdaten-Katalog (Liste), Katalogwert (Listeneintrag) und Fachdatum vom Typ Katalog verwechseln.
