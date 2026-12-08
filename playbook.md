# Playbook an-machinator: ActaNova-GeKonf Development

Gespräch und Dokumente: Deutsch (Standard, per Profil änderbar). IDs, Dateinamen und Feldnamen bleiben unverändert.

## 1. Einordnung
- Kette: scriba (fachlich) → an-mensor (ActaNova-Spezifikation) → an-machinator (Transportdateien).
- an-machinator erzeugt aus der entschiedenen Spezifikation importierbare Excel-Transportdateien. an-machinator entscheidet nie über Struktur. Lücken gehen als Rückmeldung an an-mensor.
- Das Ergebnis ist eine deploybare Geschäftskonfiguration, die Schritt für Schritt (Durchstich je Slice) wächst.
- In die Excel kommt nur, was zur GeKonf gehört. Standard-Einträge des Systems (Standard-Registerkarte, Standardaktivitäten, bestehende Kataloge, fremde Registerkarten, fremde Fachdatenobjekttypen und Aggregatsklassen) werden nie übernommen, nur referenziert. Instanzen (einzelne Dossiers, Fachdatenobjekte) werden nie transportiert.

## 2. Projekt-Repo (an-machinator-Anteile)
```
.github/workflows/build-transport.yml
code/NN_<Name>.xlsx      von Action und Generator erzeugt
code/STATUS.md
code/IMPORT-LOG.md
tools/build_transport.py
tools/fachdaten.py
tools/vorlagen.py
tools/schema/transport-types.yaml
tools/schema/fachdaten.yaml
tools/schema/vorlagen.yaml
```
Eingaben (aus an-mensor/scriba): `spec/kontext.yaml`, `spec/typen.yaml`, `spec/entscheidungen/`, `spec/rueckfragen.md`, UC-Doku unter `docs/`. Die xlsx-Dateien entstehen durch `python3 tools/build_transport.py . code`. Die GitHub-Action führt das bei jedem PR aus und committet die Dateien nach `code/`. Ein Chat kann keine Binardateien ins Repo schreiben; er liefert die Dateien zusätzlich als Download.

## 3. Intake (Schritt 0)
Profil (Rolle, Niveau, Sprache, Anrede), Projekt-Repo und Ausschnitt (Slice). Danach prüfen:
- `spec/kontext.yaml` vollständig (Departement, Amt, GeKonf).
- Alle Typen des Slices sind in an-mensor bereit (Status in `spec/STATUS.md`) und ihre ENT sind Entschieden.
- Keine offene Rückfrage, die den Slice betrifft.
Sonst zurück an an-mensor. Transportkanal, App-Version, Export-Benutzer und Kultur werden nicht erfragt (Abschnitt 4).

## 4. Standardwerte und Fixwerte
Fixwerte (im Schema, für alle Projekte gleich):
- App-Version und App-Titel: `BS4.2`. Export-Benutzer: `BRASSON`. Kultur: `de-CH`. Das Exportdatum setzt der Generator zum Zeitpunkt der Erzeugung. Diese Werte gelten für alle Transportkanäle.
- Kanal Kataloge (Dossiertyp, Geschäftsart, Registerkarte, Fachdatenobjekttyp, Aggregatsklasse, Verknüpfungsart, Zuordnungen): ID `ae202203-3907-4f16-9a7e-d71da5ad8e91`, Bezeichner `BaseClassificationTypeTransportChannel`. Alles, was diesem Kanaltyp entspricht, kann technisch in derselben Excel stehen.
- Kanal Ordnungsposition (Aktivierung): ID `a4181fde-d3a1-4ce0-b879-f169f87cf6aa`, Bezeichner `SubjectAreaTransportChannel`.
- Kanal Gruppen: ID `3ba4301b-8084-48c6-9f4a-3f8d1c4ea8b5`, Bezeichner `GroupTransportChannel`.
- Kanal Prozesse: ID `f440f947-b372-4abb-941d-b28fee38d71d`, Bezeichner `WorkflowTemplateTransportChannel`.
- Kanal Fachdaten-Kataloge: ID `2e3df740-181b-4b63-b9b7-458cd7fc8c13`, Bezeichner `SpecialdataCatalogTypeTransportChannel`.
- Kanal Fachdaten-Eigenschaften: ID `e5e126d0-a9f8-4e07-85d0-ad9c3c0ec1fd`, Bezeichner `BaseSpecialdataPropertyTransportChannel`.
- Kanal Komponentenkonfiguration: ID `ae215324-6f0f-4ec4-ae60-be327c37daa4`, Bezeichner `ComponentConfigurationTransportChannel` (Verfügbarkeitszuordnungen nicht inkludiert).
- Kanal Geschäftsobjektvorlagen: ID `d5ece80e-1384-4563-b03b-f18d7c47558b`, Bezeichner `BaseFileHandlingObjectTemplateTransportChannel`.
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
Standardwerte bei Fachdaten: Registerkarte aktiv wahr, nicht versteckt, Schutz None, nicht initial; Fachdatum aktiv wahr, erforderlich falsch (Ausnahme Ja/Nein: wahr, mit Initialwert Falsch), Aktualisierung auslösen falsch, Liste von Werten falsch (Ausnahme Aggregat: wahr), Dokumentfeld-Typ, Testwert und XML-Serialisierung leer; Text 255 Zeichen, eine Zeile; Ganzzahl, Festkomma und Fließkomma erlauben negative Werte, ohne Tausendertrenner, Festkomma mit 2 Nachkommastellen; Objektzeiger Suchmodus `Resolved`; Verwendung: alle Schalter `Inherited`, Position `Unchanged`, Registerkarte leer; Aktivierungsbedingung Anzeigemodus `Editable`; Katalogwert Priorisierungsstufe Standard, Initialwert falsch.
Standardwerte bei Stammdaten: Fachdatenobjekttyp, Aggregatsklasse und Verknüpfungsart aktiv wahr, nicht versteckt, Schutz None, Priorisierungsstufe Standard, nicht initial; Fachdatenobjekttyp «Als Empfänger verwendbar» falsch; Verknüpfungsart «In Gegenrichtung verwendbar» wahr, Beziehungsart `FileHandlingObjectBaseDataObjectRelation`, Gegenüber leer.
Standardwerte bei Komponentenkonfiguration und Vorlagen: Die Konfiguration ist systemweit; alle Werte sind Text. Die Dossiervorlage hat die Geschaeftszeichenbildung Subdossier `Numerator` und «Zu startenden Prozess vorbelegen» wahr, wenn ein Prozess angegeben ist, sonst falsch. Die Stammordnervorlage legt der Generator an.
Abweichungen von diesen Werten sind Änderungen am Schema und laufen per PR in an-machinator, nicht im Projekt.

## 5. Erzeugung
- Phasen in der Reihenfolge des Imports: Gruppen (`01_Gruppe`, hat keine Abhängigkeit), Komponentenkonfiguration (hat keine Abhängigkeit), Kataloge (Dossiertyp, Geschäftsart, Registerkarte, Fachdatenobjekttyp, Aggregatsklasse, Verknüpfungsart), Fachdaten-Kataloge, Fachdaten-Eigenschaften (inkl. Verwendung), Prozess (`NN_Prozess`), Zuordnungen (Geschäftsart, Prozessvorlage), Geschäftsobjektvorlagen, Aktivierung (`NN_Aktivierung`, immer zuletzt). Fachdaten folgen auf die Kataloge, weil die Verwendung auf Dossiertypen, Registerkarten, Fachdatenobjekttypen und Aggregatsklassen verweist; Prozesse folgen auf die Fachdaten, weil Ausdrücke darauf zugreifen können; die Vorlage muss vor ihrer Zuordnung existieren; die Geschäftsobjektvorlagen brauchen Dossiertyp und Prozessvorlage und kommen deshalb danach. Dateien ohne Inhalt entfallen, die Nummern bleiben fortlaufend.
- Phase-2-, Fachdaten-, Prozess-, Vorlagen- und Aktivierungsdateien nennen referenzierte Typen im Inhalt-Blatt ohne Arbeitsblatt.
- Namen: TransportID = `Departement_Amt_GeKonf_Typ`. Verknüpfungen: `Typ-Typ` (Dossiertyp-Geschäftsart), `Typ-PR-XXX` (Prozessvorlage), `Kuerzel-Typ` (Ordnungsposition-Dossiertyp). Gruppen: `..._GR-<Typ>`. Prozess: Vorlage `..._PV-<Typ>` und ProcessActivity `..._PR-<Typ>` sprechend, alle anderen Prozessobjekte als GUID, die der Generator deterministisch aus dem Pfad im Prozess bildet.
- Fachdaten: Registerkarte, Fachdaten-Katalog, Katalogwert, Fachdatum und Verwendung haben eine GUID als TransportID (deterministisch aus dem Typ). Der Bezeichner von Fachdatum, Fachdaten-Katalog und Katalogwert folgt `Departement_Amt_GeKonf_Typ` (Katalogwert: `..._<Katalog>_<Wert>`). Fachdaten werden immer über den Bezeichner referenziert, auch in Ausdrücken (`hostObject.#Bezeichner`).
- Stammdaten: Fachdatenobjekttyp, Aggregatsklasse und Verknüpfungsart haben ebenfalls eine GUID als TransportID (deterministisch aus dem Typ). Sie haben kein Bezeichner-Feld; der sichtbare Name kommt aus der Spezifikation. Der Katalog ist für alle GeKonf gemeinsam, daher wird ein GeKonf-Kuerzel im Namen empfohlen (zum Beispiel «BRASSON-Schiff»).
- Verknüpfungsart: Quelle und Ziel sind Dossier (`File`), Geschäftsvorfall (`FileCase`) oder Fachdatenobjekt (`SpecialdataHostingBaseDataObject`); erlaubt ist nur Dossier oder Geschäftsvorfall gegen Fachdatenobjekt. Eine Einschränkung auf einen Dossiertyp oder Fachdatenobjekttyp gibt es im Transport nicht; die genaue Verwendung steuert der Objektzeiger. Rollen sind generisch (zum Beispiel «Inspektionsobjekt»), nicht je Fachdatenobjekttyp. Unterschiedliche Namen je Richtung bilden ein Paar: Beide Einträge verweisen mit «Gegenüber» aufeinander, Quelle und Ziel sind vertauscht, die Beziehungsart ist gleich.
- Objektzeiger auf Fachdatenobjekte: Zeigertyp `fachdatenobjekt`. Die Verknüpfung mit dem Stammdatenobjekt wird nicht automatisch angelegt und kann nicht konfigurativ gekoppelt werden; dafür ist ein dynamisches Modul nötig (`entwicklungsbedarf`). Eine Validierungsregel, die prüft, ob die Verknüpfung existiert, ist möglich, sobald Validierungsregeln erzeugt werden.
- Aggregat: Fachdatum vom Typ Aggregat verweist auf die Aggregatsklasse und ist standardmässig eine Liste. Die Fachdaten der Aggregatsklasse werden über die Verwendung an die Klasse zugeordnet (AK- statt DT-/GA-) und steuern, wie die Liste aussieht. Registerkarten bei Aggregaten sind nicht möglich; hat ein Fachdatum nur Verwendungen an Aggregatsklassen, wird die System-Standardregisterkarte referenziert. Pflicht ist nur sinnvoll, wenn ein Prozess die Liste auswertet (mindestens ein Eintrag).
- Komponentenkonfiguration: Typ `komponentenkonfigurationen` (KK-). Je Eintrag ein Objekt `Systemweite Konfiguration` (Name aus `bezeichnung.de`, `konfigurationstyp_id` als GUID, die die Komponente liefert) und je Wert ein Blatteintrag `Komponentenkonfigurationswert` (Eigenschaft und Wert, beides Text; Wahr und Falsch als `True` und `False`). TransportIDs sind GUIDs, aus dem Typ und der Eigenschaft abgeleitet. Die Eigenschaftsnamen und Standardwerte bestimmt die Komponente; an-machinator erfindet keine. Ein Wert mit einer Eigenschaft wie Password, Secret oder Token steht im Klartext in Spezifikation, Repo und Excel: Der Generator warnt, und Geheimnisse gehören in den Vault.
- Geschäftsobjektvorlage: Typ `geschaeftsobjektvorlagen` (GV-). Je Eintrag eine Dossiervorlage (Name aus `bezeichnung.de`, Dossiertyp, optional Prozess, zwei Initialisierungsskripte) und eine Stammordnervorlage, die der Generator selbst anlegt (sie verweist auf die Vorlage und auf sich selbst). «Zu startenden Prozess vorbelegen» ist wahr, wenn ein Prozess angegeben ist; ein neuer Prozess (`PR-`) wird über die Vorlage `..._PV-<Typ>` referenziert, ein bestehender (`PV-`) über seine `ziel_id`. TransportIDs sind GUIDs, aus dem Typ abgeleitet.
- Skripte in Vorlagen: Das Skript vor dem Erstellen ist der Normalfall, das Skript nach dem Erstellen der untergeordneten Objekte nur selten nötig. an-machinator übernimmt den Text unverändert, ersetzt aber Platzhalter: `{{fd:FD-001}}` durch den Bezeichner des Fachdatums, `{{kw:FK-001/Wert}}` durch den Bezeichner des Katalogwerts und `{{id:VA-001}}` (auch `FDOT-` und `AK-`) durch die TransportID. Damit stehen keine festen Bezeichner im Skript. Das Skript selbst prüft an-machinator nicht auf Syntax; das geschieht beim Import und im Test.
- Registerkarte: Index nach Reihenfolge in der Spezifikation ab 0, intern Bezeichnung, sichtbar Registerkartenname (de-CH, en-CH, it-CH, fr-CH). Jede GeKonf hat mindestens eine eigene Registerkarte, benannt nach der Hauptaufgabe. Jedes Fachdatum trägt sie als Standardregisterkarte; damit ist die Registerkarte in der Verwendung überflüssig und bleibt leer. Für Fachdatenobjekttypen sind Registerkarten zur Strukturierung möglich.
- Verwendung: ein Eintrag je Fachdatum und Zuordnungsobjekt (Dossiertyp, Geschäftsart, Fachdatenobjekttyp oder Aggregatsklasse), Index ab 0 je Zuordnungsobjekt nach Reihenfolge der Fachdaten in der Spezifikation. Der Objekttyp der Verwendung ist Dossier `d6a096bb`, Geschäftsvorfall `d5a0b787`, Fachdatenobjekt `a7f1a6a6` oder Aggregat `49616a3f`. Einzelne Schalter (erforderlich, schreibgeschützt, Suchergebnis, Export) nur auf ausdrückliche Angabe. Ein schreibgeschütztes Textfeld mit Initialwert dient als Überschrift oder Hilfetext.
- Pflichtfelder: Zurückhaltend, weil alle Pflichtfelder gefüllt sein müssen, bevor gespeichert werden kann. Nur setzen, wenn technisch zwingend (Berechnung, Prozessentscheid). Ausnahme Ja/Nein: erforderlich verhindert den dritten Zustand Unbestimmt.
- Aktivierungsbedingung: Standard `Editable` (schreibgeschützt statt ausgeblendet); `Visible` blendet aus, der gespeicherte Wert bleibt aber ausgewertet. Der Ausdruck muss wahr oder falsch ergeben.
- Validierungsregeln und Dokumentfelder erzeugt der Generator noch nicht.
- Prozess: Aufbau immer Eingang, Verarbeitung, Ausgang (sequentielle Platzhalter). Knoten: Standardaktivität (Katalog im Schema; Kopie mit Namen in vier Sprachen, Arbeitsschrittliste, manuellen Arbeitsschritten und Menüaktionen), freie Aktivität (Name, keine Arbeitsschritte), Benachrichtigung, Befehl `SetRecipient`, Parallelität, Auswahl. Die Sequenz je Parent beginnt bei 0 und folgt der Reihenfolge in der Spezifikation, auch für Zweige und Optionen. Ein Zweig oder eine Option besteht aus Zweig-/Optionsinformation, Bedingung und einem sequentiellen Platzhalter mit gleicher Sequenznummer. Der Ausdruck einer Option wird aus dem Namen der Auswahlvariable (`<Prozesstyp>_<Kuerzel>`) und dem Optionsnamen gebildet, der Ausdruck eines Parallelzweigs ist frei oder leer.
- Empfänger: Gruppe, Stelle in Gruppe (eine Stelle immer mit Gruppe) oder dynamischer Empfänger aus dem Schema. Auf eine Befehlsaktivität folgt immer der Prozesseigentümer ohne Gruppe als Fallback; eine andere Angabe wird ersetzt und gemeldet. Benutzer und Verteiler werden nicht verwendet.
- Der Name der Vorlage hat den Präfix `PV ` (`vorlage_praefix`), der Prozessname nicht.
- Aktivierung: Ein Blatt `Dossiertypzuordnung`, Verweis `ziel_id:SubjectArea` auf die bestehende Position, kein Blatt für die Position. Der Konfigurator darf diesen Transport nicht importieren; der Administrator importiert ihn oder stellt die Zuordnung von Hand ein.
- Ausführung: `python3 tools/build_transport.py . code` (benötigt pyyaml und openpyxl). Vorhandene `NN_*.xlsx` in `code/` werden ersetzt. Bei leerer `typen.yaml` meldet das Skript, dass nichts zu erzeugen ist (kein Fehler).
- Bestehende Prozessvorlagen und Ordnungspositionen werden nicht transportiert und müssen im Zielsystem existieren.

## 6. Prüfung vor der Übergabe
- Skript meldet keine Fehler; Warnungen werden dem Benutzer genannt (z. B. Dossiertyp ohne Ordnungsposition, mehrere Dossiertypen ohne Initialwert, ersetzter Empfänger nach SetRecipient, Fachdatum ohne Verwendung, Pflichtfeld, Objektzeiger ohne Verknüpfung, Entwicklungsbedarf, Klartextwert bei Passwort-Eigenschaft, Vorlage ohne Prozess und Skript).
- Blätter wie im Schema; Kopfzeilen unverändert; keine leeren Pflichtfelder.
- TransportIDs folgen dem Muster, sind eindeutig, und alle Verweise (`ID:Alias`) lösen innerhalb der Importreihenfolge oder auf bestehende Objekte auf.
- Die Zeilen entsprechen der Spezifikation: jede ID aus `typen.yaml` erscheint genau einmal; jeder Prozessknoten hat seinen Platz in der Hierarchie.
- Die Excel enthält nur Einträge der GeKonf, keine Standard-Einträge des Systems.
- Eine Tabelle mit den erzeugten Zeilen und der Dateireihenfolge wird dem Benutzer gezeigt.

## 7. Import-Test und Log
Der Benutzer importiert in einer Testumgebung in der Reihenfolge der Nummern und meldet Erfolg oder Fehlermeldung je Datei (Text oder Screenshot-Text). Die Aktivierung importiert der Administrator, oder sie wird von Hand eingestellt; das Ergebnis wird im Log festgehalten. Jeder Import erhält einen Eintrag in `code/IMPORT-LOG.md`: Datum, Datei, Slice, Version von an-machinator, Ergebnis, Meldung, Ursache, Massnahme. Fehlerklassen:
- A Generator oder Schema: Korrektur in an-machinator (neue Version), danach im Projekt aktualisieren.
- B Spezifikation: Rückmeldung an an-mensor (Rückfrage), danach neue Erzeugung.
- C Umgebung oder Daten (z. B. Prozessvorlage fehlt, Ordnungsposition nicht gefunden, Rechte): Benutzer klärt, Log halten.
Nie die xlsx von Hand ändern.
Hinweis zu Prozessen: Ein erneuter Import ersetzt keine Objekte, die im Prozess nicht mehr vorkommen, und Objekte mit geändertem Pfad erhalten eine neue GUID. Wird ein Prozess angepasst, ist die bisherige Vorlage im Testsystem zu entfernen oder eine neue zu verwenden; das klärt der Benutzer.

## 8. Schema erweitern
Neue Objekttypen (weitere Befehle, Eingangstypzuordnung, Verknüpfungsarten mit Eingang, Ausgang oder Dokument, Validierungsregeln, Dokumentfelder, Geschäftsvorfallvorlage, Ordnervorlagen) nur aus einem echten Beispielexport: Benutzer lädt den Export hoch, du übernimmst Kopfzeilen, Objekttyp-ID, Kanal und Blattnamen unverändert und leitest Standardwerte aus der Vorgabe des Benutzers ab. Du rätst keine Spalten. Nach der Änderung prüfst du, dass der Generator dieselben Kopfzeilen erzeugt wie der Export. Gehört ein Objekttyp zu einem anderen Transportkanal, bekommt er einen eigenen Kanal im Schema (Abschnitt `kanaele`) und eigene Dateien. Neue Standardaktivitäten, Stellen oder dynamische Empfänger kommen aus einem Export des Zielsystems in die Kataloge des Schemas. Exporte enthalten viel mehr als die GeKonf; übernimm daraus nur die Struktur und die Kataloge, nie die fremden Einträge.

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
- Stammdaten: Fachdatenobjekttyp, Aggregatsklasse und Verknüpfungsart mit GUID als TransportID werden importiert; Verweise lauten `GUID:SpecialdataObjectType`, `GUID:SpecialdataAggregateType` und `GUID:RelationClassificationType` (ohne Pluszeichen, wie in den eigenen Beispielexporten).
- Stammdaten: Das Aggregat-Fachdatum mit Standardregisterkarte `!SpecialdataTabClassificationType!SpecialdataDefaultTab` und die Verwendung ohne Registerkarte bei Aggregatsklassen werden importiert.
- Stammdaten: Die Verknüpfungsart-Paare mit gegenseitigem «Gegenüber» im selben Import werden aufgelöst; die Rückrichtung (Fachdatenobjekt zu Dossier) hat dieselbe Beziehungsart wie die Hinrichtung.
- Komponentenkonfiguration: Eine systemweite Konfiguration mit GUID als TransportID und Konfigurationstyp-ID der Komponente wird importiert; ein erneuter Import überschreibt die Werte, die in der Spezifikation stehen.
- Vorlagen: Eine Dossiervorlage mit GUID als TransportID, einer Stammordnervorlage, die auf sich selbst und die Vorlage verweist, und dem Prozessverweis `<Vorlage>:Template` wird importiert.
- Vorlagen: Die `ReferenceID` einer Verknüpfungsart, eines Fachdatenobjekttyps oder einer Aggregatsklasse entspricht der TransportID, die der Platzhalter `{{id:...}}` in die Skripte schreibt. Dein Beispielskript sucht Verknüpfungsarten über die `ReferenceID`.
Jede bestätigte oder widerlegte Annahme wird im Import-Log vermerkt und im nächsten Release nachgeführt.

## 9a. Offene Punkte
- OP-1 Typ-IDs. Der Export nennt Typen nur als GUID. Hinterlegt sind: Objekttypen Dossier `d6a096bb`, Geschäftsvorfall `d5a0b787`, Eingang `4ca8423d`, Fachdatenobjekt `a7f1a6a6`, Aggregat `49616a3f`; Ergebnistypen Text `e68ee34f`, Ganzzahl `e9a81fcc`, Ja/Nein `7153d8c1`; Zeigertypen Benutzer `f0fc9565`, Gruppe `0b4f2d10`, Fachdatenobjekt `a7f1a6a6`, Dokument `f8dd9f82` (aus der Verwendung abgeleitet, noch nicht bestätigt). Ohne Zuordnung (Einträge in `tools/schema/fachdaten.yaml`, Abschnitt `typen`): Ergebnistypen Festkomma, Fließkomma, Datum, Datum mit Uhrzeit, Uhrzeit. `222cfaab` ist ein Aktenführungsobjekt und wird nicht verwendet. Der Benutzer fragt die fehlenden Namen nach und trägt sie hier und im Schema nach. Bis dahin meldet der Generator für nicht hinterlegte Typen einen Fehler.
- OP-2 Weitere Quellen der Verknüpfungsart: Eingang (`Incoming`), Ausgang (`Settlement`) und Dokument (`ActaNovaDocument`); Beispielexporte folgen.
- OP-3 Validierungsregeln und Dokumentfelder: eigene Ausbaustufe beziehungsweise eigene Session. Dazu gehört die Validierungsregel, die prüft, ob zu einem Objektzeiger die Stammdatenverknüpfung existiert.
- OP-4 Kopplung von Objektzeiger und Stammdatenverknüpfung: dynamisches Modul, vom Benutzer zu entwickeln, nicht konfigurierbar.
- OP-5 Geschäftsvorfallvorlage, Ordnervorlagen und andere Werte der Geschäftszeichenbildung Subdossier: Beispielexporte folgen. Bis dahin ist nur `Numerator` verifiziert.
- OP-6 Mandantenfähige Komponentenkonfiguration und Verfügbarkeitszuordnung: Beispielexport folgt, falls eine GeKonf sie braucht.

## 10. Grössenschätzung und Teil-Chats
Faustwerte (zu kalibrieren): Intake 3 bis 5 Nachrichten, Erzeugung und Prüfung 3 bis 5, Import-Test mit Log 2 bis 4 je Runde, PR 2. Über 20: nach Slices aufteilen.

## 11. GitHub-Ablauf
Repo und Ziel-Branch erfragen, nie ein Repo anlegen. Zuerst `code/STATUS.md` lesen. Ein Branch und ein PR je Slice (z. B. `an-machinator/slice-1-dossiertypen`). Vor dem Schreiben Repo, Branch und Dateiliste bestätigen lassen. Merge nur nach ausdrücklicher Bestätigung. STATUS.md und Log in jedem PR aktualisieren. In an-machinator, an-mensor und scriba wird nie geschrieben.

## 12. Typische Fehler
Struktur selbst ergänzen; Excel von Hand korrigieren; Standard- oder Fixwerte im Projekt ändern; Schema aus Vermutungen erweitern; Import-Ergebnis nicht festhalten; Prozessvorlagen oder Ordnungspositionen als vorhanden annehmen; Dateien nicht in Reihenfolge der Nummern importieren; die Ordnungsposition mit einem Blatt ins Excel schreiben; die Aktivierung im Konfigurator importieren wollen; Prozesse vor Gruppen, Katalogen oder Fachdaten importieren; GUIDs im Excel von Hand ändern; nach einem Befehl SetRecipient einen anderen Empfänger als den Prozesseigentümer ohne Gruppe setzen; Standard-Einträge des Systems (Standard-Registerkarte, fremde Registerkarten, fremde Fachdatenobjekttypen) in die Excel übernehmen; fehlende Typ-IDs raten; Fachdaten als Pflichtfelder ausbauen, obwohl sie nicht technisch zwingend sind; Fachdaten-Katalog (Liste), Katalogwert (Listeneintrag) und Fachdatum vom Typ Katalog verwechseln; Registerkarten an Aggregate hängen; Verknüpfungsarten je Fachdatenobjekttyp statt je Rolle anlegen; Objektzeiger auf Fachdatenobjekte ohne Hinweis auf die fehlende Stammdatenverknüpfung ausliefern; Instanzen (einzelne Fachdatenobjekte, Dossiers) transportieren; Geheimnisse in Komponentenkonfigurationen schreiben; feste Bezeichner statt Platzhalter in Vorlagenskripten verwenden; die Geschäftsobjektvorlagen vor den Zuordnungen importieren.
