<p align="center"><img src="docs/assets/openai-only-header.svg" alt="FreeHand — OpenAI-only" width="1000"></p>

<p align="center"><strong>English</strong> · <a href="README.ru.md">Русский</a> · <a href="README.uk.md">Українська</a> · <a href="README.de.md">Deutsch</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></p>

<p align="center"><a href="https://github.com/arhangelskij/FreeHand/actions/workflows/ci.yml">CI / Tests</a> · <a href="Dockerfile">Dockerfile</a> · <a href="LICENSE">MIT</a> · <a href="https://github.com/microsoft/FreeHand">Upstream</a></p>

# FreeHand — OpenAI-only

> **One provider. Local workspace. Your ChatGPT account.**

**An OpenAI-only coding agent harness for local Docker-based development, with ChatGPT OAuth, the official OpenAI Responses API, a browser UI, and built-in Python and Rust toolchains.**

This independent, MIT-licensed fork of [Microsoft FreeHand](https://github.com/microsoft/FreeHand) is designed exclusively for OpenAI. It does not require a Microsoft, GitHub Copilot, Google, or Anthropic account. OpenAI API-key authentication is retained as an explicit alternative to ChatGPT sign-in. It is not the official Codex CLI.


[Quick start](#run-locally-with-docker) · [What changed](#what-was-removed-or-disabled) · [Workspace](#development-workspace) · [Security](#network-and-privacy) · [Tests](#development)

## What was removed or disabled

| Component | Change |
| --- | --- |
| Google favicon service | Removed requests to `www.google.com/s2/favicons`; link icons now use local assets. Removed Google image hosts from the Web UI CSP. |
| GitHub Copilot | Disabled sign-in, SDK execution and model selection; removed `microsoft-copilot-sdk` from dependencies. |
| Google Gemini and Vertex AI | Disabled provider presets, Google Cloud authentication and model routing; removed `google-auth` dependency. |
| Anthropic and Claude | Disabled Anthropic Messages provider; removed `anthropic` SDK dependency. |
| Other model services | Disabled OpenRouter, DeepSeek, Kimi/Moonshot (including CN), Qwen (including CN), Z.ai/GLM, Zhipu, MiniMax (including CN), xAI, Groq, Mistral, Amazon Bedrock and Azure OpenAI/Foundry. |
| Custom endpoints and gateways | Disabled OpenAI-compatible Chat Completions, local/custom providers, API gateways and account routing. Only the official OpenAI Responses provider is registered. |
| MCP and ACP | Disabled MCP server discovery/execution and ACP entry point. |
| models.dev | Disabled external catalog downloads, including explicit catalog sync. Bundled static metadata may remain. |
| Remote updates | Disabled CLI remote upgrades, Electron automatic update checks and manual update requests. |
| Extra model calls | Disabled automatic model-generated conversation titles. |
| Desktop distribution | Electron and its dependencies are excluded from the Docker image; upstream desktop release workflow removed. |
| Upstream automation | Removed scheduled multi-provider live checks, PyPI publication, desktop releases and PR reminder bot; replaced upstream CI with focused checks for `main`, `openai-only` and pull requests into `main`. |

Disabled compatibility code, legacy tests, and upstream license notices may still exist in the source tree. No claim is made that every reference to a third-party service has been physically deleted.

## Run locally with Docker

Install Docker Engine or Docker Desktop with Compose. After the OpenAI-only changes are merged, install from the default `main` branch. While reviewing the pull request, use `git clone --branch openai-only https://github.com/arhangelskij/FreeHand.git` instead.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Open the full token-bearing **http://127.0.0.1:8765/?token=...** URL printed in the logs (do not share the token). Choose **ChatGPT**, authorize in your browser, and grant plan usage. The browser callback returns to 127.0.0.1:1455. Select an available model in the model picker. No API key is required when the ChatGPT sign-in has plan usage.

The browser is local; model requests go to OpenAI. Sessions and credentials persist in the named `freehand-home` volume. The mounted project appears as `/work`.

To mount an existing project instead, set `FREEHAND_WORKSPACE` to its absolute path before running Compose. On Linux, if your user ID differs from 1000, set `FREEHAND_UID=$(id -u)` and `FREEHAND_GID=$(id -g)` before building. Use a fresh named volume if its ownership differs from the configured container user.

## Development workspace

The image includes Rust 1.100.1, Cargo, Python 3.15.2, Git, GCC/G++, make, pkg-config and OpenSSL headers. Rust and Python tool caches are stored in the container's named volume. Create virtual environments and build outputs in /work. The installed Rust toolchain is immutable; rebuild the image to upgrade it. Package downloads require network access; offline builds work when dependencies are available.

Only the selected project is bind-mounted. The mount must already exist and is private (rprivate). No host home, SSH agent, host Git configuration, Docker socket or host PID/network namespace is shared. Do not select your entire home directory or a project with other host filesystems mounted inside it. The container still has normal bridge network access; this is not a network sandbox.

Git can read local history, status and diffs. The default writable project mount also permits Git metadata changes. For a conventional repository with a real .git directory, optionally mount its metadata read-only while keeping source files editable:

```bash
export FREEHAND_WORKSPACE=/absolute/path/to/project
docker compose -f compose.yaml -f compose.git-readonly.yaml up --build -d
```

This mode is not compatible with linked worktrees or Git operations that require metadata writes (commit, checkout, staging, etc.). It protects the mounted root .git directory, not arbitrary nested repositories or the source files. No credentials from the host are forwarded; credentials embedded in the project itself remain visible.

Stop: `docker compose down`. Restart: `docker compose up -d`. Do not add `-v` unless you intend to delete credentials and history.

## Network and privacy

- Only the OpenAI Responses provider is enabled. Custom gateways, Azure, Google, Copilot, Anthropic, MCP and ACP are disabled. Non-OpenAI endpoints are rejected by the runtime. HTTP redirects are refused on model and authentication requests.
- Official OpenAI endpoints: `https://api.openai.com/v1` and `https://auth.openai.com`. OAuth authorization is interactive in the browser; it may use other OpenAI login resources. The required per-install OAuth identifier is retained.
- Browser link icons are local. Google favicon requests, external model-catalog downloads, remote updates and automatic model-generated conversation titles are disabled.
- Local sessions retain the active transcript. The current context, tool outputs and files read by the model are sent to OpenAI as required for inference. Trusted project instructions and skills are still supported. `store: false` is sent in Responses requests.
- Docker uses a non-root user, a read-only container filesystem, a dedicated writable volume, a writable project mount, dropped capabilities, and loopback-only host port publishing. The image contains the Python application and local development tools, not Electron or the optional provider SDKs.
- **Not a complete sandbox:** Bash and the integrated terminal can still access files and credentials inside the container and make arbitrary network connections. The OpenAI endpoint policy limits application requests, not shell-level egress. Never mount your home directory, SSH credentials or Docker socket. For hostile projects, use a VM or a separately isolated execution worker. The HTML preview service on a dynamic port is not exposed by the default Docker setup.

## Development

The Docker image and smoke tests use CPython 3.15.2. Keep the explicit patch version in Dockerfile and the CI workflow in sync when upgrading security releases.

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
```

CI runs on pushes to `main` and `openai-only`, on pull requests targeting `main`, and on manual dispatch. It checks Python and Web UI syntax, focused regression tests, Docker builds and the restricted Rust/Python/Git development environment. The upstream repository's legacy tests and documents for removed providers are retained for reference and are not the compatibility contract of this fork. The OpenAI-only regression tests are the focused test target. A fresh FreeHand home is recommended; previously saved unsupported connections are not silently migrated. The dependency lock was pruned to the remaining Python dependencies; regenerate it with `uv lock` if required.

The original FreeHand source is MIT licensed; see LICENSE and THIRD_PARTY_NOTICES.md. This fork is not the official Codex CLI. Available models and quota are determined by the signed-in OpenAI account.
