# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false
"""Tests for Strategies.HomeBrewChunkSelector.

Covers:
  * ChunkSelector.__init__ — single_chunk_boost read from config
    * ChunkSelector.__init__ — low-score fallback toggle read from config
  * filter_threshold        — boost applied only when file_counts[path] == 1
  * filter_threshold        — web chunks use web_rerank_threshold (no boost)
  * filter_threshold        — boost == 1.0 disables promotion
  * filter_threshold        — boosted chunk in hits list (original score preserved)
  * filter_threshold        — non-boosted multi-chunk file stays below threshold
  * filter_threshold        — rerank-skip fallback when pool max < threshold
  * _print_final_score      — called when debug_level >= 1000 (smoke test, no crash)
"""

from __future__ import annotations

import os
import sys
import types
from typing import Any
from unittest.mock import Mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Gui.Colors import BRIGHT_YELLOW, YELLOW

# ---------------------------------------------------------------------------
# Stubs — avoid real Session / PrettyWriter / Config instantiation
# ---------------------------------------------------------------------------


class _StubPretty:
    """Captures write() calls for assertions."""

    def __init__(self):
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def write(self, *a, **k) -> None:
        self.calls.append((a, k))

    def last_message(self) -> str:
        if not self.calls:
            return ""
        return str(self.calls[-1][0])


class _StubConfig:
    def __init__(self, overrides: dict[str, Any] | None = None):
        # Note: SINGLE_CHUNK_SCORE_BOOST is intentionally absent from the base
        # defaults so tests can verify the "key missing → 1.0" fallback by simply
        # not including it in overrides.
        self._data: dict[str, Any] = {
            "_WEB_SEARCH.rerank_threshold": 0.40,
            "_RERANK_LOW_SCORE_FALLBACK.enabled": True,
            "_DEFAULT_CHAT_NAME": "test",
        }
        if overrides:
            self._data.update(overrides)

    def get(self, key: str, default: Any = None, **kw: Any) -> Any:
        return self._data.get(key, default)

    def get_float(self, key: str, default: float = 0.0, **kw: Any) -> float:
        val = self._data.get(key, default)
        return float(val) if val is not None else default

    def get_str(self, key: str, default: str = "", **kw: Any) -> str:
        val = self._data.get(key, default)
        return str(val) if val is not None else default

    def get_bool(self, key: str, default: bool = False, **kw: Any) -> bool:
        val = self._data.get(key, default)
        return bool(val) if val is not None else default


class _StubSession:
    """Minimal session with the fields ChunkSelector.__init__ reads."""

    def __init__(
        self,
        threshold: float = 0.35,
        web_threshold: float | None = None,
        boost: float = 1.25,
        fallback_enabled: bool = True,
        low_score_fallback_enabled: bool | None = True,
        low_recall_rescue_enabled: bool | None = True,
        debug_level: int = 0,
    ):
        self.cfg = _StubConfig(
            {
                "SINGLE_CHUNK_SCORE_BOOST": boost,
                "_WEB_SEARCH.rerank_threshold": (
                    web_threshold if web_threshold is not None else 0.40
                ),
                "_RERANK_LOW_SCORE_FALLBACK.enabled": fallback_enabled,
            }
        )
        self.pretty = _StubPretty()
        self.chroma_threshold: float = threshold
        self.web_rerank_threshold: float | None = web_threshold
        self.per_file_limit: int = 10
        self.strategy: str = "DEFAULT"
        self.retriever_k: int | None = None
        self.final_chunks_to_llm: int = 50
        self.collection_name: str = "test_col"
        self.chat_name: str = "test_chat"
        self.debug_level: int = debug_level
        self.debug_mode: str = "ge"
        self.final_retrieval_query: str | None = None
        self.rerank: bool | None = None
        self.final_retrieval_query: str | None = None
        self.history_rewrite_input_query: str | None = None
        self.enable_low_score_fallback: bool | None = low_score_fallback_enabled
        self.enable_low_recall_rescue: bool | None = low_recall_rescue_enabled
        self.rerank_low_confidence_fallback_triggered: bool = False
        self.rerank_partial_recall_rescue_triggered: bool = False


def _make_chunk(
    score: float,
    path: str,
    sources: str = "Vector",
    content: str = "some text",
    raw_score: float | None = None,
) -> Any:
    """Return a minimal document-like object ChunkSelector can process."""
    chunk = types.SimpleNamespace()
    chunk.score = score
    chunk.page_content = content
    chunk.metadata = {
        "FilePath": path,
        "FileName": os.path.basename(path),
        "retriever_sources": sources,
        "rerank_score": score,
        "raw_rerank_score": raw_score if raw_score is not None else score,
    }
    return chunk


# ---------------------------------------------------------------------------
# Import the concrete selector (ScoreRankedSelector) after stubs are ready
# ---------------------------------------------------------------------------

from Strategies.HomeBrewChunkSelector import ScoreRankedSelector  # noqa: E402


def _make_selector(session: _StubSession) -> ScoreRankedSelector:
    return ScoreRankedSelector(session)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("mode", "show_summary", "show_content"),
    [("le", True, False), ("ge", False, True), ("is", False, False)],
)
def test_score_selector_debug_levels_do_not_change_selected_chunks(
    mode, show_summary, show_content
):
    session = _StubSession(debug_level=3000)
    session.debug_mode = mode
    selector = _make_selector(session)
    chunk = _make_chunk(0.9, "")
    selector.filter_threshold = Mock(return_value=[chunk])
    selector._get_path = Mock(return_value="")
    selector._debugPrint = Mock()
    selector._print_chunk_content = Mock()

    assert selector.select([chunk]) == [chunk]
    assert selector._debugPrint.called is show_summary
    assert selector._print_chunk_content.called is show_content


# ===========================================================================
# __init__ — boost attribute
# ===========================================================================


class TestSingleChunkBoostInit:
    def test_boost_read_from_config(self):
        sel = _make_selector(_StubSession(boost=1.5))
        assert sel.single_chunk_boost == pytest.approx(1.5)

    def test_boost_defaults_to_one_when_key_missing(self):
        session = _StubSession()
        session.cfg = _StubConfig({"_WEB_SEARCH.rerank_threshold": 0.4})  # no boost key
        sel = _make_selector(session)
        assert sel.single_chunk_boost == pytest.approx(1.0)

    def test_boost_one_point_zero_stored(self):
        sel = _make_selector(_StubSession(boost=1.0))
        assert sel.single_chunk_boost == pytest.approx(1.0)

    def test_low_score_fallback_defaults_to_enabled(self):
        sel = _make_selector(_StubSession())
        assert sel.rerank_low_score_fallback_enabled is True

    def test_low_score_fallback_can_be_disabled(self):
        sel = _make_selector(_StubSession(fallback_enabled=False))
        assert sel.rerank_low_score_fallback_enabled is False

    def test_rerank_toggle_gates_fallbacks_without_erasing_preferences(self):
        session = _StubSession()
        session.rerank = False
        disabled = _make_selector(session)
        assert disabled.rerank_low_score_fallback_enabled is False
        assert disabled.rerank_low_recall_rescue_enabled is False

        session.rerank = True
        enabled = _make_selector(session)
        assert enabled.rerank_low_score_fallback_enabled is True
        assert enabled.rerank_low_recall_rescue_enabled is True


# ===========================================================================
# filter_threshold — core boost logic
# ===========================================================================


class TestFilterThresholdBoost:
    """Boost is applied only to files that appear exactly once in the pool."""

    def test_single_chunk_file_is_boosted_past_threshold(self):
        """A file with 1 chunk whose sigmoid(raw + ln(boost)) >= threshold should pass."""
        # threshold=0.59, boost=1.25 → sigmoid(0.15 + ln(1.25)) = sigmoid(0.373) ≈ 0.592 ≥ 0.59 → hit
        # sentinel keeps pool max sigmoid above threshold so absolute path is used
        session = _StubSession(threshold=0.59, boost=1.25)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.15, path="/docs/lonely.txt")
        sentinel = _make_chunk(score=0.60, path="/docs/sentinel.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk in result

    def test_single_chunk_file_still_misses_if_boost_insufficient(self):
        """Even with boost, if sigmoid(raw + ln(boost)) < threshold the chunk is dropped."""
        # threshold=0.59, boost=1.25 → sigmoid(0.10 + ln(1.25)) = sigmoid(0.323) ≈ 0.580 < 0.59 → miss
        # sentinel keeps pool max sigmoid above threshold so the absolute path is used
        session = _StubSession(threshold=0.59, boost=1.25)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.10, path="/docs/lonely.txt")
        sentinel = _make_chunk(score=0.60, path="/docs/sentinel.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk not in result

    def test_multi_chunk_file_not_boosted(self):
        """Files with >1 chunk in the pool must not receive the boost."""
        # threshold=0.59, boost=1.25.  Both chunks from the same file with
        # raw score 0.29 — sigmoid(0.29) ≈ 0.572 < 0.59 → both miss.
        # A sentinel at 0.60 keeps pool sigmoid ≥ threshold (absolute path, no fallback).
        session = _StubSession(threshold=0.59, boost=1.25)
        sel = _make_selector(session)
        c1 = _make_chunk(score=0.29, path="/docs/big.txt")
        c2 = _make_chunk(score=0.29, path="/docs/big.txt")
        sentinel = _make_chunk(score=0.60, path="/docs/sentinel.txt")
        result = sel.filter_threshold([c1, c2, sentinel])
        assert c1 not in result
        assert c2 not in result

    def test_no_boost_when_factor_is_one(self):
        """With boost=1.0 a single-chunk file below threshold must not pass."""
        # A sentinel at 0.60 keeps pool sigmoid ≥ threshold (absolute path, no fallback).
        session = _StubSession(threshold=0.59, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.29, path="/docs/lonely.txt")
        sentinel = _make_chunk(score=0.60, path="/docs/sentinel.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk not in result

    def test_original_score_preserved_on_hit(self):
        """The raw score on the document object is not mutated by the boost."""
        session = _StubSession(threshold=0.35, boost=1.25)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.29, path="/docs/lonely.txt")
        result = sel.filter_threshold([chunk])
        assert len(result) == 1
        assert result[0].score == pytest.approx(0.29)

    def test_mixed_pool_single_and_multi(self):
        """Single-chunk file is boosted; sibling chunks from large file are not."""
        session = _StubSession(threshold=0.59, boost=1.25)
        sel = _make_selector(session)
        lonely = _make_chunk(score=0.29, path="/docs/lonely.txt")
        big1 = _make_chunk(
            score=0.50, path="/docs/big.txt"
        )  # sigmoid(0.50)≈0.622 ≥ 0.59 naturally
        big2 = _make_chunk(
            score=0.29, path="/docs/big.txt"
        )  # sigmoid(0.29)≈0.572 < 0.59, no boost
        result = sel.filter_threshold([lonely, big1, big2])
        assert lonely in result  # sigmoid(0.29+ln(1.25)=0.513)≈0.626 ≥ 0.59
        assert big1 in result  # sigmoid(0.50)≈0.622 ≥ 0.59 naturally
        assert (
            big2 not in result
        )  # sigmoid(0.29)≈0.572 < 0.59, no boost (multi-chunk file)


# ===========================================================================
# filter_threshold — web chunks use web_rerank_threshold
# ===========================================================================


class TestFilterThresholdWebChunks:
    def test_web_chunk_uses_web_threshold(self):
        """Chunks flagged 'Web' in retriever_sources use web_rerank_threshold."""
        session = _StubSession(threshold=0.35, web_threshold=0.20, boost=1.0)
        sel = _make_selector(session)
        web_chunk = _make_chunk(score=0.25, path="/web/page.html", sources="Web")
        result = sel.filter_threshold([web_chunk])
        assert web_chunk in result  # 0.25 >= web threshold 0.20

    def test_web_chunk_below_web_threshold_missed(self):
        session = _StubSession(threshold=0.59, web_threshold=0.60, boost=1.0)
        sel = _make_selector(session)
        web_chunk = _make_chunk(score=0.25, path="/web/page.html", sources="Web")
        result = sel.filter_threshold([web_chunk])
        assert web_chunk not in result  # sigmoid(0.25)≈0.562 < 0.60

    def test_web_chunk_not_boosted(self):
        """Web chunks must not receive the single-chunk logit boost."""
        # web_threshold=0.60; sigmoid(0.29)≈0.572 < 0.60, no logit boost on web → miss
        session = _StubSession(threshold=0.59, web_threshold=0.60, boost=1.25)
        sel = _make_selector(session)
        web_chunk = _make_chunk(score=0.29, path="/web/page.html", sources="Web")
        result = sel.filter_threshold([web_chunk])
        assert web_chunk not in result


# ===========================================================================
# filter_threshold — progress message
# ===========================================================================


class TestFilterThresholdMessage:
    def test_boost_info_in_message_when_active(self):
        session = _StubSession(threshold=0.35, boost=1.25)
        sel = _make_selector(session)
        sel.filter_threshold([_make_chunk(score=0.50, path="/docs/a.txt")])
        messages = " ".join(str(c[0]) for c in session.pretty.calls)
        assert "single-chunk boost" in messages
        assert "1.25" in messages

    def test_no_boost_info_when_boost_is_one(self):
        session = _StubSession(threshold=0.35, boost=1.0)
        sel = _make_selector(session)
        sel.filter_threshold([_make_chunk(score=0.50, path="/docs/a.txt")])
        messages = " ".join(str(c[0]) for c in session.pretty.calls)
        assert "single-chunk boost" not in messages


# ===========================================================================
# _print_final_score — smoke test (debug path, no crash)
# ===========================================================================


class TestPrintFinalScore:
    def test_retriever_markers_are_styled_for_hits_and_misses(self):
        from Helpers.Helpers import colorize_retriever_sources

        session = _StubSession(debug_level=1000)
        selector = _make_selector(session)
        content = "x" * 140
        miss = _make_chunk(
            score=0.1, path="/docs/miss.txt", sources="Vector,HyDE", content=content
        )
        hit = _make_chunk(
            score=0.9, path="/docs/hit.txt", sources="BM25,Web", content=content
        )
        miss.metadata["chunk_id"] = "miss-id"
        hit.id = "hit-id"
        selector._print_final_score([(miss, 0.1, 0.5, 0.1)], [(hit, 0.9, 0.5, 1.0)])

        rows = [
            call
            for call in session.pretty.calls
            if call[1].get("display_formatter") is colorize_retriever_sources
        ]
        assert len(rows) == 2
        assert "[V H - - - -]" in rows[0][0][2]
        assert "[- - B - - W]" in rows[1][0][2]
        assert all("x" * 60 in row[0][2] and "x" * 61 not in row[0][2] for row in rows)
        assert rows[0][0][2].endswith("miss-id")
        assert rows[1][0][2].endswith("hit-id")
        assert any("Chunk ID" in str(call[0][2]) for call in session.pretty.calls)

    def test_selected_table_shows_id_and_marks_missing_id(self):
        session = _StubSession()
        selector = _make_selector(session)
        first = _make_chunk(score=0.9, path="/docs/one.txt", content="first\nline")
        first.metadata["chunk_id"] = "selected-id"
        second = _make_chunk(score=0.8, path="/docs/two.txt")
        selector._debugPrint([first, second])
        messages = [call[0][2] for call in session.pretty.calls]
        assert any("Chunk ID" in message for message in messages)
        assert any(
            "first line" in message and message.endswith("selected-id")
            for message in messages
        )
        assert any(
            "two.txt" in message and message.endswith("<unavailable>")
            for message in messages
        )

    def test_selected_and_score_tables_do_not_wrap(self, capsys):
        from Gui.PrettyWriter import PrettyWriter

        writer = object.__new__(PrettyWriter)
        writer.always_on = True
        writer.logger = Mock()
        writer.cfg = Mock()
        writer.cfg.get.return_value = 100
        selector = _make_selector(_StubSession())
        selector.pretty = writer
        doc = _make_chunk(score=0.9, path="/docs/test.pdf", content="example preview")
        doc.metadata["chunk_id"] = "chunk-123"
        selector._debugPrint([doc])
        selector._print_final_score([], [(doc, 0.9, 0.5, 0.9)])

        lines = capsys.readouterr().out.splitlines()
        assert (
            sum(
                "test.pdf" in line and "example preview" in line and "chunk-123" in line
                for line in lines
            )
            == 2
        )
        assert sum("Text" in line and "Chunk ID" in line for line in lines) == 2

    def test_smoke_no_crash_with_boosted_and_plain_chunks(self):
        session = _StubSession(threshold=0.59, boost=1.25, debug_level=1000)
        sel = _make_selector(session)
        # Mix: boosted hit, plain hit, plain miss
        lonely_hit = _make_chunk(score=0.29, path="/docs/lonely.txt")
        plain_hit = _make_chunk(score=0.50, path="/docs/plain.txt")
        # Two chunks from same file — no boost, sigmoid(0.10)≈0.525 < 0.59 → misses
        miss1 = _make_chunk(score=0.10, path="/docs/big.txt")
        miss2 = _make_chunk(score=0.10, path="/docs/big.txt")

        # Should not raise
        result = sel.filter_threshold([lonely_hit, plain_hit, miss1, miss2])
        assert lonely_hit in result
        assert plain_hit in result
        assert miss1 not in result
        assert miss2 not in result


# ===========================================================================
# filter_threshold — relative-band fallback (all-negative cross-encoder pool)
# ===========================================================================


class TestFilterThresholdRerankSkip:
    """When the pool's best local raw logit is below the threshold the
    cross-encoder is unconfident about the whole pool.  In that case reranking
    is skipped: every chunk is kept (``filter_threshold`` returns all of them)
    and the selector orders them by retrieval score instead of the logit.  An
    orange ``Rerank skipped`` message is emitted."""

    # threshold=0.60, pool max=0.047 → sigmoid(0.047)≈0.512 < 0.60 → skip fires
    _THRESHOLD = 0.60
    _POOL_MAX = 0.047

    def test_all_chunks_kept_when_pool_below_threshold(self):
        """When nothing clears the threshold, every chunk survives."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        best = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        worst = _make_chunk(score=0.010, path="/docs/b.pdf")
        result = sel.filter_threshold([best, worst])
        assert best in result
        assert worst in result

    def test_rerank_skipped_flag_set(self):
        """The _rerank_skipped flag is set when the fallback fires."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        sel.filter_threshold([chunk])
        assert sel._rerank_skipped is True

    def test_low_scoring_chunk_kept_in_skip_mode(self):
        """A chunk far below the pool max is still kept once rerank is skipped."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        low = _make_chunk(score=-5.0, path="/docs/a.pdf")
        pool_max = _make_chunk(score=self._POOL_MAX, path="/docs/b.pdf")
        result = sel.filter_threshold([low, pool_max])
        assert low in result

    def test_empty_pool_no_crash(self):
        """An empty pool must not raise and does not trigger the skip."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        result = sel.filter_threshold([])
        assert result == []
        assert sel._rerank_skipped is False

    def test_absolute_threshold_used_when_pool_max_exceeds_threshold(self):
        """When pool max sigmoid >= threshold the normal absolute path must be used."""
        session = _StubSession(threshold=0.60, boost=1.0)
        sel = _make_selector(session)
        above = _make_chunk(
            score=0.60, path="/docs/a.pdf"
        )  # sigmoid(0.60)≈0.645 ≥ 0.60
        below = _make_chunk(
            score=0.20, path="/docs/b.pdf"
        )  # sigmoid(0.20)≈0.550 < 0.60
        result = sel.filter_threshold([above, below])
        assert above in result
        assert below not in result
        assert sel._rerank_skipped is False

    def test_orange_skip_message_emitted(self):
        """An orange 'Rerank skipped' message is emitted when the fallback fires."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        sel.filter_threshold([chunk])
        messages = " ".join(str(c[0]) for c in session.pretty.calls).lower()
        assert "rerank skipped" in messages

    def test_no_skip_message_when_confident(self):
        """No skip message appears when the pool clears the threshold."""
        session = _StubSession(threshold=0.55, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(
            score=0.60, path="/docs/a.pdf"
        )  # sigmoid(0.60)≈0.645 ≥ 0.55
        sel.filter_threshold([chunk])
        messages = " ".join(str(c[0]) for c in session.pretty.calls).lower()
        assert "rerank skipped" not in messages

    def test_web_chunks_excluded_from_skip_calculation(self):
        """Web chunks must not influence the local-max used to decide the skip."""
        # Local chunk below threshold triggers the skip; both chunks are then kept.
        session = _StubSession(threshold=0.60, web_threshold=0.10, boost=1.0)
        sel = _make_selector(session)
        local = _make_chunk(score=0.040, path="/docs/a.pdf", sources="Vector")
        web = _make_chunk(score=0.90, path="/web/page.html", sources="Web")
        result = sel.filter_threshold([local, web])
        assert local in result
        assert web in result
        assert sel._rerank_skipped is True

    def test_retrieval_order_used_in_skip_mode(self):
        """In skip mode the selector orders by retrieval (RRF) score, not logit."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        # Low logit but high RRF → must rank first once rerank is skipped.
        winner = _make_chunk(score=-2.0, path="/docs/winner.pdf")
        winner.metadata["rrf_score"] = 0.99
        loser = _make_chunk(score=self._POOL_MAX, path="/docs/loser.pdf")
        loser.metadata["rrf_score"] = 0.01
        selected = sel.select([winner, loser])
        assert selected[0] is winner

    def test_no_skip_when_fallback_disabled(self):
        """When disabled, low-score fallback does not keep the whole pool."""
        session = _StubSession(
            threshold=self._THRESHOLD,
            boost=1.0,
            fallback_enabled=False,
        )
        sel = _make_selector(session)
        best = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        low = _make_chunk(score=-5.0, path="/docs/b.pdf")
        result = sel.filter_threshold([best, low])
        assert result == []
        assert sel._rerank_skipped is False

    def test_no_skip_when_flow_disables_fallback(self):
        """Flow toggle can disable low-score fallback even when config enables it."""
        session = _StubSession(
            threshold=self._THRESHOLD,
            boost=1.0,
            fallback_enabled=True,
            low_score_fallback_enabled=False,
        )
        sel = _make_selector(session)
        best = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        low = _make_chunk(score=-5.0, path="/docs/b.pdf")
        result = sel.filter_threshold([best, low])
        assert result == []
        assert sel._rerank_skipped is False

    @pytest.mark.parametrize(
        ("configured", "override", "flow", "rerank", "expected"),
        [
            (False, True, True, True, True),
            (True, False, True, True, False),
            (False, True, False, True, False),
            (False, True, True, False, False),
        ],
    )
    def test_session_override_respects_other_gates(
        self, configured, override, flow, rerank, expected
    ):
        session = _StubSession(
            threshold=self._THRESHOLD,
            boost=1.0,
            fallback_enabled=configured,
            low_score_fallback_enabled=flow,
            low_recall_rescue_enabled=False,
        )
        session.rerank_low_score_fallback = override
        session.rerank = rerank
        selector = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        selector.filter_threshold([chunk])
        assert selector._rerank_skipped is expected

    def test_skip_message_not_emitted_when_fallback_disabled(self):
        """No 'Rerank skipped' message is printed when fallback is disabled."""
        session = _StubSession(
            threshold=self._THRESHOLD,
            boost=1.0,
            fallback_enabled=False,
        )
        sel = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")
        sel.filter_threshold([chunk])
        messages = " ".join(str(c[0]) for c in session.pretty.calls).lower()
        assert "rerank skipped" not in messages

    def test_yellow_fallback_action_message_when_fallback_runs(self):
        """Below-threshold pool emits yellow 'Running because ... knob is on'."""
        session = _StubSession(threshold=self._THRESHOLD, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")

        sel.filter_threshold([chunk])

        assert any(
            kwargs.get("color") == BRIGHT_YELLOW
            and "Low-score fallback action: Running because"
            in str(args[2] if len(args) > 2 else "")
            for args, kwargs in session.pretty.calls
        )

    def test_yellow_fallback_action_message_when_fallback_disabled(self):
        """Below-threshold pool emits yellow 'Skipped because ... knob is off'."""
        session = _StubSession(
            threshold=self._THRESHOLD,
            boost=1.0,
            fallback_enabled=False,
        )
        sel = _make_selector(session)
        chunk = _make_chunk(score=self._POOL_MAX, path="/docs/a.pdf")

        sel.filter_threshold([chunk])

        assert any(
            kwargs.get("color") == YELLOW
            and "Low-score fallback action: Skipped because"
            in str(args[2] if len(args) > 2 else "")
            for args, kwargs in session.pretty.calls
        )


# ===========================================================================
# filter_threshold — low-recall local rescue (table-friendly fallback)
# ===========================================================================


class TestFilterThresholdLowRecallRescue:
    def test_rescues_query_overlap_chunk_from_large_pool(self):
        """Large pools with sparse local hits rescue overlap misses by retrieval rank."""
        session = _StubSession(threshold=0.60, boost=1.0)
        session.final_retrieval_query = (
            "show me the pcie card slots for the lenovo thinkstation p620"
        )
        sel = _make_selector(session)

        hits = [
            _make_chunk(
                score=0.80,
                path="/docs/ts_p620_user_guide.pdf",
                content=f"page {i} pcie card procedure",
            )
            for i in range(7)
        ]

        rescued = _make_chunk(
            score=-7.0,
            path="/docs/ts_p620_user_guide.pdf",
            content="Page 6 PCIe card slots table: Slot 1 x16, Slot 2 x8",
        )
        rescued.metadata["rrf_score"] = 0.97

        misses = [
            _make_chunk(
                score=-8.0 - (i * 0.01),
                path="/docs/ts_p620_user_guide.pdf",
                content=f"generic noise chunk {i}",
            )
            for i in range(45)
        ]
        for i, chunk in enumerate(misses):
            chunk.metadata["rrf_score"] = 0.50 - (i * 0.001)

        pool = hits + [rescued] + misses
        result = sel.filter_threshold(pool)

        assert rescued in result
        assert session.rerank_partial_recall_rescue_triggered is True

    def test_reserves_rescue_slot_for_retrieval_ranked_table_without_query_overlap(
        self,
    ):
        session = _StubSession(threshold=0.60, boost=1.0)
        session.final_retrieval_query = "show me the pcie card slots"
        sel = _make_selector(session)

        hits = [
            _make_chunk(
                score=0.80,
                path="/docs/ts_p620_user_guide.pdf",
                content=f"page {i} pcie card procedure",
            )
            for i in range(7)
        ]
        table = _make_chunk(
            score=-7.0,
            path="/docs/ts_p620_user_guide.pdf",
            content="Table 2 | Page 12\nColumns: column_1 | column_2\nRow 1: x16 | x8",
        )
        table.metadata["TableIndex"] = 2
        table.metadata["rrf_score"] = 0.97

        lexical_misses = [
            _make_chunk(
                score=-8.0 - (i * 0.01),
                path="/docs/ts_p620_user_guide.pdf",
                content=f"pcie card slots noise chunk {i}",
            )
            for i in range(45)
        ]
        for i, chunk in enumerate(lexical_misses):
            chunk.metadata["rrf_score"] = 0.50 - (i * 0.001)

        result = sel.filter_threshold(hits + [table] + lexical_misses)

        assert table in result
        assert session.rerank_partial_recall_rescue_triggered is True
        messages = [str(args[2]) for args, _kwargs in session.pretty.calls]
        assert any(
            "Kept the best retrieval-ranked table chunk" in message
            and "ts_p620_user_guide.pdf | Table 2 | Page 12" in message
            and "retrieval score=0.9700" in message
            for message in messages
        )
        assert any(
            "17 local chunk(s) (16 with query overlap)" in message
            for message in messages
        )

    def test_rescue_can_be_disabled_by_flow_toggle(self):
        """Flow knob can disable low-recall rescue while keeping thresholding active."""
        session = _StubSession(
            threshold=0.60,
            boost=1.0,
            low_recall_rescue_enabled=False,
        )
        session.final_retrieval_query = (
            "show me the pcie card slots for the lenovo thinkstation p620"
        )
        sel = _make_selector(session)

        hits = [
            _make_chunk(
                score=0.80,
                path="/docs/ts_p620_user_guide.pdf",
                content=f"page {i} pcie card procedure",
            )
            for i in range(7)
        ]

        rescued = _make_chunk(
            score=-7.0,
            path="/docs/ts_p620_user_guide.pdf",
            content="Page 6 PCIe card slots table: Slot 1 x16, Slot 2 x8",
        )
        rescued.metadata["rrf_score"] = 0.97

        misses = [
            _make_chunk(
                score=-8.0 - (i * 0.01),
                path="/docs/ts_p620_user_guide.pdf",
                content=f"generic noise chunk {i}",
            )
            for i in range(45)
        ]
        for i, chunk in enumerate(misses):
            chunk.metadata["rrf_score"] = 0.50 - (i * 0.001)

        pool = hits + [rescued] + misses
        result = sel.filter_threshold(pool)

        assert rescued not in result
        assert session.rerank_partial_recall_rescue_triggered is False

    def test_does_not_rescue_when_query_overlap_absent(self):
        """No overlap terms means no rescue, even in a large sparse pool."""
        session = _StubSession(threshold=0.60, boost=1.0)
        session.final_retrieval_query = "show me pcie card slots"
        sel = _make_selector(session)

        hits = [
            _make_chunk(
                score=0.80,
                path="/docs/ts_p620_user_guide.pdf",
                content=f"chunk {i} pcie",
            )
            for i in range(7)
        ]
        misses = [
            _make_chunk(
                score=-7.5 - (i * 0.01),
                path="/docs/ts_p620_user_guide.pdf",
                content=f"irrelevant segment {i}",
            )
            for i in range(45)
        ]

        result = sel.filter_threshold(hits + misses)

        assert len(result) == len(hits)
        assert session.rerank_partial_recall_rescue_triggered is False

    def test_rescue_log_reports_inputs_and_fixed_k_without_session_mutation(self):
        """Rescue trigger log includes input knobs and local fixed_k; session stays untouched."""
        session = _StubSession(threshold=0.60, boost=1.0)
        session.final_retrieval_query = "show me pcie card slots"
        session.retriever_k = 30
        session.final_chunks_to_llm = 15
        sel = _make_selector(session)

        hits = [
            _make_chunk(
                score=0.80,
                path="/docs/ts_p620_user_guide.pdf",
                content=f"page {i} pcie card procedure",
            )
            for i in range(7)
        ]
        rescued = _make_chunk(
            score=-7.0,
            path="/docs/ts_p620_user_guide.pdf",
            content="Page 6 PCIe card slots table: Slot 1 x16, Slot 2 x8",
        )
        rescued.metadata["rrf_score"] = 0.97

        misses = [
            _make_chunk(
                score=-8.0 - (i * 0.01),
                path="/docs/ts_p620_user_guide.pdf",
                content=f"generic noise chunk {i}",
            )
            for i in range(20)
        ]

        result = sel.filter_threshold(hits + [rescued] + misses)

        assert rescued in result
        assert session.retriever_k == 30
        assert not hasattr(session, "fixed_k")
        assert any(
            "input_fetch_k=30" in str(args[2] if len(args) > 2 else "")
            and "input_context_chunks=15" in str(args[2] if len(args) > 2 else "")
            and "fixed_k=30" in str(args[2] if len(args) > 2 else "")
            for args, _kwargs in session.pretty.calls
        )


# ===========================================================================
# filter_threshold — raw logit gate vs normalized rerank_score
# ===========================================================================


class TestRawScoreFallback:
    """Threshold gate uses raw_rerank_score when present; falls back to rerank_score."""

    def test_falls_back_to_rerank_score_when_raw_absent(self):
        """When raw_rerank_score is absent, rerank_score is used for the gate."""
        session = _StubSession(threshold=0.35, boost=1.0)
        sel = _make_selector(session)
        chunk = types.SimpleNamespace()
        chunk.score = 0.50
        chunk.page_content = "text"
        chunk.metadata = {
            "FilePath": "/docs/a.txt",
            "FileName": "a.txt",
            "retriever_sources": "Vector",
            "rerank_score": 0.50,
            # raw_rerank_score deliberately absent — fallback path
        }
        sentinel = _make_chunk(score=0.60, path="/docs/s.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk in result  # 0.50 >= 0.35 via fallback

    def test_raw_logit_below_threshold_drops_chunk_despite_high_normalized_score(self):
        """High rerank_score must not override a low raw logit at the gate."""
        # rerank_score=0.80 would pass a permissive threshold,
        # but sigmoid(raw_rerank_score=0.20)=0.550 < 0.60 → dropped.
        session = _StubSession(threshold=0.60, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.80, path="/docs/a.txt", raw_score=0.20)
        sentinel = _make_chunk(score=0.60, path="/docs/s.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk not in result  # sigmoid(0.20)≈0.550 < threshold 0.60

    def test_high_raw_logit_passes_despite_low_normalized_score(self):
        """A high raw logit passes even when normalized rerank_score is very low."""
        # rerank_score=0.10 would fail the old normalized threshold,
        # but raw_rerank_score=0.80 >= 0.35 → kept under the new gate.
        session = _StubSession(threshold=0.35, boost=1.0)
        sel = _make_selector(session)
        chunk = _make_chunk(score=0.10, path="/docs/a.txt", raw_score=0.80)
        sentinel = _make_chunk(score=0.60, path="/docs/s.txt")
        result = sel.filter_threshold([chunk, sentinel])
        assert chunk in result  # raw 0.80 >= threshold 0.35
