"""Focused tests for hypothetical-passage retrieval."""

from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest

from Commons.Exceptions import ConfigurationError, QueryTranslationError
from Config.Config import Config
from Configuration.Config_HyDE import _HYDE, _PROMPT_HYDE
from Helpers.Helpers import (
    RETRIEVER_SOURCES_COLUMN_WIDTH,
    align_retriever_sources_for_print,
    colorize_retriever_sources,
    write_retriever_legend,
)
from Orchestrator.LocalRetrievalPipeline import LocalRetrievalPipeline
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorTypes import (
    IndexedStageState,
    LocalDocs,
    LocalStageResult,
)
from Retrievers.HyDE import HyDE


@pytest.fixture
def setup_hyde(monkeypatch: pytest.MonkeyPatch) -> tuple[HyDE, Any, Any, Any]:
    host = Mock()
    host.cfg.get_dict.return_value = dict(_HYDE)
    host.cfg.get_str.return_value = _PROMPT_HYDE
    host.helperInstance.get_model_args.return_value = {"MODEL": "rewrite-model"}
    host.helperInstance.get_active_endpoint_args.return_value = {
        "OLLAMA_USES_GPU": True
    }
    host.tokenBudget.get_effective_context_limit.return_value = 4096
    host._vector_kwargs.return_value = {"k": 5, "filter": {"Collection": "A"}}
    host._chroma_where.side_effect = lambda value: value
    host._fileUtils._detect_lang_iso.return_value = (
        "en",
        False,
        None,
        None,
        None,
        None,
    )
    host.embedder.embed_query.side_effect = lambda text: [text]
    host.chatContext.annotate_chunks.side_effect = lambda hits: hits
    host.bm25_retriever.rrf_k = 60
    host._translation_backend = "argos"
    host._shared.translate_query_text.side_effect = (
        lambda text, target, source, **kw: f"{target} passage"
    )
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = (
        lambda embedding, **kwargs: [
            SimpleNamespace(
                page_content=f"corpus document {embedding[0].split()[0]}",
                metadata={"retriever_sources": "Vector", "chroma_sim": 0.2},
            )
        ]
    )
    llm = Mock()
    llm.call_llm.return_value = {"content": "hypothetical secret passage"}
    monkeypatch.setattr("Retrievers.HyDE.LLMCaller", lambda: llm)
    return (
        HyDE(host),
        host,
        llm,
        SimpleNamespace(
            translation_backend="argos",
            debug_level=3000,
            debug_mode="le",
            cfg=Config(),
            retriever_best_scores={},
            retriever_language_scores={},
            vector_hyde_search_languages=set(),
        ),
    )


def test_searches_generated_embedding_returns_only_corpus_documents(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, llm, session = setup_hyde
    docs = hyde.retrieve(session, "question DE and FR", [], translate_legs=False)

    assert host.embedder.embed_query.call_args.args == ("hypothetical secret passage",)
    assert (
        host.vector_store.similarity_search_by_vector_with_relevance_scores.call_args.kwargs
        == {"k": 5, "filter": {"Collection": "A"}}
    )
    assert docs[0].page_content == "corpus document hypothetical"
    assert docs[0].page_content != "hypothetical secret passage"
    assert docs[0].metadata["retriever_sources"] == "HyDE"
    assert session.retriever_best_scores["HyDE"].best == pytest.approx(0.2)
    assert session.retriever_language_scores["HyDE"]["unknown"].best == pytest.approx(
        0.2
    )
    assert (
        llm.call_llm.call_args.kwargs["output_token_cap"] == _HYDE["max_output_tokens"]
    )
    assert llm.call_llm.call_args.kwargs["sensitive"] is True
    assert "question DE and FR" in llm.call_llm.call_args.kwargs["prompt"]
    assert any(
        "Hypothetical answer for language en (search aid, not evidence):\n"
        "hypothetical secret passage" == call.args[2]
        for call in host.pretty.write.call_args_list
    )


def test_multilingual_legs_translate_once_preserve_filters_and_skip_source(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, llm, session = setup_hyde
    legs = [
        (lang, {"Collection": "A", "Language": lang})
        for lang in ("en", "de", "it", "fr")
    ]
    docs = hyde.retrieve(session, "question", legs, translate_legs=True)

    llm.call_llm.assert_called_once()
    assert [
        call.args[1] for call in host._shared.translate_query_text.call_args_list
    ] == ["de", "it", "fr"]
    assert all(
        call.kwargs == {"cache": False}
        for call in host._shared.translate_query_text.call_args_list
    )
    searches = (
        host.vector_store.similarity_search_by_vector_with_relevance_scores.call_args_list
    )
    assert len(searches) == 4
    assert session.vector_hyde_search_languages == {"en", "de", "it", "fr"}
    assert [call.kwargs["filter"]["Language"] for call in searches[1:]] == [
        "de",
        "it",
        "fr",
    ]
    assert len(docs) == 4
    messages = repr(host.pretty.write.call_args_list)
    assert "translation skipped" in messages
    assert "Translating HyDE from en to de" in messages
    assert "HyDE for language fr (multilingual leg)" in messages
    for language in ("de", "it", "fr"):
        assert (
            f"HyDE translation from en to {language} "
            f"(multilingual leg; search aid, not evidence):\\n{language} passage"
        ) in messages


def test_reference_passage_and_translations_are_pastel_yellow(setup_hyde, capsys):
    from Gui.Colors import PASTEL_YELLOW, RESET
    from Gui.PrettyWriter import PrettyWriter

    hyde, host, llm, session = setup_hyde
    llm.call_llm.return_value = {"content": "hypothetical example passage"}
    writer = object.__new__(PrettyWriter)
    writer.always_on = True
    writer.logger = Mock()
    writer.cfg = Mock()
    writer.cfg.get.return_value = 240
    host.pretty = writer
    hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )

    output = capsys.readouterr().out
    for passage in ("hypothetical example passage", "de passage"):
        position = output.index(passage)
        color_position = output.rfind(PASTEL_YELLOW, 0, position)
        assert color_position >= 0
        assert RESET not in output[color_position:position]
    assert all("\x1b" not in call.args[1] for call in writer.logger.log.call_args_list)


@pytest.mark.parametrize(
    ("level", "mode", "visible"),
    [
        (0, "le", False),
        (2000, "le", False),
        (3000, "le", True),
        (4000, "le", True),
        (3000, "is", True),
        (4000, "ge", False),
    ],
)
def test_passage_and_translation_respect_debug_level(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    level: int,
    mode: str,
    visible: bool,
) -> None:
    hyde, host, _, session = setup_hyde
    session.debug_level = level
    session.debug_mode = mode
    hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )
    messages = [call.args[2] for call in host.pretty.write.call_args_list]
    assert (
        any("hypothetical secret passage" in message for message in messages) is visible
    )
    assert any("de passage" in message for message in messages) is visible


def test_failed_translation_does_not_prevent_other_legs(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, _, session = setup_hyde
    host._shared.translate_query_text.side_effect = [
        QueryTranslationError("secret passage"),
        "fr passage",
    ]
    legs = [(lang, {"Language": lang}) for lang in ("de", "fr")]
    docs = hyde.retrieve(session, "question", legs, translate_legs=True)
    assert len(docs) == 2
    assert session.vector_hyde_search_languages == {"en", "fr"}
    assert "coverage is incomplete" in repr(host.pretty.write.call_args_list)
    warnings = [
        call.args[2] for call in host.pretty.write.call_args_list if call.args[0] == "W"
    ]
    assert all("secret passage" not in warning for warning in warnings)
    messages = [call.args[2] for call in host.pretty.write.call_args_list]
    assert not any("HyDE translation from en to de" in message for message in messages)
    assert any("HyDE translation from en to fr" in message for message in messages)


def test_flow_labels_report_failed_translation_and_zero_hit_searches(setup_hyde):
    hyde, host, _, session = setup_hyde
    session._flow_visualizer = FlowVisionalizer(host.pretty, include_answer=False)
    session._flow_visualizer.rendered = True
    host._shared.translate_query_text.side_effect = [
        QueryTranslationError("translation failed"),
        "fr passage",
    ]
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = (
        None
    )
    host.vector_store.similarity_search_by_vector_with_relevance_scores.return_value = (
        []
    )

    assert (
        hyde.retrieve(
            session,
            "question",
            [("de", {"Language": "de"}), ("fr", {"Language": "fr"})],
            translate_legs=True,
        )
        == []
    )
    messages = [
        call.args[2]
        for call in host.pretty.write.call_args_list
        if call.args[1] == "Flow"
    ]
    assert any(
        "[F32]" in message and "failed Lang=de" in message for message in messages
    )
    assert any(
        "[F31] primary " in message and "completed Lang=en hits=0" in message
        for message in messages
    )
    assert any(
        "[F31] * translated " in message and "completed Lang=fr hits=0" in message
        for message in messages
    )
    assert not any("[F31]" in message and "Lang=de" in message for message in messages)
    assert session._flow_visualizer.fields == {}


def test_mixed_passage_does_not_translate(setup_hyde):
    hyde, host, llm, session = setup_hyde
    llm.call_llm.return_value = {"content": "This is English. Das ist Deutsch."}
    host._fileUtils._detect_lang_iso.side_effect = [
        ("en", False, None, None, None, None),
        ("de", False, None, None, None, None),
    ]
    docs = hyde.retrieve(
        session, "question", [("fr", {"Language": "fr"})], translate_legs=True
    )
    assert len(docs) == 1
    assert session.vector_hyde_search_languages == {"unknown"}
    host._shared.translate_query_text.assert_not_called()
    assert "mixed or uncertain" in repr(host.pretty.write.call_args_list)


def test_language_variants_do_not_duplicate_corpus_chunks(setup_hyde):
    hyde, host, _, session = setup_hyde
    shared = SimpleNamespace(
        page_content="real corpus chunk", metadata={"chunk_id": "shared"}
    )
    host.vector_store.similarity_search_by_vector_with_relevance_scores.return_value = [
        shared
    ]
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = (
        None
    )
    docs = hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )
    assert docs == [shared]
    assert (
        host.vector_store.similarity_search_by_vector_with_relevance_scores.call_count
        == 2
    )


@pytest.mark.parametrize(
    ("sources", "marker"),
    [
        ("HyDE", "[- H - - - -]"),
        ("Vector,HyDE", "[V H - - - -]"),
        ("Vector,BM25,Graph,Regex,HyDE", "[V H B G R -]"),
        ("Web", "[- - - - - W]"),
        ("Vector,VectorRaw", "[V - - - - -]+"),
    ],
)
def test_retriever_sources_are_visible_in_merged_debug_output(sources, marker):
    from Chat.RAGChatImpl import RAGChatImpl

    formatted = align_retriever_sources_for_print(sources)
    assert len(formatted) == RETRIEVER_SOURCES_COLUMN_WIDTH
    assert formatted.strip() == marker

    host = SimpleNamespace(pretty=Mock())
    doc = SimpleNamespace(
        metadata={"retriever_sources": sources, "FileName": "corpus.txt"}
    )
    RAGChatImpl._print_merged_debug(host, [doc])
    assert marker in host.pretty.write.call_args.args[2]
    assert "corpus.txt" in host.pretty.write.call_args.args[2]
    assert (
        host.pretty.write.call_args.kwargs["display_formatter"]
        is colorize_retriever_sources
    )
    assert any("[H]yDE" in call.args[2] for call in host.pretty.write.call_args_list)


@pytest.mark.parametrize(
    "method",
    ["chroma", "hyde", "bm25", "graph", "regex", "web", "web_prefilter", "merge"],
)
def test_retrieval_debug_tables_show_stored_chunk_ids(method):
    from Chat.RAGChatImpl import RAGChatImpl
    from types import MethodType

    host = SimpleNamespace(pretty=Mock())
    host._print_single_score_retriever_debug = MethodType(
        RAGChatImpl._print_single_score_retriever_debug, host
    )
    docs = [
        SimpleNamespace(
            id=doc_id,
            page_content="line one\nline two",
            metadata={
                "FileName": f"doc{i}.pdf",
                "FilePath": f"https://example.test/doc{i}",
                **({"chunk_id": chunk_id} if chunk_id else {}),
            },
        )
        for i, (chunk_id, doc_id) in enumerate(
            [("stored-id", "other-id"), (None, "document-id"), (None, None)]
        )
    ]
    if method in {"chroma", "hyde"}:
        RAGChatImpl._print_chroma_debug(host, docs, channel=method)
    elif method == "web_prefilter":
        RAGChatImpl._print_web_prefilter_debug(host, docs[:1], docs[1:], "test", 0.5)
    else:
        getattr(
            RAGChatImpl, f"_print_{'merged' if method == 'merge' else method}_debug"
        )(host, docs)
    messages = [call.args[2] for call in host.pretty.write.call_args_list]
    assert any("Chunk ID" in message for message in messages)
    for i, expected in enumerate(("stored-id", "document-id", "<unavailable>")):
        row = next(message for message in messages if f"doc{i}" in message)
        assert row.endswith(expected)
        assert "\n" not in row


def test_retriever_colors_survive_wrapping_and_logs_stay_plain(capsys):
    from Gui.Colors import (
        BRIGHT_BLUE,
        BRIGHT_CYAN,
        BRIGHT_GREEN,
        BRIGHT_MAGENTA,
        BRIGHT_RED,
        BRIGHT_YELLOW,
        RESET,
        UNDERLINE,
    )
    from Gui.PrettyWriter import PrettyWriter

    writer = object.__new__(PrettyWriter)
    writer.always_on = True
    writer.logger = Mock()
    writer.cfg = Mock()
    writer.cfg.get.return_value = 55
    write_retriever_legend(writer, "Merge", "D")
    marker = align_retriever_sources_for_print("Vector,BM25,Graph,Regex,HyDE,Web")
    writer.write(
        "D",
        "Merge",
        f"0.0809 {marker} document.pdf",
        max_line_length=48,
        display_formatter=colorize_retriever_sources,
    )
    output = capsys.readouterr().out
    colors = {
        "V": BRIGHT_BLUE,
        "B": BRIGHT_GREEN,
        "G": BRIGHT_MAGENTA,
        "R": BRIGHT_YELLOW,
        "H": BRIGHT_CYAN,
        "W": BRIGHT_RED,
    }
    assert len(set(colors.values())) == len(colors)
    for initial, color in colors.items():
        assert f"{color}{UNDERLINE}{initial}{RESET}" in output
        assert f"{color}{initial}{RESET}" in output
    logged = [call.args[1] for call in writer.logger.log.call_args_list]
    assert all("\x1b" not in entry for entry in logged)
    assert any("[V H B G R W]" in entry for entry in logged)


@pytest.mark.parametrize(
    ("level", "mode", "visible"),
    [(0, "le", False), (1000, "le", True), (3000, "le", True), (3000, "ge", False)],
)
def test_hyde_displays_scored_chroma_table_for_each_search_leg(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    level: int,
    mode: str,
    visible: bool,
) -> None:
    from Chat.ChatContext import ChatContext
    from Chat.RAGChatImpl import RAGChatImpl

    hyde, host, _, session = setup_hyde
    session.debug_level = level
    session.debug_mode = mode

    def annotate(hits: list[tuple[Any, float]]) -> list[Any]:
        return ChatContext.annotate_chunks(host.chatContext, hits)

    def print_table(docs: list[Any], *, channel: str) -> None:
        RAGChatImpl._print_chroma_debug(
            host, docs, channel=channel
        )  # pyright: ignore[reportPrivateUsage]

    host.chatContext.annotate_chunks.side_effect = annotate
    host._print_chroma_debug.side_effect = print_table
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = [
        [
            (
                SimpleNamespace(
                    page_content="primary corpus chunk",
                    metadata={
                        "FileName": "hypothetical.pdf",
                        "retriever_sources": "Vector",
                    },
                ),
                0.25,
            )
        ],
        [
            (
                SimpleNamespace(
                    page_content="translated corpus chunk",
                    metadata={"FileName": "de.pdf", "retriever_sources": "Vector"},
                ),
                0.4,
            )
        ],
    ]

    docs = hyde.retrieve(
        session,
        "question",
        [("en", None), ("de", {"Language": "de"})],
        translate_legs=True,
    )

    assert len(docs) == 2
    assert all(doc.metadata["retriever_sources"] == "HyDE" for doc in docs)
    assert host._print_chroma_debug.call_count == (2 if visible else 0)
    messages = [
        call.args[2]
        for call in host.pretty.write.call_args_list
        if call.args[1] == "HyDE"
    ]
    if visible:
        assert any(
            "Results: HyDE for language en (primary leg)" in text for text in messages
        )
        assert any(
            "Results: HyDE for language de (multilingual leg)" in text
            for text in messages
        )
        assert sum("ChromaScore" in text for text in messages) == 2
        assert any(
            "0.7500" in text
            and "0.2500" in text
            and "[- H - - - -]" in text
            and "hypothetical.pdf" in text
            for text in messages
        )
        assert any(
            "0.6000" in text
            and "0.4000" in text
            and "[- H - - - -]" in text
            and "de.pdf" in text
            for text in messages
        )
    else:
        assert not any("ChromaScore" in text for text in messages)


@pytest.mark.parametrize(
    "response",
    [{"content": ""}, {"content": "x" * 4001}, {"content": "x", "error": "failed"}],
)
def test_bad_generation_does_not_search(setup_hyde, response):
    hyde, host, llm, session = setup_hyde
    llm.call_llm.return_value = response
    assert hyde.retrieve(session, "question", [], translate_legs=False) == []
    host.embedder.embed_query.assert_not_called()
    assert "Generation failed" in repr(host.pretty.write.call_args_list)


@pytest.mark.parametrize("failure_point", ["embed", "search"])
def test_search_failure_is_reported_without_exception_details(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    failure_point: str,
) -> None:
    hyde, host, _, session = setup_hyde
    operation = (
        host.embedder.embed_query
        if failure_point == "embed"
        else host.vector_store.similarity_search_by_vector_with_relevance_scores
    )
    operation.side_effect = RuntimeError("hypothetical secret passage")
    assert hyde.retrieve(session, "question", [], translate_legs=False) == []
    assert session.vector_hyde_search_languages == set()
    assert "failed (RuntimeError)" in repr(host.pretty.write.call_args_list)
    warnings = [
        call.args[2] for call in host.pretty.write.call_args_list if call.args[0] == "W"
    ]
    assert all("hypothetical secret passage" not in warning for warning in warnings)
    host._print_chroma_debug.assert_not_called()


def test_invalid_settings_fail_explicitly_and_zero_weight_skips(setup_hyde):
    hyde, host, llm, session = setup_hyde
    session.hyde_weight = -1
    with pytest.raises(ConfigurationError):
        hyde.retrieve(session, "question", [], translate_legs=False)
    session.hyde_weight = 0
    assert hyde.retrieve(session, "question", [], translate_legs=False) == []
    llm.call_llm.assert_not_called()


def test_removed_global_weight_requires_migration(setup_hyde):
    hyde, host, llm, session = setup_hyde
    host.cfg.get_dict.return_value["weight"] = 0.3
    with pytest.raises(ConfigurationError, match="_HYDE.weight was removed"):
        hyde.retrieve(session, "question", [], translate_legs=False)
    llm.call_llm.assert_not_called()


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("max_output_tokens", True),
        ("max_input_chars", 0),
        ("max_passage_chars", 1.5),
        ("temperature", float("inf")),
        ("timeout_seconds", 0),
    ],
)
def test_invalid_hyde_settings_are_rejected_before_generation(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    key: str,
    value: Any,
) -> None:
    hyde, host, llm, session = setup_hyde
    host.cfg.get_dict.return_value[key] = value
    with pytest.raises(ConfigurationError):
        hyde.retrieve(session, "question", [], translate_legs=False)
    llm.call_llm.assert_not_called()
    host.embedder.embed_query.assert_not_called()


@pytest.mark.parametrize("weight", [float("nan"), float("inf"), -0.5, True])
def test_invalid_session_weight_is_rejected_before_generation(setup_hyde, weight):
    hyde, host, llm, session = setup_hyde
    session.hyde_weight = weight
    with pytest.raises(ConfigurationError, match="hyde_weight"):
        hyde.retrieve(session, "question", [], translate_legs=False)
    llm.call_llm.assert_not_called()


@pytest.mark.parametrize("query", ["", "  ", "123456"])
def test_empty_or_oversized_query_is_skipped_before_generation(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    query: str,
) -> None:
    hyde, host, llm, session = setup_hyde
    host.cfg.get_dict.return_value["max_input_chars"] = 5
    assert hyde.retrieve(session, query, [], translate_legs=False) == []
    llm.call_llm.assert_not_called()
    host.embedder.embed_query.assert_not_called()
    assert any(
        "input limit" in call.args[2] for call in host.pretty.write.call_args_list
    )


def test_query_and_passage_at_size_limits_are_accepted(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, llm, session = setup_hyde
    host.cfg.get_dict.return_value.update(max_input_chars=5, max_passage_chars=7)
    llm.call_llm.return_value = {"content": "example"}
    assert len(hyde.retrieve(session, "12345", [], translate_legs=False)) == 1
    host.embedder.embed_query.assert_called_once_with("example")
    assert "12345" in llm.call_llm.call_args.kwargs["prompt"]


def test_missing_vector_store_fails_before_generation(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, llm, session = setup_hyde
    host.vector_store = None
    with pytest.raises(RuntimeError, match="initialized vector store"):
        hyde.retrieve(session, "question", [], translate_legs=False)
    llm.call_llm.assert_not_called()


def test_generation_exception_is_reported_without_sensitive_details(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, llm, session = setup_hyde
    llm.call_llm.side_effect = TimeoutError("private query and passage")
    assert hyde.retrieve(session, "question", [], translate_legs=False) == []
    host.embedder.embed_query.assert_not_called()
    warnings = [
        call.args[2] for call in host.pretty.write.call_args_list if call.args[0] == "W"
    ]
    assert any("Generation failed (TimeoutError)" in warning for warning in warnings)
    assert all("private query and passage" not in warning for warning in warnings)
    assert any(
        call.args[0] == "HyDE.generate" for call in host.perf_logger.log.call_args_list
    )


def test_failed_primary_search_does_not_prevent_translated_leg(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, _, session = setup_hyde
    host.embedder.embed_query.side_effect = [
        RuntimeError("private passage"),
        ["de passage"],
    ]
    docs = hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )
    assert len(docs) == 1
    assert session.vector_hyde_search_languages == {"de"}
    assert docs[0].page_content == "corpus document de"
    searches = (
        host.vector_store.similarity_search_by_vector_with_relevance_scores.call_args_list
    )
    assert len(searches) == 1
    assert searches[0].kwargs["filter"] == {"Language": "de"}
    warnings = [
        call.args[2] for call in host.pretty.write.call_args_list if call.args[0] == "W"
    ]
    assert any("primary leg) failed (RuntimeError)" in warning for warning in warnings)
    assert all("private passage" not in warning for warning in warnings)
    assert (
        sum(
            call.args[0] == "HyDE.search"
            for call in host.perf_logger.log.call_args_list
        )
        == 2
    )


@pytest.mark.parametrize("reason", ["uncertain_language", "non_argos_backend"])
def test_unavailable_translation_keeps_primary_search(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    reason: str,
) -> None:
    hyde, host, _, session = setup_hyde
    if reason == "uncertain_language":
        host._fileUtils._detect_lang_iso.return_value = (
            "en",
            True,
            None,
            None,
            None,
            None,
        )
    else:
        session.translation_backend = "other"
    docs = hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )
    assert len(docs) == 1
    assert session.vector_hyde_search_languages == (
        {"unknown"} if reason == "uncertain_language" else {"en"}
    )
    host._shared.translate_query_text.assert_not_called()
    host.vector_store.similarity_search_by_vector_with_relevance_scores.assert_called_once()
    warnings = [
        call.args[2] for call in host.pretty.write.call_args_list if call.args[0] == "W"
    ]
    expected = (
        "mixed or uncertain"
        if reason == "uncertain_language"
        else "Argos is not enabled"
    )
    assert any(expected in warning for warning in warnings)


@pytest.mark.parametrize("uses_gpu", [True, False])
def test_generation_respects_model_context_timeout_and_gpu_configuration(
    setup_hyde: tuple[HyDE, Any, Any, Any],
    uses_gpu: bool,
) -> None:
    hyde, host, llm, session = setup_hyde
    host.helperInstance.get_active_endpoint_args.return_value = {
        "OLLAMA_USES_GPU": uses_gpu
    }
    host.cfg.get_dict.return_value.update(timeout_seconds=13, temperature=0.25)
    hyde.retrieve(session, "question", [], translate_legs=False)

    kwargs = llm.call_llm.call_args.kwargs
    assert kwargs["model"] == "rewrite-model"
    assert kwargs["timeout"] == 13.0
    assert kwargs["options"] == {
        "temperature": 0.25,
        "num_ctx": 4096,
        **({} if uses_gpu else {"num_gpu": 0}),
    }
    host.tokenBudget.get_effective_context_limit.assert_called_once_with(
        "rewrite-model", session
    )


def test_no_search_hits_returns_no_generated_evidence(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, _, session = setup_hyde
    search = host.vector_store.similarity_search_by_vector_with_relevance_scores
    search.side_effect = None
    search.return_value = []
    assert hyde.retrieve(session, "question", [], translate_legs=False) == []
    assert session.vector_hyde_search_languages == {"en"}
    assert any(
        "0 document(s)" in call.args[2] for call in host.pretty.write.call_args_list
    )


def test_language_variants_merge_by_best_rank_without_repeated_hit_boost(
    setup_hyde: tuple[HyDE, Any, Any, Any],
) -> None:
    hyde, host, _, session = setup_hyde

    def doc(chunk_id: str, language: str) -> SimpleNamespace:
        return SimpleNamespace(
            page_content=f"{chunk_id} corpus text",
            metadata={"chunk_id": chunk_id, "Language": language, "chroma_sim": 0.2},
        )

    primary = [doc("a", "en"), doc("b", "en"), doc("c", "en")]
    translated = [doc("c", "de"), doc("d", "de"), doc("a", "de")]
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = [
        primary,
        translated,
    ]
    docs = hyde.retrieve(
        session, "question", [("de", {"Language": "de"})], translate_legs=True
    )

    assert [doc.metadata["chunk_id"] for doc in docs] == ["a", "c", "b", "d"]
    assert docs[0] is primary[0]
    assert docs[1] is translated[0]
    assert all(doc.metadata["retriever_sources"] == "HyDE" for doc in docs)


@pytest.fixture
def setup_hyde_pipeline(monkeypatch: pytest.MonkeyPatch) -> tuple[Any, Any, Any]:
    pipeline = object.__new__(LocalRetrievalPipeline)
    pipeline._rag_chat_impl = Mock()
    pipeline.orchestratorHelper = OrchestratorHelper()
    pipeline.orchestratorMessages = Mock()
    pipeline.indexedStageState = IndexedStageState(enable_translation=True)
    pipeline.indexedRetrievalPlanner = Mock()
    pipeline.indexedRetrievalPlanner.hyde_language_legs.return_value = [
        ("de", {"Language": "de"})
    ]
    pipeline.flow_enable_hyde_retriever = True
    pipeline.respect_legacy_retrieve_mode = False
    local_inputs = SimpleNamespace(
        indexed_query_shaping=True,
        file_filter=None,
        main_retrieval_query="resolved query",
        use_guardrail=False,
    )
    pipeline._resolve_local_stage_inputs = Mock(return_value=local_inputs)
    result = LocalStageResult(LocalDocs([], [], [], []), 0, 0)
    pipeline._run_local_retrieval_stages = Mock(return_value=result)
    pipeline._run_split_local_stages = Mock(return_value=result)
    pipeline._store_guardrail_hit_counts_if_enabled = Mock()
    pipeline._rag_chat_impl.hyde_retriever.retrieve.return_value = []
    session = SimpleNamespace(keyword_action_split=None, keyword_action_query_ids={})

    def debug_disabled(_session: object, _level: int) -> bool:
        return False

    monkeypatch.setattr(
        "Orchestrator.LocalRetrievalPipeline.DebugHelper.check_session",
        debug_disabled,
    )
    return pipeline, session, local_inputs


@pytest.mark.parametrize(
    ("flow_enabled", "respect_mode", "vector_allowed", "expected"),
    [
        (False, False, True, False),
        (True, True, False, False),
        (True, True, True, True),
        (True, False, False, True),
    ],
)
def test_pipeline_respects_flow_and_legacy_mode_gates(
    setup_hyde_pipeline: tuple[Any, Any, Any],
    flow_enabled: bool,
    respect_mode: bool,
    vector_allowed: bool,
    expected: bool,
) -> None:
    pipeline, session, _ = setup_hyde_pipeline
    pipeline.flow_enable_hyde_retriever = flow_enabled
    pipeline.respect_legacy_retrieve_mode = respect_mode
    pipeline._rag_chat_impl.mode_flags_for_local_retrievers.return_value = (
        vector_allowed,
        True,
        True,
        True,
    )
    result = pipeline.run_local_docs_stage(
        session,
        retrieve_mode="ALL",
        main_retrieval_query="query",
        alternate_queries=[],
        flow_translation_source_query="",
        resolved_guardrail=None,
    )
    assert result.hyde_docs == []
    assert result.hyde_enabled is expected
    assert pipeline._rag_chat_impl.hyde_retriever.retrieve.call_count == int(expected)
    assert pipeline.indexedRetrievalPlanner.hyde_language_legs.call_count == int(
        expected
    )


@pytest.mark.parametrize("disable", ["query_shaping", "translation"])
def test_pipeline_does_not_discover_languages_when_translation_is_disabled(
    setup_hyde_pipeline: tuple[Any, Any, Any],
    disable: str,
) -> None:
    pipeline, session, local_inputs = setup_hyde_pipeline
    if disable == "query_shaping":
        local_inputs.indexed_query_shaping = False
    else:
        pipeline.indexedStageState.enable_translation = False
    pipeline.run_local_docs_stage(
        session,
        retrieve_mode="ALL",
        main_retrieval_query="query",
        alternate_queries=[],
        flow_translation_source_query="",
        resolved_guardrail=None,
    )
    pipeline.indexedRetrievalPlanner.hyde_language_legs.assert_not_called()
    pipeline._rag_chat_impl.hyde_retriever.retrieve.assert_called_once_with(
        session,
        "resolved query",
        [],
        translate_legs=False,
    )


@pytest.mark.parametrize("configuration_failure", [False, True])
def test_language_discovery_failure_keeps_primary_or_propagates_configuration_error(
    setup_hyde_pipeline: tuple[Any, Any, Any],
    configuration_failure: bool,
) -> None:
    pipeline, session, _ = setup_hyde_pipeline
    error = (
        ConfigurationError("private filter")
        if configuration_failure
        else RuntimeError("private filter")
    )
    pipeline.indexedRetrievalPlanner.hyde_language_legs.side_effect = error

    def run() -> Any:
        return pipeline.run_local_docs_stage(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="query",
            alternate_queries=[],
            flow_translation_source_query="",
            resolved_guardrail=None,
        )

    if configuration_failure:
        with pytest.raises(ConfigurationError, match="private filter"):
            run()
        pipeline._rag_chat_impl.hyde_retriever.retrieve.assert_not_called()
    else:
        run()
        pipeline._rag_chat_impl.hyde_retriever.retrieve.assert_called_once_with(
            session,
            "resolved query",
            [],
            translate_legs=True,
        )
        warnings = [
            call.args[2]
            for call in pipeline.orchestratorMessages.write.call_args_list
            if call.args[0] == "W"
        ]
        assert any(
            "Language discovery failed (RuntimeError)" in warning
            for warning in warnings
        )
        assert all("private filter" not in warning for warning in warnings)


@pytest.mark.parametrize("split", [False, True])
@pytest.mark.parametrize("show_comparison", [False, True])
def test_pipeline_runs_once_with_resolved_query_and_associates_split_needs(
    setup_hyde_pipeline: tuple[Any, Any, Any],
    monkeypatch: pytest.MonkeyPatch,
    split: bool,
    show_comparison: bool,
) -> None:
    pipeline, session, _ = setup_hyde_pipeline
    document = SimpleNamespace(
        page_content="real corpus text", metadata={"chunk_id": "42"}
    )
    pipeline._rag_chat_impl.hyde_retriever.retrieve.return_value = [document]
    session.keyword_action_split = (
        SimpleNamespace(retrieval_queries=["first", "second"]) if split else None
    )
    session.keyword_action_query_ids = {"id:42": [0]} if split else {}

    def debug_enabled(_session: object, level: int) -> bool:
        return show_comparison and level == 3000

    monkeypatch.setattr(
        "Orchestrator.LocalRetrievalPipeline.DebugHelper.check_session",
        debug_enabled,
    )

    docs = pipeline.run_local_docs_stage(
        session,
        retrieve_mode="ALL",
        main_retrieval_query="unresolved",
        alternate_queries=[],
        flow_translation_source_query="",
        resolved_guardrail=None,
    )
    pipeline._rag_chat_impl.hyde_retriever.retrieve.assert_called_once_with(
        session, "resolved query", [("de", {"Language": "de"})], translate_legs=True
    )
    assert docs.hyde_docs == [document]
    assert session.keyword_action_query_ids == ({"id:42": [0, 1]} if split else {})
    messages = [
        call.args[2] for call in pipeline.orchestratorMessages.write.call_args_list
    ]
    assert (
        any("V-only=0 H-only=1 shared=0" in message for message in messages)
        is show_comparison
    )


def test_pipeline_combines_completed_search_languages_across_split_needs(
    setup_hyde_pipeline: tuple[Any, Any, Any],
    setup_hyde: tuple[HyDE, Any, Any, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pipeline, _, _ = setup_hyde_pipeline
    hyde, host, _, session = setup_hyde
    session.keyword_action_split = SimpleNamespace(
        retrieval_queries=["first", "second"]
    )
    session.keyword_action_query_ids = {}
    pipeline._rag_chat_impl.hyde_retriever = hyde
    pipeline._rag_chat_impl._fileUtils = host._fileUtils
    pipeline.indexedRetrievalPlanner.hyde_language_legs.return_value = [
        ("de", {"Language": "de"}),
        ("fr", {"Language": "fr"}),
    ]
    host._shared.translate_query_text.side_effect = [
        QueryTranslationError("failure"),
        "fr passage",
    ]
    host.vector_store.similarity_search_by_vector_with_relevance_scores.side_effect = (
        None
    )
    host.vector_store.similarity_search_by_vector_with_relevance_scores.return_value = (
        []
    )

    def split_stages(current_session: Any, _inputs: Any) -> LocalStageResult:
        current_session.vector_hyde_search_queries.update(["first", "second"])
        return LocalStageResult(LocalDocs([], [], [], []), 0, 0)

    pipeline._run_split_local_stages.side_effect = split_stages
    monkeypatch.setattr(
        "Orchestrator.LocalRetrievalPipeline.DebugHelper.check_session",
        lambda _session, level: level == 3000,
    )
    pipeline.run_local_docs_stage(
        session,
        retrieve_mode="ALL",
        main_retrieval_query="query",
        alternate_queries=[],
        flow_translation_source_query="",
        resolved_guardrail=None,
    )
    messages = [
        call.args[2] for call in pipeline.orchestratorMessages.write.call_args_list
    ]
    assert any("search query languages: en, fr" in message for message in messages)
    assert all("languages: de" not in message for message in messages)


def test_search_language_tracking_resets_per_turn() -> None:
    from Globals.Session import Session

    session = object.__new__(Session)
    session.vector_hyde_search_queries = {"old query"}
    session.vector_hyde_search_languages = {"de"}
    session._reset_turn_state(retrieval_language=None)
    assert session.vector_hyde_search_queries is None
    assert session.vector_hyde_search_languages is None


def test_vector_hyde_analysis_uses_fusion_identity_and_first_combined_ranks():
    from Gui.Colors import CYAN, WHITE

    pipeline = object.__new__(LocalRetrievalPipeline)
    pipeline.orchestratorMessages = Mock()

    def doc(chunk_id, text, language="en"):
        return SimpleNamespace(
            id=None,
            page_content=text,
            metadata={
                "chunk_id": chunk_id,
                "FileName": f"{text}.txt",
                "Language": language,
            },
        )

    vector = [
        doc("v", "vector"),
        doc("shared", "shared"),
        doc("shared", "duplicate"),
        doc(None, "fallback"),
    ]
    vector[0].page_content = "intro\n" + "x" * 70
    hyde = [doc("h", "hyde", "de"), doc("shared", "shared"), doc(None, "fallback")]
    original_metadata = [item.metadata.copy() for item in vector + hyde]
    pipeline._rag_chat_impl = Mock()
    pipeline._rag_chat_impl._fileUtils._detect_lang_iso.side_effect = [
        ("en", False, False, [], 1.0, 0.9),
        ("en", True, False, [], 0.0, 0.9),
    ]
    session = SimpleNamespace(
        vector_hyde_search_queries={"one", "two"},
        vector_hyde_search_languages={"de", "en"},
    )
    pipeline._print_vector_hyde_comparison(
        LocalDocs(vector, [], [], [], hyde_docs=hyde), session
    )

    messages = [
        call.args[2] for call in pipeline.orchestratorMessages.write.call_args_list
    ]
    assert "V-only=1 H-only=1 shared=2" in messages[0]
    assert "search query languages: de, en, unknown" in messages[0]
    assert messages[1].index("Ranks") == messages[2].index("V")
    assert messages[1].index("are") == messages[2].index("Language")
    assert messages[3] == "." * len(messages[2])
    colors = [
        call.kwargs["color"]
        for call in pipeline.orchestratorMessages.write.call_args_list
    ]
    assert colors[:4] == [CYAN, CYAN, CYAN, CYAN]
    assert all(color == WHITE for color in colors[4:])
    rows = messages[4:]
    assert len(rows) == 4
    assert rows[0].split()[:3] == ["1", "-", "en"]
    assert rows[1].split()[:3] == ["2", "2", "en"]
    assert rows[2].split()[:3] == ["4", "3", "en"]
    assert rows[3].split()[:3] == ["-", "1", "de"]
    assert (
        rows[0][messages[2].index("Text") : messages[2].index("Chunk ID")].strip()
        == "intro " + "x" * 54
    )
    assert rows[0].endswith("v")
    assert rows[2].endswith("<unavailable>")
    assert [item.metadata for item in vector + hyde] == original_metadata


def test_vector_hyde_analysis_explains_empty_lists():
    from Gui.Colors import CYAN

    pipeline = object.__new__(LocalRetrievalPipeline)
    pipeline.orchestratorMessages = Mock()
    session = SimpleNamespace(
        vector_hyde_search_queries=set(), vector_hyde_search_languages=set()
    )
    pipeline._print_vector_hyde_comparison(LocalDocs([], [], [], []), session)
    messages = [
        call.args[2] for call in pipeline.orchestratorMessages.write.call_args_list
    ]
    assert "V-only=0 H-only=0 shared=0" in messages[0]
    assert "search query languages: none" in messages[0]
    assert "disabled, skipped, failed" in messages[1]
    assert len(messages) == 2
    assert [
        call.kwargs["color"]
        for call in pipeline.orchestratorMessages.write.call_args_list
    ] == [CYAN, CYAN]


@pytest.mark.parametrize("width", [160, 240])
def test_vector_hyde_comparison_renders_color_preview_and_id(width, capsys):
    from Gui.Colors import CYAN, WHITE
    from Gui.PrettyWriter import PrettyWriter

    writer = object.__new__(PrettyWriter)
    writer.always_on = True
    writer.logger = Mock()
    writer.cfg = Mock()
    writer.cfg.get.return_value = width
    pipeline = object.__new__(LocalRetrievalPipeline)
    pipeline.orchestratorMessages = SimpleNamespace(write=writer.write)
    doc = SimpleNamespace(
        id=None,
        page_content="first line\nsecond line",
        metadata={"chunk_id": "chunk-123", "Language": "en", "FileName": "doc.pdf"},
    )
    session = SimpleNamespace(
        vector_hyde_search_queries=set(), vector_hyde_search_languages={"en"}
    )
    pipeline._print_vector_hyde_comparison(
        LocalDocs([doc], [], [], [], hyde_docs=[doc]), session
    )

    output = capsys.readouterr().out
    lines = output.splitlines()
    assert next(
        line for line in lines if "Pre-fusion unique chunks" in line
    ).startswith(CYAN)
    ranks_line = next(line for line in lines if "Ranks" in line and "1-based" in line)
    header_line = next(
        line for line in lines if "Language" in line and "Chunk ID" in line
    )
    assert ranks_line.startswith(CYAN)
    assert ranks_line.index("are") == header_line.index("Language")
    separator_line = lines[lines.index(header_line) + 1]
    assert separator_line.startswith(CYAN)
    assert "." * 20 in separator_line
    assert next(line for line in lines if "doc.pdf" in line).startswith(WHITE)
    assert "first line second line" in output
    assert "chunk-123" in output
    assert any(
        "doc.pdf" in line and "first line second line" in line and "chunk-123" in line
        for line in output.splitlines()
    )
    assert any(
        "Language" in line and "Text" in line and "Chunk ID" in line
        for line in output.splitlines()
    )
    logged = [call.args[1] for call in writer.logger.log.call_args_list]
    assert all("\x1b" not in entry for entry in logged)


def test_web_prefilter_text_and_id_do_not_wrap(capsys):
    from Chat.RAGChatImpl import RAGChatImpl
    from Gui.PrettyWriter import PrettyWriter

    writer = object.__new__(PrettyWriter)
    writer.always_on = True
    writer.logger = Mock()
    writer.cfg = Mock()
    writer.cfg.get.return_value = 100
    host = SimpleNamespace(pretty=writer)
    docs = [
        SimpleNamespace(
            page_content="web preview",
            metadata={
                "FilePath": f"https://example.test/{i}",
                "chunk_id": f"web-id-{i}",
            },
        )
        for i in range(2)
    ]
    RAGChatImpl._print_web_prefilter_debug(host, docs[:1], docs[1:], "test", 0.5)
    lines = capsys.readouterr().out.splitlines()
    assert any("Snippet" in line and "Chunk ID" in line for line in lines)
    for i in range(2):
        assert any(
            f"example.test/{i}" in line
            and "web preview" in line
            and f"web-id-{i}" in line
            for line in lines
        )
