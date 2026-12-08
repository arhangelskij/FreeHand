# Releasing the OpenAI-only fork

The supported distribution is a local Docker build from this repository. Upstream PyPI publication and Electron release workflows have been removed. There is no official binary installer or published Python package for this fork established by this repository.

Before merging to `main`, require the [OpenAI-only CI](../.github/workflows/ci.yml) to pass. Review dependency and base-image updates, keep Python versions in CI and Dockerfile aligned, and verify interactive ChatGPT OAuth separately. No live credentials are required by CI.

Users update from their local source checkout and rebuild with `docker compose build --pull`. Follow the [Docker guide](container.md); preserve the named data volume.
