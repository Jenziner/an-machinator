# an-machinator – ActaNova-GeKonf Development

Machinator ist der Umsetzungs-Agent des ActaNova-Pfads der Methode [BRASSON](https://github.com/Jenziner/brasson). Toolkit für die KI-gestützte Erzeugung der ActaNova-Transportdateien (Excel) aus der ActaNova-Spezifikation. Ein Space bzw. Projekt (Perplexity, ChatGPT, Claude) liest dieses Repo, führt den Konfigurator im Chat und erzeugt mit dem Generator importierbare Transportdateien.

Teil der Kette: **Scriba** (`scriba`, technologieneutrale Use-Case-Doku) → Plattform-Entscheid → **Mensor** (`an-mensor`, ActaNova-Spezifikation) → **Machinator** (`an-machinator`, Transportdateien einer deploybaren Geschäftskonfiguration).

## Inhalt

| Datei | Zweck |
|---|---|
| `system-prompt.md` | Text für das Instructions-Feld des Spaces |
| `playbook.md` | Verbindliches Regelwerk (Erzeugung, Prüfung, Import-Test) |
| `tools/build_transport.py` | Generator: Spezifikation → nummerierte Transport-xlsx |
| `tools/fachdaten.py` | Erweiterung: Registerkarten, Fachdaten-Kataloge, Fachdaten, Stammdaten-Typen |
| `tools/vorlagen.py` | Erweiterung: Komponentenkonfigurationen und Geschäftsobjektvorlagen |
| `tools/schema/transport-types.yaml` | Fixwerte, Kanäle, Spalten, Objekttyp-IDs und Standardwerte, aus echten Exporten abgeleitet |
| `tools/schema/fachdaten.yaml`, `tools/schema/vorlagen.yaml` | Zusatzschemata zu den Erweiterungen |
| `templates/` | Vorlagen: Status, Import-Log, GitHub-Action |
| `CHANGELOG.md` | Änderungen je Version |

## Struktur des Projekt-Repos

```
.github/workflows/   Actions (an-mensor-check, build-transport)
docs/                UC-Doku (scriba)
spec/                ActaNova-Spezifikation (an-mensor), Eingabe für an-machinator
code/                Transportdateien NN_*.xlsx, STATUS.md, IMPORT-LOG.md (an-machinator)
tools/               Skripte (mensor_check.py aus an-mensor; build_transport.py, fachdaten.py, vorlagen.py, schema/ aus an-machinator)
README.md
```

## Erzeugung

`python3 tools/build_transport.py . code` liest `spec/kontext.yaml` und `spec/typen.yaml` und schreibt nummerierte Dateien nach `code/` in der Importreihenfolge: Gruppen, Komponentenkonfiguration, Kataloge (inkl. Registerkarten, Fachdatenobjekttypen, Aggregatsklassen, Verknüpfungsarten), Fachdaten-Kataloge, Fachdaten, Prozesse, Zuordnungen, Geschäftsobjektvorlagen und zuletzt die Aktivierung (laut Playbook vom Administrator zu importieren; im Testsystem von der Person mit den nötigen Rechten). Die GitHub-Action macht das bei jedem Pull Request und committet die Dateien auf den PR-Branch.

## Space einrichten

1. Neuen Space anlegen und den GitHub-Connector aktivieren.
2. Inhalt von `system-prompt.md` (ab «ROLLE») ins Instructions-Feld kopieren.
3. Neuen Chat mit «Hallo» starten.

Fallback ohne Zugriff auf dieses Repo: `playbook.md`, `tools/` und `templates/` herunterladen und im Chat als Anhänge hochladen.

## Versionierung

Semantic Versioning (`vMAJOR.MINOR.PATCH`), Tag und GitHub Release je Version, Notizen aus `CHANGELOG.md`. `main` wird nur per Pull Request geändert. Der System-Prompt verweist auf einen Tag.

## Abgedeckte Objekttypen (v2.6.0)

Dossiertyp, Geschäftsart, Zuordnungen (Geschäftsart, Prozessvorlage, Ordnungsposition als Aktivierung), Gruppe, Prozess, Registerkarte, Fachdaten-Katalog und Katalogwert, Fachdatum mit Verwendung, Fachdatenobjekttyp, Aggregatsklasse, Verknüpfungsart, Komponentenkonfiguration, Geschäftsobjektvorlage.

## Noch nicht abgedeckt

Eingänge, Ausgänge, Dokumente und weitere Stammdaten; Befehlsaktivitäten (nur `SetRecipient`, nicht tragfähig) und Schlaufen; Aktivierungsbedingungen, Validierungsregeln, Dokumentfelder; Eingangstypzuordnung, Aufbewahrung, Geschäftsvorfall- und Ordnervorlagen; SEDEX, Organisationsverteiler, Expertensuchen. Neue Typen entstehen nur aus echten Beispielexporten.

## Offen

- Lizenz festlegen.
- Annahmen aus dem Playbook (Abschnitt 9) mit Importen bestätigen.
