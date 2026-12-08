<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <strong>Français</strong> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — OpenAI uniquement

> **Un seul fournisseur. Un espace de travail local. Votre compte ChatGPT.**

Un environnement d'agent de programmation indépendant pour Docker, avec ChatGPT OAuth, l'API OpenAI Responses officielle, une interface web locale et les outils Python et Rust intégrés.

Ce fork MIT de [Microsoft FreeHand](https://github.com/microsoft/FreeHand) est exclusivement consacré à OpenAI. Aucun compte Microsoft, Copilot, Google ou Anthropic n'est nécessaire. Une clé API OpenAI reste une alternative explicite. Ce projet n'est pas le CLI Codex officiel.

[Démarrage](#démarrage) · [Suppressions](#suppressions-et-désactivations) · [Espace de travail](#espace-de-travail) · [Sécurité](#sécurité) · [Tests](#tests)

## Suppressions et désactivations

| Composant | Modification |
| --- | --- |
| Google Favicons | Suppression des requêtes vers `www.google.com/s2/favicons` et des sources d'images Google dans la CSP ; icônes locales. |
| GitHub Copilot | Connexion, SDK et sélection des modèles désactivés ; dépendance `microsoft-copilot-sdk` supprimée. |
| Gemini / Vertex AI | Fournisseurs et authentification Google Cloud désactivés ; `google-auth` supprimé. |
| Anthropic / Claude | API Anthropic Messages désactivée ; SDK `anthropic` supprimé. |
| Autres services | OpenRouter, DeepSeek, Kimi/Moonshot (CN), Qwen (CN), Z.ai/GLM, Zhipu, MiniMax (CN), xAI, Groq, Mistral, Amazon Bedrock, Azure OpenAI/Foundry, y compris leurs variantes CN, désactivés. |
| API personnalisées | Chat Completions compatible OpenAI, fournisseurs locaux, passerelles et routage des comptes désactivés. |
| MCP / ACP | Découverte et exécution MCP et point d'entrée ACP désactivés. |
| models.dev | Téléchargement du catalogue externe et synchronisation manuelle désactivés. |
| Mises à jour et requêtes supplémentaires | Mises à jour CLI distantes, vérifications Electron automatiques et manuelles, génération automatique des titres désactivées. |
| Bureau et CI | Electron exclu de Docker ; publication bureau et PyPI, tests nocturnes multifournisseurs et robot de rappels PR supprimés. |

Du code de compatibilité désactivé, des tests historiques et des métadonnées statiques peuvent rester dans les sources.

## Démarrage

Installez Docker Engine ou Docker Desktop avec Compose. Après fusion, utilisez la branche par défaut `main`. Avant fusion, utilisez `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git`.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Ouvrez l'URL complète contenant le jeton affiché dans les logs ; ne partagez pas ce jeton. L'interface web écoute sur `127.0.0.1:8765`, le retour OAuth sur `127.0.0.1:1455`. Choisissez ChatGPT, autorisez l'accès dans le navigateur et l'utilisation du forfait, puis sélectionnez un modèle disponible.

## Espace de travail

Python 3.15.2, Rust 1.100.1, Cargo, Git, GCC/G++, Make, pkg-config et les en-têtes OpenSSL sont inclus. L'historique, les identifiants et les caches persistent dans le volume `freehand-home`. Le projet est monté dans `/work`. Le téléchargement des dépendances nécessite le réseau.

Définissez `FREEHAND_WORKSPACE` avec le chemin absolu du projet existant. Sous Linux, si nécessaire, définissez `FREEHAND_UID=$(id -u)` et `FREEHAND_GID=$(id -g)` avant la construction, sans utiliser root.

Pour un dépôt Git ordinaire avec un véritable répertoire `.git`, les métadonnées peuvent être montées en lecture seule :

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

Ce mode permet de lire l'historique, le statut et les diffs, mais pas de modifier les métadonnées Git. Il ne prend pas en charge les linked worktrees. Sans cette option, les métadonnées sont modifiables. Arrêt : `docker compose down`. Redémarrez avec les mêmes fichiers Compose ; n'ajoutez pas `-v` sauf pour supprimer volontairement les données.

## Sécurité

- Les requêtes du modèle et d'authentification sont limitées aux domaines officiels `api.openai.com` et `auth.openai.com`, sans redirections HTTP. OAuth dans le navigateur peut utiliser d'autres ressources de connexion OpenAI ; l'identifiant d'installation requis est conservé.
- Contexte système réduit et variables d'environnement filtrées. Le contexte actif, les résultats des outils et les fichiers lus sont envoyés à OpenAI ; les requêtes Responses utilisent `store: false`.
- Exécution non-root, système de fichiers racine en lecture seule, capabilities supprimées, élévation de privilèges interdite, ports publiés uniquement sur le loopback de l'hôte.
- Seuls le projet choisi et éventuellement son `.git` en lecture seule sont montés. Pas de partage du home, agent SSH, configuration Git, socket Docker ou espaces de noms PID/réseau de l'hôte.
- **Ce n'est pas un bac à sable complet.** Bash et le terminal ont accès aux identifiants OAuth du conteneur et au réseau. Les restrictions applicatives ne constituent pas un pare-feu sortant. Les secrets dans le projet restent lisibles. Le port dynamique de prévisualisation HTML n'est pas publié par défaut.

## Tests

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

Le CI s'exécute lors des push sur `main` et `openai-only`, des PR vers `main` et des déclenchements manuels. Il vérifie la syntaxe, les régressions, la construction Docker et les outils de développement. Un nouveau FreeHand home est recommandé ; les anciennes configurations de fournisseurs ne sont pas migrées automatiquement.

[Licence MIT](LICENSE) · [Mentions tierces](THIRD_PARTY_NOTICES.md) · [Documentation anglaise complète](README.md)
