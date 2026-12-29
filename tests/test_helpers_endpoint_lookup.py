import os
import ssl
import sys
from pathlib import Path
from typing import Any, cast
from unittest.mock import MagicMock, patch

import pytest
import requests as requests_lib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Config.Config import Config
from Helpers.Helpers import Helpers
from Configuration import Config_Global, Config_Models
from Gui.PrettyWriter import PrettyWriter
from Helpers.TLS import tls_diagnostics

# ---------------------------------------------------------------------------
# Shared stubs
# ---------------------------------------------------------------------------


class StubPrettyWriter:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def write(self, *args: Any, **kwargs: Any) -> None:
        self.calls.append((args, kwargs))


class StubConfig:
    def get_str(self, key: str, default: str = "", *, silent: bool = False) -> str:
        if key == "_ACTIVE_ENDPOINT":
            return "vllm"
        if key == "_ABSOLUTE_PATH":
            return Config_Global.require_absolute_path("test_helpers_endpoint_lookup")
        return default

    def get_dict(self, key: str, default: Any = None, *, silent: bool = False) -> Any:
        if key == "_MODELS":
            return {
                "vllm": {
                    "_VLLM": {
                        "PROVIDER": "vllm",
                        "CONNECTION": {
                            "USE_TLS": False,
                            "HTTP": {
                                "BASE_URL": "http://localhost:8000/v1/chat/completions"
                            },
                            "HTTPS": {
                                "BASE_URL": "https://localhost:4001/v1/chat/completions",
                                "CERT_CHECK": True,
                            },
                        },
                        "STREAMING_REQ": True,
                    }
                }
            }
        return default if default is not None else {}


def _configured_models() -> dict[str, Any]:
    return cast(dict[str, Any], getattr(Config_Models, "_MODELS"))


def _active_judge() -> str:
    return cast(str, getattr(Config_Models, "_ACTIVE_LLM_JUDGE"))


def _get_str_side_effect(values: dict[str, str]):
    def get_str(key: str, default: str = "", **kwargs: Any) -> str:
        _ = kwargs
        return values.get(key, default)

    return get_str


def _make_helpers(pretty: StubPrettyWriter | None = None) -> Helpers:
    return Helpers(
        cfg=cast(Config, StubConfig()),
        pretty=cast(PrettyWriter, pretty) if pretty is not None else None,
    )


@pytest.mark.parametrize(
    ("use_tls", "cert_check"),
    [
        (False, False),
        (False, True),
        (True, False),
        (True, True),
    ],
)
@pytest.mark.parametrize("provider", ["ollama", "vllm"])
def test_provider_tls_configuration(
    provider: str,
    use_tls: bool,
    cert_check: bool,
    tmp_path: Path,
) -> None:
    ca_bundle = tmp_path / "ca.pem"
    ca_bundle.write_text("test bundle", encoding="utf-8")
    connection: dict[str, Any] = {
        "USE_TLS": use_tls,
        "HTTP": {"BASE_URL": "http://localhost:8000/v1"},
        "HTTPS": {
            "BASE_URL": "https://localhost:8001/v1",
            "CERT_CHECK": cert_check,
            "CA_BUNDLE_PATH": str(ca_bundle),
        },
    }
    models: dict[str, Any] = {
        provider: {f"_{provider.upper()}": {"CONNECTION": connection}}
    }
    helpers = _make_helpers()
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": provider,
                    "_ABSOLUTE_PATH": str(tmp_path),
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=models),
        patch.object(helpers, "_is_safe_tls_path", return_value=True),
    ):
        args = helpers.get_active_endpoint_args()

    assert args["TLS_ENABLED"] is use_tls
    assert args["BASE_URL"] == connection["HTTPS" if use_tls else "HTTP"]["BASE_URL"]
    assert args["VERIFY_TLS"] == (
        str(ca_bundle.resolve()) if use_tls and cert_check else not use_tls
    )


def _ok() -> MagicMock:
    resp = MagicMock()
    resp.raise_for_status.return_value = None
    return resp


def _fail(*_a: Any, **_kw: Any) -> None:
    raise requests_lib.ConnectionError("connection refused")


# ---------------------------------------------------------------------------
# get_active_endpoint_args
# ---------------------------------------------------------------------------


def test_get_active_endpoint_args_uses_active_endpoint_impl(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    helpers = _make_helpers()

    args = helpers.get_active_endpoint_args()

    assert args["PROVIDER"] == "vllm"
    assert args["BASE_URL"] == "http://localhost:8000/v1/chat/completions"
    assert args["VERIFY_TLS"] is True
    assert args["TLS_ENABLED"] is False
    assert args["model_name"] == ""
    assert args["friendly_name"] == ""
    assert args["local_files_only"] is True


@pytest.mark.parametrize(
    ("endpoint", "expected"),
    [
        ("ollama", "qwen2.5:7b"),
        ("vllm", "qwen2_5_7b_instruct"),
    ],
)
def test_judge_model_resolves_for_active_endpoint(endpoint: str, expected: str) -> None:
    helpers = _make_helpers()
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": endpoint,
                    "_ACTIVE_LLM_JUDGE": _active_judge(),
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=_configured_models()),
    ):
        args = helpers.get_model_args("_ACTIVE_LLM_JUDGE")

    assert args["MODEL"] == expected
    assert args["model_name"] == expected
    assert args["LICENSE"] == "Apache-2.0"
    assert args["LICENSE_URL"] == (
        "https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/main/LICENSE"
    )
    assert args["USED_BY"] == ["RAGChat", "RAGChatService"]
    assert args["TOKEN_BUDGET_RESERVED_OUTPUT"] == 256


@pytest.mark.parametrize(
    ("endpoint", "expected"),
    [
        ("ollama", "qwen2.5:1.5b"),
        ("vllm", "qwen2_5_1_5b_instruct"),
    ],
)
def test_small_judge_model_spec_resolves_through_judge_selector(
    endpoint: str, expected: str
) -> None:
    helpers = _make_helpers()
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": endpoint,
                    "_ACTIVE_LLM_JUDGE": "qwen2_5_1_5b_instruct",
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=_configured_models()),
    ):
        args = helpers.get_model_args("_ACTIVE_LLM_JUDGE")

    assert args["MODEL"] == expected
    assert args["FRIENDLY_NAME"] == "Qwen2.5 1.5B Instruct (Small Judge)"
    assert args["LICENSE"] == "Apache-2.0"
    assert args["USED_BY"] == ["RAGChat", "RAGChatService"]


@pytest.mark.parametrize(
    ("endpoint", "model"),
    [
        ("ollama", "snowflake/snowflake-arctic-embed-l-v2.0"),
        ("vllm", "snowflake-embedder"),
    ],
)
def test_embedder_model_follows_endpoint_and_keeps_hf_id(
    endpoint: str, model: str
) -> None:
    helpers = _make_helpers()
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": endpoint,
                    "_ACTIVE_EMBED": "snowflake",
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=_configured_models()),
    ):
        args = helpers.get_model_args("_ACTIVE_EMBED")

    assert args["MODEL"] == model
    assert args["model_name"] == model
    assert args["hf_model_name"] == "snowflake/snowflake-arctic-embed-l-v2.0"
    assert "VLLM" not in args and "OLLAMA" not in args


def _models_with_slot_overrides() -> dict[str, Any]:
    return {
        "vllm": {
            "_VLLM": {
                "CONNECTION": {
                    "USE_TLS": False,
                    "HTTP": {"BASE_URL": "http://generic/v1"},
                    "HTTPS": {"BASE_URL": "https://generic/v1", "CERT_CHECK": True},
                },
                "REQUEST_TIMEOUT": 120.0,
                "API_KEY": "g",
            },
        },
        "m": {
            "_LLM": {"VLLM": {"MODEL": "m_vllm", "REQUEST_TIMEOUT": 300.0}},
            "_EMBED": {
                "MODEL": "hf/m",
                "VLLM": {
                    "MODEL": "m-embed",
                    "BATCH_SIZE": 8,
                    "CONNECTION": {
                        "USE_TLS": True,
                        "HTTP": {"BASE_URL": "http://embed/v1"},
                        "HTTPS": {
                            "BASE_URL": "https://embed/v1",
                            "CERT_CHECK": False,
                        },
                    },
                },
            },
        },
    }


def _patched(helpers: Helpers):
    return (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": "vllm",
                    "_ACTIVE_LLM": "m",
                    "_ACTIVE_EMBED": "m",
                }
            ),
        ),
        patch.object(
            helpers.cfg, "get_dict", return_value=_models_with_slot_overrides()
        ),
    )


def test_model_slot_overrides_generic_endpoint_values() -> None:
    helpers = _make_helpers()
    p1, p2 = _patched(helpers)
    with p1, p2:
        generic = helpers.get_active_endpoint_args()
        llm = helpers.get_active_endpoint_args("_ACTIVE_LLM")
        embed = helpers.get_active_endpoint_args("_ACTIVE_EMBED")

    assert generic["REQUEST_TIMEOUT"] == 120.0
    assert llm["REQUEST_TIMEOUT"] == 300.0
    assert llm["BASE_URL"] == "http://generic/v1" and llm["API_KEY"] == "g"
    assert "MODEL" not in llm
    assert embed["BASE_URL"] == "https://embed/v1" and embed["BATCH_SIZE"] == 8
    assert embed["TLS_ENABLED"] is True and embed["VERIFY_TLS"] is False


def test_partial_model_connection_override_does_not_inherit_global_tls() -> None:
    from Commons.Exceptions import ConfigurationError

    helpers = _make_helpers()
    models: dict[str, Any] = {
        "vllm": {
            "_VLLM": {
                "CONNECTION": {
                    "USE_TLS": True,
                    "HTTP": {"BASE_URL": "http://generic/v1"},
                    "HTTPS": {
                        "BASE_URL": "https://generic/v1",
                        "CERT_CHECK": True,
                    },
                }
            }
        },
        "m": {
            "_EMBED": {
                "MODEL": "hf/m",
                "VLLM": {
                    "CONNECTION": {"HTTP": {"BASE_URL": "http://model-specific/v1"}}
                },
            }
        },
    }
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": "vllm",
                    "_ACTIVE_EMBED": "m",
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=models),
    ):
        with pytest.raises(ConfigurationError, match="CONNECTION.USE_TLS"):
            helpers.get_active_endpoint_args("_ACTIVE_EMBED")


@pytest.mark.parametrize(
    ("use_tls", "expected_url", "expected_verify"),
    [
        (False, "http://server/v1", True),
        (True, "https://server/v1", False),
    ],
)
def test_connection_settings_select_url_and_certificate_check(
    use_tls: bool, expected_url: str, expected_verify: bool
) -> None:
    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": use_tls,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {"BASE_URL": "https://server/v1", "CERT_CHECK": False},
        }
    }

    resolved = _make_helpers().resolve_connection_args(config)

    assert resolved["BASE_URL"] == expected_url
    assert resolved["VERIFY_TLS"] is expected_verify


@pytest.mark.parametrize("use_tls", [False, True])
def test_connection_settings_reject_non_boolean_certificate_check(
    use_tls: bool,
) -> None:
    from Commons.Exceptions import ConfigurationError

    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": use_tls,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {"BASE_URL": "https://server/v1", "CERT_CHECK": "true"},
        }
    }
    with pytest.raises(ConfigurationError, match="CERT_CHECK must be True or False"):
        _make_helpers().resolve_connection_args(config)


def test_http_connection_does_not_require_or_validate_ca_bundle() -> None:
    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": False,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {"BASE_URL": "https://server/v1", "CERT_CHECK": True},
        }
    }
    helpers = _make_helpers()
    with patch.object(helpers, "_is_safe_tls_path") as guard:
        resolved = helpers.resolve_connection_args(config)
    assert resolved["VERIFY_TLS"] is True
    guard.assert_not_called()


def test_is_safe_path_uses_the_shared_path_guard() -> None:
    helpers = _make_helpers()
    path_guard = MagicMock()
    path_guard.is_safe_path.return_value = False
    helpers._path_guard = path_guard

    assert helpers.is_safe_path("outside.txt") is False
    path_guard.is_safe_path.assert_called_once_with("outside.txt")


def test_connection_settings_uses_ca_bundle_path(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    from Commons.Exceptions import ConfigurationError

    project_root = tmp_path / "project"
    project_root.mkdir()
    monkeypatch.setattr(Config_Global, "_ABSOLUTE_PATH", str(project_root))
    ca_bundle = project_root / "certs" / "ca-bundle.pem"
    ca_bundle.parent.mkdir()
    ca_bundle.write_text(
        "-----BEGIN CERTIFICATE-----\nplaceholder\n-----END CERTIFICATE-----\n",
        encoding="ascii",
    )
    helpers = _make_helpers()
    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": True,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {
                "BASE_URL": "https://server/v1",
                "CERT_CHECK": True,
                "CA_BUNDLE_PATH": str(ca_bundle),
            },
        }
    }

    resolved = helpers.resolve_connection_args(config)

    assert resolved["VERIFY_TLS"] == str(ca_bundle.resolve())

    config["CONNECTION"]["HTTPS"]["CA_BUNDLE_PATH"] = str(
        project_root / "certs" / "missing-ca-bundle.pem"
    )
    with pytest.raises(ConfigurationError, match="existing PEM bundle file"):
        helpers.resolve_connection_args(config)

    config["CONNECTION"]["HTTPS"]["CA_BUNDLE_PATH"] = ""
    with pytest.raises(ConfigurationError, match="CA_BUNDLE_PATH is required"):
        helpers.resolve_connection_args(config)


def test_connection_settings_resolves_project_relative_ca_bundle(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    project_root = tmp_path / "project"
    ca_bundle = project_root / "certs" / "caddy-root.crt"
    project_root.mkdir()
    ca_bundle.parent.mkdir(parents=True)
    ca_bundle.write_text("test certificate", encoding="ascii")
    monkeypatch.setattr(Config_Global, "_ABSOLUTE_PATH", str(project_root))
    helpers = _make_helpers()
    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": True,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {
                "BASE_URL": "https://server/v1",
                "CERT_CHECK": True,
                "CA_BUNDLE_PATH": "certs/caddy-root.crt",
            },
        }
    }

    resolved = helpers.resolve_connection_args(config)

    assert resolved["VERIFY_TLS"] == str(ca_bundle.resolve())


def test_connection_settings_rejects_ca_bundle_outside_project_root(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    project_root = tmp_path / "project"
    project_root.mkdir()
    outside_ca = tmp_path / "outside-ca.crt"
    outside_ca.write_text("test certificate", encoding="ascii")
    monkeypatch.setattr(Config_Global, "_ABSOLUTE_PATH", str(project_root))
    pretty = StubPrettyWriter()
    helpers = _make_helpers(pretty)
    config: dict[str, Any] = {
        "CONNECTION": {
            "USE_TLS": True,
            "HTTP": {"BASE_URL": "http://server/v1"},
            "HTTPS": {
                "BASE_URL": "https://server/v1",
                "CERT_CHECK": True,
                "CA_BUNDLE_PATH": str(outside_ca),
            },
        }
    }

    with pytest.raises(SystemExit):
        helpers.resolve_connection_args(config)
    assert any(call[0][0] == "E" for call in pretty.calls)


def test_connection_settings_reject_scheme_mismatch() -> None:
    from Commons.Exceptions import ConfigurationError

    with pytest.raises(ConfigurationError, match="must be a full http URL"):
        _make_helpers().resolve_connection_args(
            {
                "CONNECTION": {
                    "USE_TLS": False,
                    "HTTP": {"BASE_URL": "https://server/v1"},
                    "HTTPS": {
                        "BASE_URL": "https://server/v1",
                        "CERT_CHECK": True,
                    },
                }
            }
        )


def test_connection_settings_reject_invalid_port() -> None:
    from Commons.Exceptions import ConfigurationError

    with pytest.raises(ConfigurationError, match="HTTPS.BASE_URL is invalid"):
        _make_helpers().resolve_connection_args(
            {
                "CONNECTION": {
                    "USE_TLS": True,
                    "HTTP": {"BASE_URL": "http://server/v1"},
                    "HTTPS": {
                        "BASE_URL": "https://server:70000/v1",
                        "CERT_CHECK": True,
                    },
                }
            }
        )


# ---------------------------------------------------------------------------
# find_provider_url
# ---------------------------------------------------------------------------

_PATCH = "Helpers.Helpers.requests.get"


@pytest.mark.parametrize(
    ("level", "url", "expected"),
    [
        ("is 8100", "https://user:secret@example.test:4443/path?token=secret", True),
        ("is 8000", "https://example.test", False),
        ("ge 8101", "https://example.test", False),
        ("le 8100", "http://example.test", False),
    ],
)
def test_tls_diagnostics_respects_debug_mode_and_redacts_url(
    level: str,
    url: str,
    expected: bool,
) -> None:
    cfg = cast(Config, StubConfig())
    pretty = StubPrettyWriter()
    with patch.object(cfg, "get_str", return_value=level):
        with tls_diagnostics(cfg, cast(PrettyWriter, pretty), url, True):
            pass
    output = " ".join(str(args) for args, _ in pretty.calls)
    assert bool(output) is expected
    assert "secret" not in output
    if expected:
        assert "example.test:4443" in output
        assert "HTTPS request received a response" in output


def test_tls_diagnostics_reports_nested_verification_error_and_reraises() -> None:
    cfg = cast(Config, StubConfig())
    pretty = StubPrettyWriter()
    inner = ssl.SSLCertVerificationError(1, "verification failed")
    inner.verify_code = 20
    inner.verify_message = "unable to get local issuer certificate"
    failure = requests_lib.exceptions.SSLError(inner)
    with patch.object(cfg, "get_str", return_value="is 8100"):
        with pytest.raises(requests_lib.exceptions.SSLError) as caught:
            with tls_diagnostics(
                cfg, cast(PrettyWriter, pretty), "https://example.test", True
            ):
                raise failure
    assert caught.value is failure
    output = " ".join(str(args) for args, _ in pretty.calls)
    assert "code=20" in output
    assert "unable to get local issuer certificate" in output
    assert "HTTPS request received a response" not in output


def test_tls_diagnostics_inspects_configured_ca(tmp_path: Path) -> None:
    from datetime import datetime, timedelta, timezone
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import NameOID

    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test root")])
    now = datetime.now(timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=1))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    bundle = tmp_path / "ca.pem"
    bundle.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    cfg = cast(Config, StubConfig())
    pretty = StubPrettyWriter()
    with patch.object(cfg, "get_str", return_value="is 8100"):
        with tls_diagnostics(
            cfg, cast(PrettyWriter, pretty), "https://example.test", str(bundle)
        ):
            pass
    output = " ".join(str(args) for args, _ in pretty.calls)
    assert "test root" in output
    assert cert.fingerprint(hashes.SHA256()).hex() in output
    assert "valid:" in output


def test_tls_diagnostics_reports_invalid_ca_without_blocking_request(
    tmp_path: Path,
) -> None:
    bundle = tmp_path / "ca.pem"
    bundle.write_text("invalid", encoding="ascii")
    cfg = cast(Config, StubConfig())
    pretty = StubPrettyWriter()
    with patch.object(cfg, "get_str", return_value="is 8100"):
        with tls_diagnostics(
            cfg, cast(PrettyWriter, pretty), "https://example.test", str(bundle)
        ):
            pass
    output = " ".join(str(args) for args, _ in pretty.calls)
    assert "CA bundle inspection failed: SSLError" in output
    assert "HTTPS request received a response" in output


class TestFindProviderUrl:
    """Unit tests for Helpers.find_provider_url."""

    def test_https_probe_emits_tls_failure_without_extra_requests(self) -> None:
        pretty = StubPrettyWriter()
        h = _make_helpers(pretty)
        failure = requests_lib.exceptions.SSLError("handshake failed")
        with (
            patch.object(h.cfg, "get_str", return_value="is 8100"),
            patch(_PATCH, side_effect=[failure, _ok()]) as get,
        ):
            result = h.find_provider_url(
                base_url="https://models.test:4443/v1/chat/completions",
                probe_path="/v1/models",
                generate_path="/v1/chat/completions",
                default_port=4443,
                headers={},
                label="VLLM",
                verify=True,
            )
        output = " ".join(str(args) for args, _ in pretty.calls)
        assert "requests.exceptions.SSLError" in output
        assert "HTTPS request received a response" in output
        assert result == "https://localhost:4443/v1/chat/completions"
        assert get.call_count == 2

    def test_configured_url_works_first_try(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()

        def fake_get(url: str, **kw: Any) -> MagicMock:
            if url == "http://myhost:8000/v1/models":
                return _ok()
            raise requests_lib.ConnectionError("not this one")

        with patch(_PATCH, side_effect=fake_get):
            result = h.find_provider_url(
                base_url="http://myhost:8000/v1/chat/completions",
                probe_path="/v1/models",
                generate_path="/v1/chat/completions",
                default_port=8000,
                headers={},
                label="VLLM",
            )

        assert result == "http://myhost:8000/v1/chat/completions"

    def test_falls_back_to_localhost_same_port(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()

        def fake_get(url: str, **kw: Any) -> MagicMock:
            if url == "http://localhost:11434/api/tags":
                return _ok()
            raise requests_lib.ConnectionError("refused")

        with patch(_PATCH, side_effect=fake_get):
            result = h.find_provider_url(
                base_url="http://host.docker.internal:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        assert result == "http://localhost:11434/api/generate"

    def test_falls_back_to_default_port(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """When configured port differs, default-port fallback candidates are tried."""
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()

        def fake_get(url: str, **kw: Any) -> MagicMock:
            if url == "http://localhost:11434/api/tags":
                return _ok()
            raise requests_lib.ConnectionError("refused")

        with patch(_PATCH, side_effect=fake_get):
            result = h.find_provider_url(
                base_url="http://host.docker.internal:9999/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        assert result == "http://localhost:11434/api/generate"

    def test_returns_none_when_all_candidates_fail(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()

        with patch(_PATCH, side_effect=_fail):
            result = h.find_provider_url(
                base_url="http://host.docker.internal:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        assert result is None

    def test_no_duplicate_when_configured_host_is_localhost(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()
        tried: list[str] = []

        def fake_get(url: str, **kw: Any) -> None:
            tried.append(url)
            raise requests_lib.ConnectionError("refused")

        with patch(_PATCH, side_effect=fake_get):
            h.find_provider_url(
                base_url="http://localhost:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        assert tried.count("http://localhost:11434/api/tags") == 1

    def test_max_six_candidates_tried(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()
        tried: list[str] = []

        def fake_get(url: str, **kw: Any) -> None:
            tried.append(url)
            raise requests_lib.ConnectionError("refused")

        with patch(_PATCH, side_effect=fake_get):
            h.find_provider_url(
                base_url="http://myhost:9999/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        assert len(tried) <= 6

    def test_headers_forwarded_to_requests(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()
        captured: list[dict[str, Any]] = []

        def fake_get(
            url: str, headers: dict[str, str] | None = None, **kw: Any
        ) -> MagicMock:
            captured.append(headers or {})
            return _ok()

        custom = {"Authorization": "Bearer tok", "Content-Type": "application/json"}
        with patch(_PATCH, side_effect=fake_get):
            h.find_provider_url(
                base_url="http://localhost:8000/v1/chat/completions",
                probe_path="/v1/models",
                generate_path="/v1/chat/completions",
                default_port=8000,
                headers=custom,
                label="VLLM",
            )

        assert captured[0] == custom

    @pytest.mark.parametrize("verify", [False, "C:/certs/ca-bundle.pem"])
    def test_https_probe_forwards_certificate_check(self, verify: bool | str) -> None:
        h = _make_helpers()
        captured: list[dict[str, Any]] = []

        def fake_get(url: str, **kwargs: Any) -> MagicMock:
            captured.append({"url": url, **kwargs})
            return _ok()

        with patch(_PATCH, side_effect=fake_get):
            result = h.find_provider_url(
                base_url="https://models.example:4001/v1/chat/completions",
                probe_path="/v1/models",
                generate_path="/v1/chat/completions",
                default_port=4001,
                headers={},
                label="VLLM",
                verify=verify,
            )

        assert result == "https://models.example:4001/v1/chat/completions"
        assert captured[0]["verify"] == verify

    def test_pretty_writer_emits_ok_on_success(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        pretty = StubPrettyWriter()
        h = _make_helpers(pretty)

        with patch(_PATCH, return_value=_ok()):
            h.find_provider_url(
                base_url="http://localhost:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        messages: list[str] = [str(args[0][2]) for args in pretty.calls]
        assert any("OK" in m for m in messages)

    def test_pretty_writer_emits_failed_on_all_failures(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        pretty = StubPrettyWriter()
        h = _make_helpers(pretty)

        with patch(_PATCH, side_effect=_fail):
            h.find_provider_url(
                base_url="http://localhost:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        messages: list[str] = [str(args[0][2]) for args in pretty.calls]
        # Filter to only probe result messages (not "Trying next:" informational messages)
        probe_messages = [m for m in messages if m.startswith("Probing")]
        assert all("failed" in m for m in probe_messages)
        assert len(probe_messages) >= 1

    def test_configured_port_equals_default_no_extra_candidates(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """When configured port == default_port no extra candidates are added."""
        monkeypatch.setenv("HF_HUB_OFFLINE", "1")
        h = _make_helpers()
        tried: list[str] = []

        def fake_get(url: str, **kw: Any) -> None:
            tried.append(url)
            raise requests_lib.ConnectionError("refused")

        with patch(_PATCH, side_effect=fake_get):
            h.find_provider_url(
                base_url="http://otherhost:11434/api/generate",
                probe_path="/api/tags",
                generate_path="/api/generate",
                default_port=11434,
                headers={},
                label="OLLAMA",
            )

        # Candidates: otherhost:11434, localhost:11434, 127.0.0.1:11434, host.docker.internal:11434
        # No extra candidates for default_port (same as configured)
        assert len(tried) == 4


@pytest.mark.parametrize(
    ("endpoint", "expected"),
    [
        ("ollama", "hf_slot"),
        ("vllm", "hf_role"),
    ],
)
def test_model_hf_api_key_supersedes_global(endpoint: str, expected: str) -> None:
    helpers = _make_helpers()
    models: dict[str, Any] = {
        "m": {
            "_LLM_REWRITE_PROMPT": {
                "HF_API_KEY": "hf_role",
                "OLLAMA": {"MODEL": "m", "HF_API_KEY": "hf_slot"},
            }
        }
    }
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "_ACTIVE_ENDPOINT": endpoint,
                    "_ACTIVE_LLM_REWRITE_PROMPT": "m",
                    "_HF_API_KEY": "hf_global",
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=models),
    ):
        assert (
            helpers.get_model_args("_ACTIVE_LLM_REWRITE_PROMPT")["hf_api_key"]
            == expected
        )


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        (None, "Test_embedder_snowflake"),  # config COLLECTION / --collection
        ("MyDocs", "MyDocs_embedder_snowflake"),
        ("Test_embedder_snowflake", "Test_embedder_snowflake"),
        ("Test_embedder_bge_m3", "Test_embedder_bge_m3"),  # other embedder: left as is
        (
            "Test_snowflake",
            "Test_snowflake_embedder_snowflake",
        ),  # plain impl suffix is no embedder suffix
        ("", ""),
    ],
)
def test_embedder_collection_name(name: str | None, expected: str) -> None:
    helpers = _make_helpers()
    models: dict[str, Any] = {
        "snowflake": {"_EMBED": {}},
        "bge_m3": {"_EMBED": {}},
        "mistral": {"_LLM": {}},
    }
    with (
        patch.object(
            helpers.cfg,
            "get_str",
            side_effect=_get_str_side_effect(
                {
                    "COLLECTION": "Test",
                    "_ACTIVE_EMBED": "snowflake",
                }
            ),
        ),
        patch.object(helpers.cfg, "get_dict", return_value=models),
    ):
        assert helpers.embedder_collection_name(name) == expected


def test_active_embedder_collections(tmp_path: Path) -> None:
    for d in (
        "Test_embedder_snowflake",
        "Docs_embedder_snowflake",
        "Test_embedder_bge_m3",
        "Test_embedder_snowflake_ChatContext",
        ".hidden_embedder_snowflake",
        "Legacy_snowflake",
        "Legacy",
    ):
        (tmp_path / d).mkdir()
    (tmp_path / "file_embedder_snowflake").write_text("x")
    helpers = _make_helpers()
    with patch.object(
        helpers.cfg,
        "get_str",
        side_effect=_get_str_side_effect(
            {
                "_ACTIVE_EMBED": "snowflake",
                "_CHROMA_DB_DIR": str(tmp_path),
            }
        ),
    ):
        assert helpers.active_embedder_collections() == [
            "Docs_embedder_snowflake",
            "Test_embedder_snowflake",
        ]


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Test_embedder_snowflake", "Test"),
        ("Test_embedder_bge_m3", "Test"),
        ("Test", "Test"),
        ("Test_Second_embedder_snowflake", "Test_Second"),
        ("Test_snowflake", "Test_snowflake"),
        ("Test_embedder_mistral", "Test_embedder_mistral"),
    ],
)
def test_base_collection_name(name: str, expected: str) -> None:
    helpers = _make_helpers()
    models: dict[str, Any] = {
        "snowflake": {"_EMBED": {}},
        "bge_m3": {"_EMBED": {}},
        "mistral": {"_LLM": {}},
    }
    with patch.object(helpers.cfg, "get_dict", return_value=models):
        assert helpers.base_collection_name(name) == expected


def test_history_key_is_shared_across_embedders() -> None:
    from Gui.HistoryManager import HistoryManager

    assert HistoryManager.key("Test_embedder_snowflake", "MyChat") == "Test_MyChat"
    assert HistoryManager.key("Test_embedder_bge_m3", "MyChat") == "Test_MyChat"
    assert HistoryManager.key("Test", "MyChat") == "Test_MyChat"
