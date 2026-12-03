# Changelog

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

- System-Prompt mit Schritt 0 (Profil, Projekt-Repo, ans-Stand) und Lesepflicht für dieses Repo mit gepinnter Version.
- Playbook: Standardwerte, Erzeugung, Prüfung, Import-Test mit Log, Fehlerklassen, Regeln zur Schema-Erweiterung.
- `tools/build_transport.py` und `tools/schema/transport-types.yaml`: Generator für Dossiertyp, Geschäftsart, Geschäftsartzuordnung und Prozessvorlagenzuordnung inklusive Inhalt-Blatt. Spaltenheader aus echten Exporten.
- Vorlagen: `STATUS.md`, `IMPORT-LOG.md`, GitHub-Action, die die xlsx als Artefakt baut.
