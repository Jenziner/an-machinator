# Changelog

## v2.6.0

    Umbenennung zu Machinator (alt `and`).


## v2.5.0

Komponentenkonfiguration und Geschäftsobjektvorlagen (Durchstich 6).

- Neuer Kanal `ComponentConfigurationTransportChannel` mit den Blättern `Systemweite Konfiguration` und `Komponentenkonfigurationswert`. Es gibt pro Komponente und GeKonf eine systemweite Konfiguration mit Eigenschaften und Standardwerten (wie früher INI-Dateien). Die Verfügbarkeitszuordnungen (`IncludeAvailabilityAssignments` 0) und die mandantenfähige Konfiguration sind nicht enthalten.
- Neuer Kanal `BaseFileHandlingObjectTemplateTransportChannel` mit den Blättern `Dossiervorlage` und `Stammordnervorlage`. Die Dossiervorlage verweist auf Dossiertyp, optional auf einen Prozess (Vorbelegung des zu startenden Prozesses) und trägt zwei Initialisierungsskripte (vor und nach dem Erstellen der untergeordneten Objekte). Die Stammordnervorlage legt der Generator automatisch an; sie verweist auf die Vorlage und auf sich selbst.
- Neue Phasen: `komponenten` (direkt nach den Gruppen) und `vorlagen` (nach den Zuordnungen, vor der Aktivierung). Die Dateinamen bleiben `NN_Name`, fortlaufend pro Lauf.
- Platzhalter in den Skripten: `{{fd:FD-001}}` ergibt den Bezeichner des Fachdatums, `{{kw:FK-001/Wert}}` den Bezeichner des Katalogwerts, `{{id:VA-001}}` (auch FDOT- und AK-) die TransportID. Damit bleiben die Skripte richtig, wenn sich Departement, Amt oder GeKonf ändern. Unbekannte Platzhalter sind Fehler.
- Prüfungen: Komponentenkonfigurationen brauchen eine gültige Konfigurationstyp-ID (GUID) und eindeutige Eigenschaften. Eigenschaften mit Namen wie Password, Secret oder Token lösen eine Warnung aus, weil der Wert im Klartext in Repo und Excel steht. Vorlagen ohne Prozess und Skript erhalten eine Warnung. Andere Werte als `Numerator` bei der Geschäftszeichenbildung für Subdossiers sind nicht verifiziert und werden gewarnt.
- Neue Dateien: `tools/vorlagen.py` und `tools/schema/vorlagen.yaml`. `tools/fachdaten.py` lädt sie; `build_transport.py` bleibt unverändert. Alle neuen TransportIDs sind GUIDs, die der Generator aus dem Pfad ableitet.
- Nicht enthalten: Geschäftsvorfallvorlage (braucht einen Export), Ordnervorlagen, Verfügbarkeitszuordnung und mandantenfähige Komponentenkonfiguration.

## v2.4.0

Stammdaten: Fachdatenobjekttyp, Aggregatsklasse und Verknüpfungsart (Durchstich 5).

- Drei neue Blätter in der Katalog-Datei: `Fachdatenobjekttyp` (mit «Als Empfänger verwendbar»), `Fachdaten-Aggregatsklasse` und `Verknüpfungsart`. Die Kopfzeilen sind aus den Beispielexporten übernommen und geprüft. Es werden nur Typen transportiert, nie einzelne Fachdatenobjekte oder Inhalte.
- Neuer Fachdatentyp Aggregat (Blatt `Aggregat`): verweist auf die Aggregatsklasse, Liste von Werten ist standardmässig wahr. Fachdaten, die nur an Aggregatsklassen hängen, brauchen keine Registerkarte; der Generator setzt dann die System-Standardregisterkarte.
- Verwendung: Fachdaten lassen sich auch Fachdatenobjekttypen (FDOT-) und Aggregatsklassen (AK-) zuordnen, mit den Objekttypen `a7f1a6a6` (Fachdatenobjekt) und `49616a3f` (Aggregat). Bei Aggregaten bleibt die Registerkarte der Verwendung immer leer. Bei Fachdatenobjekten sind Registerkarten möglich.
- Verknüpfungsarten: Quelle und Ziel sind Dossier, Geschäftsvorfall oder Fachdatenobjekt (immer Dossier/Geschäftsvorfall gegen Fachdatenobjekt). Die Beziehungsart ist `FileHandlingObjectBaseDataObjectRelation`. Ein Paar mit «Gegenüber» bildet beide Richtungen mit unterschiedlichen Namen ab. In Gegenrichtung verwendbar ist standardmässig wahr.
- Objektzeiger auf Fachdatenobjekte: Zeigertyp `fachdatenobjekt` (`a7f1a6a6`), optional mit `fdo_typ`, `verknuepfung` und `entwicklungsbedarf`. Ohne Verknüpfung warnt der Generator, weil die Beziehung vom Stammdatenobjekt aus nicht sichtbar ist.
- Typ-IDs: Dokument (`f8dd9f82`, aus der Verwendung abgeleitet, nicht bestätigt) und Fachdatenobjekt als Zeigertypen; Fachdatenobjekt und Aggregat als Objekttypen für Berechnet und Aktivierungsbedingung. `222cfaab` ist ein Aktenführungsobjekt und wird nicht verwendet.
- Schema `tools/schema/fachdaten.yaml` v2 und Generator `tools/fachdaten.py` erweitert. Alle neuen Transport-IDs sind GUIDs, die der Generator aus dem Pfad ableitet.
- Nicht enthalten: Validierungsregeln (Prüfung, ob die Stammdatenverknüpfung existiert, folgt mit den Validierungsregeln), Dokumentfelder, Eingang, Ausgang und Dokument als Quelle der Verknüpfungsart, Fachdatenobjekt-zu-Fachdatenobjekt-Verknüpfungen.

## v2.3.0

Fachdaten (Durchstich 4): Registerkarte, Fachdaten-Katalog und Fachdatum.

- Neue Typen in der Spezifikation: `registerkarten` (RK-), `fachdatenkataloge` (FK-, mit Katalogwerten) und `fachdaten` (FD-, mit Zuordnung zu Dossiertyp oder Geschäftsart).
- Registerkarte: neues Blatt `Fachdaten-Registerkarte` in der Katalog-Datei. Internes Bezeichnung und sichtbarer Registerkartenname getrennt, Index ab 0 nach Reihenfolge der Liste. Die Standard-Registerkarte und fremde Registerkarten werden nicht transportiert.
- Fachdaten-Kataloge: neuer Kanal `SpecialdataCatalogTypeTransportChannel` mit den Blättern `Fachdaten-Katalog` und `Katalogwert`.
- Fachdaten-Eigenschaften: neuer Kanal `BaseSpecialdataPropertyTransportChannel` mit den Fachdatentypen Text, URL, Uhrzeit, Ja/Nein, Ganzzahl, Festkomma, Fließkomma, Datum/Datum mit Uhrzeit, Berechnet, Katalog und Objektzeiger, dazu Aktivierungsbedingung und Verwendung.
- Alle Bezeichner folgen der Namenskonvention `Departement_Amt_GeKonf_Typ` (Fachdatum, Fachdaten-Katalog, Katalogwert als `..._<Katalog>_<Wert>`). TransportIDs sind GUIDs, aus dem Pfad abgeleitet.
- Jedes Fachdatum trägt die Registerkarte als Standardregisterkarte; die Registerkarte in der Verwendung bleibt leer. Index der Verwendung je Zuordnungsobjekt ab 0.
- Ja/Nein ist standardmässig erforderlich (kein dritter Zustand) und hat den Initialwert Falsch. Andere Pflichtfelder erzeugen eine Warnung.
- Aktivierungsbedingung: Standard `Editable` (schreibgeschützt statt ausgeblendet); `Visible` erzeugt eine Warnung.
- Zusatzschema `tools/schema/fachdaten.yaml` und Modul `tools/fachdaten.py`; neue Dateireihenfolge: Gruppe, Kataloge (inkl. Registerkarte), Fachdaten-Kataloge, Fachdaten-Eigenschaften, Prozess, Zuordnungen, Aktivierung.
- Offener Punkt: Die GUIDs für einige Ergebnis- und Zeigertypen sind noch nicht hinterlegt (Playbook, Abschnitt 9a). Der Generator meldet dann einen Fehler statt zu raten.
- Nicht enthalten: Aggregate und Aggregatsklassen, Fachdatenobjekttypen, Validierungsregeln, Dokumentfelder (Dokumentfeld-Typ, Testwert, XML-Serialisierung bleiben leer).

## v2.2.0

Gruppen und Prozesse (Durchstich 3).

- Neuer Typ Gruppe (`gruppen`, `GR-`): Kanal `GroupTransportChannel`, Datei `NN_Gruppe`, immer die erste Datei. Variabel sind TransportID, Name und Kurzbezeichnung; die übrigen Felder stehen wie im Beispielexport (Adressfelder `*`).
- Neuer Typ Prozess (`prozesse`, `PR-`): Kanal `WorkflowTemplateTransportChannel`, Datei `NN_Prozess`. Vorlage und ProcessActivity haben sprechende IDs (`..._PV-<Typ>`, `..._PR-<Typ>`), alle anderen Objekte eine GUID, die aus dem Pfad im Prozess abgeleitet wird.
- Prozessaufbau: immer Eingang, Verarbeitung, Ausgang. Knoten: Standardaktivität, freie Aktivität, Benachrichtigung, Befehl `SetRecipient`, Parallelität mit Zweigen, Auswahl mit Optionen. Die Sequenz je Parent beginnt bei 0 und folgt der Reihenfolge in der Spezifikation. Zweige und Optionen sind sequentielle Platzhalter mit gleicher Sequenznummer wie ihre Zweig- oder Optionsinformation.
- Alle Aktivitäten: schreibgeschützt in der Instanz (`InstanceReadOnly` wahr, `ReadOnly`), E-Mail-Benachrichtigung `Standard`. Auf eine Befehlsaktivität folgt immer der Prozesseigentümer ohne Gruppe als Empfänger.
- Standardaktivitäten (13) sind im Schema als Katalog hinterlegt und werden als Kopie in den Prozess übernommen, samt manuellen Arbeitsschritten und Menüaktionen. Stellen (23), Arbeitsschrittlisten, dynamische Empfänger (9) und Aktivitätsobjekttypen (Dossier, Geschäftsvorfall, Eingang) liegen ebenfalls im Schema.
- Prozessvorlagenzuordnung kann auf eigene Prozesse (`PR-`) oder weiterhin auf bestehende Vorlagen (`PV-`) verweisen. Die Vorlage trägt den Namenspräfix `PV ` (Einstellung `vorlage_praefix`).
- Reihenfolge der Dateien: Gruppe, Kataloge, (später Fachdaten), Prozess, Zuordnungen, Aktivierung.
- Schema v4: Spaltengruppen und Pfadpräfixe, damit die Datei lesbar bleibt.
- Nicht enthalten: weitere Befehle als `SetRecipient`, Zweigende und Erledigungsmodus ausser den Startwerten, Benutzer und Verteiler als Empfänger, Eskalationen.

## v2.1.0

Ordnungsposition als Aktivierung der GeKonf (Durchstich 2).

- Neuer Transportkanal `SubjectAreaTransportChannel` (ID `a4181fde-d3a1-4ce0-b879-f169f87cf6aa`) mit eigenen Kanal-Eigenschaften aus dem Beispielexport. App-Version, App-Titel, Export-Benutzer und Kultur bleiben Fixwerte für alle Kanäle.
- Neues Objekt `SubjectAreaFileTypeLink` (Blatt `Dossiertypzuordnung`): Kopfzeilen aus dem Export. Verfügbarkeit fest `File`, übergeordneter Dossiertyp leer.
- Die Ordnungsposition selbst hat kein Blatt (sie wird nicht verändert). Sie steht nur im Inhalt-Blatt als referenzierter Typ; die Zuordnung verweist mit `ziel_id:SubjectArea` auf die bestehende Position.
- Phase 3 (aktivierung): Die Datei `NN_Aktivierung.xlsx` ist immer die letzte Nummer. Der Konfigurator darf sie nicht importieren; der Administrator importiert sie oder stellt die Zuordnung von Hand ein.
- Initialwert: bei einem Dossiertyp je Position automatisch wahr; bei mehreren muss die Spezifikation genau einen festlegen (sonst Warnung, bei mehr als einem Fehler).
- TransportID der Zuordnung: `Departement_Amt_GeKonf_<Kuerzel>-<Typ>` (z. B. `UVEK_BAHT_SZL_OP9-Zulassung`).
- Warnung, wenn ein Dossiertyp keiner Ordnungsposition zugeordnet ist.
- Schema v3: `kanaele` und `fix` getrennt; Aliase tragen ihren Kanal.
- Nicht enthalten: Eingangstypzuordnung (spätere Version) und Aufbewahrung.

## v2.0.0

Strukturwechsel und Bereinigung nach dem ersten erfolgreichen Import (BAHT).

- Fixwerte im Schema: Transportkanal `ae202203-3907-4f16-9a7e-d71da5ad8e91`, AppVersion und AppTitle `BS4.2`, Export-Benutzer `BRASSON`, Kultur `de-CH`. Das Datum wird bei der Erzeugung gesetzt. Der Intake fragt sie nicht mehr ab.
- Zwei Phasen: zuerst Dateien mit allen Objekten (ohne Verweise), dann Dateien, die nur noch referenzieren. Dateien und Kanalname im Muster `NN_Name`, NN fortlaufend pro Lauf (z. B. `01_BaseClassificationType`, `02_Zuordnungen`).
- Neue Struktur: Eingabe `spec/` (statt `docs/actanova/`), Ausgabe und Log in `code/` (statt `config/actanova/`).
- `build_transport.py <projekt-root> <ausgabeordner>`; leere `typen.yaml` ergibt kein Fehler.
- GitHub-Action baut die Dateien und committet sie nach `code/` auf den PR-Branch.
- Playbook: 0 bis n Geschäftsarten je Dossiertyp, bestätigte Annahmen aus dem BAHT-Import.

## v1.0.0

Erste Version (Durchstich 1: Dossiertypen und Geschäftsarten).

- System-Prompt mit Schritt 0 (Profil, Projekt-Repo, an-mensor-Stand) und Lesepflicht für dieses Repo mit gepinnter Version.
- Playbook: Standardwerte, Erzeugung, Prüfung, Import-Test mit Log, Fehlerklassen, Regeln zur Schema-Erweiterung.
- `tools/build_transport.py` und `tools/schema/transport-types.yaml`: Generator für Dossiertyp, Geschäftsart, Geschäftsartzuordnung und Prozessvorlagenzuordnung inklusive Inhalt-Blatt. Spaltenheader aus echten Exporten.
- Vorlagen: `STATUS.md`, `IMPORT-LOG.md`, GitHub-Action, die die xlsx als Artefakt baut.
