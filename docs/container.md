# Docker — FreeHand OpenAI-only

[English](../README.md) · [Русский](../README.ru.md)

Use the Dockerfile and Compose files in **this fork**, not the upstream Microsoft installer or PyPI package.

## Build and start

After merging the OpenAI-only changes, clone the default branch. Before merging, add `--branch openai-only` to the clone command.

```bash
git clone https://github.com/arhangelskij/FreeHand.git
cd FreeHand
mkdir -p workspace
docker compose build --pull
docker compose up -d
docker compose logs freehand
```

Open the full token-bearing URL in the logs and choose ChatGPT. The Web UI is published on host `127.0.0.1:8765`; the OAuth callback on `127.0.0.1:1455`. Complete browser authorization yourself. The official OpenAI API-key option is also available in the Web UI.

## Existing project

Set `FREEHAND_WORKSPACE` to the absolute path of the existing project before starting Compose. On Linux, match non-root file ownership with `FREEHAND_UID=$(id -u)` and `FREEHAND_GID=$(id -g)` if necessary.

For a conventional Git repository with a real `.git` directory, mount the metadata read-only:

```bash
export FREEHAND_WORKSPACE="/absolute/path/to/project"
docker compose -f compose.yaml -f compose.git-readonly.yaml build --pull
docker compose -f compose.yaml -f compose.git-readonly.yaml up -d
```

Python, Rust, Cargo, Git and native build tools are included. Project files are editable at `/work`. Authentication, history and caches live in a separate named volume, `freehand-home`.

Stop or restart with the same Compose files. Do not remove the volume unless you intend to delete its data.

## Security boundary

Non-root execution, a read-only container root, dropped capabilities, no privilege escalation, and localhost-only published ports are configured. Do not mount host home directories, credential sockets, Docker sockets, or unrelated filesystems.

This is not a full sandbox: shell commands can access credentials within the container and make network requests. Do not confuse application-level OpenAI endpoint checks with an outbound firewall. Optional read-only Git protection applies only to the mounted root metadata directory.

See the [main README](../README.md#network-and-privacy) for current security limitations.
