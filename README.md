# and – ActaNova-GeKonf Development

Toolkit für die KI-gestützte Erzeugung der ActaNova-Transportdateien (Excel) aus der ActaNova-Spezifikation. Ein Perplexity-Space (oder ein anderes KI-Tool) liest dieses Repo, führt den Konfigurator im Chat und erzeugt mit dem Generator importierbare Transportdateien.

Teil der Kette: **ucg** (fachliche Use-Case-Doku) → **ans** (ActaNova-Spezifikation) → **and** (Transportdateien einer deploybaren Geschäftskonfiguration).

## Inhalt

| Datei | Zweck |
|---|---|
| `system-prompt.md` | Text für das Instructions-Feld des Spaces |
| `playbook.md` | Verbindliches Regelwerk (Erzeugung, Prüfung, Import-Test) |
| `tools/build_transport.py` | Generator: Spezifikation → Transport-xlsx |
| `tools/schema/transport-types.yaml` | Spalten, Objekttyp-IDs und Standardwerte, aus echten Exporten abgeleitet |
| `templates/` | Vorlagen: Status, Import-Log, GitHub-Action |
| `CHANGELOG.md` | Änderungen je Version |

## Eingaben aus dem Projekt-Repo

`docs/actanova/kontext.yaml` und `docs/actanova/spec/typen.yaml` (aus ans), dazu die UC-Doku (ucg). Der Generator kopiert sich mit seinem Schema ins Projekt (`tools/`).

## Space einrichten

1. Neuen Space anlegen und den GitHub-Connector aktivieren.
2. Inhalt von `system-prompt.md` (ab «ROLLE») ins Instructions-Feld kopieren.
3. Neuen Chat mit «Hallo» starten.

Fallback ohne Zugriff auf dieses Repo: `playbook.md`, `tools/` und `templates/` herunterladen und im Chat als Anhänge hochladen.

## Versionierung

Semantic Versioning (`vMAJOR.MINOR.PATCH`), Tag und GitHub Release je Version, Notizen aus `CHANGELOG.md`. `main` wird nur per Pull Request geändert. Der System-Prompt verweist auf einen Tag.

## Abgedeckte Objekttypen (v1.0.0)

Dossiertyp, Geschäftsart, Geschäftsartzuordnung für Dossiertyp, Prozessvorlagenzuordnung. Weitere Typen (Fachdaten, Fachdatenobjekte) folgen in späteren Durchstüchen und werden immer aus einem echten Beispielexport abgeleitet.

## Offen

- Lizenz festlegen.
- Annahmen aus dem Playbook (Abschnitt 9) mit dem ersten erfolgreichen Import bestätigen.
