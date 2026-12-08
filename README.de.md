<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <strong>Deutsch</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — nur OpenAI

> **Ein Anbieter. Ein lokaler Arbeitsbereich. Dein ChatGPT-Konto.**

Ein unabhängiges Coding-Agent-Framework für die lokale Entwicklung in Docker, mit ChatGPT OAuth, offizieller OpenAI Responses API, Browser-Oberfläche und integrierten Python- und Rust-Werkzeugen.

Dieser MIT-lizenzierte Fork von [Microsoft FreeHand](https://github.com/microsoft/FreeHand) ist ausschließlich für OpenAI vorgesehen. Ein Microsoft-, Copilot-, Google- oder Anthropic-Konto ist nicht erforderlich. Ein OpenAI-API-Schlüssel bleibt als ausdrückliche Alternative verfügbar. Dies ist nicht die offizielle Codex CLI.

[Schnellstart](#schnellstart) · [Entfernte Funktionen](#entfernt-oder-deaktiviert) · [Arbeitsbereich](#arbeitsbereich) · [Sicherheit](#sicherheit) · [Tests](#tests)

## Entfernt oder deaktiviert

| Komponente | Änderung |
| --- | --- |
| Google Favicons | Anfragen an `www.google.com/s2/favicons` und Google-Bildquellen in der Web-UI-CSP entfernt. Lokale Symbole. |
| GitHub Copilot | Anmeldung, SDK-Ausführung und Modellauswahl deaktiviert; Abhängigkeit `microsoft-copilot-sdk` entfernt. |
| Gemini / Vertex AI | Anbieter und Google-Cloud-Anmeldung deaktiviert; `google-auth` entfernt. |
| Anthropic / Claude | Anthropic Messages API deaktiviert; SDK `anthropic` entfernt. |
| Weitere Modelldienste | OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry und entsprechende regionale Varianten deaktiviert. |
| Benutzerdefinierte APIs | OpenAI-kompatible Chat Completions, lokale Anbieter, Gateways und Konto-Routing deaktiviert. |
| MCP / ACP | MCP-Erkennung und -Ausführung sowie ACP-Einstiegspunkt deaktiviert. |
| models.dev | Externe Modellkataloge und manuelle Synchronisierung deaktiviert. |
| Updates und zusätzliche Anfragen | Remote-CLI-Updates, automatische und manuelle Electron-Updateprüfungen sowie automatische Gesprächstitel deaktiviert. |
| Desktop und CI | Electron ist nicht im Docker-Image enthalten; Desktop- und PyPI-Veröffentlichung, nächtliche Mehranbieter-Tests und PR-Erinnerungsbot entfernt. |

Deaktivierter Kompatibilitätscode, ältere Tests und statische Metadaten können im Quellcode verbleiben.

## Schnellstart

Docker Engine oder Docker Desktop mit Compose installieren. Nach dem Merge den Standardbranch `main` verwenden. Vor dem Merge: `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Die vollständige URL mit Token aus den Logs öffnen; den Token nicht weitergeben. Die Web-UI verwendet `127.0.0.1:8765`, der OAuth-Callback `127.0.0.1:1455`. ChatGPT auswählen, die Browser-Anmeldung abschließen, die Nutzung des Abonnements erlauben und ein verfügbares Modell wählen.

## Arbeitsbereich

Python 3.15.2, Rust 1.100.1, Cargo, Git, GCC/G++, Make, pkg-config und OpenSSL-Entwicklungsheader sind enthalten. Verlauf, Anmeldung und Caches bleiben im Docker-Volume `freehand-home` erhalten. Das Projekt wird unter `/work` eingebunden. Für Downloads von Abhängigkeiten ist Netzwerkzugriff erforderlich.

Den absoluten Pfad eines vorhandenen Projekts über `FREEHAND_WORKSPACE` festlegen. Unter Linux bei Bedarf vor dem Build `FREEHAND_UID=$(id -u)` und `FREEHAND_GID=$(id -g)` setzen; nicht als root ausführen.

Bei einem regulären Git-Repository mit echtem `.git`-Verzeichnis lassen sich die Metadaten schreibgeschützt einbinden:

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

Dieser Modus erlaubt das Lesen von Verlauf, Status und Diffs, aber keine Schreibzugriffe auf Git-Metadaten. Linked Worktrees werden nicht unterstützt. Standardmäßig sind die Git-Metadaten beschreibbar. Stoppen: `docker compose down`. Beim Neustart dieselben Compose-Dateien verwenden. `-v` nur hinzufügen, wenn die gespeicherten Daten gelöscht werden sollen.

## Sicherheit

- Modell- und Authentifizierungsanfragen sind auf die offiziellen Hosts `api.openai.com` und `auth.openai.com` beschränkt; HTTP-Weiterleitungen werden abgelehnt. Browser-OAuth kann weitere OpenAI-Anmelderessourcen verwenden. Die erforderliche Installationskennung bleibt erhalten.
- Reduzierter Systemkontext und gefilterte Umgebungsvariablen. Aktiver Kontext, Werkzeugergebnisse und gelesene Dateien werden an OpenAI übermittelt; Responses verwendet `store: false`.
- Nicht-root-Ausführung, schreibgeschütztes Root-Dateisystem, entfernte Capabilities, keine Privilegieneskalation, Ports nur am Loopback des Hosts veröffentlicht.
- Nur das ausgewählte Projekt und optional dessen schreibgeschütztes `.git` werden eingebunden. Host-Home, SSH-Agent, Git-Konfiguration, Docker-Socket und Host-PID-/Netzwerk-Namensräume werden nicht geteilt.
- **Keine vollständige Sandbox.** Bash und das Terminal können auf OAuth-Zugangsdaten im Container und das Netzwerk zugreifen. Anwendungsseitige Endpunktbeschränkungen sind keine ausgehende Firewall. Geheimnisse im Projekt bleiben lesbar. Der dynamische HTML-Vorschauport ist standardmäßig nicht veröffentlicht.

## Tests

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI läuft bei Pushes auf `main` und `openai-only`, PRs nach `main` sowie manueller Ausführung. Geprüft werden Syntax, Regressionen, Docker-Build und Entwicklungswerkzeuge. Ein neues FreeHand-Home wird empfohlen; alte Anbieterkonfigurationen werden nicht automatisch migriert.

[MIT-Lizenz](LICENSE) · [Drittanbieterhinweise](THIRD_PARTY_NOTICES.md) · [Vollständige englische Dokumentation](README.md)
