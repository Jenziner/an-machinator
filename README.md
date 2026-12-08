# an-machinator – ActaNova-GeKonf Development

Toolkit für die KI-gestützte Erzeugung der ActaNova-Transportdateien (Excel) aus der ActaNova-Spezifikation. Ein Perplexity-Space (oder ein anderes KI-Tool) liest dieses Repo, führt den Konfigurator im Chat und erzeugt mit dem Generator importierbare Transportdateien.

Teil der Kette: **scriba** (fachliche Use-Case-Doku) → **an-mensor** (ActaNova-Spezifikation) → **an-machinator** (Transportdateien einer deploybaren Geschäftskonfiguration).

## Inhalt

| Datei | Zweck |
|---|---|
| `system-prompt.md` | Text für das Instructions-Feld des Spaces |
| `playbook.md` | Verbindliches Regelwerk (Erzeugung, Prüfung, Import-Test) |
| `tools/build_transport.py` | Generator: Spezifikation → nummerierte Transport-xlsx |
| `tools/schema/transport-types.yaml` | Fixwerte, Kanäle, Spalten, Objekttyp-IDs und Standardwerte, aus echten Exporten abgeleitet |
| `templates/` | Vorlagen: Status, Import-Log, GitHub-Action |
| `CHANGELOG.md` | Änderungen je Version |

## Struktur des Projekt-Repos

```
.github/workflows/   Actions (an-mensor-check, build-transport)
docs/                UC-Doku (scriba)
spec/                ActaNova-Spezifikation (an-mensor), Eingabe für an-machinator
code/                Transportdateien NN_*.xlsx, STATUS.md, IMPORT-LOG.md (an-machinator)
tools/               Skripte (an-mensor_check.py, build_transport.py, schema/)
README.md
```

## Erzeugung

`python3 tools/build_transport.py . code` liest `spec/kontext.yaml` und `spec/typen.yaml` und schreibt nummerierte Dateien nach `code/`: zuerst alle Objekte (Phase 1), dann die Dateien, die nur noch referenzieren (Phase 2), zuletzt die Aktivierung (Phase 3, vom Administrator zu importieren). Die GitHub-Action macht das bei jedem Pull Request und committet die Dateien auf den PR-Branch.

## Space einrichten

1. Neuen Space anlegen und den GitHub-Connector aktivieren.
2. Inhalt von `system-prompt.md` (ab «ROLLE») ins Instructions-Feld kopieren.
3. Neuen Chat mit «Hallo» starten.

Fallback ohne Zugriff auf dieses Repo: `playbook.md`, `tools/` und `templates/` herunterladen und im Chat als Anhänge hochladen.

## Versionierung

Semantic Versioning (`vMAJOR.MINOR.PATCH`), Tag und GitHub Release je Version, Notizen aus `CHANGELOG.md`. `main` wird nur per Pull Request geändert. Der System-Prompt verweist auf einen Tag.

## Abgedeckte Objekttypen (v2.1.0)

Dossiertyp, Geschäftsart, Geschäftsartzuordnung für Dossiertyp, Prozessvorlagenzuordnung, Dossiertypzuordnung zur Ordnungsposition (Aktivierung). Weitere Typen folgen aus echten Beispielexporten: Fachdaten (v2.2.0), Prozess minimal (v2.3.0). Offen: Eingangstypzuordnung, Aufbewahrung.

## Offen

- Lizenz festlegen.
- Annahmen aus dem Playbook (Abschnitt 9) mit Importen bestätigen.
