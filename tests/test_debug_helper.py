from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from Config.Config import Config
from Globals.Session import Session
from Gui.Informer import Informer
from Gui.PrettyWriter import PrettyWriter
from Helpers.ChromaDBHelper import ChromaDBHelper
from Helpers.DebugHelper import DebugHelper


@pytest.mark.parametrize("default", [3000, "3000"])
def test_cli_accepts_exact_debug_level_with_numeric_or_string_default(
    monkeypatch: pytest.MonkeyPatch,
    default: int | str,
) -> None:
    from Config.AddConstantsFromConfigFile import AddConstantsFromConfigFile
    from Configuration import Config_Global

    monkeypatch.setattr(Config_Global, "DEBUG_LEVEL", default)
    parser = AddConstantsFromConfigFile()
    args = parser.parse_args(["--debug-level", "is 8100"])
    assert args.debug_level == "is 8100"
    assert DebugHelper.parse(args.debug_level) == (8100, "is")


@pytest.mark.parametrize(
    ("level", "mode", "visible"),
    [
        (None, "le", False),
        (0, "ge", False),
        (3000, "le", False),
        (3000, "ge", True),
        (3320, "is", True),
        (3400, "is", False),
        (3400, "le", True),
    ],
)
def test_session_debug_respects_session_level(
    level: int | None,
    mode: str,
    visible: bool,
) -> None:
    session = Session()
    session.pretty = Mock(spec=PrettyWriter)
    session.debug_level = level
    session.debug_mode = mode
    session.query = "question"

    session.debug(["query"], context="test")

    if visible:
        session.pretty.write.assert_called_once_with(
            "D", "Session (test)", "query = 'question'", force=True
        )
    else:
        session.pretty.write.assert_not_called()


def test_session_debug_resolves_paths_and_reports_missing_values() -> None:
    from Chat.Query.KeywordActionSplitter import KeywordActionSplit

    session = Session()
    session.pretty = Mock(spec=PrettyWriter)
    session.debug_level = 3320
    session.debug_mode = "is"
    session.keyword_action_split = KeywordActionSplit(
        ["first", "second"], None, "", [], []
    )
    session.keyword_action_language_queries = {0: {"en": "question"}}
    session.referent_resolution = {"keys": {"0": "string key", 0: "integer key"}}
    setattr(session, "debug_tuple", ("first", "second"))
    session.debug(
        [
            "keyword_action_split.retrieval_queries.1",
            "keyword_action_language_queries.0.en",
            "referent_resolution.keys.0",
            "keyword_action_split.retrieval_queries.2",
            "referent_resolution.absent",
            "debug_tuple.1",
            "debug_tuple.2",
        ]
    )

    assert [call.args[2] for call in session.pretty.write.call_args_list] == [
        "keyword_action_split.retrieval_queries.1 = 'second'",
        "keyword_action_language_queries.0.en = 'question'",
        "referent_resolution.keys.0 = 'string key'",
        "keyword_action_split.retrieval_queries.2 = <not found>",
        "referent_resolution.absent = <not found>",
        "debug_tuple.1 = 'second'",
        "debug_tuple.2 = <not found>",
    ]


def test_session_debug_show_all_includes_dynamic_state_and_rejects_bad_paths() -> None:
    session = Session()
    session.pretty = Mock(spec=PrettyWriter)
    session.debug_level = 3320
    session.query = "question"
    setattr(session, "dynamic_state", {"value": 7})
    setattr(session, "dynamic.state", 8)

    session.debug(show_all=True)

    messages = [call.args[2] for call in session.pretty.write.call_args_list]
    assert "query = 'question'" in messages
    assert "dynamic_state = {'value': 7}" in messages
    assert "dynamic.state = 8" in messages
    with pytest.raises(ValueError, match="requires paths or show_all=True"):
        session.debug()
    with pytest.raises(ValueError, match="paths or show_all, not both"):
        session.debug(["query"], show_all=True)
    with pytest.raises(ValueError, match="Invalid session debug path"):
        session.debug(["query..value"])
    with pytest.raises(TypeError, match="must be a list"):
        session.debug("query")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="Invalid session debug path"):
        session.debug([None])  # type: ignore[list-item]


def test_session_debug_prints_when_global_debug_is_off_and_masks_secrets(
    capsys: pytest.CaptureFixture[str],
) -> None:
    session = Session()
    session.debug_level = 3320
    session.debug_mode = "is"
    writer = PrettyWriter(logger=Mock())
    writer.cfg = Mock(spec=Config)
    writer.cfg.get_str.return_value = "none"
    writer.cfg.get.return_value = 160
    session.pretty = writer
    session.base_kwargs = {"api_key": "do-not-log"}

    session.debug(["base_kwargs.api_key"])
    session.debug(["base_kwargs"])

    output = capsys.readouterr().out
    assert "base_kwargs.api_key" in output
    assert "do-not-log" not in output
    assert "******" in output


def test_reset_turn_state_emits_only_the_relevant_session_fields() -> None:
    session = Session()
    session.pretty = Mock(spec=PrettyWriter)
    session.debug_level = 3320
    session.query = "new turn"

    session.reset_turn_state()

    calls = session.pretty.write.call_args_list
    assert len(calls) == 5
    assert all(call.args[1] == "Session (turn reset)" for call in calls)
    assert "query = 'new turn'" in [call.args[2] for call in calls]


class TestDebugHelperCheckSession:
    def test_check_session_accepts_string_numeric_level(self):
        session = SimpleNamespace(debug_level="3000", debug_mode="ge")

        assert DebugHelper.check_session(session, 3000) is True
        assert DebugHelper.check_session(session, 2900) is False
        assert DebugHelper.check_session(session, 3100) is True

    def test_check_session_defaults_to_le_when_mode_is_missing(self):
        session = SimpleNamespace(debug_level=1000, debug_mode=None)

        assert DebugHelper.check_session(session, 500) is True
        assert DebugHelper.check_session(session, 1100) is False


@pytest.mark.parametrize("raw", [3000, "3000", " 3000 "])
def test_bare_level_defaults_to_le_for_config_guards(raw: str | int) -> None:
    assert DebugHelper.parse(raw) == (3000, "le")
    cfg = Mock(spec=Config)
    cfg.get_str.return_value = str(raw)
    helper = DebugHelper(cfg)
    for level, visible in ((2900, True), (3000, True), (3100, False), (4000, False)):
        assert helper.active(level) is visible
        assert DebugHelper.check(cfg, level) is visible


def test_scaled_levels_allow_intermediate_values() -> None:
    from Configuration.Config_Global import DEBUG_LEVEL, _ALLOWED_DEBUG_LEVELS

    assert DEBUG_LEVEL == 3000
    assert _ALLOWED_DEBUG_LEVELS["Query Rewrite"] == 2900
    assert _ALLOWED_DEBUG_LEVELS["Standard"] == 3000
    assert _ALLOWED_DEBUG_LEVELS["Prompt Check Input"] == 3100
    assert _ALLOWED_DEBUG_LEVELS["Session"] == 3320
    assert _ALLOWED_DEBUG_LEVELS["Markdown"] == 15000
    assert DebugHelper.parse("is 3050") == (3050, "is")
    session = SimpleNamespace(debug_level=3050, debug_mode="le")
    assert DebugHelper.check_session(session, 3000)
    assert not DebugHelper.check_session(session, 3100)


@pytest.mark.parametrize("mode", [None, "le", "ge", "is"])
def test_api_numeric_debug_level_defaults_to_le(
    monkeypatch: pytest.MonkeyPatch,
    mode: str | None,
) -> None:
    from Api.ChatCompletionHandler import ChatCompletionRequest
    from Api.ChatRequestSessionMapper import RequestSessionMapper
    from Chat.QueryParts import QueryParts

    cfg = Config()
    config_set = Mock()
    monkeypatch.setattr(cfg, "set", config_set)
    session = Session()
    session.debug_mode = "ge"
    request = ChatCompletionRequest(
        model="documents",
        messages=[],
        debug_level=3000,
        debug_mode=mode,
    )

    RequestSessionMapper(Mock(spec=QueryParts), cfg).apply(request, session)

    expected_mode = mode or "le"
    assert session.debug_mode == expected_mode
    assert DebugHelper.check_session(session, 4000) is (expected_mode == "ge")
    config_set.assert_called_once_with("DEBUG_LEVEL", f"{expected_mode} 3000")


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("le", [True, True, False]),
        ("ge", [False, True, True]),
        ("is", [False, True, False]),
        ("<=", [True, True, False]),
        (">=", [False, True, True]),
        ("==", [False, True, False]),
    ],
)
def test_comparison_modes_match_message_level(mode, expected):
    cfg = Mock(spec=Config)
    cfg.get_str.return_value = f"{mode} 3000"
    session = SimpleNamespace(debug_level=3000, debug_mode=mode)
    helper = DebugHelper(cfg)

    for level, visible in zip((2900, 3000, 3100), expected):
        assert helper.active(level) is visible
        assert DebugHelper.check(cfg, level) is visible
        assert DebugHelper.check_session(session, level) is visible


@pytest.mark.parametrize("mode", ["ge", "le", "is"])
def test_zero_level_is_silent_in_config_and_session(mode):
    cfg = Mock(spec=Config)
    cfg.get_str.return_value = f"{mode} 0"
    session = SimpleNamespace(debug_level=0, debug_mode=mode)

    assert not DebugHelper(cfg).active(3000)
    assert not DebugHelper.check(cfg, 3000)
    assert not DebugHelper.check_session(session, 3000)


@pytest.mark.parametrize(
    ("level", "mode", "visible"),
    [
        (3000, "le", False),
        (3000, "is", False),
        (3000, "ge", True),
        (4000, "le", True),
        (4000, "is", True),
        (0, "ge", False),
        (None, "le", True),
    ],
)
def test_informer_config_dump_uses_session_not_global(
    monkeypatch: pytest.MonkeyPatch,
    level: int | None,
    mode: str,
    visible: bool,
) -> None:
    informer = object.__new__(Informer)
    informer.cfg = Mock(spec=Config)
    informer.cfg.get_str.return_value = "ge 3000"
    informer.pretty = Mock()
    informer.piplineSummarizer = Mock()
    informer.friendly_name = "RAGChat"
    startup_calls = [Mock(), Mock(), Mock()]
    for method, callback in zip(
        ("_check_ollama_is_running", "_inform_cuda", "_llm_info"), startup_calls
    ):
        monkeypatch.setattr(informer, method, callback)
    session = object.__new__(Session)
    session.debug_level = level
    session.debug_mode = mode

    informer.inform(session)

    assert informer.cfg.print_config_values.called is visible
    labels = [call.args[1] for call in informer.pretty.write.call_args_list]
    assert ("Actual config values:" in labels) is visible
    informer.piplineSummarizer.display.assert_called_once()
    for callback in startup_calls:
        callback.assert_called_once()


@pytest.mark.parametrize(
    ("exists", "deletion_succeeds"),
    [(True, True), (True, False), (False, False)],
)
def test_informer_reports_chroma_deletion_only_after_success(
    monkeypatch: pytest.MonkeyPatch,
    exists: bool,
    deletion_succeeds: bool,
) -> None:
    import os

    informer = object.__new__(Informer)
    informer.cfg = Mock(spec=Config)
    informer.cfg.get_bool.return_value = False
    informer.cfg.get_str.side_effect = lambda key: {
        "_CHROMA_DB_DIR": "chroma",
        "_BM25_INDEX.BM25_INDEX_DIR": "bm25",
        "_GRAPH_INDEX.GRAPH_INDEX_DIR": "graph",
        "_REGEX_INDEX.REGEX_INDEX_DIR": "regex",
    }[key]
    informer.helpers = Mock()
    informer.helpers.embedder_collection_name.return_value = "collection"
    pretty = Mock()
    informer.pretty = pretty

    chroma = object.__new__(ChromaDBHelper)
    chroma.cfg = informer.cfg
    chroma.pretty = informer.pretty
    chroma.fileUtils = Mock()

    def delete(path: str) -> bool:
        assert not any(
            "Deleted Chroma DB directory" in str(call.args)
            for call in pretty.write.call_args_list
        )
        return deletion_succeeds

    chroma.fileUtils.delete_file_or_dir.side_effect = delete
    informer.chromaDBHelper = chroma
    monkeypatch.setattr(
        chroma,
        "change_chroma_collection",
        Mock(return_value=("collection", os.path.join("chroma", "collection"))),
    )
    target = os.path.join("chroma", "collection")
    monkeypatch.setattr(os.path, "exists", lambda path: exists and path == target)

    informer._delete_collection()

    messages = [str(call.args[2]) for call in pretty.write.call_args_list]
    assert any("scheduled for deletion" in message for message in messages)
    assert not any("is deleted" in message for message in messages)
    assert any("Deleted Chroma DB directory" in message for message in messages) is (
        exists and deletion_succeeds
    )
    if exists:
        chroma.fileUtils.delete_file_or_dir.assert_called_once_with(target)
    else:
        chroma.fileUtils.delete_file_or_dir.assert_not_called()


def test_command_processor_settings_and_queries_share_session(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import Chat.CommandProcessor as module

    query_parts = Mock()
    query_parts.session = object.__new__(Session)
    for name in ("RAGChatImpl", "ChromaDBHelper", "HistoryManager"):
        monkeypatch.setattr(module, name, Mock())
    monkeypatch.setattr(module, "QueryParts", Mock(return_value=query_parts))
    cfg = Mock(spec=Config)
    cfg.get.return_value = 160
    monkeypatch.setattr(module, "Config", Mock(return_value=cfg))

    processor = module.CommandProcessor()

    assert processor.session is processor.queryParts.session
