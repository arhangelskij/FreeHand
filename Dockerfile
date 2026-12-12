FROM rust:1.100.1-slim-trixie AS rust-toolchain
RUN rustup component add rustfmt clippy \
 && mkdir -p /opt/rust \
 && cp -a "$(rustc --print sysroot)/." /opt/rust/

FROM python:3.15.2-slim-trixie

ARG FREEHAND_UID=1000
ARG FREEHAND_GID=1000

COPY --from=rust-toolchain /opt/rust /opt/rust
RUN apt-get update \
 && apt-get install -y --no-install-recommends bash git ca-certificates build-essential pkg-config libssl-dev \
 && rm -rf /var/lib/apt/lists/* \
 && for tool in /opt/rust/bin/*; do ln -s "$tool" "/usr/local/bin/$(basename "$tool")"; done \
 && groupadd --gid "$FREEHAND_GID" freehand \
 && useradd --uid "$FREEHAND_UID" --gid "$FREEHAND_GID" --create-home freehand \
 && mkdir -p /freehand-home/.cargo /freehand-home/.cache/pip /work \
 && chown -R "$FREEHAND_UID:$FREEHAND_GID" /freehand-home /work \
 && chmod 700 /freehand-home \
 && git config --system core.hooksPath /dev/null \
 && git config --system credential.helper ""

WORKDIR /build
COPY uv.lock /tmp/freehand-uv.lock
# Pin runtime dependency versions from the checked-in lock before copying application code.
RUN python -c 'import tomllib; from pathlib import Path; data = tomllib.loads(Path("/tmp/freehand-uv.lock").read_text()); Path("/tmp/freehand-constraints.txt").write_text("".join(p["name"] + "==" + p["version"] + "\n" for p in data["package"] if "version" in p))' \
 && python -m pip install --no-cache-dir -c /tmp/freehand-constraints.txt prompt_toolkit rich \
 && rm /tmp/freehand-uv.lock /tmp/freehand-constraints.txt

COPY pyproject.toml README.md LICENSE THIRD_PARTY_NOTICES.md ./
COPY src/ src/
RUN python -m pip install --no-cache-dir --no-deps . \
 && python -m pip check \
 && rm -rf /build

ENV HOME=/freehand-home \
    FREEHAND_HOME=/freehand-home \
    CARGO_HOME=/freehand-home/.cargo \
    PIP_CACHE_DIR=/freehand-home/.cache/pip \
    GIT_CONFIG_GLOBAL=/dev/null \
    GIT_TERMINAL_PROMPT=0 \
    GIT_OPTIONAL_LOCKS=0 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

USER freehand
WORKDIR /work
EXPOSE 8765 1455
ENTRYPOINT ["freehand"]
CMD ["web", "--port", "8765", "--no-open"]
