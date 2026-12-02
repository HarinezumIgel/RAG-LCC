# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportArgumentType=false, reportUnknownArgumentType=false, reportPrivateUsage=false, reportAttributeAccessIssue=false, reportReturnType=false
"""Tests for Config typed indirect accessors."""

import threading
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest

import Config.Config as cfg_mod


class _StubPrettyWriter:
    def write(self, *args: Any, **kwargs: Any) -> None:
        _ = (args, kwargs)
        return None


def _build_config(raw_cfg: dict[str, Any]) -> cfg_mod.Config:
    cfg = object.__new__(cfg_mod.Config)
    cfg._initialized = True
    cfg._lock = threading.RLock()
    cfg.cfg = raw_cfg
    cfg.args = {}
    cfg.pretty = _StubPrettyWriter()
    return cfg


def test_indirect_list_resolves_nested_value() -> None:
    cfg = _build_config(
        {
            "_ARGOS_DEFINITIONS": {
                "ACTIVE_LANGUAGES": ["en", "de"],
            }
        }
    )

    assert cfg.indirect_list("_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES") == ["en", "de"]


def test_indirect_dict_follows_plain_alias_chain() -> None:
    cfg = _build_config(
        {
            "_LANG_CODE_TO_NAME": {"en": "english", "de": "german"},
            "_LANG_ALIAS": "_LANG_CODE_TO_NAME",
            "_ARGOS_DEFINITIONS": {
                "LANG_CODE_TO_NAME": "_LANG_ALIAS",
            },
        }
    )

    got = cfg.indirect_dict("_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME")

    assert got == {"en": "english", "de": "german"}


def test_indirect_dict_follows_prefixed_alias_chain() -> None:
    cfg = _build_config(
        {
            "_LANG_CODE_TO_NAME": {"en": "english"},
            "_LANG_ALIAS": "$_LANG_CODE_TO_NAME",
            "_ARGOS_DEFINITIONS": {
                "LANG_CODE_TO_NAME": "_LANG_ALIAS",
            },
        }
    )

    got = cfg.indirect_dict("_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME")

    assert got == {"en": "english"}


def test_get_list_rejects_dollar_prefixed_key() -> None:
    cfg = _build_config(
        {
            "_ARGOS_DEFINITIONS": {
                "ACTIVE_LANGUAGES": ["en"],
            }
        }
    )

    with pytest.raises(TypeError, match="indirect_list"):
        cfg.get_list("$_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES")


def test_get_dict_rejects_dollar_prefixed_key() -> None:
    cfg = _build_config(
        {
            "_ARGOS_DEFINITIONS": {
                "LANG_CODE_TO_NAME": {"en": "english"},
            }
        }
    )

    with pytest.raises(TypeError, match="indirect_dict"):
        cfg.get_dict("$_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME")


def test_indirect_get_resolves_dotted_alias_target() -> None:
    cfg = _build_config(
        {
            "_SPACY": {
                "GRAPH": {
                    "spacy_model": "en_core_web_sm",
                }
            },
            "_GRAPH_INDEX": {
                "spacy_model": "$_SPACY.GRAPH.spacy_model",
            },
        }
    )

    value, slot = cfg.indirect_get("_GRAPH_INDEX.spacy_model")

    assert value == "en_core_web_sm"
    assert slot == "_SPACY.GRAPH.spacy_model"


def test_indirect_dict_resolves_dotted_alias_target() -> None:
    cfg = _build_config(
        {
            "_SPACY": {
                "REGEX": {
                    "spacy_models_by_language": {"de": "de_core_news_sm"},
                }
            },
            "_REGEX_INDEX": {
                "spacy_models_by_language": "$_SPACY.REGEX.spacy_models_by_language",
            },
        }
    )

    value = cfg.indirect_dict("_REGEX_INDEX.spacy_models_by_language")

    assert value == {"de": "de_core_news_sm"}


def test_config_global_validate_absolute_path_rejects_indirection(
    tmp_path, monkeypatch, capsys
) -> None:
    import Configuration.Config_Global as cfg_global

    alias_name = "_TEST_ABSOLUTE_PATH_ALIAS"
    alias_value = str(tmp_path)

    monkeypatch.setattr(cfg_global, alias_name, alias_value, raising=False)

    with pytest.raises(SystemExit) as exc_info:
        cfg_global.validate_absolute_path(f"${alias_name}", "unit_test", "unit_test")
    assert exc_info.value.code == 1
    assert "direct absolute path" in capsys.readouterr().err


def test_config_global_validate_absolute_path_rejects_relative_alias(
    monkeypatch,
    capsys,
) -> None:
    import Configuration.Config_Global as cfg_global

    alias_name = "_TEST_RELATIVE_PATH_ALIAS"
    monkeypatch.setattr(cfg_global, alias_name, "relative/path", raising=False)

    with pytest.raises(SystemExit) as exc_info:
        cfg_global.validate_absolute_path(f"${alias_name}", "unit_test", "unit_test")
    assert exc_info.value.code == 1
    assert "direct absolute path" in capsys.readouterr().err


@pytest.mark.parametrize("app", ["RAGChat", "RAGChatService", "RAGLoad", "DocClassify"])
def test_confidence_module_is_loaded_for_each_runtime(app, monkeypatch) -> None:
    import Configuration.Config_Confidence as confidence_config

    monkeypatch.setattr(cfg_mod.sys, "argv", [f"{app}.py"])
    cfg = object.__new__(cfg_mod.Config)
    cfg.__init__()

    assert cfg.get("_CONFIDENCE_LOGGING") == confidence_config._CONFIDENCE_LOGGING
    assert cfg.get("_QUALITY_CONFIDENCE") == confidence_config._QUALITY_CONFIDENCE
    prompt = cfg.get("_PROMPT_QUALITY_DIMENSION_JUDGE")
    assert "answer to evaluate" in prompt.format(answer="answer to evaluate")
    assert not hasattr(cfg_mod.Config_Global, "_CONFIDENCE_LOGGING")
    assert not hasattr(cfg_mod.Config_Global, "_QUALITY_CONFIDENCE")
    assert not hasattr(
        cfg_mod.Config_RAGChat_Prompts, "_PROMPT_QUALITY_DIMENSION_JUDGE"
    )


def test_app_confidence_override_has_precedence(monkeypatch) -> None:
    override = {"emit_in_answer_block": False}
    monkeypatch.setattr(cfg_mod.sys, "argv", ["RAGChat.py"])
    monkeypatch.setattr(
        cfg_mod.Config_RAGChat, "_QUALITY_CONFIDENCE", override, raising=False
    )
    cfg = object.__new__(cfg_mod.Config)
    cfg.__init__()

    assert cfg.get("_QUALITY_CONFIDENCE.emit_in_answer_block") is False


@pytest.mark.parametrize(
    ("app", "service"), [("RAGChat", False), ("RAGChatService", True)]
)
def test_final_query_check_has_app_specific_algo_results_default(
    app: str,
    service: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from Chat.Query.QueryValidation import QueryValidation

    monkeypatch.setattr(cfg_mod.sys, "argv", [f"{app}.py"])
    cfg = object.__new__(cfg_mod.Config)
    cfg.__init__()
    cfg.pretty = Mock()
    session: Any = SimpleNamespace(
        is_service=service,
        final_prompt_check_md="",
        final_query_compliance_blocked=False,
        query="hedgehogs",
    )
    ai = SimpleNamespace(
        check_user_prompt_with_filter_chain=Mock(return_value=(False, [])),
        check_prompt_with_llm_guard=Mock(return_value=(False, "")),
        accumulator=SimpleNamespace(
            format_results_as_md=Mock(return_value="Filter results")
        ),
    )
    host: Any = SimpleNamespace(
        cfg=cfg,
        aiHelpers=ai,
        pretty=Mock(),
        _log_final_query_check=Mock(),
        retrievalGate=SimpleNamespace(check_pronouns_resolved=Mock(return_value=False)),
        intent_filter=SimpleNamespace(score_query=Mock(return_value=(0, "ALLOW", []))),
    )

    assert QueryValidation._check_gates(host, session, "hedgehogs") is False
    assert session.query == "hedgehogs"
    assert "Filter results" in session.final_prompt_check_md
    cfg.pretty.write.assert_not_called()


@pytest.mark.parametrize(
    "prompt_slot", ["_PROMPT_CHAT", "_PROMPT_CHAT_MISTRAL", "_PROMPT_CHAT_LLAMA"]
)
def test_chat_runtimes_resolve_the_same_answer_prompt(prompt_slot, monkeypatch) -> None:
    from langchain_core.prompts import PromptTemplate

    formatted_prompts: list[str] = []
    for app in ("RAGChat", "RAGChatService"):
        monkeypatch.setattr(cfg_mod.sys, "argv", [f"{app}.py"])
        cfg = object.__new__(cfg_mod.Config)
        cfg.__init__()
        prompt, _ = cfg.indirect_get(prompt_slot)
        formatted_prompts.append(
            PromptTemplate.from_template(prompt).format(
                context="PCIe 4.0 x8 card slot 6; PCIe 4.0 x16 card slot 5.",
                input="Describe the PCIe card slots of the Lenovo P620 ThinkStation.",
                response_language="german",
            )
        )

    assert formatted_prompts[0] == formatted_prompts[1]
    assert "Write your final answer in: german" in formatted_prompts[1]
