# Siveron – Docker-Starterpaket

Stand: 25.10.2026. Dieses Paket enthält Quellcode und eine Docker-Bauanleitung,
**kein fertig gebautes Docker-Image**. Hier konnte noch kein Container gebaut oder
gestartet werden, weil keine Docker-Laufzeit verfügbar ist. Systemübergreifende
Funktion und lokale Maps-Browsersuche sind deshalb noch nicht bestätigt.

## Was du benötigst

- Docker mit Compose v2 (`--wait`-Unterstützung); unter Windows/macOS typischerweise
  Docker Desktop im Modus für Linux-Container. Installation/Virtualisierung müssen
  auf deinem Rechner erlaubt sein.
- Internet für den ersten Build: Basis-Images, Python-Pakete, Chromium und die
  projektlokale Codex CLI 0.159.3 werden heruntergeladen.
- Einen freien lokalen Port 5555 und genügend Speicher für Browser/Images.
- Für den Dashboard-Einstieg weder Claude- noch Codex-Anmeldung.

Das Image enthält Python 3.12.15, die festgehaltenen Python-Abhängigkeiten,
Chromium und die gepinnte Codex CLI. Es enthält keine Anmeldung, keine privaten
Geschäftsdaten und kein LLM/GGUF-Modell. Der Build läuft für die Architektur des
Docker-Rechners; GPU-Zugriff wird für das Dashboard nicht benötigt.

## Starten

1. ZIP vollständig entpacken. Docker starten.
2. Windows: `docker/starter/Start.cmd` ausführen.
   macOS/Linux: im entpackten Hauptordner `bash docker/starter/Start.command`.
3. Nach erfolgreichem Build: http://127.0.0.1:5555 im Browser öffnen.

Alternativ im entpackten Hauptordner:

```bash
docker compose -f docker/starter/compose.yaml up --build -d --wait
```

Im ursprünglichen Repository existiert eine ältere `docker-compose.yml` für ein
anderes Betriebsmodell. Sie wird aus diesem ZIP entfernt. Nur die Starter-Konfiguration
verwenden. Die Startdateien im ZIP-Hauptordner rufen diese ebenfalls auf.

## Verhalten und Grenzen

Es startet nur das Dashboard, nicht der Vertriebsagent. E-Mail/LinkedIn bleiben
anfangs deaktiviert, das Tageslimit ist null, Freigaben sind erforderlich und die
neue Datenbank hat eine Versandsperre. Das Dashboard erlaubt später bewusste
Konfigurationsänderungen; dies ist keine dauerhaft unveränderbare Demo-Sperre.
Ein unvollständiger Geschäfts-/KI-Einrichtungsstand ist zunächst erwartet.

Es gibt kein automatisches Cloud-Fallback und keine WhatsApp-/Voice-Anbindung.
Die [llama.cpp-README](../../docs/local-llm/README.md) hilft beim separaten API-Test.
**Siveron kann diesen lokalen Endpoint noch nicht als Brain-Provider nutzen.**
Ein späterer Adapter und ein echter Hardwaretest fehlen. Deine 16 GB VRAM allein
bestimmen weder Modellwahl noch erreichbare Kontextlänge oder Geschwindigkeit.

Der Dashboard-Port ist nur an Host-Loopback gebunden. Nicht ohne zusätzliche
Zugriffssicherung ins Netzwerk/Internet freigeben; das Dashboard ist für lokale
Nutzung vorgesehen. Die Modell-/Codex-Schutzprüfungen bleiben unverändert.

## Daten, Stoppen und Diagnose

Private Einstellungen, Datenbank, Produktwissen und ein späterer CLI-Login liegen
im Docker-Volume `siveron-starter_workspace`, unabhängig vom Quellcode-ZIP.
Sie bleiben beim normalen Stoppen und Neuerstellen des Containers erhalten.
Es werden keine Authentifizierungsordner des Host-Rechners eingebunden.

```bash
docker compose -f docker/starter/compose.yaml stop
docker compose -f docker/starter/compose.yaml ps
docker compose -f docker/starter/compose.yaml logs --tail=100
```

Zum erneuten Start ohne Neubau:

```bash
docker compose -f docker/starter/compose.yaml up -d --wait
```

Port belegt? Ändere nur den linken Port in `127.0.0.1:5555:5555`, z.B. in
`127.0.0.1:5556:5555`, und starte neu. Browseradresse dann entsprechend ändern.
Bei Download-/Buildfehlern die Fehlermeldung ohne Zugangsdaten weitergeben.
Die Health-Prüfung bestätigt HTTP-Erreichbarkeit, nicht die Betriebsbereitschaft
von KI, Maps oder Mail. Ein Container kann nach einem Buildfehler noch gar nicht
existieren; dann ist die Ausgabe des Build-Befehls die wichtigste Diagnose.

## Sichern, aktualisieren und weitergeben

Vor einem Update alle Schreibvorgänge beenden und den Container stoppen.
Ein Backup lässt sich nach erfolgreichem Image-Build so anlegen:

```bash
docker compose -f docker/starter/compose.yaml stop
docker compose -f docker/starter/compose.yaml run --rm --no-deps --entrypoint /bin/tar dashboard -czf /state/backup.tar.gz --exclude=./backup.tar.gz -C /state .
docker compose -f docker/starter/compose.yaml cp dashboard:/state/backup.tar.gz ./siveron-private-backup.tar.gz
```

Das Backup ist privat und kann Zugangsdaten enthalten. Nicht zusammen mit dem
Starterpaket verschicken. Für ein Update erst Backup erstellen, dann neue
Quellversion verwenden und neu bauen; die Datenbank wird beim Start initialisiert/
migriert. Ein Backup ist die Grundlage für eine geplante Wiederherstellung, kein
Versprechen, ältere Anwendungsversionen mit einer neueren Datenbank nutzen zu können.
`down -v` oder das Löschen des Volumes entfernt die gespeicherten Daten.

Ein vollständig offline übertragbares Image kann **nach** erfolgreichem Build und
Container-Test auf einem passenden Docker-Rechner erzeugt werden:

```bash
docker image save -o siveron-starter-image.tar siveron-starter:local
```

Auf einem Rechner mit passender Architektur importieren:

```bash
docker image load -i siveron-starter-image.tar
docker compose -f docker/starter/compose.yaml up -d --no-build --pull never --wait
```

Image, Volume und laufender Container sind unterschiedliche Dinge: Nur das Image
speichern, nicht den persönlichen laufenden Container mit `docker commit` exportieren.
Für amd64 und arm64 sind getrennte getestete Images erforderlich. Dieses ZIP kann
auf beiden Architekturen als Bauquelle dienen; beides wurde noch nicht gebaut.

Referenzen: [Docker Compose](https://docs.docker.com/compose/gettingstarted/),
[Docker Volumes](https://docs.docker.com/engine/storage/volumes/).
