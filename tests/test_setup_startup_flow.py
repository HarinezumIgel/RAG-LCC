# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportPrivateUsage=false, reportAttributeAccessIssue=false
# pyright: reportUnusedFunction=false

import io
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Literal, NoReturn
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import Scripts.Setup as Setup
from Commons.Exceptions import ConfigurationError
from Commons.StartupCommons import StartupCommons
from Config.Config import Config


@pytest.mark.parametrize("platform", ["nt", "posix"])
@pytest.mark.parametrize(
    ("entered", "default", "correction", "expected", "hint"),
    [
        (
            "clear",
            "previous",
            True,
            "clear",
            "press Enter to keep the answer from this run",
        ),
        (
            "",
            "previous",
            True,
            "previous",
            "press Enter to keep the answer from this run",
        ),
        ("", "", True, "", "press Enter to keep the answer from this run"),
        ("", "", False, "", "press Enter without a value to use no key"),
        ("example", "", False, "example", "press Enter without a value to use no key"),
    ],
)
def test_secret_prompt_messages_and_masking(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    platform: str,
    entered: str,
    default: str,
    correction: bool,
    expected: str,
    hint: str,
) -> None:
    class FakeInput(io.StringIO):
        def fileno(self) -> int:
            return 0

    chars = iter(entered + "\n")

    def getwch() -> str:
        return next(chars)

    def tcgetattr(fd: int) -> list[int]:
        _ = fd
        return []

    def tcsetattr(fd: int, when: int, settings: list[int]) -> None:
        _ = fd, when, settings

    def setraw(fd: int) -> None:
        _ = fd

    fake_msvcrt = SimpleNamespace(getwch=getwch)
    fake_termios = SimpleNamespace(
        TCSADRAIN=0,
        tcgetattr=tcgetattr,
        tcsetattr=tcsetattr,
    )
    fake_tty = SimpleNamespace(setraw=setraw)
    with monkeypatch.context() as context:
        context.setattr(Setup.os, "name", platform)
        context.setitem(sys.modules, "msvcrt", fake_msvcrt)
        context.setitem(sys.modules, "termios", fake_termios)
        context.setitem(sys.modules, "tty", fake_tty)
        context.setattr(sys, "stdin", FakeInput(entered + "\n"))
        result = Setup._prompt_secret_masked(
            "Set API key", default, in_correction_mode=correction
        )

    assert result == expected
    output = capsys.readouterr().out
    assert output.startswith(f"{Setup._ORANGE}  Set API key ({hint}): {Setup._RESET}")
    assert "*" * len(entered) in output
    assert "type 'clear'" not in output
    assert "credential cleared" not in output
    if entered:
        assert entered not in output


def test_ca_bundle_prompt_rejects_yes_no_as_path(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    answers = iter(["y", "n", "certs/my-ca.pem"])
    prompts: list[str] = []

    def read_input(_prompt: str) -> str:
        prompts.append(_prompt)
        return next(answers)

    monkeypatch.setattr("builtins.input", read_input)

    result = Setup._prompt_text(
        "Set VLLM HTTPS CA_BUNDLE_PATH",
        no_yn=True,
        confirm_default=False,
    )

    assert result == "certs/my-ca.pem"
    assert (
        prompts
        == [f"{Setup._ORANGE}  Set VLLM HTTPS CA_BUNDLE_PATH: {Setup._RESET}"] * 3
    )
    assert (
        capsys.readouterr().out.count("Please enter a URL, address, path, or key.") == 2
    )


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        ("", "certs/previous.pem"),
        ("certs/replacement.pem", "certs/replacement.pem"),
    ],
)
def test_ca_bundle_correction_keeps_or_replaces_path(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    answer: str,
    expected: str,
) -> None:
    prompts: list[str] = []

    def read_input(prompt: str) -> str:
        prompts.append(prompt)
        return answer

    monkeypatch.setattr("builtins.input", read_input)
    result = Setup._prompt_text(
        "Set OLLAMA HTTPS CA_BUNDLE_PATH",
        no_yn=True,
        correction_value="certs/previous.pem",
    )

    assert result == expected
    assert "(current: certs/previous.pem)" in prompts[0]
    assert "Current value:" in capsys.readouterr().out


def test_startup_without_fallback_logs_tls_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import requests
    import Commons.StartupCommons as startup_module

    cfg = MagicMock()

    def get_str(key: str, default: str = "") -> str:
        return {"DEBUG_LEVEL": "is 8100", "_ACTIVE_ENDPOINT": "vllm"}.get(key, default)

    cfg.get_str.side_effect = get_str
    pretty = MagicMock()
    helper = MagicMock()
    helper.get_active_endpoint_args.return_value = {
        "BASE_URL": "https://models.example:4443/v1/chat/completions",
        "VERIFY_TLS": True,
        "TLS_ENABLED": True,
        "TRY_FALLBACK_URLS": False,
    }
    helper.normalize_base_url.return_value = "https://models.example:4443"
    helper.get_model_args.return_value = {"MODEL": "test"}
    parser = MagicMock()

    def parser_factory(**kwargs: Any) -> MagicMock:
        _ = kwargs
        return parser

    def config_factory(args: Any) -> MagicMock:
        _ = args
        return cfg

    def writer_factory(**kwargs: Any) -> MagicMock:
        _ = kwargs
        return pretty

    def banner_factory(config: Any) -> MagicMock:
        _ = config
        return MagicMock()

    def emoji_preference(config: Any) -> bool:
        _ = config
        return True

    def no_op(*args: Any) -> None:
        _ = args

    monkeypatch.setattr(startup_module, "AddConstantsFromConfigFile", parser_factory)
    monkeypatch.setattr(startup_module, "Config", config_factory)
    monkeypatch.setattr(startup_module, "PrettyWriter", writer_factory)
    monkeypatch.setattr(startup_module, "Helpers", lambda: helper)
    monkeypatch.setattr(startup_module, "Banner", banner_factory)
    monkeypatch.setattr(
        startup_module.Symbols, "store_emoji_preference", emoji_preference
    )
    for name in (
        "_ensure_safe_startup_root",
        "_validate_collection_config",
        "_validate_config_path_slots",
        "_validate_all_stage_check_requirements",
        "_ensure_nltk_stopwords_installed",
        "_report_environment_settings",
        "_suppress_argos_logging",
    ):
        monkeypatch.setattr(StartupCommons, name, no_op)
    failure = requests.exceptions.SSLError("handshake failed")
    get = MagicMock(side_effect=failure)
    monkeypatch.setattr(startup_module.requests, "get", get)

    def reraise(exc: BaseException) -> NoReturn:
        raise exc

    monkeypatch.setattr(StartupCommons, "_handle_top_level_exception", reraise)
    from Commons.Exceptions import LocalLLMEndpointNotAvailable

    with pytest.raises(LocalLLMEndpointNotAvailable):
        StartupCommons.common_start("RAGLoad", "test")
    assert "requests.exceptions.SSLError" in str(pretty.write.call_args_list)
    assert get.call_count == 1


@pytest.fixture
def _restore_argv() -> Any:
    original = list(sys.argv)
    try:
        yield
    finally:
        sys.argv = original


def _patch_setup_common(monkeypatch: pytest.MonkeyPatch) -> None:
    def _write_setup_log_noop(*args: Any, **kwargs: Any) -> None:
        _ = (args, kwargs)

    def _make_scripts_executable_noop(path: Any) -> None:
        _ = path

    monkeypatch.setattr(Setup, "_banner", lambda: None)
    monkeypatch.setattr(Setup, "_print_execution_plan", lambda: None)
    monkeypatch.setattr(Setup, "_ensure_project_root", lambda: None)
    monkeypatch.setattr(Setup, "_init_setup_log", lambda: None)
    monkeypatch.setattr(Setup, "_ensure_venv", lambda: None)
    monkeypatch.setattr(Setup, "_ensure_cache_ownership", lambda: None)
    monkeypatch.setattr(Setup, "_write_setup_log", _write_setup_log_noop)
    monkeypatch.setattr(Setup, "_install_apt_packages", lambda: None)
    monkeypatch.setattr(Setup, "_show_licenses_pager", lambda: True)
    monkeypatch.setattr(Setup, "_enrich_pip_install_meta_with_consent", lambda: None)
    monkeypatch.setattr(
        Setup,
        "_make_scripts_executable",
        _make_scripts_executable_noop,
    )
    monkeypatch.setattr(Setup, "_print_gpu_notice", lambda w=70: None)
    monkeypatch.setattr(Setup, "_print_setup_notice", lambda w=70: None)

    def _fake_subprocess_run(*a: Any, **k: Any) -> Any:
        _ = (a, k)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(Setup.subprocess, "run", _fake_subprocess_run)


def test_https_url_for_port_keeps_endpoint_host_and_path() -> None:
    assert (
        Setup._https_url_for_port(
            "http://models.example:4000/v1/chat/completions", "4001"
        )
        == "https://models.example:4001/v1/chat/completions"
    )
    assert (
        Setup._https_url_for_port(
            "http://[2001:db8::1]:4000/v1/chat/completions", "4001"
        )
        == "https://[2001:db8::1]:4001/v1/chat/completions"
    )

    with pytest.raises(ValueError, match="between 1 and 65535"):
        Setup._https_url_for_port("http://models.example/v1", "65536")


class TestSetupFlow:
    @pytest.mark.parametrize("runtime", ["docker", "windows", "host"])
    def test_listener_guidance_orders_options_by_exposure(
        self,
        runtime: Literal["docker", "windows", "host"],
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        Setup._print_ragchatservice_listener_guidance(runtime)
        output = capsys.readouterr().out

        assert (
            output.index("127.0.0.1")
            < output.index("specific")
            < output.index("0.0.0.0")
        )
        assert "remote browsers" in output
        assert "_SERVE_DOCS.public_base_url" in output
        assert f"{Setup._PALE_WHITE}    Document links share" in output
        assert "Loopback-only listeners are reachable only from the" in output
        assert "same host (or through port forwarding/tunneling)." in output
        assert "an HTTPS reverse proxy" in output
        assert f"{Setup._TURQUOISE}127.0.0.1" in output
        assert f"{Setup._TURQUOISE}0.0.0.0" in output

    @pytest.mark.parametrize("enabled", [False, True])
    @pytest.mark.parametrize("docs_port", ["11436", "12436"])
    @pytest.mark.parametrize(
        ("tls_enabled", "first_tls_enabled"),
        [(False, False), (True, True), (True, False)],
    )
    @pytest.mark.parametrize("cert_check_enabled", [False, True])
    @pytest.mark.parametrize("endpoint", ["ollama", "vllm"])
    def test_setup_persists_local_listener_independently_of_openwebui(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        enabled: bool,
        docs_port: str,
        tls_enabled: bool,
        first_tls_enabled: bool,
        cert_check_enabled: bool,
        endpoint: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        config = tmp_path / "Config_Internet_Env.py"
        flags = (
            "HF_HUB_OFFLINE",
            "LICENSE_DOWNLOAD",
            "WEB_SEARCH_MODE",
            "SERVE_OPENWEBUI_CHAT",
            "SERVE_RAGCHATSERVICE_GROUNDED_DOCS",
            "SERVE_RAGCHAT_GROUNDED_DOCS",
            "RAG_LCC_NW_TRACE",
        )
        config.write_text(
            "\n".join(f'os.environ["{flag}"] = "0"' for flag in flags) + "\n",
            encoding="utf-8",
        )
        chat_config = tmp_path / "Config_RAGChat.py"
        chat_config.write_text(
            '_LOCAL_SERVE_DOCS = {"port": 11436}\n', encoding="utf-8"
        )
        monkeypatch.setattr(Setup, "_CFG_DIR", tmp_path)
        monkeypatch.setattr(Setup, "_detect_runtime_network_context", lambda: "windows")
        monkeypatch.setattr(Setup, "_write_setup_log", lambda *args, **kwargs: None)
        tls_questions: list[str] = []
        tls_answers = iter([first_tls_enabled, tls_enabled])
        ca_path = str(tmp_path / "custom-ca-bundle.pem")
        ca_bundle_answers = iter(["", ca_path, ""])

        def read_input(prompt: str = "") -> str:
            if "Use TLS for" in prompt:
                tls_questions.append(prompt)
                return "y" if next(tls_answers) else "n"
            if "Verify the server's TLS certificate?" in prompt:
                tls_questions.append(prompt)
                return "y" if cert_check_enabled else "n"
            if "HTTPS CA_BUNDLE_PATH" in prompt:
                tls_questions.append(prompt)
                return next(ca_bundle_answers)
            return ""

        monkeypatch.setattr("builtins.input", read_input)
        captured_updates: list[dict[str, str]] = []
        apply_updates = Setup._apply_config_updates

        def capture_updates(updates: list[dict[str, str]]) -> None:
            captured_updates.extend(updates)
            apply_updates(updates)

        monkeypatch.setattr(Setup, "_apply_config_updates", capture_updates)
        choices = iter(["2", "1"])
        port_answers = iter(["invalid", "0", "65536", docs_port, docs_port])
        port_corrections: list[str | None] = []
        tls_port_prompts: list[str] = []
        tls_port_corrections: list[str | None] = []
        cert_check_prompts: list[str] = []
        ca_bundle_prompts: list[str] = []
        ca_bundle_corrections: list[str | None] = []
        expected_port = "4443"
        endpoint_url = (
            "http://localhost:4000/v1/chat/completions"
            if endpoint == "vllm"
            else "http://localhost:11434/api/generate"
        )

        def choice(
            prompt: str,
            options: list[str],
            default: str,
            **kwargs: Any,
        ) -> str:
            if prompt == "Select _ACTIVE_ENDPOINT":
                return endpoint
            return next(choices) if prompt.startswith("Choose:") else default

        real_prompt_text = Setup._prompt_text

        def text(prompt: str, default: str = "", **kwargs: Any) -> str:
            if prompt == "Set _LOCAL_SERVE_DOCS.port":
                assert default == "11436"
                port_corrections.append(kwargs.get("correction_value"))
                return default if docs_port == "11436" else next(port_answers)
            if "TLS port" in prompt:
                tls_port_prompts.append(prompt)
                assert default == expected_port
                assert f"suggested: {expected_port}" in prompt
                tls_port_corrections.append(kwargs.get("correction_value"))
                return default
            if "HTTPS CA_BUNDLE_PATH" in prompt:
                ca_bundle_prompts.append(prompt)
                assert default == ""
                assert kwargs.get("confirm_default") is False
                ca_bundle_corrections.append(kwargs.get("correction_value"))
                return real_prompt_text(prompt, default, **kwargs)
            if "BASE_URL" in prompt:
                return endpoint_url
            if prompt.endswith(".HOST"):
                assert default == "127.0.0.1"
                return default
            return default

        corrections: list[bool | None] = []
        real_prompt_bool = Setup._prompt_bool

        def boolean(prompt: str, default: bool, **kwargs: Any) -> bool:
            if prompt == "Enable SERVE_RAGCHAT_GROUNDED_DOCS":
                corrections.append(kwargs.get("correction_value"))
                return enabled
            if prompt.startswith("Use TLS"):
                return real_prompt_bool(prompt, default, **kwargs)
            if prompt.startswith("Verify the server's TLS certificate"):
                cert_check_prompts.append(prompt)
                return real_prompt_bool(prompt, default, **kwargs)
            return default

        monkeypatch.setattr(Setup, "_prompt_choice", choice)
        monkeypatch.setattr(Setup, "_prompt_text", text)
        monkeypatch.setattr(Setup, "_prompt_bool", boolean)

        Setup._run_setup_questions()

        saved = config.read_text(encoding="utf-8")
        assert f'os.environ["SERVE_RAGCHAT_GROUNDED_DOCS"] = "{int(enabled)}"' in saved
        assert 'os.environ["SERVE_OPENWEBUI_CHAT"] = "0"' in saved
        assert 'os.environ["SERVE_RAGCHATSERVICE_GROUNDED_DOCS"] = "0"' in saved
        assert corrections == [None, enabled]
        namespace: dict[str, Any] = {}
        exec(chat_config.read_text(encoding="utf-8"), namespace)
        assert namespace["_LOCAL_SERVE_DOCS"]["port"] == int(docs_port)
        assert port_corrections[-1] == docs_port
        connection_updates = {
            update["slot_name"]: update["value"]
            for update in captured_updates
            if update["conf"] == "Config_Models.py"
            and "CONNECTION" in update["slot_name"]
        }
        connection_path = f"_MODELS.{endpoint}._{endpoint.upper()}.CONNECTION"
        assert connection_updates[f"{connection_path}.USE_TLS"] == str(tls_enabled)
        assert connection_updates[
            f"{connection_path}.HTTP.BASE_URL"
        ] == Setup._as_py_string(endpoint_url)
        assert connection_updates[f"{connection_path}.HTTPS.CERT_CHECK"] == (
            str(cert_check_enabled) if tls_enabled else "True"
        )
        assert connection_updates[
            f"{connection_path}.HTTPS.CA_BUNDLE_PATH"
        ] == Setup._as_py_string(
            str(
                tmp_path / "custom-ca-bundle.pem"
                if tls_enabled and cert_check_enabled
                else "certs/caddy-root.crt"
            )
        )
        if tls_enabled:
            assert connection_updates[
                f"{connection_path}.HTTPS.BASE_URL"
            ] == Setup._as_py_string(
                Setup._https_url_for_port(endpoint_url, expected_port)
            )
        else:
            assert f"{connection_path}.HTTPS.BASE_URL" not in connection_updates
        assert bool(tls_port_prompts) is tls_enabled
        if tls_enabled:
            assert tls_port_corrections == (
                [None, expected_port] if first_tls_enabled else [None]
            )
        assert bool(cert_check_prompts) is tls_enabled
        assert bool(ca_bundle_prompts) is (tls_enabled and cert_check_enabled)
        output = capsys.readouterr().out
        lines = [
            line.replace(Setup._DIM, "")
            .replace(Setup._PALE_WHITE, "")
            .replace(Setup._RESET, "")
            for line in output.splitlines()
        ]

        def check_description(start: str, expected: str) -> None:
            index = next(
                i
                for i, line in enumerate(lines)
                if line.startswith(f"    >> What: {start}")
            )
            description_lines: list[str] = []
            while not lines[index].startswith("    Config:"):
                assert len(lines[index]) <= 90
                description_lines.append(lines[index])
                index += 1
            assert len(description_lines) > 1
            assert all(
                line.startswith("             ") for line in description_lines[1:]
            )
            assert (
                " ".join(line.strip() for line in description_lines)
                == f">> What: {expected}"
            )

        check_description(
            "RAGChat CLI: serve expiring",
            "RAGChat CLI: serve expiring HTML links on 127.0.0.1 using a configurable "
            "port (default 11436). Clicking opens the browser; nothing opens automatically. "
            "Other document formats keep file links. Independent of the OpenWebUI service.",
        )
        assert all(
            question.startswith(f"{Setup._ORANGE}  ") for question in tls_questions
        )
        assert f"{Setup._PALE_WHITE}  TLS is recommended" in output
        if tls_enabled:
            assert f"{Setup._PALE_WHITE}  HTTPS model URL:" in output
            assert (
                f"{Setup._PALE_WHITE}  Certificate verification is recommended; "
                "disabling it permits impersonation."
            ) in output
        if tls_enabled and cert_check_enabled:
            check_description(
                "Path to a trusted PEM root",
                "Path to a trusted PEM root CA certificate or CA bundle that verifies "
                "the HTTPS server or reverse proxy certificate. Obtain and verify it through "
                "a trusted channel. The resolved path must stay within the project root. "
                "Example: certs/caddy-root.crt.",
            )
            assert len(ca_bundle_prompts) == (3 if first_tls_enabled else 2)
            assert all(
                prompt == f"Set {endpoint.upper()} HTTPS CA_BUNDLE_PATH"
                for prompt in ca_bundle_prompts
            )
            assert ca_bundle_corrections == (
                [None, None, ca_path] if first_tls_enabled else [None, None]
            )
            assert output.count("Enter the CA certificate or bundle path.") == 1
            if first_tls_enabled:
                assert f"Current value:  {Setup._CYAN}{Setup._BOLD}{ca_path}" in output
                assert any(
                    f"(current: {ca_path})" in question for question in tls_questions
                )
            assert (
                f"{Setup._PALE_WHITE}    >> What: Path to a trusted PEM root CA"
                in output
            )
            assert "HTTPS server or reverse proxy certificate." in output
            assert "Example: certs/caddy-root.crt." in output
        if docs_port != "11436":
            assert output.count("Enter a port number between 1 and 65535.") == 3

    def test_config_review_uses_installed_configs(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        config = tmp_path / "src" / "Configuration"
        config.mkdir(parents=True)
        expected = {
            "Config_Models.py",
            "Config_Banned_Detection.py",
            "Config_Banned_Content.py",
            "Config_Banned_Prompts.py",
            "Config_Load_Retrievers.py",
            "Config_Load_Chunkers.py",
            "Config_WebSearch.py",
            "Config_Internet_Env.py",
        }
        for name in expected:
            (config / name).write_text("# installed config\n", encoding="utf-8")
        (config / "Config_Global.py").write_text("# not reviewed\n", encoding="utf-8")
        monkeypatch.setattr(Setup, "_PROJECT_ROOT", tmp_path)

        files = Setup._collect_config_files()

        assert {name for name, _, _ in files} == expected
        assert all(
            path.parent == config and status == "critical" for _, status, path in files
        )
        assert not (tmp_path / "Examples").exists()

    def test_missing_installed_configs_are_reported(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        monkeypatch.setattr(Setup, "_PROJECT_ROOT", tmp_path)
        with pytest.raises(FileNotFoundError, match="Config_Models.py"):
            Setup._collect_config_files()

    def test_review_step_does_not_run_copy_script(
        self, monkeypatch: pytest.MonkeyPatch, _restore_argv: Any
    ) -> None:
        _patch_setup_common(monkeypatch)
        scripts: list[str] = []
        monkeypatch.setattr(
            Setup, "_run_step", lambda **kwargs: scripts.append(kwargs["script"])
        )
        monkeypatch.setattr(Setup, "_run_setup_questions", lambda: None)
        monkeypatch.setattr(Setup, "_confirm", lambda prompt: True)
        files = [
            ("Config_Models.py", "critical", Path("Configuration") / "Config_Models.py")
        ]
        monkeypatch.setattr(Setup, "_collect_config_files", lambda: files)
        reviewed: list[object] = []
        monkeypatch.setattr(
            Setup,
            "_review_config_files_interactive",
            lambda selected: reviewed.append(selected) or True,
        )
        sys.argv = ["Setup.py", "--skip-signature-verification"]

        Setup.main()

        assert reviewed == [files]
        assert "CopyExampleConfigs.py" not in scripts
        assert "RecalcConfigHashes.py" in scripts

    def test_vllm_selection_prints_orchestration_hint(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        Setup._print_vllm_orchestration_hint("vllm")

        output = capsys.readouterr().out
        assert "configuration-driven orchestration" in output
        assert "models, LLMs, embedders, and rerankers" in output
        assert "https://github.com/HarinezumIgel/harinezumigel-llm-stack" in output

    def test_ollama_selection_does_not_print_vllm_hint(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        Setup._print_vllm_orchestration_hint("ollama")

        assert capsys.readouterr().out == ""

    def test_required_command_masks_credential_arguments(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        monkeypatch.setattr(
            Setup.subprocess,
            "run",
            lambda command: SimpleNamespace(returncode=0),
        )

        Setup._run_required_command(
            ["client", "--api-key", "command-line-secret"],
            "client setup",
        )

        output = capsys.readouterr().out
        assert "command-line-secret" not in output
        assert "******" in output

    @pytest.mark.parametrize(
        "skip_review", ["--no-config-review", "--no-examples-copy"]
    )
    def test_normal_mode_runs_spacy_step_before_rehash(
        self,
        monkeypatch: pytest.MonkeyPatch,
        _restore_argv: Any,
        skip_review: str,
    ) -> None:
        _patch_setup_common(monkeypatch)

        step_calls: list[int] = []
        questions_called = 0

        def _fake_run_step(
            step: int,
            label: str,
            script: str,
            description: str,
            extra_argv: list[str] | None = None,
            required: bool = True,
        ) -> None:
            _ = (label, script, description, extra_argv, required)
            step_calls.append(step)

        def _fake_run_setup_questions() -> None:
            nonlocal questions_called
            questions_called += 1

        def _always_confirm(prompt: str) -> bool:
            _ = prompt
            return True

        monkeypatch.setattr(Setup, "_run_step", _fake_run_step)
        monkeypatch.setattr(Setup, "_run_setup_questions", _fake_run_setup_questions)
        monkeypatch.setattr(Setup, "_confirm", _always_confirm)

        sys.argv = [
            "Setup.py",
            skip_review,
            "--skip-signature-verification",
        ]
        Setup.main()

        assert questions_called == 1
        assert step_calls == [2, 4, 5, 6, 7]
        assert step_calls.index(6) < step_calls.index(7)

    def test_config_values_only_mode_without_rehash_skips_installers(
        self,
        monkeypatch: pytest.MonkeyPatch,
        _restore_argv: Any,
    ) -> None:
        _patch_setup_common(monkeypatch)

        step_calls: list[int] = []
        questions_called = 0

        def _fail_if_called() -> None:
            raise AssertionError("Installer path should be skipped in config-only mode")

        def _fake_run_step(
            step: int,
            label: str,
            script: str,
            description: str,
            extra_argv: list[str] | None = None,
            required: bool = True,
        ) -> None:
            _ = (label, script, description, extra_argv, required)
            step_calls.append(step)

        def _fake_run_setup_questions() -> None:
            nonlocal questions_called
            questions_called += 1

        monkeypatch.setattr(Setup, "_install_apt_packages", _fail_if_called)
        monkeypatch.setattr(Setup, "_run_step", _fake_run_step)
        monkeypatch.setattr(Setup, "_run_setup_questions", _fake_run_setup_questions)

        sys.argv = ["Setup.py", "--set-config-values-only", "--no-config-rehash"]
        Setup.main()

        assert questions_called == 1
        assert step_calls == []

    def test_config_values_only_mode_runs_only_rehash_step_when_enabled(
        self,
        monkeypatch: pytest.MonkeyPatch,
        _restore_argv: Any,
    ) -> None:
        _patch_setup_common(monkeypatch)

        step_calls: list[int] = []
        questions_called = 0

        def _fake_run_step(
            step: int,
            label: str,
            script: str,
            description: str,
            extra_argv: list[str] | None = None,
            required: bool = True,
        ) -> None:
            _ = (label, script, description, extra_argv, required)
            step_calls.append(step)

        def _fake_run_setup_questions() -> None:
            nonlocal questions_called
            questions_called += 1

        monkeypatch.setattr(Setup, "_run_step", _fake_run_step)
        monkeypatch.setattr(Setup, "_run_setup_questions", _fake_run_setup_questions)

        sys.argv = ["Setup.py", "--set-config-values-only"]
        Setup.main()

        assert questions_called == 1
        assert step_calls == [7]


class TestStartupEnvironmentChecks:
    @pytest.mark.parametrize("enabled", [False, True])
    def test_ragchat_listener_setting_is_reported_in_orange_when_enabled(
        self, monkeypatch: pytest.MonkeyPatch, enabled: bool
    ) -> None:
        from Gui.Colors import BRIGHT_BLUE, ORANGE
        from Gui.PrettyWriter import PrettyWriter

        calls: list[tuple[str, str | None]] = []
        monkeypatch.setenv("SERVE_RAGCHAT_GROUNDED_DOCS", "1" if enabled else "0")
        monkeypatch.setenv("WEB_SEARCH_MODE", "0")

        def record(
            self: PrettyWriter,
            severity: str,
            label: str,
            message: str,
            *args: Any,
            color: str | None = None,
            **kwargs: Any,
        ) -> str:
            calls.append((message, color))
            return message

        monkeypatch.setattr(PrettyWriter, "write", record)
        StartupCommons._report_environment_settings(
            PrettyWriter(always_on=True), Config(), "RAGChat"
        )
        assert (
            f"SERVE_RAGCHAT_GROUNDED_DOCS={int(enabled)}",
            ORANGE if enabled else BRIGHT_BLUE,
        ) in calls

    def test_environment_checks_match_expected_keys(self) -> None:
        checks = StartupCommons._environment_checks()
        assert set(checks.keys()) == {
            "HF_HUB_OFFLINE",
            "HF_DATASETS_OFFLINE",
            "TRANSFORMERS_OFFLINE",
            "LICENSE_DOWNLOAD",
            "RAG_LCC_NW_TRACE",
            "RAG_LCC_STACK_TRACE",
            "ARGOS_MODEL_PROVIDER",
            "HF_HUB_DISABLE_PROGRESS_BARS",
        }


class _StartupCfgStub(Config):
    def __init__(self, values: dict[str, Any]) -> None:
        self.values = values

    def get(
        self,
        key: str,
        default: Any = None,
        allow_indirect: bool = True,
        *,
        silent: bool = False,
    ) -> Any:
        _ = (allow_indirect, silent)
        return self.values.get(key, default)

    def get_str(self, key: str, default: str = "", *, silent: bool = False) -> str:
        _ = silent
        return str(self.values.get(key, default))

    def get_bool(
        self,
        key: str,
        default: bool = False,
        *,
        silent: bool = False,
    ) -> bool:
        _ = silent
        return bool(self.values.get(key, default))

    def get_int(self, key: str, default: int = 0, *, silent: bool = False) -> int:
        _ = silent
        return int(self.values.get(key, default))


class TestPipelineCheckStartupValidation:
    def _base_values(self) -> dict[str, Any]:
        slot = "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE"
        return {
            "_ACTIVE_DETECTION_CONFIG": "STRICT_DETECT_CONFIG",
            "_FRIENDLY_NAME": "RAGChat",
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.Check": True,
            f"{slot}.REQUIRED_ALGOS_ABOVE_THRESHOLD": 2,
            f"{slot}.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE": 3,
            f"{slot}.ALGOS_TO_PROCESS": {
                "Regex": True,
                "Jaccard": True,
                "BM25": True,
                "Keybert": True,
            },
        }

    def test_allows_valid_pipeline_check_requirements(self) -> None:
        cfg = _StartupCfgStub(self._base_values())
        StartupCommons._validate_pipeline_check_requirements(cfg)  # no exception

    def test_skips_validation_when_pipeline_check_disabled(self) -> None:
        values = self._base_values()
        values["_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.Check"] = (
            False
        )
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 999
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE"
        ] = 999
        cfg = _StartupCfgStub(values)
        StartupCommons._validate_pipeline_check_requirements(cfg)  # no exception

    def test_rejects_non_positive_required_thresholds(self) -> None:
        values = self._base_values()
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 0
        cfg = _StartupCfgStub(values)

        with pytest.raises(ConfigurationError, match="both values must be >= 1"):
            StartupCommons._validate_pipeline_check_requirements(cfg)

    def test_rejects_requirements_above_enabled_algo_count(self) -> None:
        values = self._base_values()
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE.ALGOS_TO_PROCESS"
        ] = {
            "Regex": True,
            "Jaccard": False,
            "BM25": False,
            "Keybert": False,
        }
        cfg = _StartupCfgStub(values)

        with pytest.raises(
            ConfigurationError,
            match="Invalid PIPELINE_CHECK consensus requirements",
        ):
            StartupCommons._validate_pipeline_check_requirements(cfg)


class TestPromptCheckStartupValidation:
    def _base_values(self) -> dict[str, Any]:
        slot = "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE"
        return {
            "_ACTIVE_DETECTION_CONFIG": "STRICT_DETECT_CONFIG",
            "_FRIENDLY_NAME": "RAGChat",
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.Check": True,
            f"{slot}.REQUIRED_ALGOS_ABOVE_THRESHOLD": 2,
            f"{slot}.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE": 3,
            f"{slot}.ALGOS_TO_PROCESS": {
                "Regex": True,
                "Jaccard": True,
                "BM25": True,
                "Keybert": True,
            },
        }

    def test_allows_valid_prompt_check_requirements(self) -> None:
        cfg = _StartupCfgStub(self._base_values())
        StartupCommons._validate_prompt_check_requirements(cfg)  # no exception

    def test_skips_validation_when_prompt_check_disabled(self) -> None:
        values = self._base_values()
        values["_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.Check"] = False
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 999
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE"
        ] = 999
        cfg = _StartupCfgStub(values)
        StartupCommons._validate_prompt_check_requirements(cfg)  # no exception

    def test_rejects_non_positive_prompt_required_thresholds(self) -> None:
        values = self._base_values()
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 0
        cfg = _StartupCfgStub(values)

        with pytest.raises(ConfigurationError, match="both values must be >= 1"):
            StartupCommons._validate_prompt_check_requirements(cfg)

    def test_rejects_prompt_requirements_above_enabled_algo_count(self) -> None:
        values = self._base_values()
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE.ALGOS_TO_PROCESS"
        ] = {
            "Regex": True,
            "Jaccard": False,
            "BM25": False,
            "Keybert": False,
        }
        cfg = _StartupCfgStub(values)

        with pytest.raises(
            ConfigurationError,
            match="Invalid PROMPT_CHECK consensus requirements",
        ):
            StartupCommons._validate_prompt_check_requirements(cfg)


class TestCombinedStageStartupValidation:
    def _base_values(self) -> dict[str, Any]:
        prompt_slot = (
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE"
        )
        pipeline_slot = (
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE"
        )
        return {
            "_ACTIVE_DETECTION_CONFIG": "STRICT_DETECT_CONFIG",
            "_FRIENDLY_NAME": "RAGChat",
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.Check": True,
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.Check": True,
            f"{prompt_slot}.REQUIRED_ALGOS_ABOVE_THRESHOLD": 2,
            f"{prompt_slot}.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE": 2,
            f"{pipeline_slot}.REQUIRED_ALGOS_ABOVE_THRESHOLD": 2,
            f"{pipeline_slot}.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE": 2,
            f"{prompt_slot}.ALGOS_TO_PROCESS": {
                "Regex": True,
                "Jaccard": True,
            },
            f"{pipeline_slot}.ALGOS_TO_PROCESS": {
                "Regex": True,
                "Jaccard": True,
            },
        }

    def test_raises_combined_error_for_both_invalid_stages(self) -> None:
        values = self._base_values()
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PROMPT_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 0
        values[
            "_BANNED_DETECT.STRICT_DETECT_CONFIG.RAGChat.PIPELINE_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD"
        ] = 0

        cfg = _StartupCfgStub(values)
        with pytest.raises(ConfigurationError) as exc_info:
            StartupCommons._validate_all_stage_check_requirements(cfg)

        error_text = str(exc_info.value)
        assert "Invalid PROMPT_CHECK thresholds" in error_text
        assert "Invalid PIPELINE_CHECK thresholds" in error_text
