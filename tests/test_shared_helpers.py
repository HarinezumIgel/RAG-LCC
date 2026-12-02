# pyright: reportUnknownParameterType=false, reportMissingParameterType=false, reportUnknownVariableType=false, reportUnknownMemberType=false
"""
Tests for SharedHelpers pure-logic methods: normalize, tokenize, char_ngrams, jaccard, containment.
Uses DI to inject a stub Config so no real config file is needed.
"""

import pytest
import sys, os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Compliance.SharedHelpers import SharedHelpers

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class StubPrettyWriter:
    """Absorbs all write() calls silently."""

    def write(self, *a, **kw):
        return None


class CollectingPrettyWriter:
    """Collects write() calls so tests can assert warning emission."""

    def __init__(self):
        self.calls: list[tuple[tuple[object, ...], dict[str, object]]] = []

    def write(self, *a, **kw):
        self.calls.append((a, kw))
        return None


class StubConfig:
    """Returns safe defaults for SharedHelpers config keys."""

    def get(self, key, default=None):
        mapping = {
            "DEBUG_LEVEL": 0,
            "_LEET_MAP": {"@": "a", "$": "s", "0": "o", "1": "i", "3": "e"},
            "_CONFUSABLES": {},
        }
        return mapping.get(key, default)

    def get_int(self, key, default=0) -> int:
        return int(self.get(key, default))  # type: ignore[reportArgumentType]

    def get_str(self, key, default="") -> str:
        return str(self.get(key, default))  # type: ignore[reportArgumentType]

    def get_bool(self, key, default=False) -> bool:
        return bool(self.get(key, default))  # type: ignore[reportArgumentType]

    def get_float(self, key, default=0.0) -> float:
        return float(self.get(key, default))  # type: ignore[reportArgumentType]

    def get_list(self, key, default=None, *, silent=False) -> list[object]:
        return self.get(key, default if default is not None else [])  # type: ignore[reportReturnType]

    def get_dict(self, key, default=None, *, silent=False) -> dict[str, object]:
        return self.get(key, default if default is not None else {})  # type: ignore[reportReturnType]

    indirect_list = get_list
    indirect_dict = get_dict


@pytest.fixture(autouse=True)
def reset_shared_helpers():
    """Reset the SharedHelpers singleton before each test."""
    SharedHelpers._reset()  # type: ignore[reportPrivateUsage]
    yield
    SharedHelpers._reset()  # type: ignore[reportPrivateUsage]


@pytest.fixture
def sh():
    """Return a SharedHelpers instance with stub deps."""
    return SharedHelpers(cfg=StubConfig(), pretty=StubPrettyWriter())  # type: ignore[reportArgumentType]


# ---------------------------------------------------------------------------
# normalize
# ---------------------------------------------------------------------------


class TestNormalize:
    def test_empty_string(self, sh):
        assert sh.normalize("") == ""

    def test_lowercases(self, sh):
        assert sh.normalize("HELLO World") == "hello world"

    def test_nfkc_compatibility(self, sh):
        # NFKC decomposes ﬁ ligature to 'fi'
        assert "fi" in sh.normalize("ﬁnd")

    def test_collapses_whitespace(self, sh):
        assert sh.normalize("hello   world") == "hello world"

    def test_leet_map_applied(self, sh):
        result = sh.normalize("h3llo")
        assert result == "hello"

    def test_strips_trailing_whitespace(self, sh):
        assert sh.normalize("  hello  ") == "hello"


# ---------------------------------------------------------------------------
# tokenize
# ---------------------------------------------------------------------------


class TestTokenize:
    def test_empty_string(self, sh):
        assert sh.tokenize("") == []

    def test_simple_sentence(self, sh):
        tokens = sh.tokenize("Hello World 123")
        assert tokens == ["hello", "world", "123"]

    def test_punctuation_stripped(self, sh):
        tokens = sh.tokenize("hello, world! test.")
        assert tokens == ["hello", "world", "test"]

    def test_mixed_case_lowered(self, sh):
        tokens = sh.tokenize("FoO BAR")
        assert tokens == ["foo", "bar"]


# ---------------------------------------------------------------------------
# char_ngrams
# ---------------------------------------------------------------------------


class TestCharNgrams:
    def test_bigrams(self, sh):
        grams = sh.char_ngrams("abcd", 2, 2)
        assert grams == ["ab", "bc", "cd"]

    def test_range(self, sh):
        grams = sh.char_ngrams("abc", 1, 2)
        assert grams == ["a", "b", "c", "ab", "bc"]

    def test_empty_string(self, sh):
        assert sh.char_ngrams("", 2, 3) == []

    def test_n_larger_than_text(self, sh):
        grams = sh.char_ngrams("ab", 3, 3)
        assert grams == []


# ---------------------------------------------------------------------------
# jaccard (static)
# ---------------------------------------------------------------------------


class TestJaccard:
    def test_identical_sets(self):
        assert SharedHelpers.jaccard(["a", "b"], ["a", "b"]) == 1.0

    def test_disjoint_sets(self):
        assert SharedHelpers.jaccard(["a", "b"], ["c", "d"]) == 0.0

    def test_partial_overlap(self):
        # {a, b} & {b, c} = {b}, union = {a, b, c} -> 1/3
        score = SharedHelpers.jaccard(["a", "b"], ["b", "c"])
        assert abs(score - 1 / 3) < 1e-9

    def test_empty_lists(self):
        assert SharedHelpers.jaccard([], []) == 0.0


# ---------------------------------------------------------------------------
# containment (static)
# ---------------------------------------------------------------------------


class TestContainment:
    def test_full_containment(self):
        # {a, b, c} & {a, b} = {a, b}, min(3, 2) = 2 -> 2/2 = 1.0
        assert SharedHelpers.containment(["a", "b", "c"], ["a", "b"]) == 1.0

    def test_no_overlap(self):
        assert SharedHelpers.containment(["a"], ["b"]) == 0.0

    def test_partial(self):
        # {a, b, c} & {a, d} = {a}, min(3, 2) = 2 -> 1/2 = 0.5
        assert SharedHelpers.containment(["a", "b", "c"], ["a", "d"]) == 0.5

    def test_empty(self):
        assert SharedHelpers.containment([], ["a"]) == 0.0


# ---------------------------------------------------------------------------
# is_language_supported
# ---------------------------------------------------------------------------


class TestIsLanguageSupported:
    def test_english_always_supported(self, sh):
        assert sh.is_language_supported("en") is True
        assert sh.is_language_supported("english") is True

    def test_iso_code_in_installed_langs(self, sh):
        # Simulate having "de" installed
        sh.installed_langs["de"] = object()
        assert sh.is_language_supported("de") is True

    def test_nltk_name_resolved_to_iso(self, sh):
        # "german" → "de" via lang_name_to_code
        sh.lang_name_to_code["german"] = "de"
        sh.installed_langs["de"] = object()
        assert sh.is_language_supported("german") is True

    def test_not_installed_returns_false(self, sh):
        assert sh.is_language_supported("ja") is False

    def test_empty_string_treated_as_english(self, sh):
        assert sh.is_language_supported("") is True

    def test_none_treated_as_english(self, sh):
        assert sh.is_language_supported(None) is True  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# check_language_support
# ---------------------------------------------------------------------------


class TestCheckLanguageSupport:
    """Tests for the extracted check_language_support gate."""

    def test_supported_language_returns_none(self, sh):
        assert sh.check_language_support("en") is None

    def test_unsupported_defaults_to_fallback_en(self, sh):
        # StubConfig has no UNSUPPORTED_LANGUAGE_ACTION → default FALLBACK_EN
        assert sh.check_language_support("ja") is None

    def test_unsupported_not_ok(self, sh):
        sh.cfg = _cfg_with_action("NOT_OK")
        assert sh.check_language_support("ja", "/doc.pdf") == "NOT_OK"

    def test_unsupported_not_ok_warns_once_per_language(self, sh):
        sh.cfg = _cfg_with_action("NOT_OK")
        pretty = CollectingPrettyWriter()
        sh.pretty = pretty

        assert sh.check_language_support("ja", "/doc_a.pdf") == "NOT_OK"
        assert sh.check_language_support("ja", "/doc_b.pdf") == "NOT_OK"

        warnings = [
            str(args[2])
            for args, _kwargs in pretty.calls
            if len(args) >= 3 and args[1] == "Language"
        ]
        not_ok_warnings = [
            message
            for message in warnings
            if "UNSUPPORTED_LANGUAGE_ACTION=NOT_OK" in message
        ]
        assert len(not_ok_warnings) == 1

    def test_unsupported_human_review_treated_as_fallback(self, sh):
        sh.cfg = _cfg_with_action("HUMAN_REVIEW")
        assert sh.check_language_support("ja") is None

    def test_unsupported_fallback_en_explicit(self, sh):
        sh.cfg = _cfg_with_action("FALLBACK_EN")
        assert sh.check_language_support("ja") is None

    def test_unsupported_fallback_en_emits_orange_warning_once(self, sh):
        sh.cfg = _cfg_with_action("FALLBACK_EN")
        pretty = CollectingPrettyWriter()
        sh.pretty = pretty

        assert sh.check_language_support("ja") is None
        assert sh.check_language_support("ja") is None

        warnings = [
            str(args[2])
            for args, _kwargs in pretty.calls
            if len(args) >= 3 and args[1] == "Language"
        ]
        fallback_warnings = [
            message
            for message in warnings
            if "falling back to English-only checks" in message
        ]
        assert len(fallback_warnings) == 1

    def test_runtime_language_warning_is_independent_from_translate_warnings(self, sh):
        sh.cfg = _cfg_with_action("FALLBACK_EN")
        # Simulate that translation paths already warned for this language.
        sh.warned_langs.add("hu")
        # Keep this deterministic across local environments with varying installs.
        sh.installed_langs.pop("hu", None)
        pretty = CollectingPrettyWriter()
        sh.pretty = pretty

        assert sh.check_language_support("hungarian") is None

        warnings = [
            str(args[2])
            for args, _kwargs in pretty.calls
            if len(args) >= 3 and args[1] == "Language"
        ]
        assert any(
            "falling back to English-only checks" in message for message in warnings
        )

    def test_installed_lang_always_none_regardless_of_action(self, sh):
        sh.installed_langs["de"] = object()
        sh.cfg = _cfg_with_action("NOT_OK")
        assert sh.check_language_support("de") is None


class TestArgosStartupLanguageInventoryWarnings:
    def test_warns_when_active_languages_missing_from_installed_inventory(
        self,
        monkeypatch,
    ):
        class _Lang:
            def __init__(self, name, code):
                self.name = name
                self.code = code

        class _Cfg(StubConfig):
            def get(self, key, default=None):
                mapping = {
                    "_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES": ["en", "de", "es"],
                    "_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME": {
                        "en": "english",
                        "de": "german",
                        "es": "spanish",
                    },
                }
                if key in mapping:
                    return mapping[key]
                return super().get(key, default)

        monkeypatch.setattr(
            "Compliance.SharedHelpers.translate.get_installed_languages",
            lambda: [_Lang("English", "en")],
        )

        pretty = CollectingPrettyWriter()
        _ = SharedHelpers(cfg=_Cfg(), pretty=pretty)  # type: ignore[reportArgumentType]

        warning_messages = [
            str(args[2])
            for args, _kwargs in pretty.calls
            if len(args) >= 3 and args[1] == "Argos Translate"
        ]
        assert any(
            "Configured active language(s) not installed locally: de, es" in message
            for message in warning_messages
        )


class TestWarnedMissingLanguages:
    def test_should_warn_once_per_category_and_key(self, sh):
        assert sh._should_warn_once("argos.translation-pair-missing", "en->de") is True
        assert sh._should_warn_once("argos.translation-pair-missing", "en->de") is False
        assert sh._should_warn_once("spacy.model-unavailable", "en->de") is True


class TestSpacyStartupModelWarnings:
    def test_warns_when_active_spacy_model_packages_are_missing(self, monkeypatch):
        class _Lang:
            def __init__(self, name, code):
                self.name = name
                self.code = code

        class _Cfg(StubConfig):
            def get(self, key, default=None):
                mapping = {
                    "_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES": ["en", "de"],
                    "_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME": {
                        "en": "english",
                        "de": "german",
                    },
                    "_SPACY_MODELS_BY_ACTIVE_LANGUAGE": {
                        "en": "en_core_web_sm",
                        "de": "de_core_news_sm",
                    },
                }
                if key in mapping:
                    return mapping[key]
                return super().get(key, default)

            def get_dict(self, key, default=None, *, silent=False):
                value = self.get(key, default if default is not None else {})
                return value if isinstance(value, dict) else {}

        monkeypatch.setattr(
            "Compliance.SharedHelpers.translate.get_installed_languages",
            lambda: [_Lang("English", "en"), _Lang("German", "de")],
        )
        monkeypatch.setattr(
            SharedHelpers,
            "_is_spacy_package_installed",
            staticmethod(lambda package: package == "en_core_web_sm"),
        )

        pretty = CollectingPrettyWriter()
        _ = SharedHelpers(cfg=_Cfg(), pretty=pretty)  # type: ignore[reportArgumentType]

        warning_messages = [
            str(args[2])
            for args, _kwargs in pretty.calls
            if len(args) >= 3 and args[1] == "spaCy"
        ]
        assert any(
            "Configured active spaCy model package(s) unavailable: de:de_core_news_sm"
            in message
            for message in warning_messages
        )


def _cfg_with_action(action: str):
    """Return a StubConfig that returns *action* for UNSUPPORTED_LANGUAGE_ACTION."""

    class _Cfg(StubConfig):
        def get(self, key, default=None):
            if key == "UNSUPPORTED_LANGUAGE_ACTION":
                return action
            return super().get(key, default)

    return _Cfg()


class TestInstalledInventoryAlignment:
    def test_argos_and_spacy_installed_lines_use_aligned_columns(
        self,
        monkeypatch,
    ):
        class _Lang:
            def __init__(self, name, code):
                self.name = name
                self.code = code

        class _CollectingPretty:
            def __init__(self):
                self.calls = []

            def write(self, *a, **kw):
                self.calls.append((a, kw))
                return None

        class _Cfg:
            def __init__(self):
                self.mapping = {
                    "DEBUG_LEVEL": "1000",
                    "_LEET_MAP": {},
                    "_CONFUSABLES": {},
                    "_SPACY_MODELS_BY_ACTIVE_LANGUAGE": {
                        "de": "de_core_news_sm",
                        "en": "en_core_web_sm",
                        "es": "es_core_news_sm",
                        "fr": "fr_core_news_sm",
                        "it": "it_core_news_sm",
                    },
                    "_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES": [
                        "en",
                        "de",
                        "es",
                        "fr",
                        "it",
                    ],
                    "_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME": {
                        "en": "english",
                        "de": "german",
                        "es": "spanish",
                        "fr": "french",
                        "it": "italian",
                    },
                }

            def get(self, key, default=None):
                return self.mapping.get(key, default)

            def get_int(self, key, default=0):
                return int(self.get(key, default))

            def get_str(self, key, default=""):
                return str(self.get(key, default))

            def get_bool(self, key, default=False):
                return bool(self.get(key, default))

            def get_float(self, key, default=0.0):
                return float(self.get(key, default))

            def get_list(self, key, default=None, silent=False):
                _ = silent
                value = self.get(key, default if default is not None else [])
                return value if isinstance(value, list) else []

            def get_dict(self, key, default=None, silent=False):
                _ = silent
                value = self.get(key, default if default is not None else {})
                return value if isinstance(value, dict) else {}

            indirect_list = get_list
            indirect_dict = get_dict

        monkeypatch.setattr(
            "Compliance.SharedHelpers.translate.get_installed_languages",
            lambda: [
                _Lang("Italian", "it"),
                _Lang("Spanish", "es"),
            ],
        )
        monkeypatch.setattr(
            SharedHelpers,
            "_is_spacy_package_installed",
            staticmethod(lambda _name: True),
        )

        pretty = _CollectingPretty()
        _ = SharedHelpers(cfg=_Cfg(), pretty=pretty)

        messages = [str(call[0][2]) for call in pretty.calls if len(call[0]) >= 3]
        argos_lines = [m for m in messages if m.startswith("Lang:")]
        spacy_lines = [m for m in messages if m.startswith("Pkg:")]

        assert argos_lines
        assert spacy_lines

        installed_positions = {m.index("Installed") for m in argos_lines + spacy_lines}
        code_open_positions = {m.index("(") for m in argos_lines + spacy_lines}
        code_close_positions = {m.index(")") for m in argos_lines + spacy_lines}

        assert len(installed_positions) == 1
        assert len(code_open_positions) == 1
        assert len(code_close_positions) == 1
