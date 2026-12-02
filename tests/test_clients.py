import json
import sys

import pytest

from devops_mcp import clients, server


def test_every_client_renders():
    for name in clients.CLIENT_NAMES:
        assert "devops-mcp" in clients.render(name)


def test_json_clients_are_valid_json():
    for name in ("claude-desktop", "cursor", "windsurf", "vscode", "gemini-cli", "zed"):
        text = clients.render(name).split("\n", 1)[1]
        json.loads(text)


def test_print_config(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["devops-mcp", "--print-config", "cursor"])
    assert server._cli_flag() is True
    assert '"mcpServers"' in capsys.readouterr().out


def test_print_config_unknown_client_exits(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["devops-mcp", "--print-config", "nope"])
    with pytest.raises(SystemExit) as e:
        server._cli_flag()
    assert e.value.code == 2
    assert "Pick a client" in capsys.readouterr().err


def test_transport_defaults_to_stdio():
    assert server._transport_args([]) == ("stdio", {})


def test_http_transport_defaults_to_loopback():
    t, kw = server._transport_args(["--transport", "streamable-http"])
    assert t == "streamable-http"
    assert kw == {"host": "127.0.0.1", "port": 8000}


def test_bad_transport_exits(capsys):
    with pytest.raises(SystemExit):
        server._transport_args(["--transport", "carrier-pigeon"])
    assert "--transport must be" in capsys.readouterr().err


def test_non_loopback_host_warns(caplog):
    with caplog.at_level("WARNING"):
        server._transport_args(["--transport", "sse", "--host", "0.0.0.0"])
    assert "no authentication" in caplog.text
