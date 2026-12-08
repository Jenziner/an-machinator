# Import-Log

Jeder Import in ein ActaNova-System wird festgehalten, je Datei in der Reihenfolge der Nummern. Fehlerklassen: A Generator/Schema, B Spezifikation, C Umgebung/Daten. Die Aktivierung (letzte Datei) importiert der Administrator oder stellt sie von Hand ein; auch das wird hier vermerkt.

| Datum | Datei | Slice | an-machinator-Version | Zielsystem | Ergebnis | Meldung | Klasse | Ursache | Massnahme |
|---|---|---|---|---|---|---|---|---|---|
| [JJJJ-MM-TT] | [01_Name.xlsx] | 1 | [vX.Y.Z] | [Test] | Erfolg / Fehler | [Text] | A / B / C | [Ursache] | [Massnahme] |

## Annahmen

| Annahme | Status (offen / bestätigt / widerlegt) | Beleg |
|---|---|---|
| Verknüpfungs-TransportID im Muster Typ-Typ und Bindestriche | bestätigt (BAHT 2026-12-03) | |
| Mehrere Objekttypen in einer Datei | bestätigt (BAHT 2026-12-03) | |
| Phasen: Objekte, dann Zuordnungen mit Typen ohne Arbeitsblatt im Inhalt-Blatt | offen | |
| Kanal-ID in mehreren Dateien | offen | |
| AppTitle BS4.2 | offen | |
| Blatt Template ohne Blattnamen bei Prozessvorlagen | offen | |
| Aktivierung ohne Blatt Ordnungsposition (nur Verweis) lässt sich importieren und verändert die Position nicht | offen | |
| Verweis ziel_id:SubjectArea wird aufgelöst | offen | |
