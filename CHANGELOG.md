# Changelog

## v1.0.0

Erste Version (Durchstich 1: Dossiertypen und Geschäftsarten).

- System-Prompt mit Schritt 0 (Profil, Projekt-Repo, ans-Stand) und Lesepflicht für dieses Repo mit gepinnter Version.
- Playbook: Standardwerte, Erzeugung, Prüfung, Import-Test mit Log, Fehlerklassen, Regeln zur Schema-Erweiterung.
- `tools/build_transport.py` und `tools/schema/transport-types.yaml`: Generator für Dossiertyp, Geschäftsart, Geschäftsartzuordnung und Prozessvorlagenzuordnung inklusive Inhalt-Blatt. Spaltenheader aus echten Exporten.
- Vorlagen: `STATUS.md`, `IMPORT-LOG.md`, GitHub-Action, die die xlsx als Artefakt baut.
