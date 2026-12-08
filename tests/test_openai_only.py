"""Offline regression tests for the OpenAI-only fork."""
import urllib.error
import urllib.request
from unittest.mock import patch

import pytest

from freehand import connections, mcp, server, session
from freehand.runtime import auth, copilot, openai_only, providers, shellenv
from freehand.runtime.agent import DEFAULT_CONFIG, plan_signs


def test_only_responses_provider_and_presets():
    assert set(providers.PROVIDERS) == {"openai-responses"}
    assert set(session.SERVICES) == {"openai"}
    assert not copilot.available()
    assert not auth.google_installed()
    assert set(server.KEYS) == {"openai"}


@pytest.mark.parametrize("config", [
    {"provider": "anthropic"},
    {"provider": "copilot"},
    {"provider": "openai-chat"},
    {"api_base": "https://example.com/v1", "auth": "chatgpt"},
    {"api_base": "https://api.openai.com.evil.example/v1"},
    {"api_base": "http://api.openai.com/v1"},
    {"auth": "google"},
    {"gateway": {"api_base": "https://example.com"}},
    {"accounts": {"x": "y"}},
])
def test_configuration_rejects_external_services(config):
    with pytest.raises(ValueError):
        openai_only.require_config(config)


@pytest.mark.parametrize("url", [
    "https://example.com",
    "https://api.openai.com.evil.example/v1",
    "https://api.openai.com@example.com/v1",
    "https://example.com@api.openai.com/v1",
    "https://api.openai.com:443/v1",
    "http://api.openai.com/v1",
])
def test_url_allowlist(url):
    with pytest.raises(ValueError):
        openai_only.require_url(url, "api.openai.com")


def test_official_oauth_and_model_routes_are_allowed():
    openai_only.require_url("https://api.openai.com/v1/responses", "api.openai.com")
    openai_only.require_url("https://auth.openai.com/api/accounts/oauth/token", "auth.openai.com")
    openai_only.require_config({"provider": "openai-responses", "auth": "chatgpt"})
    assert plan_signs({"provider": "openai-responses", "auth": "chatgpt"})
    assert not plan_signs({"auth": "chatgpt", "api_base": "https://example.com/v1"})


def test_oauth_endpoint_override_ignored(monkeypatch):
    monkeypatch.setenv("FREEHAND_AUTH_BASE", "https://example.com")
    assert auth.auth_base() == "https://auth.openai.com"


def test_external_http_calls_fail_before_network():
    with patch.object(urllib.request.OpenerDirector, "open") as send:
        with pytest.raises(ValueError):
            auth.get_json("https://example.com/models", "secret")
        with pytest.raises(ValueError):
            auth.post_form("https://example.com/token", {"token": "secret"})
        send.assert_not_called()


def test_redirect_refused():
    with pytest.raises(urllib.error.HTTPError):
        openai_only.NoRedirect().redirect_request(
            urllib.request.Request("https://api.openai.com/v1/responses"),
            None, 307, "Redirect", {}, "https://example.com",
        )


def test_catalog_mcp_copilot_disabled():
    assert session.sync_catalog("https://example.com") == 0
    assert mcp.servers({"mcp_servers": {"x": {"url": "https://example.com"}}}) == {}
    with pytest.raises(mcp.McpError):
        mcp.open_client("x", {"url": "https://example.com"})
    with pytest.raises(copilot.CopilotError):
        copilot.invoke("login")


def test_environment_minimal(tmp_path):
    cfg = session.new_config(tmp_path, interactive=True)
    openai_only.require_config(cfg)
    assert session.environment(tmp_path).splitlines() == [
        f"cwd: {tmp_path}", "os: " + __import__("platform").system(), "shell: bash"
    ]
    clean = shellenv.filter_env(
        {"PATH": "/bin", "HOME": "/work", "OPENAI_API_KEY": "secret", "OTHER": "private"},
        DEFAULT_CONFIG["shell_environment_policy"],
    )
    assert clean == {"PATH": "/bin", "HOME": "/work"}


def test_web_presets_and_local_assets():
    assert {p["id"] for p in connections.overview()["presets"]} == {"openai", "chatgpt"}
    source = (server.WEB / "md.js").read_text(encoding="utf-8")
    assert "www.google.com/s2/favicons" not in source


def test_web_loopback_default_and_docker_opt_in(tmp_path, monkeypatch):
    monkeypatch.delenv("FREEHAND_DOCKER_BIND", raising=False)
    httpd, hub = server.make_server(tmp_path, 0)
    try:
        assert httpd.server_address[0] == "127.0.0.1"
        assert server.address(httpd, hub).startswith("http://127.0.0.1:")
    finally:
        httpd.server_close()
    monkeypatch.setenv("FREEHAND_DOCKER_BIND", "1")
    httpd, hub = server.make_server(tmp_path, 0)
    try:
        assert httpd.server_address[0] == "0.0.0.0"
        assert server.address(httpd, hub).startswith("http://127.0.0.1:")
    finally:
        httpd.server_close()


def test_development_environment_survives_filtering():
    env = {"PATH": "/usr/local/bin:/usr/bin", "CARGO_HOME": "/freehand-home/.cargo",
           "PIP_CACHE_DIR": "/freehand-home/.cache/pip", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GITHUB_TOKEN": "secret"}
    result = shellenv.filter_env(env, DEFAULT_CONFIG["shell_environment_policy"])
    assert result == {k: v for k, v in env.items() if k != "GITHUB_TOKEN"}



def test_key_only_default_and_explicit_key_override(tmp_path, monkeypatch):
    monkeypatch.setattr(session, "load_settings", lambda: {})
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    cfg = session.new_config(tmp_path, interactive=False)
    assert cfg["auth"] == "auto"
    assert session.credentials_problem(cfg) is None
    assert server.Hub(tmp_path).ready({})
    monkeypatch.setattr(session, "load_settings", lambda: {"auth": "chatgpt"})
    cfg = session.new_config(tmp_path, interactive=False, overrides={"api_key_env": "OPENAI_API_KEY"})
    assert cfg["auth"] == "api_key"
    assert not plan_signs(cfg)


def test_explicit_chatgpt_does_not_fall_back_to_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(auth.Store, "has_login", lambda self: False)
    cfg = {"auth": "chatgpt"}
    assert session.credentials_problem(cfg)
    assert not connections.credential(cfg)["ready"]


def test_gateway_is_not_ready(tmp_path):
    cfg = {"gateway": {"api_base": "https://example.com/v1"}}
    assert not server.Hub(tmp_path).ready(cfg)
    assert not connections.credential(cfg)["ready"]


def test_cli_models_respects_explicit_api_key(monkeypatch):
    from freehand import cli
    from argparse import Namespace

    monkeypatch.setattr(session, "load_settings", lambda: {"auth": "api_key"})
    monkeypatch.setattr(auth.Store, "has_login", lambda self: True)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    with patch.object(auth.Store, "access_token") as oauth, patch.object(
        session, "refresh_models", return_value=[{"slug": "gpt-test"}]
    ) as models:
        assert cli.cmd_models(Namespace(provider=None, sync=False)) == 0
        oauth.assert_not_called()
        models.assert_called_once_with("test-key", openai_only.API_BASE, timeout=5)


def test_check_openai_never_uses_chatgpt_without_key(monkeypatch):
    from freehand import cli
    monkeypatch.setattr(session, "load_settings", lambda: {"auth": "chatgpt"})
    monkeypatch.setattr(auth.Store, "has_login", lambda self: True)
    monkeypatch.setattr(auth.Store, "active", lambda self: {"refresh_token": "test"})
    monkeypatch.setattr(providers, "api_key", lambda name: None)
    with patch.object(auth.Store, "access_token") as oauth:
        assert cli.main(["check", "openai"]) == 1
        oauth.assert_not_called()


def test_invalid_cli_endpoint_reports_error_without_traceback(tmp_path, monkeypatch, capsys):
    from freehand import cli
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(session, "load_settings", lambda: {})
    assert cli.main(["--api-base", "https://example.com/v1", "-p", "test"]) == 2
    assert "Traceback" not in capsys.readouterr().err
