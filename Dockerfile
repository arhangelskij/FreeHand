FROM python:3.15.2-slim-trixie

ARG FREEHAND_UID=1000
ARG FREEHAND_GID=1000

RUN apt-get update \
 && apt-get install -y --no-install-recommends bash git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid "$FREEHAND_GID" freehand \
 && useradd --uid "$FREEHAND_UID" --gid "$FREEHAND_GID" --create-home freehand \
 && mkdir -p /freehand-home /work \
 && chown "$FREEHAND_UID:$FREEHAND_GID" /freehand-home /work \
 && chmod 700 /freehand-home

WORKDIR /build
COPY pyproject.toml README.md LICENSE THIRD_PARTY_NOTICES.md ./
COPY src/ src/
RUN python -m pip install --no-cache-dir . \
 && rm -rf /build

ENV HOME=/freehand-home \
    FREEHAND_HOME=/freehand-home \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

USER freehand
WORKDIR /work
EXPOSE 8765 1455
ENTRYPOINT ["freehand"]
CMD ["web", "--port", "8765", "--no-open"]
