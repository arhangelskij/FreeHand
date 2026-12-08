# OpenAI-only CI

The [CI workflow](../.github/workflows/ci.yml) runs on pushes to `main` and `openai-only`, pull requests into `main`, and manual dispatch.

Checks include Python compilation, Web UI JavaScript syntax, focused regression tests, Docker Compose validation, image builds, toolchain execution and write restrictions. The workflow does not use real OpenAI credentials or validate interactive OAuth.

```bash
python -m pip install -e '.[dev]'
python -m pytest -q tests/test_openai_only.py
docker compose config
docker compose build --pull
```

Legacy upstream provider and desktop tests are retained for reference and are not the fork's supported CI target. See the [README](../README.md) for deployment and security limitations.
