"""Network and provider policy for the OpenAI-only fork (stdlib only)."""
from __future__ import annotations

import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_BASE = "https://api.openai.com/v1"
AUTH_BASE = "https://auth.openai.com"
PROVIDER = "openai-responses"
DISABLED = "This fork supports only the official OpenAI Responses API and ChatGPT sign-in."


class PolicyError(ValueError):
    """Invalid configuration for this fork."""


def require_config(cfg: dict[str, Any]) -> None:
    if (cfg.get("provider") or PROVIDER) != PROVIDER:
        raise PolicyError(DISABLED)
    if str(cfg.get("api_base") or API_BASE).rstrip("/") != API_BASE:
        raise PolicyError(DISABLED)
    if (cfg.get("auth") or "auto") not in ("auto", "chatgpt", "api_key"):
        raise PolicyError(DISABLED)
    if cfg.get("gateway") or cfg.get("accounts"):
        raise PolicyError(DISABLED)


def require_url(url: str, *hosts: str) -> None:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc not in hosts:
        raise ValueError("External endpoint is disabled in this fork: " + str(parsed.hostname))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Do not forward bearer tokens or OAuth forms to a redirected endpoint."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "Redirect refused", headers, fp)


def opener():
    return urllib.request.build_opener(NoRedirect())
