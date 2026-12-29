"""CLI knobs for flow overrides (reranking_query_source, retrieval_language, flow aliases)."""

from unittest.mock import Mock
from unittest.mock import MagicMock

import logging
import os
import re

import pytest

from Chat.QueryParts import Cmd, QueryParts
from Commons.Exceptions import ConfigurationError
from Config.Config import Config
from Globals.Session import Session
from Gui.Picker import RETURN_LABEL
from Gui.PrettyWriter import PrettyWriter
from Helpers.Helpers import Helpers
from Helpers.DebugHelper import DebugHelper
from Orchestrator import FlowConfig


@pytest.fixture
def query_parts(monkeypatch: pytest.MonkeyPatch):
    from types import SimpleNamespace
    from Orchestrator.OrchestratorOverrides import OrchestratorOverrides

    qp = object.__new__(QueryParts)
    qp.session = Session()
    config = Config()
    flows = config.get_dict("_ORCHESTRATION_FLOWS")
    values = {
        "_ORCHESTRATION_FLOWS": flows,
        "_ORCHESTRATION_FLOW_ALIASES": config.get_dict("_ORCHESTRATION_FLOW_ALIASES"),
        "_DEFAULT_ORCHESTRATION_FLOW": "NATIVE_ALL",
        "_ALLOWED_RETRIEVE_MODES": ["ALL", "VECTOR", "BM25", "GRAPH", "REGEX", "WEB"],
    }
    qp.cfg = Mock(spec=Config)
    monkeypatch.setattr(qp.cfg, "get_bool", Mock(return_value=False))
    for name in (
        "argostranslate.utils",
        "urllib3",
        "urllib3.connectionpool",
        "httpcore",
    ):
        logger = logging.getLogger(name)
        monkeypatch.setattr(logger, "level", logger.level)
    for method in (qp.cfg.get, qp.cfg.get_dict, qp.cfg.get_list, qp.cfg.get_str):
        method.side_effect = lambda key, default=None: values.get(key, default)
    qp.tokenBudget = Mock()
    qp.prompt_map = QueryParts.COMMAND_SPECS
    qp.allowed_orchestration_flows = list(flows)
    qp._startup_debug = {"debug_level": "3000", "debug_mode": "le"}
    qp.ragChatImpl = Mock(
        orchestrator=SimpleNamespace(
            orchestratorOverrides=OrchestratorOverrides(SimpleNamespace(cfg=qp.cfg))
        )
    )
    return qp


def test_rerank_query_source_set_and_clear(query_parts):
    query_parts.apply(Cmd("reranking_query_source", "=", "original_query"))
    assert query_parts.session.reranking_query_source == "ORIGINAL_QUERY"
    query_parts.apply(Cmd("reranking_query_source", "-"))
    assert query_parts.session.reranking_query_source is None


def test_hyde_weight_set_and_invalid_values(query_parts, capsys):
    query_parts.apply(Cmd("hyde_weight", "=", "0.5"))
    assert query_parts.session.hyde_weight == 0.5
    for value in ("-1", "nan", "inf"):
        query_parts.apply(Cmd("hyde_weight", "=", value))
        assert query_parts.session.hyde_weight == 0.5
        assert "hyde_weight" in capsys.readouterr().out


def test_hyde_weight_loads_from_each_strategy(query_parts, monkeypatch):
    query_parts.cfg = Config()
    query_parts.helpers = Mock()
    original_get_float = query_parts.cfg.get_float

    def get_float(key, default=0.0, **kwargs):
        if key == "_STRATEGIES.WIDE.hyde_weight":
            return 0.25
        return original_get_float(key, default, **kwargs)

    monkeypatch.setattr(query_parts.cfg, "get_float", get_float)
    query_parts.applyStrategyDefaults("DEFAULT")
    assert query_parts.session.hyde_weight == 1.0
    query_parts.apply(Cmd("hyde_weight", "=", "0.7"))
    query_parts.applyStrategyDefaults("WIDE")
    assert query_parts.session.hyde_weight == 0.25

    monkeypatch.setattr(
        query_parts.cfg,
        "get_float",
        lambda key, default=0.0: (
            -1 if key.endswith(".hyde_weight") else original_get_float(key, default)
        ),
    )
    with pytest.raises(ConfigurationError, match="hyde_weight"):
        query_parts.applyStrategyDefaults("WIDE")


def test_flow_visualizer_setting_set_invalid_and_clear(query_parts, capsys):
    assert query_parts.session.flow_visualizer is True
    query_parts.apply(Cmd("flow_visualizer", "=", "true"))
    assert query_parts.session.flow_visualizer is True
    query_parts.apply(Cmd("flow_visualizer", "=", "invalid"))
    assert query_parts.session.flow_visualizer is True
    assert "Must be a boolean" in capsys.readouterr().out
    query_parts.apply(Cmd("flow_visualizer", "=", "false"))
    assert query_parts.session.flow_visualizer is False
    query_parts.apply(Cmd("flow_visualizer", "-"))
    assert query_parts.session.flow_visualizer is True


@pytest.mark.parametrize("value", ["true", "1", "false", "0"])
def test_rerank_command_sets_and_clears_override(query_parts, value):
    query_parts.applyOrchestrationFlowDefaults("ENGLISH_ALL_NO_RERANK")
    query_parts.apply(Cmd("rerank", "=", value))
    assert query_parts.session.rerank is (value in ("true", "1"))
    assert not hasattr(query_parts.session, "enable_rerank")
    query_parts.apply(Cmd("rerank", "-"))
    assert query_parts.session.rerank is None


def test_invalid_rerank_command_preserves_override(query_parts, capsys):
    query_parts.session.rerank = False
    query_parts.apply(Cmd("rerank", "=", "invalid"))
    assert query_parts.session.rerank is False
    # A typing mistake does not print the whole help.
    assert (
        capsys.readouterr().out
        == "⚠ rerank: Must be a boolean (true/false, yes/no, 1/0)\n"
    )


def test_invalid_rerank_query_source_keeps_previous(query_parts, capsys):
    query_parts.session.reranking_query_source = "REWRITTEN_QUERY"
    query_parts.apply(Cmd("reranking_query_source", "=", "bogus"))
    assert "Invalid reranking_query_source" in capsys.readouterr().out
    assert query_parts.session.reranking_query_source == "REWRITTEN_QUERY"


def test_retrieval_language_set_and_clear(query_parts):
    query_parts.apply(Cmd("retrieval_language", "=", "native"))
    assert query_parts.session.retrieval_language_override == "NATIVE"
    query_parts.apply(Cmd("retrieval_language", "-"))
    assert query_parts.session.retrieval_language_override is None


def test_invalid_retrieval_language_keeps_previous(query_parts, capsys):
    query_parts.session.retrieval_language_override = "ENGLISH"
    query_parts.apply(Cmd("retrieval_language", "=", "german"))
    assert "Invalid retrieval_language" in capsys.readouterr().out
    assert query_parts.session.retrieval_language_override == "ENGLISH"


def test_keyword_action_splitter_alias_set_clear_and_help(query_parts, capsys):
    query_parts.apply(Cmd("keyword_action_splitter", "=", "true"))
    assert query_parts.session.enable_keyword_action_splitter is True
    query_parts.help()
    assert "keyword_action_splitter [" in capsys.readouterr().out
    query_parts.apply(Cmd("enable_keyword_action_splitter", "-"))
    assert query_parts.session.enable_keyword_action_splitter is None


def test_flow_synonym_switch_sets_session_default(query_parts):
    flows = {"CUSTOM": {"expand_indexed_queries_with_synonyms": False}}
    query_parts.cfg.get_dict.side_effect = lambda name, default=None: (
        flows if name == "_ORCHESTRATION_FLOWS" else default
    )
    query_parts.allowed_orchestration_flows = ["CUSTOM"]
    query_parts.applyOrchestrationFlowDefaults("CUSTOM")
    assert query_parts.session.enable_indexed_query_wordnet_expansion is False


def test_hyde_command_set_clear_and_flow_default(query_parts):
    query_parts.applyOrchestrationFlowDefaults("NATIVE_ALL")
    assert query_parts.session.enable_hyde_retriever is False
    query_parts.apply(Cmd("enable_hyde_retriever", "=", "true"))
    assert query_parts.session.enable_hyde_retriever is True
    query_parts.apply(Cmd("enable_hyde_retriever", "-"))
    assert query_parts.session.enable_hyde_retriever is None


def test_monster_selection_applies_switches_and_preserves_overrides(
    query_parts: QueryParts,
) -> None:
    query_parts.applyOrchestrationFlowDefaults("ENGLISH_BM25")
    query_parts.session.hyde_weight = 0.7
    query_parts.apply(Cmd("orchestrator_flow", "=", "monster"))
    assert query_parts.session.orchestrator_flow == "MONSTER"
    for field in FlowConfig.FLOW_SWITCH_KEY_TO_FIELD.values():
        session_attr = "rerank" if field == "enable_rerank" else field
        assert getattr(query_parts.session, session_attr) is True, session_attr
    assert query_parts.session.hyde_weight == 0.7

    query_parts.apply(Cmd("hyde", "=", "false"))
    query_parts.apply(Cmd("rerank", "=", "false"))
    assert query_parts.session.enable_hyde_retriever is False
    assert query_parts.session.rerank is False
    query_parts.applyOrchestrationFlowDefaults("NATIVE_ALL")
    assert query_parts.session.enable_hyde_retriever is False
    assert query_parts.session.enable_indexed_query_wordnet_expansion is False
    assert query_parts.session.enable_guardrail_leg is False
    assert query_parts.session.rerank is True


def test_help_explains_every_setting_once_in_its_editor(
    query_parts, capsys, monkeypatch
):
    monkeypatch.setattr(
        "shutil.get_terminal_size", lambda fallback=(80, 24): os.terminal_size((80, 24))
    )
    query_parts.help()
    output = re.sub(r"\x1b\[[0-9;]*m", "", capsys.readouterr().out)
    assert all(len(line) <= 79 for line in output.splitlines())
    chat, flow = output.split("Settings in flow")
    flow, commands = flow.split("Settings commands")
    for name, text in query_parts._explanations().items():
        assert (
            len(re.findall(rf"^      {name}(?: \[[F0-9,-]+\])?:", chat + flow, re.M))
            == 1
        ), name
        assert text in " ".join((chat + flow).split())
    assert (
        "      web_search:" in chat
        and "      bm25 [F23]:" in flow
        and "      strategy [F45]:" in flow
    )
    assert "summarize: or s: [file]" in commands and "name=value" in commands


def test_help_keeps_new_commands_visible(query_parts, capsys):
    query_parts.prompt_map = {
        **QueryParts.COMMAND_SPECS,
        "future_setting": {
            "section": "New section",
            "prompt": "Future command explanation.",
        },
    }
    query_parts.help()
    output = capsys.readouterr().out
    assert "Other commands" in output
    assert "future_setting: Future command explanation." in output


def test_shared_settings_layout_preserves_values_and_deduplicates_help(
    query_parts, capsys
):
    values = {
        "file_cap": 15,
        "use_chat_context": True,
        "summary_length": "medium",
        "strategy": "DEFAULT",
        "query_rewrite": False,
        "orchestrator_flow": "NATIVE_ALL",
    }
    query_parts.session_values = Mock(return_value=values)
    query_parts.print_values()
    output = capsys.readouterr().out
    for section in (
        "Chat settings",
        "Summarize settings",
        "Retrieval settings",
        "Orchestration settings",
    ):
        assert section in output
    assert "retrieval strategy='DEFAULT'" in output
    assert "query_rewrite=False" in output
    assert output.count("file_cap=15") == 2
    query_parts.help()
    help_output = capsys.readouterr().out
    assert help_output.count("      file_cap [") == 1
    assert help_output.count("      use_chat_context [") == 1


@pytest.mark.parametrize("enabled", [True, False])
def test_query_rewrite_settings_have_separate_group(query_parts, capsys, enabled):
    query_parts.session.use_chat_context = True
    query_parts.session.turns = 10
    query_parts.session.prune_batch = 5
    query_parts.session.max_history_turns = 3
    query_parts.apply(Cmd("query_rewrite", "=", str(enabled).lower()))
    assert query_parts.session.enable_query_rewrite is enabled

    query_parts.print_values()
    output = capsys.readouterr().out
    chat_line = output.split("Chat Context")[1].split("▶")[0]
    rewrite_line = next(line for line in output.splitlines() if "Query Rewrite" in line)
    assert "history_keep=10" in chat_line and "history_prune=5" in chat_line
    expected_mode = "salient_fallback" if enabled else "off"
    assert f"query_rewrite='{expected_mode}'" in rewrite_line
    assert "topic_summary" not in output
    assert "rewrite_context" not in chat_line
    assert "rewrite_context=3" in output.split("Query Rewrite")[1].split("▶")[0]


@pytest.mark.parametrize(
    "flow, language",
    [
        ("NATIVE_ALL", "NATIVE"),
        ("ENGLISH_ALL", "ENGLISH"),
        ("ORIGINAL_VECTOR", "ENGLISH"),
    ],
)
def test_flow_defaults_seed_language_and_rerank_source(query_parts, flow, language):
    query_parts.session.retrieval_language_override = "something-stale"
    query_parts.session.reranking_query_source = "ORIGINAL_QUERY"
    query_parts.session.enable_keyword_action_splitter = False
    query_parts.applyOrchestrationFlowDefaults(flow)
    assert query_parts.session.enable_keyword_action_splitter is True
    assert query_parts.session.retrieval_language_override == language
    assert query_parts.session.reranking_query_source == (
        query_parts.cfg.get_dict("_ORCHESTRATION_FLOWS")[flow]["reranking_query_source"]
    )


@pytest.mark.parametrize(
    "legacy, current",
    [
        ("BGE_ENC_XENC", "NATIVE_ALL"),
        ("thorough_query_rewrite", "ENGLISH_ALL_MULTILEG"),
    ],
)
def test_legacy_flow_name_resolves(query_parts, legacy, current):
    assert query_parts.applyOrchestrationFlowDefaults(legacy) == current
    assert query_parts.session.orchestrator_flow == current


def test_invalid_orchestrator_flow_keeps_previous(query_parts, capsys):
    query_parts.applyOrchestrationFlowDefaults("ENGLISH_ALL")
    query_parts.apply(Cmd("orchestrator_flow", "=", "TRANSLATION_FOCUSED"))
    assert "Invalid orchestrator_flow" in capsys.readouterr().out
    assert query_parts.session.orchestrator_flow == "ENGLISH_ALL"


@pytest.mark.parametrize(
    "name, raw, expected",
    [
        ("summary_length", "very long", "very_long"),
        ("summary_temperature", "0", 0.0),
        ("chunk_overlap", "0", 0),
    ],
)
def test_summarize_settings_set_and_clear(
    query_parts: QueryParts,
    name: str,
    raw: str,
    expected: str | float | int,
) -> None:
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, name) == expected
    assert query_parts.session_values()[name] == expected
    query_parts.apply(Cmd(name, "-"))
    assert getattr(query_parts.session, name) is None
    assert query_parts.COMMAND_SPECS[name]["section"] == "Summarize settings"


@pytest.mark.parametrize(
    "name, raw",
    [
        ("summary_length", "huge"),
        ("summary_temperature", "nan"),
        ("summary_temperature", "2"),
        ("chunk_overlap", "-1"),
        ("chunk_overlap", "1.5"),
    ],
)
def test_invalid_summarize_setting_reports_error(
    query_parts: QueryParts,
    capsys: pytest.CaptureFixture[str],
    name: str,
    raw: str,
) -> None:
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, name) is None
    assert name in capsys.readouterr().out


def test_summarize_section_shows_effective_defaults(
    query_parts: QueryParts,
    capsys: pytest.CaptureFixture[str],
) -> None:
    query_parts.cfg = Config()
    query_parts.print_values()
    output = capsys.readouterr().out
    assert "Summarize settings" in output
    assert "summary_length='medium'" in output
    assert "summary_temperature=0.3" in output
    assert "chunk_overlap=5" in output


@pytest.mark.parametrize(
    "name,attr,raw,expected",
    [
        ("referent_confidence_threshold", "referent_confidence_threshold", "0", 0.0),
        ("referent_ambiguity_margin", "referent_ambiguity_margin", "1", 1.0),
    ],
)
def test_referent_settings_set_and_clear(query_parts, name, attr, raw, expected):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"confidence_threshold": 0.75, "ambiguity_margin": 0.05}
        if key == "_REFERENT_RESOLUTION"
        else default
    )
    initial = query_parts.session_values()[name]
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, attr) == expected
    assert query_parts.session_values()[name] == expected
    query_parts.session.reset_turn_state()
    assert getattr(query_parts.session, attr) == expected
    query_parts.apply(Cmd(name, "-"))
    assert getattr(query_parts.session, attr) is None
    assert query_parts.session_values()[name] == initial
    assert getattr(Session(), attr) is None


@pytest.mark.parametrize(
    "name,raw",
    [
        ("referent_confidence_threshold", "nan"),
        ("referent_confidence_threshold", "inf"),
        ("referent_confidence_threshold", "-0.1"),
        ("referent_ambiguity_margin", "1.1"),
        ("referent_ambiguity_margin", "bad"),
    ],
)
def test_invalid_referent_settings_keep_previous(query_parts, capsys, name, raw):
    attr = query_parts.COMMAND_SPECS[name]["attr"]
    previous = 0.4
    setattr(query_parts.session, attr, previous)
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, attr) == previous
    assert capsys.readouterr().out


@pytest.fixture
def initialized_query_parts(query_parts, monkeypatch):
    import Chat.QueryParts as module

    for dependency in (
        "HistoryManager",
        "CollectionPicker",
        "RAGChatImpl",
        "FileList",
        "MetadataPicker",
        "TokenBudget",
    ):
        monkeypatch.setattr(module, dependency, Mock())
    monkeypatch.setattr(module.FlowConfig, "validate_flow_config", Mock())
    monkeypatch.setattr(module.FlowConfig, "allowed_flow_names", Mock(return_value=[]))
    monkeypatch.setattr(query_parts, "_load_startup_strategy", Mock())
    monkeypatch.setattr(query_parts, "applyOrchestrationFlowDefaults", Mock())
    monkeypatch.setattr(
        query_parts, "_default_orchestration_flow", Mock(return_value="")
    )
    query_parts._initialized = False
    QueryParts.__init__(query_parts, cfg=query_parts.cfg, pretty=Mock(), helpers=Mock())
    return query_parts


@pytest.mark.parametrize(
    "name", ["indexed_queries_alternatives", "rerank_low_score_fallback"]
)
def test_config_boolean_override_commands(
    initialized_query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    name: str,
) -> None:
    qp = initialized_query_parts
    monkeypatch.setattr(qp.cfg, "get_bool", Mock(return_value=False))
    assert qp.session_values()[name] is False
    for command in qp.handle(f"{name}=true"):
        qp.apply(command)
    assert getattr(qp.session, name) is True
    qp.apply(Cmd(name, "=", "invalid"))
    assert getattr(qp.session, name) is True
    assert "boolean" in capsys.readouterr().out
    qp.apply(Cmd(name, "-"))
    assert getattr(qp.session, name) is None
    assert qp.session_values()[name] is False


@pytest.mark.parametrize("name", ["rerank_stage", "enable_rerank"])
def test_removed_rerank_alias_does_not_change_override(
    initialized_query_parts, name, capsys
):
    query_parts = initialized_query_parts
    query_parts.session.rerank = False
    for command in query_parts.handle(f"{name}=true"):
        query_parts.apply(command)
    assert query_parts.session.rerank is False
    assert not hasattr(query_parts.session, name)
    assert name not in query_parts.session_values()
    capsys.readouterr()
    query_parts.help()
    assert name not in capsys.readouterr().out


def test_referent_commands_are_parsed_and_applied(initialized_query_parts):
    query_parts = initialized_query_parts
    commands = query_parts.handle(
        "query_rewrite=salient referent_confidence_threshold=0.25 referent_ambiguity_margin=0.1"
    )
    for command in commands:
        query_parts.apply(command)
    assert len(commands) == 3
    assert query_parts.session.query_rewrite_mode == "salient"
    assert query_parts.session.referent_confidence_threshold == 0.25
    assert query_parts.session.referent_ambiguity_margin == 0.1


def test_referent_settings_group_and_defaults(query_parts, capsys):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"confidence_threshold": 0.75, "ambiguity_margin": 0.05}
        if key == "_REFERENT_RESOLUTION"
        else default
    )
    query_parts.print_values()
    output = capsys.readouterr().out
    line = output.split("Referent Resolution")[1].split("▶")[0]
    assert "referent_resolution=" not in line
    assert "referent_confidence_threshold=0.75" in line
    assert "referent_ambiguity_margin=0.05" in line


@pytest.mark.parametrize("mode", ["salient", "salient_fallback", "last_answer", "off"])
def test_query_rewrite_mode_set_clear_and_session_isolation(query_parts, capsys, mode):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
    )
    query_parts.apply(Cmd("enable_query_rewrite", "=", mode))
    assert query_parts.session.query_rewrite_mode == mode
    assert query_parts.session.enable_query_rewrite is (mode != "off")
    query_parts.session.reset_turn_state()
    assert query_parts.session_values()["query_rewrite"] == mode
    assert Session().query_rewrite_mode is None
    query_parts.apply(Cmd("enable_query_rewrite", "=", "invalid"))
    assert query_parts.session.query_rewrite_mode == mode
    assert "query_rewrite must be one of" in capsys.readouterr().out
    query_parts.apply(Cmd("enable_query_rewrite", "-"))
    assert query_parts.session.query_rewrite_mode is None
    assert query_parts.session_values()["query_rewrite"] == "salient_fallback"


def test_query_rewrite_boolean_can_reenable_a_disabled_config(query_parts):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"mode": "off"} if key == "_QUERY_REWRITE" else default
    )
    query_parts.apply(Cmd("enable_query_rewrite", "=", "true"))
    assert query_parts.session_values()["query_rewrite"] == "salient_fallback"
    query_parts.apply(Cmd("enable_query_rewrite", "=", "false"))
    assert query_parts.session_values()["query_rewrite"] == "off"


def test_retriever_tuning_values_stay_in_one_group(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        query_parts,
        "session_values",
        lambda session=None: {"fetch_k": 100, "context_chunks": 50, "threshold": 0.5},
    )
    query_parts.print_values()
    output = capsys.readouterr().out
    group = output.split("Retriever tuning")[1].split("▶")[0]
    assert all(
        entry in group
        for entry in ("fetch_k=100", "context_chunks=50", "threshold=0.5")
    )


@pytest.fixture
def strategy_warning_parts(query_parts):
    helpers = Mock(spec=Helpers)
    helpers.get_chunker_max_size.return_value = 256
    helpers.get_model_args.return_value = {
        "MODEL": "test-model",
        "TOKEN_BUDGET_RESERVED_SYSTEM": 1024,
        "TOKEN_BUDGET_RESERVED_OUTPUT": 2048,
    }
    budget = Mock()
    budget.get_effective_context_limit.return_value = 32768
    budget.count_tokens_approx.return_value = 332
    pretty = Mock()
    query_parts.helpers = helpers
    query_parts.tokenBudget = budget
    query_parts.pretty = pretty
    query_parts.session.strategy = "ULTRA_WIDE"
    query_parts.session.retriever_k = 3000
    return query_parts, budget, pretty


@pytest.mark.parametrize(
    "chunks, context_limit, warns",
    [
        (20, 32768, False),
        (89, 32768, False),
        (90, 32768, True),
        (1500, 32768, True),
        (150, 65536, False),
    ],
)
def test_strategy_warning_uses_active_session_chunk_count(
    strategy_warning_parts,
    chunks: int,
    context_limit: int,
    warns: bool,
) -> None:
    query_parts, budget, _ = strategy_warning_parts
    query_parts.session.final_chunks_to_llm = chunks
    budget.get_effective_context_limit.return_value = context_limit
    warning = query_parts.strategy_context_warning(query_parts.session)
    assert bool(warning) is warns
    if warning:
        assert f"context_chunks={chunks:,}" in warning
        assert f"({context_limit:,} tokens)" in warning
        assert "larger LLM context window" in warning
        assert "Actual fit depends" in warning
    assert query_parts.session.final_chunks_to_llm == chunks
    assert query_parts.session.retriever_k == 3000
    budget.get_effective_context_limit.assert_called_once_with(
        "test-model", query_parts.session
    )


@pytest.mark.parametrize("chunks, warns", [(20, False), (1500, True)])
def test_strategy_change_warns_using_active_chunks(
    strategy_warning_parts,
    chunks: int,
    warns: bool,
) -> None:
    query_parts, _, pretty = strategy_warning_parts
    query_parts.session.final_chunks_to_llm = chunks
    query_parts.allowed_strategies = ["ULTRA_WIDE"]
    query_parts._base_defaults = Mock(return_value="")
    query_parts.apply(Cmd("strategy", "=", "ultra_wide"))
    assert bool(pretty.write.call_args_list) is warns
    if warns:
        assert pretty.write.call_args.args[0] == "W"
        assert f"context_chunks={chunks:,}" in pretty.write.call_args.args[2]
    assert query_parts.session.final_chunks_to_llm == chunks


def test_context_chunk_override_updates_warning_with_new_value(
    strategy_warning_parts,
) -> None:
    query_parts, _, pretty = strategy_warning_parts
    query_parts.session.final_chunks_to_llm = 20
    query_parts.apply(Cmd("context_chunks", "=", "1500"))
    assert "context_chunks=1,500" in pretty.write.call_args.args[2]
    assert query_parts.session.final_chunks_to_llm == 1500


def test_return_from_chat_name_picker_preserves_session(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Chat.QueryParts as module

    monkeypatch.setattr(
        QueryParts, "_list_chat_names", lambda self, collection: ["chat"]
    )
    picker = MagicMock()
    picker.select.return_value.execute.return_value = None
    monkeypatch.setattr(module, "inquirer", picker)
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd("chat_name", "!"))

    assert vars(query_parts.session) == before
    choices = picker.select.call_args.kwargs["choices"]
    assert choices[-1].value is None
    assert choices[-1].name == RETURN_LABEL


def test_bare_debug_command_selects_le(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    query_parts.allowed_debug_levels = {"Standard": 3000}
    query_parts.session.debug_mode = "ge"
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)

    query_parts.apply(Cmd("debug_level", "=", "3000"))

    assert query_parts.session.debug_mode == "le"
    assert DebugHelper.check_session(query_parts.session, 3000)
    assert not DebugHelper.check_session(query_parts.session, 4000)
    config_set.assert_called_once_with("DEBUG_LEVEL", "le 3000", force=True)


def test_debug_level_updates_network_logger_live(
    query_parts: QueryParts,
    caplog: pytest.LogCaptureFixture,
) -> None:
    query_parts.allowed_debug_levels = {"Grounding": 3300}
    logger = logging.getLogger("urllib3.connectionpool")
    logger.setLevel(logging.DEBUG)

    query_parts.apply(Cmd("debug_level", "=", "le 3300"))
    with caplog.at_level(logging.DEBUG):
        logger.debug("network message outside selected levels")
    assert "network message outside selected levels" not in caplog.text
    assert logger.level == logging.WARNING

    query_parts.apply(Cmd("debug_level", "=", "ge 3300"))
    assert logger.level == logging.DEBUG
    query_parts.apply(Cmd("debug_mode", "=", "is"))
    assert logger.level == logging.WARNING


def test_url_debug_overrides_level_filter(
    query_parts: QueryParts, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(query_parts.cfg, "get_bool", Mock(return_value=True))
    query_parts.allowed_debug_levels = {"Standard": 3000}
    query_parts.apply(Cmd("debug_level", "=", "le 3000"))
    assert logging.getLogger("urllib3.connectionpool").level == logging.DEBUG


@pytest.mark.parametrize(
    ("level", "mode", "enabled"),
    [
        (14999, "le", False),
        (15000, "le", True),
        (15000, "is", True),
        (15001, "is", False),
        (15001, "ge", False),
    ],
)
def test_scaled_markdown_level_applies_live(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    level: int,
    mode: str,
    enabled: bool,
) -> None:
    from Chat.SessionSettingsApplier import FileUtils

    markdown = Mock()
    monkeypatch.setattr(FileUtils, "configure_markdown_debug", markdown)
    monkeypatch.setattr(FileUtils, "configure_network_debug", Mock())
    monkeypatch.setattr(query_parts.cfg, "set", Mock())

    query_parts._set_debug(level, mode)

    markdown.assert_called_once_with(enabled)


def test_collection_return_does_not_switch_store_or_clear_filters(
    query_parts: QueryParts,
) -> None:
    query_parts.collectionPicker = MagicMock()
    query_parts.collectionPicker.pick_collection.return_value = None
    query_parts.ragChatImpl = MagicMock()
    query_parts.hist = MagicMock()
    query_parts.session.file_path = r"D:\docs\current.pdf"
    query_parts.session.metadata_filters = {"Author": "A"}
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd("collection", "!"))

    assert vars(query_parts.session) == before
    query_parts.ragChatImpl.set_vector_store.assert_not_called()
    query_parts.hist.save.assert_not_called()


def test_collection_picker_uses_session_selection_on_reopening(
    query_parts: QueryParts,
) -> None:
    query_parts.collectionPicker = MagicMock()
    query_parts.collectionPicker.pick_collection.side_effect = [
        "Selected_embedder_bge_m3",
        None,
    ]
    query_parts.ragChatImpl = MagicMock()
    query_parts.hist = MagicMock()
    query_parts.reset_things = Mock()
    query_parts.session.collection_name = "Test_embedder_bge_m3"

    query_parts.apply(Cmd("collection", "!"))
    assert query_parts.session.collection_name == "Selected_embedder_bge_m3"
    query_parts.collectionPicker.pick_collection.assert_called_once_with(
        "Test_embedder_bge_m3"
    )
    query_parts.ragChatImpl.set_vector_store.assert_called_once_with(
        query_parts.session
    )

    query_parts.apply(Cmd("collection", "!"))
    assert query_parts.collectionPicker.pick_collection.call_args.args == (
        "Selected_embedder_bge_m3",
    )
    assert query_parts.session.collection_name == "Selected_embedder_bge_m3"
    query_parts.ragChatImpl.set_vector_store.assert_called_once()


@pytest.mark.parametrize("operator", ["=", "!"])
@pytest.mark.parametrize("error", ["CollectionNotFoundError", "InvalidCollectionName"])
def test_unusable_collection_keeps_the_current_one(
    query_parts: QueryParts,
    capsys: pytest.CaptureFixture[str],
    error: str,
    operator: str,
) -> None:
    import Commons.Exceptions as exceptions

    query_parts.collectionPicker = Mock()
    query_parts.collectionPicker.pick_collection.return_value = "Nope"
    query_parts.ragChatImpl = Mock()
    query_parts.ragChatImpl.set_vector_store.side_effect = getattr(exceptions, error)(
        "Nope"
    )
    query_parts.hist = Mock()
    query_parts.session.collection_name = "Current"
    query_parts.session.file_path = "D:/docs/a.pdf"
    query_parts.session.metadata_filters = {"Author": "A"}
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd("collection", operator, "Nope"))

    assert vars(query_parts.session) == before
    assert "'Nope' cannot be used. Keeping 'Current'." in capsys.readouterr().out


@pytest.mark.parametrize("name", ["file", "path"])
def test_file_picker_return_preserves_pin(
    query_parts: QueryParts,
    name: str,
) -> None:
    query_parts.fileList = MagicMock()
    query_parts.fileList.select.return_value = None
    query_parts.ragChatImpl = MagicMock()
    query_parts.session.file_path = r"D:\docs\current.pdf"
    query_parts.session.file_path_select = "path"
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd(name, "!"))

    assert vars(query_parts.session) == before
    query_parts.fileList.set.assert_not_called()


@pytest.fixture
def flow_step_parts(initialized_query_parts, monkeypatch):
    """Real parser, configuration and flow resolution; no retrieval services."""
    from types import SimpleNamespace
    from Configuration import Config_Global, Config_RAGChat_Strategies
    from Orchestrator.OrchestratorOverrides import OrchestratorOverrides

    qp = initialized_query_parts
    qp.cfg = Config()
    qp.allowed_strategies = list(Config_RAGChat_Strategies._STRATEGIES)
    qp.allowed_debug_levels = Config_Global._ALLOWED_DEBUG_LEVELS
    qp.tokenBudget.get_context_limit.return_value = 32768
    for key in ("_STRATEGIES", "_ALLOWED_RETRIEVE_MODES"):
        monkeypatch.setitem(qp.cfg.cfg, key, getattr(Config_RAGChat_Strategies, key))
    monkeypatch.setitem(qp.cfg.cfg, "_FRIENDLY_NAME", "RAGChat")
    monkeypatch.setattr(qp, "_warn_strategy_context", Mock())
    qp.ragChatImpl.orchestrator.orchestratorOverrides = OrchestratorOverrides(
        SimpleNamespace(cfg=qp.cfg)
    )
    qp.applyStrategyDefaults("DEFAULT")
    qp.pretty.terminal_line_size = 300
    qp.pretty.write_plain = PrettyWriter().write_plain
    monkeypatch.setattr(
        "shutil.get_terminal_size", lambda fallback=(80, 24): os.terminal_size(fallback)
    )
    qp.session.orchestrator_flow = "NATIVE_ALL"
    qp.session.enable_bm25_retriever = True
    qp.session.enable_hyde_retriever = True
    return qp


def _run(qp, raw: str) -> None:
    for command in qp.handle(raw):
        qp.apply(command)


def test_chat_settings_leave_out_exactly_the_settings_in_the_flow(
    flow_step_parts, capsys
):
    from Orchestrator.FlowVisionalizer import FlowVisionalizer

    flow_step_parts.show_flow()
    chart = capsys.readouterr().out
    flow_step_parts.show_settings()
    output = capsys.readouterr().out
    keys = {
        key
        for groups in QueryParts._SETTINGS_LAYOUT.values()
        for names in groups.values()
        for key in names
    }
    in_flow = {key for key in keys if FlowVisionalizer.shows_setting(key)}
    assert {
        "bm25",
        "bm25_weight",
        "rerank",
        "query_rewrite",
        "grounding",
        "fetch_k",
        "web_weight",
        "referent_confidence_threshold",
        "context_chunks",
        "temperature",
        "bm25_pre_filter",
        "strategy",
        "use_chat_context",
        "max_output_tokens",
        "context_size",
        "preferred_response_language",
    } <= in_flow
    for key in in_flow:
        assert re.search(rf"[ .]{key}=", chart)
        assert key == "web_search" or f" {key}=" not in output
    for key in {"web_search"} | keys - in_flow - {
        "help",
        "extra_ollama_options",
        "ollama_top_level_params",
        "orchestrator_flow",
    }:
        assert output.count(f" {key}=") == 1
    assert "API passthrough" not in output
    assert "[F" not in output
    for emptied in (
        "Retriever weights",
        "Strategy overrides",
        "Context/session",
        "Flow stages",
        "Retrieval settings",
        "Orchestration settings",
    ):
        assert emptied not in output
    hint = next(line for line in output.splitlines() if "Flow settings" in line)
    assert "enter flow" in hint and hint.startswith("  \033[1m\033[38;2;255;165;0m")


@pytest.mark.parametrize("columns, limit", [(200, 100), (80, 79)])
def test_chat_settings_break_lines_between_settings(
    flow_step_parts, monkeypatch, capsys, columns, limit
):
    flow_step_parts.session.file_name = "annual-report-2026.pdf"
    flow_step_parts.session.file_path = "D:/documents/annual-report-2026.pdf"
    monkeypatch.setattr(
        "shutil.get_terminal_size",
        lambda fallback=(80, 24): os.terminal_size((columns, 24)),
    )
    flow_step_parts.show_settings()
    lines = re.sub(r"\x1b\[[0-9;]*m", "", capsys.readouterr().out).splitlines()
    too_long = [
        line
        for line in lines
        if len(line) > limit and "  " in line.strip().partition(": ")[2]
    ]
    assert not too_long
    first = next(i for i, line in enumerate(lines) if "▶ Pinned file/metadata " in line)
    indent = lines[first].index("file=")
    assert (
        lines[first + 1][:indent].isspace() and not lines[first + 1][indent].isspace()
    )


def test_complete_settings_list_keeps_flow_settings_and_markers(
    flow_step_parts, capsys
):
    flow_step_parts.print_values()
    output = capsys.readouterr().out
    assert "bm25=True [F23]" in output
    assert "[F23]" in output.split("bm25_weight=")[1].split("  ")[0]
    assert "hyde=True [F30-F33]" in output
    assert "[F40,F42-F44]" in output.split("  rerank=")[1].split("  ")[0]
    assert "[F" not in output.split("collection=")[1].split("  ")[0]


@pytest.mark.parametrize(
    "name, changed",
    [
        ("bm25_weight", "0.123"),
        ("temperature", "0.987"),
        ("fetch_k", "77"),
        ("history_keep", "33"),
    ],
)
def test_clear_restores_one_strategy_default(flow_step_parts, capsys, name, changed):
    before = flow_step_parts.session_values()
    assert before[name]
    flow_step_parts.session.vector_weight = 0.456
    _run(flow_step_parts, f"{name}={changed}")
    assert flow_step_parts.session_values()[name] != before[name]
    flow_step_parts.apply(Cmd(name, "-"))
    assert flow_step_parts.session_values()[name] == before[name]
    assert flow_step_parts.session.vector_weight == 0.456
    assert f"[{name}] reset to" in capsys.readouterr().out


def test_clear_restores_application_defaults(flow_step_parts):
    session = flow_step_parts.session
    default_mark_text = Session().mark_text
    session.mark_text = not default_mark_text
    session.web_search, session.retrieve_mode = True, "WEB"
    session.fetch_page_content = True
    session.web_rerank_threshold = 0.5
    for name in (
        "mark_text",
        "web_search",
        "fetch_page_content",
        "web_rerank_threshold",
    ):
        flow_step_parts.apply(Cmd(name, "-"))
    assert session.mark_text is default_mark_text
    assert session.web_search is False
    assert session.retrieve_mode != "WEB"
    assert session.fetch_page_content is False
    assert session.web_rerank_threshold is None


def test_clear_without_a_default_says_so(flow_step_parts, capsys):
    before = flow_step_parts.session_values()
    flow_step_parts.apply(Cmd("chat_name", "-"))
    assert "chat_name has no default to restore" in capsys.readouterr().out
    assert flow_step_parts.session_values() == before


def _settings_prompt(qp, *entries: str) -> None:
    """Run the real settings prompt with typed entries, then leave it."""
    from Chat.CommandProcessor import CommandProcessor

    processor = object.__new__(CommandProcessor)
    processor.queryParts, processor.session = qp, qp.session
    processor.hist = Mock()
    processor.hist.prompt.side_effect = [*entries, "", "question"]
    processor.configure_and_query()


def test_settings_prompt_shows_updated_flow_rows_after_a_change(
    flow_step_parts, capsys
):
    _settings_prompt(flow_step_parts, "bm25_weight=0.6 rerank=false")
    output = capsys.readouterr().out
    assert output.count("Updated flow steps:") == 1
    updated = output.split("Updated flow steps:")[1].splitlines()
    main = next(line for line in updated if "[F23] * main" in line)
    assert "? conditional" in main and re.search(r"bm25=true +bm25_weight=0\.6 ", main)
    rerank = next(line for line in updated if "[F42] overall" in line)
    assert "– off: disabled by flow or session" in rerank and "rerank=false" in rerank
    assert any("[F43]" in line for line in updated)
    assert not any("[F22]" in line for line in updated)


@pytest.mark.parametrize("entry", ["bm25_weight=abc", "history_keep=7", "bm25-"])
def test_settings_prompt_stays_quiet_without_a_flow_change(
    flow_step_parts, capsys, entry
):
    _settings_prompt(flow_step_parts, entry)
    assert "Updated flow steps:" not in capsys.readouterr().out


def test_disabled_flow_overview_also_hides_updates(flow_step_parts, capsys):
    flow_step_parts.session.flow_visualizer = False
    _settings_prompt(flow_step_parts, "bm25=false")
    assert flow_step_parts.session.enable_bm25_retriever is False
    assert "Updated flow steps:" not in capsys.readouterr().out


@pytest.mark.parametrize(
    "name",
    ["vector_weight", "bm25_weight", "graph_weight", "regex_weight", "web_weight"],
)
@pytest.mark.parametrize("value", ["-1", "nan", "inf"])
def test_every_weight_rejects_invalid_numbers(flow_step_parts, capsys, name, value):
    before = getattr(flow_step_parts.session, name)
    _run(flow_step_parts, f"{name}={value}")
    assert getattr(flow_step_parts.session, name) == before
    assert f"{name} must be a finite nonnegative number" in capsys.readouterr().out


@pytest.fixture
def flow_editor(flow_step_parts, monkeypatch):
    """The editor as flow builds it, without starting the full-screen application."""
    import Chat.QueryParts as module

    editors = []
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: True))
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    monkeypatch.setattr(module.FlowEditor, "run", lambda self: editors.append(self))
    _run(flow_step_parts, "flow")
    return editors[0]


def _select(editor, reference: str, setting: str) -> None:
    from Gui.FlowEditor import _cells

    editor.row = next(
        i for i, row in enumerate(editor.rows) if row.reference == reference
    )
    names = [cell.name for cell in _cells(editor.rows[editor.row])]
    editor.cell = names.index(setting)


def _press(editor, *keys: str) -> None:
    for key in keys:
        assert editor.handle(key)


def test_flow_editor_toggles_and_resets_a_switch(flow_step_parts, flow_editor):
    _select(flow_editor, "F42/overall", "rerank")
    _press(flow_editor, " ")
    assert flow_step_parts.session.rerank is False
    assert (
        "rerank=false" in flow_editor.message and "F40,F42-F44" in flow_editor.message
    )
    assert flow_editor.rows[flow_editor.row].status == "– off"
    _press(flow_editor, "delete")
    assert flow_step_parts.session.rerank is None
    assert flow_editor.rows[flow_editor.row].status == "✓ scheduled"


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("chat", ("chat", "!", None)),
        ("C:", ("chat", "!", None)),
        ("chat?", ("chat", "!", None)),
        ("flow!", ("flow", "!", None)),
        ("f:", ("flow", "!", None)),
        ("Strategy", ("strategy", "!", None)),
        ("hyde?", ("enable_hyde_retriever", "!", None)),
        (
            "path=D:/docs/chat-file-notes.pdf",
            ("path", "=", "D:/docs/chat-file-notes.pdf"),
        ),
        (
            "path='D:/my docs/strategy=x.pdf'",
            ("path", "=", "D:/my docs/strategy=x.pdf"),
        ),
    ],
)
def test_settings_line_is_a_name_or_an_assignment(
    initialized_query_parts, raw, expected
):
    assert [
        (cmd.token, cmd.op, cmd.payload) for cmd in initialized_query_parts.handle(raw)
    ] == [expected]


def test_settings_line_accepts_several_assignments(initialized_query_parts):
    parsed = initialized_query_parts.handle(
        "bm25=false top_k = 20 metadata=Title:My report"
    )
    assert [(cmd.token, cmd.payload) for cmd in parsed] == [
        ("enable_bm25_retriever", "false"),
        ("top_k", "20"),
        ("metadata", "Title:My report"),
    ]


@pytest.mark.parametrize(
    "raw, hint",
    [
        ("file-", "Enter file to restore"),
        ("strategy*narrow", "strategy=VALUE"),
        ("F23=false", "changed in flow"),
        ("F30!", "changed in flow"),
        ("how does BM25 work?", "For a question, press ↵"),
        ("strategy narrow", "name=value"),
        ("show", "Enter chat"),
        ("show?", "Enter chat"),
    ],
)
def test_other_settings_lines_are_rejected_with_a_hint(
    initialized_query_parts, raw, hint
):
    assert initialized_query_parts.handle(raw) == []
    assert hint in initialized_query_parts.hint(raw)


def test_every_setting_name_opens_at_its_setting(flow_step_parts, monkeypatch):
    import Chat.QueryParts as module

    opened, listed = [], []
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: True))
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    monkeypatch.setattr(
        module.FlowEditor, "run", lambda self: opened.append(self) or ""
    )
    monkeypatch.setattr(
        module.SettingsListEditor, "run", lambda self: opened.append(self) or ""
    )
    monkeypatch.setattr(flow_step_parts, "_pick_listed", listed.append)
    before = flow_step_parts.session_values()
    names = {*QueryParts.COMMAND_SPECS, *QueryParts._FRIENDLY_TOKEN_MAP} - {"help"}
    for name in names:
        opened.clear()
        listed.clear()
        _run(flow_step_parts, name)
        if name in module._LIST_PICKERS:
            assert listed == [name] and not opened
            continue
        cell = opened[0].current()
        assert flow_step_parts._normalize_token(
            cell.name
        ) == flow_step_parts._normalize_token(name)
        assert (opened[0].mode == "browse") is (cell.value in ("true", "false")), name
    assert flow_step_parts.session_values() == before


def test_web_search_is_in_both_editors(
    flow_step_parts, flow_editor, settings_editor, monkeypatch
):
    monkeypatch.setenv("WEB_SEARCH_MODE", "1")
    _select_listed(settings_editor, "web_search")
    _press(settings_editor, "enter", "right", "enter")
    assert flow_step_parts.session.web_search is True
    flow_editor._reload()
    _select(flow_editor, "F34", "web_search")
    assert flow_editor.current().value == "local_and_web"
    _press(flow_editor, "enter", "delete")
    assert flow_step_parts.session.web_search is False and flow_editor.mode == "browse"


def test_editors_explain_the_selected_setting(
    flow_step_parts, flow_editor, settings_editor
):
    from Gui.Colors import PASTEL_YELLOW

    explanations = flow_step_parts._explanations()
    for editor in (flow_editor, settings_editor):
        for editor.row in range(editor.first_row, len(editor.rows)):
            for editor.cell, cell in enumerate(editor._selectable()):
                if cell.name and cell.name != "orchestrator_flow":
                    detail = editor._info(cell)[1]
                    assert detail and (
                        cell.name in explanations or cell.name.startswith("enable_")
                    ), cell.name

    _select(flow_editor, "F23/main", "bm25_weight")
    text = f"{PASTEL_YELLOW}{explanations['bm25_weight']}"
    assert text in flow_editor._footer().value
    _press(flow_editor, "0")
    assert text in flow_editor._footer().value
    _press(flow_editor, "enter")
    footer = flow_editor._footer().value
    assert "updated F20,F21,F23" in footer or "updated F23" in footer
    assert text in footer


@pytest.mark.parametrize(
    "name",
    [
        "query_rewrite",
        "web_search",
        "strategy",
        "retrieval_language",
        "fetch_page_content",
    ],
)
def test_editor_explains_each_choice(flow_step_parts, flow_editor, name):
    general = flow_step_parts._explanations()[name]
    options = flow_editor._choices(name)
    texts = [flow_editor._explain(name, option) for option in options]
    assert general not in texts and len(set(texts)) == len(options)


def test_editor_offers_the_default_as_a_choice(flow_step_parts, flow_editor):
    session = flow_step_parts.session
    _select(flow_editor, "F45", "context_chunks")
    default = flow_editor.current().value
    _press(flow_editor, "7", "enter")
    assert session.final_chunks_to_llm == 7
    assert (
        f"context_chunks=7 · default {default}"
        in flow_editor._info(flow_editor.current())[0]
    )
    _press(flow_editor, "enter")
    assert f"now 7, default {default}" in flow_editor._footer().value
    _press(flow_editor, "delete")
    assert str(session.final_chunks_to_llm) == default and flow_editor.mode == "browse"

    _select(flow_editor, "F03", "query_rewrite")
    _press(flow_editor, "enter", "left", "enter")
    assert session.query_rewrite_mode is not None
    _press(
        flow_editor,
        "enter",
        *["right"] * (len(flow_editor.options) - flow_editor.option),
        "left",
        "enter",
    )
    assert session.query_rewrite_mode is None and session.enable_query_rewrite is None


@pytest.mark.parametrize(
    "name, changed, attr",
    [
        ("strategy", "NARROW", "strategy"),
        ("debug_level", "2900", "debug_level"),
        ("debug_mode", "ge", "debug_mode"),
        ("flow_visualizer", "false", "flow_visualizer"),
        ("terminal_line_size", "77", None),
    ],
)
def test_restoring_a_display_or_profile_setting(
    flow_step_parts, monkeypatch, name, changed, attr
):
    monkeypatch.setitem(
        flow_step_parts.cfg.cfg, "_ACTIVE_CHUNK_SELECT_STRATEGY", "DEFAULT"
    )
    monkeypatch.setitem(flow_step_parts.cfg.cfg, "TERMINAL_LINE_SIZE", 160)
    monkeypatch.setitem(flow_step_parts.cfg.cfg, "DEBUG_LEVEL", "le 3000")
    flow_step_parts._startup_debug = {"debug_level": "3000", "debug_mode": "le"}
    flow_step_parts._startup_line_size = 160
    flow_step_parts.session.debug_level, flow_step_parts.session.debug_mode = 3000, "le"
    before = flow_step_parts.session_values()
    flow_step_parts.apply(Cmd(name, "=", changed))
    assert flow_step_parts.session_values()[name] != before[name]
    assert flow_step_parts._default_text(name) == str(before[name]).lower().replace(
        "default", "DEFAULT"
    )
    assert flow_step_parts.session_values()[name] != before[name]
    flow_step_parts.apply(Cmd(name, "-"))
    assert flow_step_parts.session_values()[name] == before[name]


@pytest.mark.parametrize(
    "command, first, other",
    [
        ("chat", "chat_name=", "[F23]"),
        ("flow", "[F23]", "chat_name="),
    ],
)
def test_keep_leaves_a_copy_in_the_terminal(
    flow_step_parts, monkeypatch, capsys, command, first, other
):
    _screens(flow_step_parts, monkeypatch, 160, ["k"], command)
    kept = capsys.readouterr().out
    assert first in kept and other not in kept
    _screens(flow_step_parts, monkeypatch, 160, ["q"], command)
    assert first not in capsys.readouterr().out


@pytest.mark.parametrize("name", ["file", "path"])
def test_file_picker_can_remove_the_pin(flow_step_parts, monkeypatch, name):
    import Gui.FileList as module

    files = object.__new__(module.FileList)
    files.entries, files.cur, files.current_store, files.usage = [], None, None, "File"
    flow_step_parts.fileList = files
    flow_step_parts.ragChatImpl.indexed_file_paths.return_value = []
    picker = MagicMock()
    picker.select.side_effect = lambda choices, **kwargs: MagicMock(
        execute=Mock(
            return_value=next(
                choice.value for choice in choices if choice.name == "Remove filter"
            )
        )
    )
    monkeypatch.setattr(module, "inquirer", picker)
    session = flow_step_parts.session
    session.file_path, session.file_path_select = "D:/docs/a.pdf", "path"
    _run(flow_step_parts, name)
    assert session.file_name is session.file_path is session.file_path_select is None
    picker.select.reset_mock()
    _run(flow_step_parts, name)
    picker.select.assert_not_called()


@pytest.mark.parametrize(
    "name, attribute, expected",
    [
        ("file", "file_name", "b.pdf"),
        ("path", "file_path", "D:/docs/b.pdf"),
    ],
)
def test_chat_settings_offer_indexed_files_before_any_question(
    flow_step_parts,
    monkeypatch,
    name,
    attribute,
    expected,
):
    import Gui.FileList as module

    files = object.__new__(module.FileList)
    files.entries, files.cur, files.current_store, files.usage = [], None, None, "File"
    flow_step_parts.fileList = files
    flow_step_parts.ragChatImpl.indexed_file_paths.return_value = [
        "D:/docs/b.pdf",
        "D:/docs/a.pdf",
    ]
    picker = MagicMock()
    picker.select.side_effect = lambda choices, **kwargs: MagicMock(
        execute=Mock(return_value=choices[1]["value"])
    )
    monkeypatch.setattr(module, "inquirer", picker)
    keys = ["\x1b[B" + ("\x1b[C" if name == "path" else "") + "\r", "q"]
    _screens(flow_step_parts, monkeypatch, 160, keys, "chat")
    names = [
        choice["name"] for choice in picker.select.call_args.kwargs["choices"][:-1]
    ]
    assert names == ["a.pdf @ D:/docs/a.pdf", "b.pdf @ D:/docs/b.pdf"]
    assert getattr(flow_step_parts.session, attribute) == expected


def test_file_picker_falls_back_to_used_files(flow_step_parts, capsys):
    flow_step_parts.fileList = Mock()
    flow_step_parts.fileList.select.return_value = None
    flow_step_parts.ragChatImpl.indexed_file_paths.side_effect = ValueError(
        "collection is locked"
    )
    _run(flow_step_parts, "file")
    assert "collection is locked" in capsys.readouterr().out
    assert flow_step_parts.fileList.select.call_args.kwargs["indexed"] == []


def test_startup_loads_the_configured_strategy(flow_step_parts, monkeypatch, capsys):
    monkeypatch.delattr(flow_step_parts, "_load_startup_strategy")
    monkeypatch.setitem(
        flow_step_parts.cfg.cfg, "_ACTIVE_CHUNK_SELECT_STRATEGY", "narrow"
    )
    flow_step_parts._load_startup_strategy()
    assert flow_step_parts.session.strategy == "NARROW"
    monkeypatch.setitem(
        flow_step_parts.cfg.cfg, "_ACTIVE_CHUNK_SELECT_STRATEGY", "typo"
    )
    flow_step_parts._load_startup_strategy()
    assert flow_step_parts.session.strategy == "NARROW"
    assert "Invalid _ACTIVE_CHUNK_SELECT_STRATEGY 'TYPO'" in capsys.readouterr().out


@pytest.mark.parametrize(
    "line, expected",
    [
        ("c:", ("chat", "")),
        ("Chat:", ("chat", "")),
        ("chat", ("chat", "")),
        ("f:", ("flow", "")),
        ("flow?", ("flow", "")),
        ("s:", ("summarize", "")),
        ("summarize", ("summarize", "")),
        ("s: my report.pdf", ("summarize", "my report.pdf")),
        ("summary:a.pdf", ("summarize", "a.pdf")),
        ("cl:", ("clear", "")),
        ("clear", ("clear", "")),
        ("b:", ("back", "")),
        ("h:", ("help", "")),
        ("help", ("help", "")),
        ("b", ("back", "")),
        ("back:", ("back", "")),
        *(
            (text, ("", text))
            for text in (
                "c",
                "s",
                "c: drive is full, why?",
                "C:\\docs\\a.pdf",
                "s:\\share\\a.pdf",
                "clear the cache?",
                "back pain",
                "flow chart of BM25",
                "help me find the contract",
                "new: what is BM25?",
                "summarize the report",
                "",
            )
        ),
    ],
)
def test_question_prompt_commands(line, expected):
    from Chat.CommandProcessor import CommandProcessor

    assert CommandProcessor._question_command(line) == expected


def test_settings_opened_from_the_question_prompt_return_to_it(
    flow_step_parts, monkeypatch, capsys
):
    from Chat.CommandProcessor import CommandProcessor

    processor = object.__new__(CommandProcessor)
    processor.queryParts, processor.session = flow_step_parts, flow_step_parts.session
    processor.hist = Mock()
    processor.hist.prompt.side_effect = ["", "c:", "f:", "b:", "", "s: a.pdf"]
    monkeypatch.setattr(flow_step_parts, "edit_settings", Mock())
    monkeypatch.setattr(
        flow_step_parts,
        "edit_flow",
        lambda: setattr(flow_step_parts.session, "bm25_weight", 0.6),
    )
    assert processor.configure_and_query().query == "summarize: a.pdf"
    flow_step_parts.edit_settings.assert_called_once_with()
    prompts = [
        ("Settings" if "Settings>" in call.args[0] else "Question")
        for call in processor.hist.prompt.call_args_list
    ]
    assert prompts == [
        "Settings",
        "Question",
        "Question",
        "Question",
        "Settings",
        "Question",
    ]
    output = capsys.readouterr().out
    assert output.count("Settings commands") == 2 and "bm25_weight=0.6" in output


def test_flow_editor_announces_every_step_a_setting_updates(
    flow_step_parts,
    flow_editor,
    monkeypatch,
):
    from Gui.FlowEditor import _cells
    from Orchestrator.FlowVisionalizer import _SETTING_STEPS

    def steps(text: str) -> set[str]:
        found: set[str] = set()
        for first, last in re.findall(r"F(\d\d)(?:-F(\d\d))?", text):
            found.update(
                f"F{number:02d}" for number in range(int(first), int(last or first) + 1)
            )
        return found

    monkeypatch.setenv("WEB_SEARCH_MODE", "1")
    flow_editor._reload()
    updated: dict[str, set[str]] = {}
    # Another strategy changes unrelated settings; web_only hides later local changes.
    names = [name for name in _SETTING_STEPS if name not in {"strategy", "web_search"}]
    for name in [*names, "web_search"]:
        reference = next(
            row.reference
            for row in flow_editor.rows
            if name in {cell.name for cell in _cells(row)}
        )
        _select(flow_editor, reference, name)
        announced = steps(flow_editor._info(flow_editor.current())[0])
        updated[name] = set()
        # Switches end up on; weights reject "true" and stay at zero.
        for value in flow_editor._choices(name) or ("1", "0", "true"):
            flow_editor._run(flow_editor.current(), "=", value)
            updated[name] |= steps(flow_editor.message.partition("updated ")[2])
        assert updated[name] and updated[name] <= announced, name

    assert updated["hyde_weight"] == {"F30", "F31", "F32", "F33"}
    assert updated["retrieval_language"] == {"F05", "F15"}
    assert {"F20", "F21"} <= updated["regex_weight"]
    assert {"F29", "F35", "F36"} <= updated["web_search"]


def test_flow_editor_types_and_nudges_weights(flow_step_parts, flow_editor):
    session = flow_step_parts.session
    _select(flow_editor, "F23/main", "bm25_weight")
    _press(flow_editor, "0", ".", "6", "5", "backspace", "enter")
    assert session.bm25_weight == 0.6
    _press(flow_editor, "+", "+", "-")
    assert session.bm25_weight == 0.7
    _press(flow_editor, "enter", "0", "enter", "-")
    assert session.bm25_weight == 0.0
    assert "retriever weight is zero" in flow_editor.rows[flow_editor.row].message


def test_flow_editor_keeps_a_rejected_number_open_and_escape_cancels(
    flow_step_parts, flow_editor
):
    before = flow_step_parts.session.bm25_weight
    _select(flow_editor, "F23/main", "bm25_weight")
    _press(flow_editor, "1", ".", ".", "enter")
    assert flow_editor.mode == "type"
    assert flow_editor.message.startswith("⚠")
    _press(flow_editor, "escape")
    assert flow_editor.mode == "browse"
    assert flow_step_parts.session.bm25_weight == before
    assert flow_editor.handle("escape") is False


@pytest.mark.parametrize(
    "reference, name",
    [
        ("F03", "query_rewrite"),
        ("F05", "retrieval_language"),
        ("F55", "confidence_evaluation"),
        ("F22/main", "main_retrieval_query_source"),
        ("F42/overall", "reranking_query_source"),
        ("F22/secondary", "secondary_guardrail_query_source"),
        ("F34", "fetch_page_content"),
        ("F45", "strategy"),
    ],
)
def test_flow_editor_offers_only_accepted_choices(flow_editor, reference, name):
    _select(flow_editor, reference, name)
    options = flow_editor._choices(name)
    current = flow_editor.current().value
    assert current in options
    for _ in options:
        following = options[(options.index(current) + 1) % len(options)]
        # The entry after the last option restores the default.
        _press(flow_editor, "enter")
        steps = (
            1
            if following != options[0]
            else len(flow_editor.options) - len(options) + 1
        )
        _press(flow_editor, *["right"] * steps, "enter")
        assert "⚠" not in flow_editor.message
        assert flow_editor.current().value == following
        current = flow_editor.current().value


@pytest.mark.parametrize(
    "reference, name, attr, typed, expected",
    [
        (
            "F03",
            "referent_confidence_threshold",
            "referent_confidence_threshold",
            "0.8",
            0.8,
        ),
        ("F06", "rewrite_context", "max_history_turns", "2", 2),
        ("F22/main", "fetch_k", "retriever_k", "60", 60),
        ("F34", "web_fetch_k", "web_fetch_k", "4", 4),
        ("F42/overall", "web_weight", "web_weight", "0.7", 0.7),
        ("F45", "context_chunks", "final_chunks_to_llm", "20", 20),
        ("F45", "threshold", "chroma_threshold", "0.4", 0.4),
        ("F45", "file_cap", "per_file_limit", "8", 8),
        ("F45", "web_rerank_threshold", "web_rerank_threshold", "0.2", 0.2),
        ("F50", "temperature", "temperature", "0.3", 0.3),
        ("F50", "max_output_tokens", "max_output_tokens_override", "512", 512),
        ("F50", "context_size", "context_size_override", "4096", 4096),
    ],
)
def test_flow_editor_changes_and_resets_tuning_values(
    flow_step_parts,
    flow_editor,
    reference,
    name,
    attr,
    typed,
    expected,
):
    session = flow_step_parts.session
    _select(flow_editor, reference, name)
    before, status = (
        flow_editor.current().value,
        flow_editor.rows[flow_editor.row].status,
    )
    default = getattr(session, attr)
    _press(flow_editor, *typed, "enter")
    assert getattr(session, attr) == expected
    assert flow_editor.current().value == typed != before
    assert flow_editor.rows[flow_editor.row].status == status
    _press(flow_editor, "delete")
    assert getattr(session, attr) == default
    assert flow_editor.current().value == before


def test_disabled_chat_history_turns_the_rewrite_steps_off(
    flow_step_parts, flow_editor
):
    def status(reference: str) -> str:
        return next(
            row.message for row in flow_editor.rows if row.reference == reference
        )

    _select(flow_editor, "F06", "use_chat_context")
    _press(flow_editor, " ")
    assert flow_step_parts.session.use_chat_context is False
    assert status("F06") == status("F07") == "– off: chat history disabled"
    assert not status("F03").startswith("– off")
    _press(flow_editor, "delete")
    assert flow_step_parts.session.use_chat_context is True
    assert status("F06").startswith("? conditional")


def test_choosing_the_active_strategy_keeps_changed_values(
    flow_step_parts, flow_editor
):
    flow_step_parts.session.bm25_weight = 0.4
    _select(flow_editor, "F45", "strategy")
    _press(flow_editor, "enter", "enter")
    assert flow_editor.message == "No change"
    assert flow_step_parts.session.bm25_weight == 0.4


def test_response_language_command_and_editor(flow_step_parts, flow_editor, capsys):
    session = flow_step_parts.session
    languages = flow_step_parts._response_languages()
    language = next(name for name in languages if name != "english")
    _run(flow_step_parts, f"preferred_response_language={language.upper()}")
    assert session.preferred_response_language == language
    _run(flow_step_parts, "preferred_response_language=klingon")
    assert session.preferred_response_language == language
    assert "Invalid preferred_response_language 'klingon'" in capsys.readouterr().out
    flow_editor._reload()
    _select(flow_editor, "F50", "preferred_response_language")
    assert flow_editor.current().value == language
    _press(flow_editor, "delete")
    assert session.preferred_response_language is None
    assert flow_editor.current().value == "auto"
    _press(flow_editor, "enter", "enter")
    assert session.preferred_response_language == languages[0]


@pytest.fixture
def settings_editor(flow_step_parts, monkeypatch):
    """The editor as chat builds it, without starting the full-screen application."""
    import Chat.QueryParts as module

    editors = []
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: True))
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    monkeypatch.setattr(
        module.SettingsListEditor, "run", lambda self: editors.append(self) or ""
    )
    _run(flow_step_parts, "chat")
    return editors[0]


def _select_listed(editor, name: str) -> None:
    editor.row, editor.cell = next(
        (r, c)
        for r, row in enumerate(editor.rows)
        for c, cell in enumerate(row.cells)
        if cell.name == name
    )


def test_settings_editor_offers_exactly_the_listed_settings(
    flow_step_parts, settings_editor, capsys
):
    capsys.readouterr()
    flow_step_parts.show_settings()
    listed = capsys.readouterr().out
    cells = [cell for row in settings_editor.rows for cell in row.cells if cell.name]
    assert len(cells) == len({cell.name for cell in cells})
    assert all(f" {cell.text}" in listed for cell in cells)
    assert {cell.name for cell in cells} >= {
        "debug_level",
        "collection",
        "file",
        "web_search",
        "terminal_line_size",
    }


@pytest.mark.parametrize(
    "name, attr, keys, expected",
    [
        ("history_keep", "turns", ["7", "enter"], 7),
        ("summary_temperature", "summary_temperature", ["0", ".", "5", "enter"], 0.5),
        ("summary_length", "summary_length", ["enter", "right", "enter"], "long"),
        ("flow_visualizer", "flow_visualizer", [" "], False),
        ("debug_mode", "debug_mode", ["enter", "right", "enter"], "ge"),
    ],
)
def test_settings_editor_changes_values(
    flow_step_parts, settings_editor, monkeypatch, name, attr, keys, expected
):
    monkeypatch.setattr(flow_step_parts.cfg, "set", Mock())
    _select_listed(settings_editor, name)
    before = settings_editor.current().value
    _press(settings_editor, *keys)
    assert getattr(flow_step_parts.session, attr) == expected
    assert settings_editor.current().value == str(expected).lower() != before


def test_settings_editor_keeps_the_debug_mode_when_the_level_changes(
    flow_step_parts, settings_editor, monkeypatch
):
    monkeypatch.setattr(flow_step_parts.cfg, "set", Mock())
    flow_step_parts.session.debug_mode = "ge"
    _select_listed(settings_editor, "debug_level")
    _press(settings_editor, "enter", "right", "enter")
    assert flow_step_parts.session.debug_level == 3010
    assert flow_step_parts.session.debug_mode == "ge"


def test_settings_editor_rejects_an_invalid_number(flow_step_parts, settings_editor):
    _select_listed(settings_editor, "summary_temperature")
    _press(settings_editor, "2", "enter")
    assert settings_editor.mode == "type" and settings_editor.message.startswith("⚠")
    assert flow_step_parts.session.summary_temperature is None


@pytest.mark.parametrize(
    "name", ["collection", "chat_name", "file", "path", "metadata"]
)
def test_settings_editor_hands_lists_to_their_picker(settings_editor, name):
    _select_listed(settings_editor, name)
    assert settings_editor.handle("5") is True and settings_editor.mode == "browse"
    assert settings_editor.handle("enter") is False
    assert settings_editor.picker == name


def test_chat_settings_without_a_terminal(flow_step_parts, monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: False))
    _run(flow_step_parts, "chat")
    output = capsys.readouterr().out
    assert "needs an interactive terminal" in output and "Chat settings" in output


@pytest.mark.parametrize(
    "reference, name",
    [
        ("F03", "query_rewrite"),
        ("F05", "retrieval_language"),
        ("F22/main", "main_retrieval_query_source"),
        ("F34", "fetch_page_content"),
        ("F55", "confidence_evaluation"),
        ("F45", "strategy"),
    ],
)
def test_flow_editor_marks_current_and_default_choices(
    flow_step_parts, flow_editor, monkeypatch, reference, name
):
    from Gui.Colors import CHOICE_CURRENT, CHOICE_DEFAULT

    monkeypatch.setitem(
        flow_step_parts.cfg.cfg, "_ACTIVE_CHUNK_SELECT_STRATEGY", "DEFAULT"
    )
    _select(flow_editor, reference, name)
    options, default = flow_editor._choices(name), flow_editor.current().value
    changed = 1 if default == options[0] else 0
    away, back = ("right", "left") if changed else ("left", "right")
    _press(
        flow_editor,
        "enter",
        *[away] * abs(changed - options.index(default)),
        "enter",
        "enter",
    )
    before = vars(flow_step_parts.session).copy()
    footer = flow_editor._footer().value
    assert f"{CHOICE_CURRENT}current: {options[changed]}" in footer
    assert f"{CHOICE_DEFAULT}default: {default}" in footer
    assert f"{CHOICE_DEFAULT} {default} " in footer
    _press(flow_editor, back)
    assert f"{CHOICE_CURRENT} {options[changed]} " in flow_editor._footer().value
    assert vars(flow_step_parts.session) == before


def test_debug_default_is_the_startup_level(
    flow_step_parts, settings_editor, monkeypatch
):
    monkeypatch.setattr(flow_step_parts.cfg, "set", Mock())
    flow_step_parts._startup_debug = {"debug_level": "3000", "debug_mode": "le"}
    _select_listed(settings_editor, "debug_level")
    _press(settings_editor, "enter", "right", "enter", "enter")
    footer = settings_editor._footer().value
    assert "current: 3010" in footer and "default: 3000" in footer


@pytest.mark.parametrize(
    "name, changed, current, default",
    [
        ("hyde", "enable_hyde_retriever", "true", "false"),
        (
            "query_rewrite",
            "enable_query_rewrite",
            "salient_fallback",
            "salient_fallback",
        ),
        ("collection", None, "Docs", ""),
    ],
)
def test_picker_marks_use_effective_values(
    flow_step_parts, name, changed, current, default
):
    flow_step_parts.session.collection_name = "Docs"
    if changed:
        setattr(flow_step_parts.session, changed, True)
    before = vars(flow_step_parts.session).copy()
    assert flow_step_parts._value_text(name) == current
    assert flow_step_parts._default_text(name) == default
    assert vars(flow_step_parts.session) == before


def test_flow_editor_rejects_an_out_of_range_referent_threshold(
    flow_step_parts, flow_editor
):
    before = flow_step_parts.session.referent_confidence_threshold
    _select(flow_editor, "F03", "referent_confidence_threshold")
    _press(flow_editor, "2", "enter")
    assert flow_editor.mode == "type" and flow_editor.message.startswith("⚠")
    assert flow_step_parts.session.referent_confidence_threshold == before


def test_flow_editor_reports_web_search_blocked_by_the_administrator(
    flow_step_parts, flow_editor, monkeypatch
):
    monkeypatch.setenv("WEB_SEARCH_MODE", "0")
    _select(flow_editor, "F34", "web_search")
    _press(flow_editor, "enter", "right", "enter")
    assert "disabled by administrator" in flow_editor.message
    assert flow_step_parts.session.web_search is False


def test_flow_editor_reference_jumps_and_fixed_rows_cannot_change(
    flow_step_parts, flow_editor
):
    before = flow_step_parts.session_values()
    flow_editor.row = next(
        i for i, row in enumerate(flow_editor.rows) if row.reference == "F54"
    )
    _press(flow_editor, "enter")
    assert flow_editor.rows[flow_editor.row].reference == "F52"
    for reference in ("F41", "F01"):
        flow_editor.row = next(
            i for i, row in enumerate(flow_editor.rows) if row.reference == reference
        )
        _press(flow_editor, "enter", " ", "delete", "5", "right")
    assert flow_step_parts.session_values() == before


@pytest.fixture
def selectable_flows(flow_step_parts, monkeypatch):
    """Undo the fixture's flow stubs, so that selecting a flow applies its real defaults."""
    from Orchestrator import FlowConfig

    for name in ("applyOrchestrationFlowDefaults", "_default_orchestration_flow"):
        monkeypatch.delattr(flow_step_parts, name)
    names = list(FlowConfig.load_flow_map(flow_step_parts.cfg))
    monkeypatch.setattr(flow_step_parts, "allowed_orchestration_flows", names)
    monkeypatch.setattr(FlowConfig, "allowed_flow_names", Mock(return_value=names))
    flow_step_parts.applyOrchestrationFlowDefaults("NATIVE_ALL")
    return names


def _choose_flow(editor, names: list[str], name: str) -> None:
    _press(editor, "f")
    distance = names.index(name) - names.index(editor.flow)
    _press(editor, *["right" if distance > 0 else "left"] * abs(distance), "enter")


def test_flow_editor_switches_the_flow_and_keeps_weights(
    selectable_flows, flow_step_parts, flow_editor
):
    session = flow_step_parts.session
    session.bm25_weight = 0.4
    _choose_flow(flow_editor, selectable_flows, "ENGLISH_VECTOR")
    assert session.orchestrator_flow == flow_editor.flow == "ENGLISH_VECTOR"
    assert (
        "orchestrator_flow=ENGLISH_VECTOR" in flow_editor.message
        and "F20-F28" in flow_editor.message
    )
    bm25 = next(row for row in flow_editor.rows if row.reference == "F23/main")
    assert bm25.status == "– off" and "bm25=false" in bm25.settings
    assert session.bm25_weight == 0.4
    _press(flow_editor, "delete")
    assert (
        flow_editor.flow
        == session.orchestrator_flow
        == flow_step_parts._default_orchestration_flow()
    )


def test_flow_editor_keeps_changed_switches_when_the_flow_stays(
    selectable_flows, flow_step_parts, flow_editor
):
    flow_step_parts.session.enable_bm25_retriever = False
    _press(flow_editor, "f", "enter")
    assert flow_editor.message == "No change"
    _press(flow_editor, "f", "right", "escape")
    assert flow_editor.flow == "NATIVE_ALL"
    assert flow_step_parts.session.enable_bm25_retriever is False


@pytest.mark.parametrize(
    "depth, selected",
    [
        ("DEPTH_24_BIT", "ansiblack bg:#fff0aa"),
        ("DEPTH_1_BIT", "reverse"),
    ],
)
def test_flow_editor_opens_at_the_flow_and_highlights_the_selection(
    flow_editor, monkeypatch, depth, selected
):
    from types import SimpleNamespace
    from prompt_toolkit.formatted_text import to_formatted_text
    import Gui.SettingsEditor as module

    def highlighted(text) -> str:
        return "".join(
            part[1] for part in to_formatted_text(text) if part[0].strip() == selected
        )

    size = SimpleNamespace(get_size=lambda: SimpleNamespace(columns=160))
    app = SimpleNamespace(color_depth=getattr(module.ColorDepth, depth), output=size)
    monkeypatch.setattr(module, "get_app", lambda: app)
    assert highlighted(flow_editor._header()) == flow_editor.flow
    assert highlighted(flow_editor._body()) == ""
    _select(flow_editor, "F23/main", "bm25_weight")
    assert highlighted(flow_editor._header()) == ""
    assert highlighted(flow_editor._body()) == flow_editor.current().text


def test_flow_editor_title_is_above_the_first_step(selectable_flows, flow_editor):
    for key in ("home", "up"):
        flow_editor.row = 0
        _press(flow_editor, key, key, "right", "5", "+")
        assert flow_editor.current().name == "orchestrator_flow"
        assert flow_editor.mode == "browse"
    _press(flow_editor, "down")
    assert flow_editor.rows[flow_editor.row].reference == "F01"


def test_flow_editor_falls_back_to_the_chart_without_a_terminal(
    flow_step_parts, monkeypatch, capsys
):
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: False))
    _run(flow_step_parts, "flow")
    output = capsys.readouterr().out
    assert "needs an interactive terminal" in output and "[F23] * main" in output


def _screens(
    qp, monkeypatch, columns: int, batches: list[str], command: str = "flow"
) -> list[str]:
    """Send real keys through the real application, in a window shorter than the chart."""
    from prompt_toolkit.application import create_app_session
    from prompt_toolkit.data_structures import Size
    from prompt_toolkit.input import create_pipe_input
    from prompt_toolkit.output import DummyOutput
    import Gui.SettingsEditor as module

    class Output(DummyOutput):
        def get_size(self) -> Size:
            return Size(rows=24, columns=columns)

    screens: list[str] = []

    class TrackedApplication(module.Application):
        def __init__(self, *args, **kwargs) -> None:
            super().__init__(*args, **kwargs)
            self.after_render += self._capture

        def _capture(self, app) -> None:
            screen = app.renderer._last_screen
            if screen is not None:
                screens.append(
                    "\n".join(
                        "".join(screen.data_buffer[y][x].char for x in range(columns))
                        for y in range(24)
                    )
                )
                if batches:
                    keyboard.send_text(batches.pop(0))

    monkeypatch.setattr(module, "Application", TrackedApplication)
    monkeypatch.setattr("sys.stdin", Mock(isatty=lambda: True))
    monkeypatch.setattr("sys.stdout.isatty", lambda: True, raising=False)
    with create_pipe_input() as keyboard, create_app_session(
        input=keyboard, output=Output()
    ):
        _settings_prompt(qp, command)
    return screens


@pytest.mark.parametrize("columns", [160, 80])
def test_flow_editor_application_switches_the_flow(
    selectable_flows, flow_step_parts, monkeypatch, columns
):
    steps = selectable_flows.index("ENGLISH_BM25") - selectable_flows.index(
        "NATIVE_ALL"
    )
    screens = _screens(
        flow_step_parts, monkeypatch, columns, ["\r", "\x1b[C" * steps, "\r", "q"]
    )
    assert flow_step_parts.session.orchestrator_flow == "ENGLISH_BM25"
    choosing = next(screen for screen in screens if "BM25 retrieval only" in screen)
    assert all(name in choosing for name in selectable_flows)
    assert "Enter apply" in choosing and "━▶ Flow NATIVE_ALL" in choosing
    assert "━▶ Flow ENGLISH_BM25" in screens[-1]


@pytest.mark.parametrize("columns", [160, 80])
def test_flow_editor_application_from_the_settings_prompt(
    flow_step_parts, monkeypatch, capsys, columns
):
    rows = flow_step_parts.flow_rows()
    target = next(i for i, row in enumerate(rows) if row.reference == "F23/main")
    screens = _screens(
        flow_step_parts,
        monkeypatch,
        columns,
        ["\x1b[B" * (target + 1), "\x1b[C", "0.6", "\r", "q"],
    )
    assert flow_step_parts.session.bm25_weight == 0.6
    final = screens[-1]
    assert "Flow NATIVE_ALL" in final and "Esc close" in final
    assert any(
        line.startswith("━▶") and "[F23] * main" in line for line in final.splitlines()
    )
    assert "bm25_weight=0.6" in final
    assert any(
        "bm25_weight (now " in screen and ": 0.6" in screen for screen in screens
    )
    updated = capsys.readouterr().out.split("Updated flow steps:")[1]
    assert "bm25_weight=0.6" in updated


@pytest.mark.parametrize("columns", [160, 80])
def test_settings_editor_application_returns_after_a_picker(
    flow_step_parts, monkeypatch, columns
):
    def pick(name: str) -> None:
        assert name == "chat_name"
        flow_step_parts.session.chat_name = "Picked"

    monkeypatch.setattr(flow_step_parts, "_open", pick)
    screens = _screens(
        flow_step_parts,
        monkeypatch,
        columns,
        ["\x1b[C", "\r", "\x1b[B", "q"],
        "chat",
    )
    after = next(screen for screen in screens if "chat_name='Picked'" in screen)
    cursor = next(line for line in after.splitlines() if line.startswith("━▶"))
    assert "Talk with" in cursor and "chat_name='Picked'" in cursor
    assert (
        "Chat settings · changes apply to this session" in after
        and "Esc close" in after
    )


def test_settings_editor_opens_the_flow_editor(flow_step_parts, monkeypatch):
    screens = _screens(
        flow_step_parts, monkeypatch, 160, ["\x1b[F", "\r", "q", "q"], "chat"
    )
    assert any("━▶ Flow NATIVE_ALL" in screen for screen in screens)
    assert "open the flow editor" in screens[-1]
