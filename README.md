# Fußball-Termine – persönliche Spielplanseite

Eine statische, mobilfreundliche HTML-Übersicht für die fünf verlinkten Vereinsmannschaften und die DFB-U-Nationalteams U21 bis U17.

## Was die Seite macht

- zeigt nur zukünftige Termine,
- gruppiert die Termine nach Mannschaft,
- zeigt Datum, Anstoßzeit, Gegner/Veranstaltung und Spielort (wenn verfügbar),
- lädt `data/data.json` bei jedem Seitenaufruf neu,
- aktualisiert die Quelldaten automatisch alle sechs Stunden über GitHub Actions,
- zeigt Fehler einzelner Quellen an, statt nicht vorhandene Termine zu erfinden.

## Wichtiger Hinweis zu den Datenquellen

- DFB-Termine: Auslesen der öffentlichen Termin-Tabellen auf DFB.de.
- Vereinsmannschaften: Abruf über eine **inoffizielle Drittanbieter-REST-API**, die FUSSBALL.DE-Daten ausliest. FUSSBALL.DE stellt laut öffentlicher Dokumentation keine allgemeine offizielle Spielplan-API bereit. Drittanbieter-Dienste können ausfallen oder ihre Schnittstelle ändern.
- Bei Ausfall einer Quelle bleibt der letzte erfolgreich gespeicherte Stand für genau diese Mannschaft erhalten; zusätzlich wird der Fehlerstatus angezeigt.
- Ein Termin ohne bestätigte Adresse wird mit „Spielort noch offen“ dargestellt.

## Einrichtung mit GitHub Pages – Schritt für Schritt

### 1. GitHub-Konto anlegen
1. Öffne https://github.com/
2. Klicke auf **Sign up** und erstelle ein kostenloses Konto.
3. Bestätige deine E-Mail-Adresse.

### 2. Neues Repository erstellen
1. Nach dem Login oben rechts auf **+** klicken.
2. **New repository** auswählen.
3. Als Namen z. B. `fussball-termine` eintragen.
4. **Public** auswählen (für kostenlose GitHub-Pages-Veröffentlichung am einfachsten).
5. **Add a README file** kann aktiviert bleiben.
6. **Create repository** anklicken.

### 3. Dateien hochladen
1. Entpacke die heruntergeladene ZIP-Datei auf deinem Computer.
2. Öffne dein neues Repository auf GitHub.
3. Klicke auf **Add file** → **Upload files**.
4. Öffne den entpackten Ordner und ziehe dessen INHALT in das Upload-Fenster – wichtig: `index.html`, `update_data.py`, `data`, `.github` und `README.md` müssen direkt im Hauptverzeichnis des Repositorys liegen.
5. Unten auf **Commit changes** klicken.

### 4. Automatische Aktualisierung einschalten
1. Im Repository auf **Settings** klicken.
2. Links unter **Code and automation** → **Actions** → **General** öffnen.
3. Unter **Workflow permissions** die Option **Read and write permissions** auswählen.
4. Auf **Save** klicken.
5. Oben auf **Actions** gehen.
6. Falls GitHub fragt, Workflows zu aktivieren, bestätigen.
7. Den Workflow **Spielpläne aktualisieren** anklicken.
8. Rechts **Run workflow** → **Run workflow** auswählen.
9. Warten, bis der Lauf mit grünem Häkchen abgeschlossen ist. Bei roten Warnungen die Protokolle öffnen; die Website zeigt die betroffene Quelle ebenfalls an.

Der automatische Lauf ist auf alle sechs Stunden eingestellt. GitHub führt geplante Workflows gelegentlich etwas später aus.

### 5. Website veröffentlichen
1. **Settings** → **Pages** öffnen.
2. Unter **Build and deployment** bei **Source** `Deploy from a branch` wählen.
3. Bei **Branch** `main` und Ordner `/ (root)` auswählen.
4. **Save** klicken.
5. Nach kurzer Zeit erscheint dort die Website-Adresse, normalerweise:
   `https://DEIN-GITHUB-NAME.github.io/fussball-termine/`

### 6. Später Änderungen machen
- Für manuelle Aktualisierung: **Actions** → **Spielpläne aktualisieren** → **Run workflow**.
- Die Teamnamen/IDs und Quellen stehen oben in `update_data.py`.
- Das Aussehen und die Darstellung bearbeitest du in `index.html`.
- Nach Änderungen an Dateien jeweils **Commit changes** anklicken.

## Lokal testen (optional)

Im Projektordner ein Terminal öffnen und ausführen:

```bash
python -m pip install requests beautifulsoup4
python update_data.py
python -m http.server 8000
```

Dann `http://localhost:8000` im Browser öffnen.

## Fehlerbehebung

- **„Keine zukünftigen Termine“:** Quelle hat aktuell keine zukünftigen Termine geliefert oder die API ist nicht erreichbar.
- **„Abruf derzeit nicht möglich“:** Im GitHub-Menü **Actions** den letzten Workflow-Lauf öffnen und die Fehlermeldung ansehen.
- **DFB-Tabelle geändert:** `parse_dfb()` in `update_data.py` muss an die neue Tabellenstruktur angepasst werden.
- **FUSSBALL.DE-Schnittstelle geändert/ausgefallen:** Drittanbieter-API ist nicht offiziell. Dann muss die API-Adresse oder der Abrufweg angepasst werden.
