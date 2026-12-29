"""Global shared configuration defaults and hash-pinned settings."""

# pylint: disable=invalid-name

# -------------------------------------------------------------------------
# - Lookup order (highest priority first):
#     Config_<RAGChat.py|Config_RAGLoad.py|Config_DocClassify.py>,
#     Config_WebSearch.py, Config_Banned_Detection.py,
#     Config_Banned_Content.py, Config_Banned_Prompts.py,
#     Config_Load_Retrievers.py, Config_Load_Chunkers.py,
#     Config_Models.py,
#     Config_Languages.py, Config_Global.py
# - CLI overrides are allowed only for Config_Global and the active app config
# - CLI-overridable entries must not start with _ or $
# - Entries starting with $ are indirect lookups
# - Top-level settings must be uppercase
# -------------------------------------------------------------------------

import os

from Compliance.path_validation import validate_absolute_path

_VERSION = "v1.0/1780 2026-12-29"

# -----------------------------------------------------------------------------
# Adjust these hashes when you changed any of these files:
# Config_Models.py, Config_Banned_Detection.py,
# Config_Banned_Content.py, Config_Banned_Prompts.py,
# Config_Load_Retrievers.py, Config_Load_Chunkers.py,
# Config_WebSearch.py, or Config_Internet_Env.py.
# All keys below must be present.
# Run:  python src/Scripts/RecalcConfigHashes.py  to update automatically.
# -----------------------------------------------------------------------------
_CRITICAL_CONFIG_HASHES = {
    "Config_Models": "",
    "Config_Banned_Detection": "",
    "Config_Banned_Content": "",
    "Config_Banned_Prompts": "",
    "Config_Load_Retrievers": "",
    "Config_Load_Chunkers": "",
    "Config_WebSearch": "",
    "Config_Internet_Env": "",
}

# -----------------------------------------------------------------------------
# Force CPU or GPU usage. Set EMBEDDER_BITS to 32 if USE_CPU = True
# -----------------------------------------------------------------------------
USE_CPU = False
# !! set to 32 if USE_CPU = TRUE.
# If 16 bits are used on GPU, accelerate needs to be installed
EMBEDDER_BITS = 32  # 16, 32 !! set to 32 if USE_CPU = TRUE

# -----------------------------------------------------------------------------
# Base paths and modes
# -----------------------------------------------------------------------------

# Auto-detect and validate project root from this file's location
# (src/Configuration/).
_ABSOLUTE_PATH = validate_absolute_path(  # pyright: ignore[reportConstantRedefinition]
    os.path.normpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    ),
    "Config_Global._ABSOLUTE_PATH",
    "Config_Global",
)

# Shared project-local cache root for Argos/NLTK/spaCy script assets.
# Relative values are resolved against _ABSOLUTE_PATH by consumers.
_CACHE_PATH = ".caches"

# -----------------------------------------------------------------------------
# Paths for document loading and processing. Root folder for documents
# Change "Test" to point to your document dir
# -----------------------------------------------------------------------------
DOC_DIR = os.path.join(_ABSOLUTE_PATH, "TestDocs")

# -----------------------------------------------------------------------------
# Handle exclusions
# -----------------------------------------------------------------------------
# Exclusion CSV files and their staging temp file must pass the project-root path guard.
_EXCLUSIONS_DIR = os.path.join(_ABSOLUTE_PATH, r"Exclusions")
# Omit excluded files from processing
USE_EXCLUSIONS = False

# -----------------------------------------------------------------------------
# HF pathes
# -----------------------------------------------------------------------------
_HF_HOME = (
    os.path.join(
        os.path.expanduser("~"), ".cache"
    )  # Windows: C:\Users\<current-user>\.cache
    if os.name == "nt"
    else os.path.join("/home", "vscode", ".cache")  # Linux / macOS
)
_HF_HUB_CACHE = os.path.join(_HF_HOME, ".hf-cache")


# -----------------------------------------------------------------------------
# Unsupported-language handling
# -----------------------------------------------------------------------------
# What to do when a document's detected language is not installed in
# Argos Translate (i.e. banlists cannot be translated).
#   "NOT_OK"       – reject the document; write to NOT_OK CSV, skip processing
#   "FALLBACK_EN"  – process silently with English-fallback banlists (legacy default)
UNSUPPORTED_LANGUAGE_ACTION = "NOT_OK"

# -----------------------------------------------------------------------------
# Tesseract for text extraction
# -----------------------------------------------------------------------------
# Tesseract lookup is resolved in Helpers.configure_tesseract().

# -----------------------------------------------------------------------------
# Set to false if you don't have the MS Office component installed
# -----------------------------------------------------------------------------
_OFFICE_DOC_EXTRACTION = {
    "Word": True,
    "Power Point": True,
    "Excel": True,
}

# -----------------------------------------------------------------------------
# Suffixes that are considered as text files
# -----------------------------------------------------------------------------
_CONSIDER_AS_TEXT_FILE = ["txt", "md", "py", "c", "h", "cpp", "csv", "log"]
# -----------------------------------------------------------------------------
# Debug settings.
# Format: 3000 / le 3000 (<= 3000)  ge 3000 (>= 3000)  is 3000 (== 3000)  none / "" (no debug)
# Can also be set via --debug-level CLI arg or in-chat with: debug_level=ge 3000
# -----------------------------------------------------------------------------
_ALLOWED_DEBUG_LEVELS = {
    "None": 0,  # No debug output; the selected flow explanation remains visible
    "Basic": 1000,  # Pass/fail outcomes across all subsystems
    "Service": 2000,  # API request dump, service lifecycle
    "Retrieval Orchestration": 2800,  # Stage-by-stage retrieval orchestration flow
    "Query Rewrite": 2900,  # Rewrite decisions, topic detection, and spaCy query tags
    "Standard": 3000,  # Pipeline flow: session state, retrieval decisions
    "Chat History Metadata": 3010,  # Scoped history text, metadata and annotations
    # Text fed to banned-phrase filter chain + system-message hint.
    "Prompt Check Input": 3100,
    # Full retrieved chunk text + metadata (file, chunk_id, hash, scores).
    "Chunk Content": 3200,
    # Answer grounding: translated answer text (or no-translation-needed status),
    # per-chunk sentence matches, snippet counts, marker type.
    "Grounding": 3300,
    "Session": 3320,  # Selected session state at retrieval checkpoints
    "Summary Details": 3400,  # Intermediate batch and aggregation summaries
    "Algos": 4000,  # Scorer internals, masker, accumulator, keyword extraction
    "Components": 5500,  # Synonyms detail, argostranslate, transformers, URL logging
    "Chat Prompt": 6000,  # Full prompt text sent to LLM
    "Extracted Content": 7000,  # Raw document content from classification
    "LLM Response": 8000,  # Raw LLM request/response detail
    "TLS": 8100,  # Provider HTTPS verification and connection diagnostics
    "Streaming": 10000,  # Per-chunk raw streaming output
    "Markdown": 15000,  # markdown-it parser debug output
}

DEBUG_LEVEL = (
    3000  # Default: <=3000. Examples: none (silent)  ge 3000  is 3300 (Grounding only)
)

# Enable urllib (http requests) debugging
URL_DEBUG = False

# Enable HF Debug
HF_DEBUG = False

# -----------------------------------------------------------------------------
# Fix broken LLM JSON outputs
# Try to fix broken JSON outputs from LLMs by appending missing closing braces.
# This is a quick and dirty fix if models do not return "strict JSON"
# -----------------------------------------------------------------------------
TRY_FIX_JSON_LLM_REPLY = True

# Log File (Legal Compliance)
LOG_FILE = r"compliance.log"

# Performance event log — set False to suppress all perf_event output.
# When True, start/stop timestamps are written to logs/Performance/<AppName>_Performance_<timestamp>.log.
PERFORMANCE_LOGGING = True

_LOG_DIRECTORY = os.path.join(_ABSOLUTE_PATH, "logs")

CSV_DELIMITER = r";"

# Seconds to wait for Ollama/OpenAI responses
REQUEST_TIMEOUT = 600

# =============================================================================
# Language detection tuning (lingua-language-detector)
# Consumed exclusively by FileUtils._detect_lang_iso / _log_lang_detection.
# Independent of Argos Translate — kept separate to avoid confusion.
# =============================================================================
_LANGUAGE_DETECTION: dict[str, int | float] = {
    # -----------------------------------------------------------------
    # Minimum word count required to attempt language detection.
    # Texts with fewer words skip detection and fall back to 'en'.
    # 1–2-word inputs carry too little signal for reliable detection
    # even with full-accuracy lingua.
    # -----------------------------------------------------------------
    "MIN_WORDS": 3,
    # -----------------------------------------------------------------
    # Lingua confidence floor applied to long text
    # (>= CONF_FULL_WORDS words).  For shorter text the effective
    # threshold is scaled up linearly toward 0.90 — see
    # FileUtils._detect_lang_iso.  Calibrated for lingua's realistic
    # confidence values (unlike langdetect's inflated scores).
    # -----------------------------------------------------------------
    "MIN_CONFIDENCE": 0.60,
    # -----------------------------------------------------------------
    # Word count at which MIN_CONFIDENCE is applied without any upward
    # scaling.  Below this the threshold rises linearly.
    # -----------------------------------------------------------------
    "CONF_FULL_WORDS": 10,
}

# Language activation/mapping and Argos pair catalog moved to
# src/Configuration/Config_Languages.py.

# -----------------------------------------------------------------------------
# Terminal line size: characters per output line used for PrettyWriter word-wrap.
# RAGChat overrides this with a {"debug": …, "no_debug": …} dict (Config_RAGChat_Display.py)
# so the width switches automatically when debug_level is toggled in-session.
# -----------------------------------------------------------------------------
TERMINAL_LINE_SIZE = 160

# -----------------------------------------------------------------------------
# LLM answer display
#   bg: name of a Colors.py constant for the background, or None to disable
#   fg: name of a Colors.py constant for the foreground, or None for default
# Adjust the 256-color values in Colors.py (ANSWER_BG / ANSWER_FG) to your taste.
# -----------------------------------------------------------------------------
ANSWER_DISPLAY = {
    "bg": "ANSWER_BG",
    "fg": "ANSWER_FG",
}


# -----------------------------------------------------------------------------
# DO NOT EDIT: Shared absolute-path guard wrappers used by other config modules.
# Keep these wrappers stable to preserve import/call contracts.
# -----------------------------------------------------------------------------
def require_absolute_path(caller_name: str) -> str:
    """Return validated `_ABSOLUTE_PATH` for dependent config modules."""
    return validate_absolute_path(
        _ABSOLUTE_PATH,
        "Config_Global._ABSOLUTE_PATH",
        caller_name,
    )
