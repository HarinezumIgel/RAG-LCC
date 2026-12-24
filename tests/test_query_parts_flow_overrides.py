"""CLI knobs for flow overrides (reranking_query_source, retrieval_language, flow aliases)."""

from unittest.mock import Mock
from unittest.mock import MagicMock

import logging

import pytest

from Chat.QueryParts import Cmd, QueryParts
from Commons.Exceptions import ConfigurationError
from Config.Config import Config
from Globals.Session import Session
from Gui.Picker import RETURN_LABEL
from Helpers.Helpers import Helpers
from Helpers.DebugHelper import DebugHelper


@pytest.fixture
def query_parts(monkeypatch: pytest.MonkeyPatch):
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
    return qp


def test_rerank_query_source_set_show_clear(query_parts, capsys):
    query_parts.apply(Cmd("reranking_query_source", "=", "original_query"))
    assert query_parts.session.reranking_query_source == "ORIGINAL_QUERY"
    query_parts.apply(Cmd("reranking_query_source", "?"))
    assert "[reranking_query_source] ORIGINAL_QUERY" in capsys.readouterr().out
    query_parts.apply(Cmd("reranking_query_source", "-"))
    assert query_parts.session.reranking_query_source is None


def test_hyde_weight_set_show_and_invalid_values(query_parts, capsys):
    query_parts.apply(Cmd("hyde_weight", "=", "0.5"))
    assert query_parts.session.hyde_weight == 0.5
    query_parts.apply(Cmd("hyde_weight", "?"))
    assert "[hyde_weight] 0.5" in capsys.readouterr().out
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


def test_flow_visualizer_setting_set_show_invalid_and_clear(query_parts, capsys):
    assert query_parts.session.flow_visualizer is True
    query_parts.apply(Cmd("flow_visualizer", "=", "true"))
    assert query_parts.session.flow_visualizer is True
    query_parts.apply(Cmd("flow_visualizer", "?"))
    assert "[flow_visualizer]" in capsys.readouterr().out
    query_parts.apply(Cmd("flow_visualizer", "=", "invalid"))
    assert query_parts.session.flow_visualizer is True
    assert "Invalid" in capsys.readouterr().out
    query_parts.apply(Cmd("flow_visualizer", "-"))
    assert query_parts.session.flow_visualizer is False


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
    assert "Invalid" in capsys.readouterr().out


def test_invalid_rerank_query_source_keeps_previous(query_parts, capsys):
    query_parts.session.reranking_query_source = "REWRITTEN_QUERY"
    query_parts.apply(Cmd("reranking_query_source", "=", "bogus"))
    assert "Invalid reranking_query_source" in capsys.readouterr().out
    assert query_parts.session.reranking_query_source == "REWRITTEN_QUERY"


def test_retrieval_language_set_show_clear(query_parts, capsys):
    query_parts.apply(Cmd("retrieval_language", "=", "native"))
    assert query_parts.session.retrieval_language_override == "NATIVE"
    query_parts.apply(Cmd("retrieval_language", "?"))
    assert "[retrieval_language] NATIVE" in capsys.readouterr().out
    query_parts.apply(Cmd("retrieval_language", "-"))
    assert query_parts.session.retrieval_language_override is None


def test_invalid_retrieval_language_keeps_previous(query_parts, capsys):
    query_parts.session.retrieval_language_override = "ENGLISH"
    query_parts.apply(Cmd("retrieval_language", "=", "german"))
    assert "Invalid retrieval_language" in capsys.readouterr().out
    assert query_parts.session.retrieval_language_override == "ENGLISH"


def test_keyword_action_splitter_alias_set_clear_and_help(query_parts, capsys):
    query_parts.split_regex = Mock()
    query_parts.split_regex.split.return_value = ["keyword_action_splitter=true"]
    query_parts.compiled_regex = Mock()
    match = query_parts.compiled_regex.match.return_value
    match.group.side_effect = lambda index: ("keyword_action_splitter", "=", "true")[
        index - 1
    ]
    token = query_parts.handle("keyword_action_splitter=true")[0].token
    query_parts.apply(Cmd(token, "=", "true"))
    assert query_parts.session.enable_keyword_action_splitter is True
    query_parts.help()
    assert "keyword_action_splitter:" in capsys.readouterr().out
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


def test_hyde_command_set_show_clear_and_flow_default(query_parts, capsys):
    query_parts.applyOrchestrationFlowDefaults("NATIVE_ALL")
    assert query_parts.session.enable_hyde_retriever is False
    query_parts.apply(Cmd("enable_hyde_retriever", "=", "true"))
    assert query_parts.session.enable_hyde_retriever is True
    query_parts.apply(Cmd("enable_hyde_retriever", "?"))
    assert "True" in capsys.readouterr().out
    query_parts.apply(Cmd("enable_hyde_retriever", "-"))
    assert query_parts.session.enable_hyde_retriever is None


@pytest.mark.parametrize(
    "command",
    [Cmd("orchestrator_flow", "!"), Cmd("orchestrator_flow", "*", "")],
)
def test_orchestration_flow_pickers_include_explanations(
    query_parts,
    monkeypatch: pytest.MonkeyPatch,
    command: Cmd,
) -> None:
    import Chat.QueryParts as module

    flow_name = query_parts.allowed_orchestration_flows[0]
    explanation = query_parts.cfg.get_dict("_ORCHESTRATION_FLOWS")[flow_name][
        "explanation"
    ]
    picker = Mock(return_value=flow_name)
    monkeypatch.setattr(module, "pick_value", picker)
    query_parts.applyOrchestrationFlowDefaults = Mock(return_value=flow_name)
    query_parts.print_values = Mock()

    query_parts.apply(command)

    choices = picker.call_args.kwargs["choices"]
    flow_choice = next(choice for choice in choices if choice.value == flow_name)
    assert " ".join(explanation.split()) in " ".join(flow_choice.name.split())
    assert flow_choice.name.startswith(f"{flow_name} — ")
    assert picker.call_args.kwargs["multiline"] is True
    assert picker.call_args.kwargs["max_height"] == "100%"


@pytest.mark.parametrize("columns", [40, 60, 80, 120])
def test_flow_picker_wraps_explanations_to_terminal_width(
    query_parts,
    monkeypatch: pytest.MonkeyPatch,
    columns: int,
) -> None:
    import os
    import Chat.QueryParts as module
    from rich.cells import cell_len

    monkeypatch.setattr(
        module.shutil, "get_terminal_size", lambda: os.terminal_size((columns, 30))
    )
    flows = query_parts.cfg.get_dict("_ORCHESTRATION_FLOWS")
    choices = query_parts._orchestration_flow_choices()

    assert any("\n" in choice.name for choice in choices)
    for choice in choices:
        expected = f"{choice.value} — {flows[choice.value]['explanation']}"
        assert " ".join(choice.name.split()) == " ".join(expected.split())
        assert all(cell_len(line) <= columns - 2 for line in choice.name.splitlines())


def test_help_matches_startup_sections_and_keeps_all_commands(query_parts, capsys):
    query_parts.help()
    output = capsys.readouterr().out
    headings = [
        "Chat settings",
        "Summarize settings",
        "Retrieval settings",
        "Orchestration settings",
    ]
    positions = [output.index(heading) for heading in headings]
    assert positions == sorted(positions)
    for key, spec in QueryParts.COMMAND_SPECS.items():
        assert f"      ▶ {key}:" in output
        assert spec["prompt"] in output
    assert output.index("      ▶ reranking_query_source:") > positions[3]
    assert output.index("      ▶ summary_length:") > positions[1]
    assert output.index("      ▶ threshold:") > positions[2]
    assert "show? displays grouped current values" in output
    assert "summarize: name or full path" in output
    assert "strategy*name / orchestrator_flow*FLOW" in output
    for key in (
        "query_rewrite",
        "pronoun_subst",
        "rerank",
        "low_recall_rescue",
        "low_score_fallback",
        "grounding",
        "vector",
        "bm25",
        "graph",
        "regex",
    ):
        assert f"      ▶ {key}:" in output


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
    assert help_output.count("      ▶ file_cap:") == 1
    assert help_output.count("      ▶ use_chat_context:") == 1


@pytest.mark.parametrize("enabled", [True, False])
def test_query_rewrite_settings_have_separate_group(query_parts, capsys, enabled):
    query_parts.session.use_chat_context = True
    query_parts.session.turns = 10
    query_parts.session.prune_batch = 5
    query_parts.session.max_history_turns = 3
    query_parts.split_regex = Mock()
    query_parts.split_regex.split.return_value = [
        f"query_rewrite={str(enabled).lower()}"
    ]
    query_parts.compiled_regex = Mock()
    match = query_parts.compiled_regex.match.return_value
    match.group.side_effect = lambda index: (
        "query_rewrite",
        "=",
        str(enabled).lower(),
    )[index - 1]
    query_parts.apply(query_parts.handle(f"query_rewrite={str(enabled).lower()}")[0])
    assert query_parts.session.enable_query_rewrite is enabled

    query_parts.print_values()
    output = capsys.readouterr().out
    chat_line = next(
        line for line in output.splitlines() if "use_chat_context=True" in line
    )
    rewrite_line = next(
        line for line in output.splitlines() if "rewrite_context=3" in line
    )
    assert "history_keep=10" in chat_line and "history_prune=5" in chat_line
    expected_mode = "salient_fallback" if enabled else "off"
    assert f"query_rewrite='{expected_mode}'" in rewrite_line
    assert "topic_summary" not in output
    assert "rewrite_context" not in chat_line
    assert "Query Rewrite" in rewrite_line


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
def test_summarize_settings_set_show_clear(
    query_parts: QueryParts,
    capsys: pytest.CaptureFixture[str],
    name: str,
    raw: str,
    expected: str | float | int,
) -> None:
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, name) == expected
    query_parts.apply(Cmd(name, "?"))
    assert f"[{name}] {expected}" in capsys.readouterr().out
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


@pytest.mark.parametrize(
    "name, selection",
    [
        ("summary_length", "long"),
        ("summary_temperature", "0.5"),
        ("chunk_overlap", "3"),
    ],
)
def test_summary_pickers_apply_values(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    selection: str,
) -> None:
    import Chat.QueryParts as module

    picker = MagicMock()
    picker.select.return_value.execute.return_value = selection
    picker.text.return_value.execute.return_value = selection
    monkeypatch.setattr(module, "inquirer", picker)
    query_parts.apply(Cmd(name, "!"))
    expected = {
        "summary_length": "long",
        "summary_temperature": 0.5,
        "chunk_overlap": 3,
    }
    assert getattr(query_parts.session, name) == expected[name]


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
def test_referent_settings_set_show_clear(
    query_parts, capsys, name, attr, raw, expected
):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"confidence_threshold": 0.75, "ambiguity_margin": 0.05}
        if key == "_REFERENT_RESOLUTION"
        else default
    )
    initial = query_parts.session_values()[name]
    query_parts.apply(Cmd(name, "=", raw))
    assert getattr(query_parts.session, attr) == expected
    query_parts.apply(Cmd(name, "?"))
    assert f"[{name}] {expected}" in capsys.readouterr().out
    query_parts.session.reset_turn_state()
    assert getattr(query_parts.session, attr) == expected
    query_parts.apply(Cmd(name, "-"))
    assert getattr(query_parts.session, attr) is None
    query_parts.apply(Cmd(name, "?"))
    assert f"[{name}] {initial}" in capsys.readouterr().out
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


@pytest.mark.parametrize(
    "name,selection,expected",
    [
        ("referent_confidence_threshold", "0.3", 0.3),
        ("referent_ambiguity_margin", "0.2", 0.2),
    ],
)
def test_referent_setting_pickers(query_parts, monkeypatch, name, selection, expected):
    import Chat.QueryParts as module

    picker = MagicMock()
    picker.select.return_value.execute.return_value = selection
    picker.text.return_value.execute.return_value = selection
    monkeypatch.setattr(module, "inquirer", picker)
    query_parts.apply(Cmd(name, "!"))
    assert (
        getattr(query_parts.session, query_parts.COMMAND_SPECS[name]["attr"])
        == expected
    )
    from prompt_toolkit.validation import ValidationError

    validator = picker.text.call_args.kwargs["validate"]
    with pytest.raises(ValidationError):
        validator("nan")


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
    monkeypatch.setattr(query_parts, "_defaults", Mock())
    monkeypatch.setattr(query_parts, "applyOrchestrationFlowDefaults", Mock())
    monkeypatch.setattr(
        query_parts, "_default_orchestration_flow", Mock(return_value="")
    )
    query_parts._initialized = False
    QueryParts.__init__(query_parts, cfg=query_parts.cfg, pretty=Mock(), helpers=Mock())
    return query_parts


def test_hyde_alias_and_picker_use_real_command_parser(
    initialized_query_parts, monkeypatch
):
    import Chat.QueryParts as module

    qp = initialized_query_parts
    for command in qp.handle("hyde=true"):
        qp.apply(command)
    assert qp.session.enable_hyde_retriever is True
    monkeypatch.setattr(module, "pick_value", Mock(return_value=False))
    for command in qp.handle("hyde!"):
        qp.apply(command)
    assert qp.session.enable_hyde_retriever is False
    assert qp.session_values()["hyde"] is False


@pytest.mark.parametrize(
    "name", ["indexed_queries_alternatives", "rerank_low_score_fallback"]
)
def test_config_boolean_override_commands(
    initialized_query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    name: str,
) -> None:
    import Chat.QueryParts as module

    qp = initialized_query_parts
    monkeypatch.setattr(qp.cfg, "get_bool", Mock(return_value=False))
    assert qp.session_values()[name] is False
    for command in qp.handle(f"{name}=true"):
        qp.apply(command)
    assert getattr(qp.session, name) is True
    qp.apply(Cmd(name, "?"))
    assert f"[{name}] True (session)" in capsys.readouterr().out
    qp.apply(Cmd(name, "=", "invalid"))
    assert getattr(qp.session, name) is True
    assert "boolean" in capsys.readouterr().out
    monkeypatch.setattr(module, "pick_value", Mock(return_value=False))
    qp.apply(Cmd(name, "!"))
    assert getattr(qp.session, name) is False
    qp.apply(Cmd(name, "-"))
    assert getattr(qp.session, name) is None
    qp.apply(Cmd(name, "?"))
    assert f"[{name}] False (config)" in capsys.readouterr().out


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
    line = next(line for line in output.splitlines() if "Referent Resolution" in line)
    assert "referent_resolution=" not in line
    assert "referent_confidence_threshold=0.75" in line
    assert "referent_ambiguity_margin=0.05" in line
    query_parts.help()
    output = capsys.readouterr().out
    assert output.index("Referent Resolution") < output.index("Summarize settings")


@pytest.mark.parametrize("mode", ["salient", "salient_fallback", "last_answer", "off"])
def test_query_rewrite_mode_set_show_clear_and_session_isolation(
    query_parts, capsys, mode
):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
    )
    query_parts.apply(Cmd("enable_query_rewrite", "=", mode))
    assert query_parts.session.query_rewrite_mode == mode
    assert query_parts.session.enable_query_rewrite is (mode != "off")
    query_parts.session.reset_turn_state()
    query_parts.apply(Cmd("enable_query_rewrite", "?"))
    assert f"[query_rewrite] {mode}" in capsys.readouterr().out
    assert query_parts.session_values()["query_rewrite"] == mode
    assert Session().query_rewrite_mode is None
    query_parts.apply(Cmd("enable_query_rewrite", "=", "invalid"))
    assert query_parts.session.query_rewrite_mode == mode
    assert "query_rewrite must be one of" in capsys.readouterr().out
    query_parts.apply(Cmd("enable_query_rewrite", "-"))
    assert query_parts.session.query_rewrite_mode is None
    assert query_parts.session_values()["query_rewrite"] == "salient_fallback"


def test_query_rewrite_picker_choices_and_default(query_parts, monkeypatch):
    import Chat.QueryParts as module

    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"mode": "salient_fallback"} if key == "_QUERY_REWRITE" else default
    )
    picker = MagicMock()
    picker.select.return_value.execute.return_value = "last_answer"
    monkeypatch.setattr(module, "inquirer", picker)
    query_parts.apply(Cmd("enable_query_rewrite", "!"))
    assert query_parts.session.query_rewrite_mode == "last_answer"
    kwargs = picker.select.call_args.kwargs
    assert kwargs["default"] == "salient_fallback"
    assert [choice.value for choice in kwargs["choices"]] == [
        "salient",
        "salient_fallback",
        "off",
        "last_answer",
        None,
    ]


def test_query_rewrite_boolean_can_reenable_a_disabled_config(query_parts):
    query_parts.cfg.get_dict.side_effect = lambda key, default=None: (
        {"mode": "off"} if key == "_QUERY_REWRITE" else default
    )
    query_parts.apply(Cmd("enable_query_rewrite", "=", "true"))
    assert query_parts.session_values()["query_rewrite"] == "salient_fallback"
    query_parts.apply(Cmd("enable_query_rewrite", "=", "false"))
    assert query_parts.session_values()["query_rewrite"] == "off"


def test_retriever_tuning_values_stay_on_one_line(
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
    tuning_line = next(
        line for line in output.splitlines() if "Retriever tuning" in line
    )
    assert "fetch_k=100  context_chunks=50  threshold=0.5" in tuning_line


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
def test_strategy_picker_warns_using_active_chunks(
    strategy_warning_parts,
    monkeypatch: pytest.MonkeyPatch,
    chunks: int,
    warns: bool,
) -> None:
    import Chat.QueryParts as module

    query_parts, _, pretty = strategy_warning_parts
    query_parts.session.final_chunks_to_llm = chunks
    query_parts.allowed_strategies = ["ULTRA_WIDE"]
    query_parts._base_defaults = Mock(return_value="")
    monkeypatch.setattr(module, "pick_value", Mock(return_value="ULTRA_WIDE"))
    query_parts.apply(Cmd("strategy", "!"))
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


@pytest.mark.parametrize(
    "name",
    [
        "summary_length",
        "confidence_evaluation",
        "rerank",
        "strategy",
        "orchestrator_flow",
        "main_retrieval_query_source",
        "secondary_guardrail_query_source",
        "reranking_query_source",
        "retrieval_language",
        "debug_level",
        "debug_mode",
        "chat_name",
        "web_search",
        "fetch_page_content",
    ],
)
def test_return_from_setting_picker_preserves_session_and_config(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_strategies = ["DEFAULT"]
    query_parts.allowed_debug_levels = {"off": 0, "normal": 3000, "verbose": 4000}
    query_parts.session.debug_level = 3000
    query_parts.session.debug_mode = "ge"
    query_parts.session.rerank = True
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    monkeypatch.setattr(module, "get_active_language_codes", lambda cfg: ["en"])
    monkeypatch.setattr(module, "get_lang_code_to_name", lambda cfg: {"en": "English"})
    monkeypatch.setattr(
        QueryParts, "_list_chat_names", lambda self, collection: ["chat"]
    )
    monkeypatch.setattr(
        module.QualityDimensionEvaluator, "resolve_mode", lambda cfg, s: "off"
    )
    picker = MagicMock()
    picker.select.return_value.execute.return_value = None
    picker.select.return_value.application.layout.find_all_windows.return_value = [
        Mock(content=picker.select.return_value.content_control)
    ]
    monkeypatch.setattr(module, "inquirer", picker)
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd(name, "!"))

    assert vars(query_parts.session) == before
    config_set.assert_not_called()
    choices = picker.select.call_args.kwargs["choices"]
    assert choices[-1].value is None
    assert choices[-1].name == RETURN_LABEL


def test_return_from_debug_comparison_rolls_back_level_choice(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_debug_levels = {"normal": 3000, "verbose": 4000}
    query_parts.session.debug_level = 3000
    query_parts.session.debug_mode = "ge"
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    picker = MagicMock()
    picker.select.return_value.execute.side_effect = [4000, None]
    monkeypatch.setattr(module, "inquirer", picker)

    query_parts.apply(Cmd("debug_level", "!"))

    assert query_parts.session.debug_level == 3000
    assert query_parts.session.debug_mode == "ge"
    config_set.assert_not_called()


@pytest.mark.parametrize(
    "level, mode, combined",
    [
        (0, "ge", "none"),
        (3000, "ge", "ge 3000"),
        (3000, "le", "le 3000"),
        (4000, "is", "is 4000"),
    ],
)
def test_debug_picker_applies_level_and_mode_together(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    level: int,
    mode: str,
    combined: str,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_debug_levels = {"off": 0, "normal": 3000, "verbose": 4000}
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    picker = MagicMock()
    picker.select.return_value.execute.side_effect = [level, mode]
    monkeypatch.setattr(module, "inquirer", picker)

    query_parts.apply(Cmd("debug_level", "!"))

    assert query_parts.session.debug_level == level
    assert query_parts.session.debug_mode == mode
    config_set.assert_called_once_with("DEBUG_LEVEL", combined, force=True)


def test_debug_picker_labels_and_filters_selected_level(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_debug_levels = {"Standard": 3000}
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    picker = MagicMock()
    picker.select.return_value.execute.side_effect = [3000, "le"]
    monkeypatch.setattr(module, "inquirer", picker)

    query_parts.apply(Cmd("debug_level", "!"))

    choices = picker.select.call_args_list[1].kwargs["choices"]
    labels = {choice.value: choice.name for choice in choices}
    assert "<= 3000" in labels["le"]
    assert ">= 3000" in labels["ge"]
    assert "== 3000" in labels["is"]
    assert DebugHelper.check_session(query_parts.session, 2900)
    assert DebugHelper.check_session(query_parts.session, 3000)
    assert not DebugHelper.check_session(query_parts.session, 3100)
    config_set.assert_called_once_with("DEBUG_LEVEL", "le 3000", force=True)


def test_debug_picker_exposes_and_selects_chat_history_metadata(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Chat.QueryParts as module
    from Configuration.Config_Global import _ALLOWED_DEBUG_LEVELS

    query_parts.allowed_debug_levels = _ALLOWED_DEBUG_LEVELS
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    picker = MagicMock()
    picker.select.return_value.execute.side_effect = [3010, "is"]
    monkeypatch.setattr(module, "inquirer", picker)

    query_parts.apply(Cmd("debug_level", "!"))

    choices = picker.select.call_args_list[0].kwargs["choices"]
    assert any(
        choice.name == "Chat History Metadata" and choice.value == 3010
        for choice in choices
    )
    assert query_parts.session.debug_level == 3010
    assert query_parts.session.debug_mode == "is"
    config_set.assert_called_once_with("DEBUG_LEVEL", "is 3010", force=True)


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


def test_debug_picker_updates_network_logger_live(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_debug_levels = {"Grounding": 3300}
    picker = MagicMock()
    picker.select.return_value.execute.side_effect = [3300, "le"]
    monkeypatch.setattr(module, "inquirer", picker)
    logger = logging.getLogger("urllib3.connectionpool")
    logger.setLevel(logging.DEBUG)

    query_parts.apply(Cmd("debug_level", "!"))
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


@pytest.mark.parametrize("enabled", [True, False])
def test_boolean_picker_applies_true_and_false(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    enabled: bool,
) -> None:
    import Chat.QueryParts as module

    picker = MagicMock()
    picker.select.return_value.execute.return_value = enabled
    monkeypatch.setattr(module, "inquirer", picker)

    query_parts.apply(Cmd("rerank", "!"))

    assert query_parts.session.rerank is enabled


@pytest.mark.parametrize("name", ["strategy", "orchestrator_flow"])
def test_return_from_defaults_picker_does_not_reset_session(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
) -> None:
    import Chat.QueryParts as module

    query_parts.allowed_strategies = ["DEFAULT"]
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    picker = MagicMock()
    picker.select.return_value.execute.return_value = None
    picker.select.return_value.application.layout.find_all_windows.return_value = [
        Mock(content=picker.select.return_value.content_control)
    ]
    monkeypatch.setattr(module, "inquirer", picker)
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd(name, "*", ""))

    assert vars(query_parts.session) == before
    config_set.assert_not_called()


@pytest.mark.parametrize(
    "name",
    [
        "summary_temperature",
        "chunk_overlap",
        "temperature",
        "use_chat_context",
        "mark_text",
        "terminal_line_size",
        "context_size",
    ],
)
def test_empty_typed_setting_keeps_current_value(
    query_parts: QueryParts,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
) -> None:
    import Chat.QueryParts as module

    picker = MagicMock()
    picker.text.return_value.execute.return_value = ""
    config_set = Mock()
    monkeypatch.setattr(query_parts.cfg, "set", config_set)
    monkeypatch.setattr(module, "inquirer", picker)
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd(name, "!"))

    assert picker.text.call_args.kwargs["validate"]("") is True
    assert vars(query_parts.session) == before
    config_set.assert_not_called()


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


@pytest.mark.parametrize("name", ["file", "path"])
def test_file_picker_return_preserves_pin(
    query_parts: QueryParts,
    name: str,
) -> None:
    query_parts.fileList = MagicMock()
    query_parts.fileList.select.return_value = None
    query_parts.session.file_path = r"D:\docs\current.pdf"
    query_parts.session.file_path_select = "path"
    before = dict(vars(query_parts.session))

    query_parts.apply(Cmd(name, "!"))

    assert vars(query_parts.session) == before
    query_parts.fileList.set.assert_not_called()
