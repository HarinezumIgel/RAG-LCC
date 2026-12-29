"""Tests for orchestration flow catalog helpers, overrides and retriever narrowing."""

import os
import sys
from types import SimpleNamespace
from typing import Any

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Commons.Exceptions import ConfigurationError
from Configuration import Config_KeywordActionSplitter, Config_Orchestrator
from Globals.Session import Session
from Orchestrator import FlowConfig
from Orchestrator.OrchestratorOverrides import OrchestratorOverrides


class _CfgStub:
    def __init__(self, values: dict[str, Any]) -> None:
        self._values = values

    def get(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def get_dict(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def get_list(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def get_str(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)


def _shipped_cfg(**overrides: Any) -> _CfgStub:
    values = {
        "_ORCHESTRATION_FLOWS": Config_Orchestrator._ORCHESTRATION_FLOWS,
        "_ORCHESTRATION_FLOW_ALIASES": Config_Orchestrator._ORCHESTRATION_FLOW_ALIASES,
        "_ALLOWED_ORCHESTRATION_FLOWS": Config_Orchestrator._ALLOWED_ORCHESTRATION_FLOWS,
        "_DEFAULT_ORCHESTRATION_FLOW": Config_Orchestrator._DEFAULT_ORCHESTRATION_FLOW,
        "_ALLOWED_RETRIEVE_MODES": [
            "VECTOR",
            "BM25",
            "GRAPH",
            "REGEX",
            "VECTOR_BM25",
            "ALL",
            "WEB",
        ],
    }
    values.update(overrides)
    return _CfgStub(values)


class TestShippedCatalog:
    def test_config_read_errors_propagate(self, monkeypatch):
        cfg = _shipped_cfg()

        def fail(key: str, default: Any = None) -> Any:
            raise ValueError("invalid flow configuration")

        monkeypatch.setattr(cfg, "get_dict", fail)

        with pytest.raises(ValueError, match="invalid flow configuration"):
            FlowConfig.load_flow_map(cfg)

    def test_shipped_config_validates(self):
        FlowConfig.validate_flow_config(_shipped_cfg())

    def test_every_flow_lists_every_known_key(self):
        for name, profile in Config_Orchestrator._ORCHESTRATION_FLOWS.items():
            missing = FlowConfig.KNOWN_FLOW_KEYS - set(profile)
            assert not missing, f"{name} missing {sorted(missing)}"

    def test_keyword_action_splitter_is_enabled_in_shipped_flows(self):
        assert all(
            profile["use_keyword_action_splitter"] is True
            for profile in Config_Orchestrator._ORCHESTRATION_FLOWS.values()
        )
        assert "enabled" not in Config_KeywordActionSplitter._KEYWORD_ACTION_SPLITTER

    def test_default_flow_is_native_all(self):
        assert FlowConfig.default_flow_name(_shipped_cfg()) == "NATIVE_ALL"

    def test_hyde_is_opt_in_for_shipped_and_older_custom_flows(self):
        assert all(
            profile["run_hyde"] is False
            for name, profile in Config_Orchestrator._ORCHESTRATION_FLOWS.items()
            if name != "MONSTER"
        )
        cfg = _shipped_cfg(
            _ORCHESTRATION_FLOWS={"CUSTOM": {"run_vector": True}},
            _DEFAULT_ORCHESTRATION_FLOW="CUSTOM",
        )
        profile = OrchestratorOverrides(
            SimpleNamespace(cfg=cfg)
        ).resolve_orchestration_flow_profile(_session(orchestrator_flow="CUSTOM"))
        assert profile.enable_hyde_retriever is False

    def test_monster_resolves_all_flow_switches(self) -> None:
        cfg = _shipped_cfg()
        assert FlowConfig.select_flow_name(cfg, "monster") == "MONSTER"
        profile = OrchestratorOverrides(
            SimpleNamespace(cfg=cfg)
        ).resolve_orchestration_flow_profile(_session(orchestrator_flow="MONSTER"))
        assert profile.name == "MONSTER"
        for field in FlowConfig.FLOW_SWITCH_KEY_TO_FIELD.values():
            assert getattr(profile, field) is True, field
        assert profile.retrieval_language_mode == "ENGLISH"
        assert profile.main_retrieval_query_source == "REWRITTEN_QUERY"
        assert profile.secondary_guardrail_query_source == "TRANSLATED_QUERY"
        assert profile.reranking_query_source == "REWRITTEN_QUERY"
        assert profile.confidence_evaluation == "both"

    @pytest.mark.parametrize(
        "legacy, current",
        [
            ("BGE_ENC_XENC", "NATIVE_ALL"),
            ("thorough_query_rewrite", "ENGLISH_ALL_MULTILEG"),
            ("ORIGINAL_LANGUAGE_VECTOR_ONLY", "ORIGINAL_VECTOR"),
        ],
    )
    def test_legacy_names_resolve(self, legacy, current):
        assert FlowConfig.select_flow_name(_shipped_cfg(), legacy) == current

    @pytest.mark.parametrize(
        "removed", ["TRANSLATION_FOCUSED", "ORIGINAL_LANGUAGE_ALL_RETRIEVERS"]
    )
    def test_removed_flows_fall_back_to_default(self, removed):
        assert FlowConfig.select_flow_name(_shipped_cfg(), removed) == "NATIVE_ALL"


class TestValidation:
    @pytest.mark.parametrize("enabled", [True, False])
    def test_synonym_switch_resolves(self, enabled):
        cfg = _shipped_cfg(
            _ORCHESTRATION_FLOWS={
                "CUSTOM": {"expand_indexed_queries_with_synonyms": enabled}
            },
            _DEFAULT_ORCHESTRATION_FLOW="CUSTOM",
        )
        raw = FlowConfig.flow_profile_raw(cfg, "CUSTOM")
        assert raw["expand_indexed_queries_with_synonyms"] is enabled
        profile = OrchestratorOverrides(
            SimpleNamespace(cfg=cfg)
        ).resolve_orchestration_flow_profile(_session(orchestrator_flow="CUSTOM"))
        assert profile.enable_indexed_query_wordnet_expansion is enabled

    def test_synonym_switch_rejects_non_boolean(self):
        cfg = _shipped_cfg(
            _ORCHESTRATION_FLOWS={
                "CUSTOM": {"expand_indexed_queries_with_synonyms": "false"}
            }
        )
        with pytest.raises(ConfigurationError, match="must be True or False"):
            FlowConfig.load_flow_map(cfg)

    def test_old_wordnet_switch_is_rejected(self):
        cfg = _shipped_cfg(
            _ORCHESTRATION_FLOWS={
                "CUSTOM": {
                    "expand_indexed_queries_with_wordnet": False,
                }
            }
        )
        with pytest.raises(
            ConfigurationError, match="expand_indexed_queries_with_wordnet.*unknown key"
        ):
            FlowConfig.load_flow_map(cfg)

    @pytest.mark.parametrize(
        "old_key",
        ["main_query_source", "secondary_query_source", "rerank_query_source"],
    )
    def test_old_query_source_keys_are_rejected(self, old_key):
        with pytest.raises(ConfigurationError, match=f"{old_key}.*unknown key"):
            FlowConfig.validate_flow_profiles({"CUSTOM": {old_key: "ORIGINAL_QUERY"}})

    @pytest.mark.parametrize("value", ["", "   ", None, True, 12])
    def test_invalid_explanation_rejected(self, value):
        with pytest.raises(ConfigurationError, match="explanation.*nonempty string"):
            FlowConfig.validate_flow_profiles({"X": {"explanation": value}})

    def test_explanation_is_optional_for_custom_flows(self):
        FlowConfig.validate_flow_profiles({"X": {"run_vector": True}})

    def test_unknown_key_and_bad_values_are_reported_together(self):
        flows = {
            "X": {
                "run_vectr": True,
                "run_bm25": "yes",
                "main_retrieval_query_source": "FOO",
                "retrieval_language": "german",
                "force_retrieve_mode": "NOPE",
            }
        }
        with pytest.raises(ConfigurationError) as exc_info:
            FlowConfig.validate_flow_profiles(
                flows,
                allowed_query_sources=list(FlowConfig.QUERY_SOURCES),
            )
        message = str(exc_info.value)
        for fragment in (
            "run_vectr",
            "run_bm25",
            "main_retrieval_query_source",
            "retrieval_language",
            "force_retrieve_mode",
        ):
            assert fragment in message

    def test_unknown_default_flow_rejected(self):
        with pytest.raises(ConfigurationError):
            FlowConfig.validate_flow_config(
                _shipped_cfg(_DEFAULT_ORCHESTRATION_FLOW="NOPE")
            )

    def test_alias_to_unknown_flow_rejected(self):
        with pytest.raises(ConfigurationError):
            FlowConfig.validate_flow_config(
                _shipped_cfg(_ORCHESTRATION_FLOW_ALIASES={"OLD": "MISSING"})
            )

    def test_alias_shadowing_real_flow_rejected(self):
        with pytest.raises(ConfigurationError):
            FlowConfig.validate_flow_config(
                _shipped_cfg(_ORCHESTRATION_FLOW_ALIASES={"ENGLISH_ALL": "NATIVE_ALL"})
            )


class TestValueHelpers:
    @pytest.mark.parametrize(
        "mode, expected",
        [
            ("ALL", (True, True, True, True)),
            ("VECTOR", (True, False, False, False)),
            ("bm25", (False, True, False, False)),
            ("VECTOR_BM25", (True, True, False, False)),
        ],
    )
    def test_mode_flags(self, mode, expected):
        assert FlowConfig.mode_flags_for_local_retrievers(mode) == expected

    @pytest.mark.parametrize(
        "mode, expected",
        [
            ("", False),
            (None, False),
            ("ALL", False),
            ("WEB", False),
            ("VECTOR", True),
            ("bm25", True),
        ],
    )
    def test_narrows_local_retrievers(self, mode, expected):
        assert FlowConfig.narrows_local_retrievers(mode) is expected

    @pytest.mark.parametrize(
        "value, expected",
        [("english", "ENGLISH"), (" Native ", "NATIVE"), ("de", None), (None, None)],
    )
    def test_normalize_retrieval_language(self, value, expected):
        assert FlowConfig.normalize_retrieval_language(value) == expected


def _overrides() -> OrchestratorOverrides:
    return OrchestratorOverrides(SimpleNamespace(cfg=_shipped_cfg()))


def _session(**attrs: Any) -> Session:
    session = Session()
    session.orchestrator_flow = "ENGLISH_ALL"
    for name, value in attrs.items():
        setattr(session, name, value)
    return session


class TestOverrides:
    @pytest.mark.parametrize("flow", ["ENGLISH_ALL", "ENGLISH_ALL_NO_RERANK"])
    @pytest.mark.parametrize("override", [None, False, True])
    def test_rerank_override_replaces_flow_default(
        self,
        flow: str,
        override: bool | None,
    ) -> None:
        overrides = _overrides()
        session = _session(orchestrator_flow=flow, rerank=override)
        baseline = overrides.resolve_orchestration_flow_profile(session)
        effective = overrides.resolve_effective_flow_profile_for_session(
            session, baseline
        )
        expected = baseline.enable_rerank if override is None else override
        overrides.apply_query_rewrite_flow_controls(session, flow_profile=effective)

        assert effective.enable_rerank is expected
        assert session.rerank is expected
        assert not hasattr(session, "enable_rerank")

    def test_rerank_toggle_preserves_independent_fallback_preferences(self) -> None:
        overrides = _overrides()
        session = _session(rerank=False, enable_low_recall_rescue=False)
        baseline = overrides.resolve_orchestration_flow_profile(session)
        disabled = overrides.resolve_effective_flow_profile_for_session(
            session, baseline
        )
        overrides.apply_query_rewrite_flow_controls(session, flow_profile=disabled)
        session.rerank = True
        enabled = overrides.resolve_effective_flow_profile_for_session(
            session, baseline
        )
        overrides.apply_query_rewrite_flow_controls(session, flow_profile=enabled)

        assert session.rerank is True
        assert session.enable_low_score_fallback is True
        assert session.enable_low_recall_rescue is False

    def test_flow_baseline(self):
        profile = _overrides().resolve_orchestration_flow_profile(_session())
        assert profile.name == "ENGLISH_ALL"
        assert profile.retrieval_language_mode == "ENGLISH"
        assert profile.reranking_query_source == "REWRITTEN_QUERY"

    def test_missing_keyword_action_splitter_switch_defaults_to_enabled(self):
        flows = {
            **Config_Orchestrator._ORCHESTRATION_FLOWS,
            "ENGLISH_ALL": {
                key: value
                for key, value in Config_Orchestrator._ORCHESTRATION_FLOWS[
                    "ENGLISH_ALL"
                ].items()
                if key != "use_keyword_action_splitter"
            },
        }
        cfg = _shipped_cfg(_ORCHESTRATION_FLOWS=flows)
        profile = OrchestratorOverrides(
            SimpleNamespace(cfg=cfg)
        ).resolve_orchestration_flow_profile(_session())
        assert profile.enable_keyword_action_splitter is True

    def test_legacy_flow_name_is_persisted_as_new_name(self):
        session = _session(orchestrator_flow="THOROUGH_QUERY_REWRITE")
        profile = _overrides().resolve_orchestration_flow_profile(session)
        assert profile.name == "ENGLISH_ALL_MULTILEG"
        assert session.orchestrator_flow == "ENGLISH_ALL_MULTILEG"

    def test_session_rerank_source_and_language_override_flow(self):
        overrides = _overrides()
        session = _session(
            reranking_query_source="original_query",
            retrieval_language_override="native",
        )
        profile = overrides.resolve_orchestration_flow_profile(session)
        effective = overrides.resolve_effective_flow_profile_for_session(
            session, profile
        )
        assert effective.reranking_query_source == "ORIGINAL_QUERY"
        assert effective.retrieval_language_mode == "NATIVE"

    def test_invalid_session_values_are_ignored(self):
        overrides = _overrides()
        session = _session(
            reranking_query_source="BOGUS", retrieval_language_override="german"
        )
        profile = overrides.resolve_orchestration_flow_profile(session)
        effective = overrides.resolve_effective_flow_profile_for_session(
            session, profile
        )
        assert effective.reranking_query_source == profile.reranking_query_source
        assert effective.retrieval_language_mode == profile.retrieval_language_mode
