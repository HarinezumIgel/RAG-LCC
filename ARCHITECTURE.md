# Architecture Overview

> **Lab / Research Use Only.** See [Lab Disclaimer](#-lab-disclaimer) below and [LEGAL.md](LEGAL.md) for governance guidance.

## 🔬 Lab Disclaimer

This software is a **research and experimental laboratory tool**. It is not a certified compliance product, a legal instrument, or a substitute for qualified legal, security, or regulatory advice.

- Detection algorithms, thresholds, and consensus rules are configurable and must be tuned by the operator for their specific context. Default values are illustrative starting points only.
- No automated system can guarantee detection of all policy violations, data leaks, or compliance issues. False negatives (missed violations) and false positives (incorrect flags) will occur.
- The "[compliance](#-definition-compliance-rag-lcc)" terminology used throughout this codebase refers to a configurable keyword/phrase detection pipeline, not to any legal standard or certification.
- The operator is solely responsible for validating that the tool behaves correctly for their use case, for reviewing all outputs, and for any decisions made based on those outputs.
- This tool does not provide legal advice, does not constitute a Data Protection Impact Assessment (DPIA), and does not satisfy any regulatory obligation on its own.
- **This tool is not intended for production use.** It is a lab and research environment only. There is no hardening, no security audit, no SLA, and no support commitment.
- Use is entirely at the operator's own risk.

## 📖 Definition: Compliance (RAG-LCC)

Compliance in the context of RAG‑LCC means the configurable, algorithmic process used to detect, flag, and optionally block or redact content according to operator‑supplied keyword lists, thresholds, and consensus rules. Compliance checks are a technical detection pipeline only and do not by themselves establish legal, regulatory, or contractual compliance. Final decisions about enforcement, disclosure, or remediation must be made by a qualified human operator.

Key points

Detection only: RAG‑LCC performs automated detection and scoring; it does not make legal determinations.

Operator control: Keyword lists, thresholds, and consensus rules are supplied and tunable by the operator.

Human responsibility: Configured rules can automatically mask or block content. Operators should review results and establish appropriate approval and disclosure procedures.

Scope: Applies to document ingestion, prompt validation, and LLM output validation as configured in Configuration/Config_*.py.

Limitations: Detection is probabilistic; false positives and false negatives will occur.

## 🏗️ System Design

RAG-LCC follows a modular, configuration-driven architecture intended for laboratory and research use. The system provides a tunable pipeline for experimenting with LLM parameters, detection algorithm combinations, and keyword-based filter chains.

Four applications share the same core infrastructure:

- **RAGLoad** — ingests documents, applies text masking and optional compliance checks, and builds four synchronized local retrieval stores (ChromaDB vector, BM25, graph, regex).
- **RAGChat** — retrieves relevant chunks from the store and answers queries via an LLM; applies compliance checks to both the prompt and the LLM response. With `SERVE_RAGCHAT_GROUNDED_DOCS="1"`, it also binds a loopback-only HTTP listener and accepts HTML document/answer requests (default port `11436`).
- **RAGChatService** — exposes the same RAG pipeline as RAGChat over an OpenAI-compatible REST API; entry point is a network listener instead of the terminal GUI.
- **DocClassify** — classifies documents in a directory using keyword extraction, stemming, and optional LLM-assisted label generation; writes results to CSV.

RAGChatService starts its API listener when `SERVE_OPENWEBUI_CHAT="1"` (default
port `11435`); `SERVE_RAGCHATSERVICE_GROUNDED_DOCS="1"` additionally enables
document requests on that same listener. Both applications can therefore bind
and accept requests even with local models and outbound network access disabled.
The development configuration currently enables all three switches. See
[document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

## 🖼️ Overview Diagram

![RAG-LCC Overview Diagram](Documentation/Pics/RAG-LCC-Overview.png)

## 🎯 Core Design Principles

1. **Configuration-Driven**: All behavior parameterized via Python config files (`Config_*.py`) with CLI override support
2. **Offline-First**: Designed to operate locally; actual behavior depends on configuration and third‑party components
3. **User Responsibility**: Framework enables; users verify compliance and appropriateness
4. **Explicit Over Hidden**: No automatic assumptions about behavior
5. **Singleton Patterns**: Stateful components use singletons to maintain consistency
6. **Modular Detection**: Multiple algorithms with consensus scoring for compliance checks

## 🧩 Component Hierarchy

```text
src/
│
├── Apps/                          Entry points
│   ├── RAGLoad.py                 Document ingestion pipeline
│   ├── RAGChat.py                 Interactive retrieval + multi-turn chat (CLI)
│   ├── RAGChatService.py          OpenAI-compatible REST API wrapper for RAGChat
│   ├── DocClassify.py             Batch document classification
│   └── resources/                 Static assets (favicon, etc.)
│
├── Configuration/                 Config files read at startup
│   ├── Config_Global.py           Shared defaults (paths, hardware, debug)
│   ├── Config_Confidence.py       Confidence logging, quality evaluation, judge prompt
│   ├── Config_ConfidenceEvaluator.py  C_heuristic weights, fallback penalty, band thresholds
│   ├── Config_ContextSummarizer.py    Document-summary length, prompts, temperature
│   ├── Config_Grounder.py         Grounding sensitivity, source marking, summary word limits
│   ├── Config_Load_Retrievers.py  Collection/store lifecycle and HNSW retrieval params
│   ├── Config_Load_Chunkers.py    Chunker routing, chunker params, metadata extraction
│   ├── Config_Languages.py        Re-exports the three Config_Languages_* modules below
│   ├── Config_Languages_Catalog.py        Language catalog, active languages, Argos pairs
│   ├── Config_Languages_Normalization.py  WordNet, leet-speak and confusable maps
│   ├── Config_Languages_Retrievers.py     spaCy model maps, BM25/Graph/Regex index settings
│   ├── Config_Models.py           Model definitions, _ACTIVE_* selectors, endpoint metadata
│   ├── Config_Banned_Detection.py Detection pipelines, thresholds, and per-app checks
│   ├── Config_Banned_HumanReview_CSV.py  HUMAN_REVIEW CSV presentation settings
│   ├── Config_Banned_Content.py   Banned-word lists and masking regex configuration
│   ├── Config_Banned_Prompts.py   Prompt-check templates for compliance LLMs
│   ├── Config_WebSearch.py        Web search backend and intent-filter settings
│   ├── Config_Internet_Env.py     Internet access and network-tracing env vars
│   ├── Config_Orchestrator.py     Orchestration flow catalog, default flow, aliases, _INDEXED_QUERY
│   ├── Config_RAGChat.py          RAGChat core defaults (log/history paths, KeyBERT, default chat)
│   ├── Config_RAGChat_Strategies.py  Chunk-selection strategies and allowed retrieve modes
│   ├── Config_RAGChat_Prompts.py  Chat and topic-detection prompt templates
│   ├── Config_RAGChat_Rewrite.py  Query rewrite/expansion, multi-query, dedup, low-score fallback
│   ├── Config_KeywordActionSplitter.py  Split-query defaults, limits, sampling, and JSON prompt
│   ├── Config_RAGChat_Display.py  Terminal width, single-chunk score boost, highlight colours
│   ├── Config_RAGChatService.py   Service-specific overrides for REST/OpenWebUI mode
│   ├── Config_RAGLoad.py          Ingestion-specific settings
│   └── Config_DocClassify.py      Classification model params and extraction keys
│
├── Config/                        Config loader
│   ├── Config.py                  Hierarchical config resolver (lookup-order chain)
│   ├── CliOverridePolicy.py       Which constants may be overridden from the CLI
│   └── AddConstantsFromConfigFile.py  Injects config module attributes into a Config instance
│
├── Pipeline/                      Pipeline orchestration
│   └── LoadAndClassifyProcessor.py  Drives the load + classify pipeline (RAGLoad / DocClassify)
│
├── Strategies/                    Processing strategies and chunkers
│   ├── DocumentIngestionStrategy.py  Chunk, embed, and store documents
│   ├── ClassifyStrategy.py        LLM-based document classification
│   ├── ClassifyHelper.py          Classification workflow helpers
│   ├── ProcessingStrategy.py      Base / abstract strategy contract
│   ├── HomeBrewChunkSelector.py   Custom chunk selection logic (NARROW / WIDE / etc.)
│   ├── StrategyType.py            Strategy enum and type constants
│   └── Chunkers/                  Chunker implementations
│       ├── ChunkerStrategy.py     Base class / ABC for all chunkers
│       ├── RecursiveChunker.py    Fixed-size word chunks with overlap
│       ├── SemanticChunker.py     Embedding-based semantic boundary detection
│       ├── SentenceWindowChunker.py  Sentence-packed chunks up to MAX_CHUNK_SIZE
│       ├── SlidingWindowChunker.py   Overlapping sentence windows
│       ├── HeadingChunker.py      Heading-aware structural chunking (breadcrumb mode)
│       ├── PageBasedChunker.py    ABC for page-oriented chunkers
│       ├── SlideChunker.py        Per-slide chunking (PPTX / PPT)
│       ├── PdfPageChunker.py      Per-page chunking (PDF)
│       ├── TableChunker.py        Ordered Word/PDF extraction with table-aware chunks
│       ├── DocumentMetadataExtractor.py  Document-level metadata (author, title, dates) for PDF/Office
│       └── SentenceSplitter.py    Sentence boundary utility used by multiple chunkers
│
├── Retrievers/                    Retrieval engines and web-leg filters
│   ├── BM25Retriever.py           Okapi BM25 keyword retrieval
│   ├── HyDE.py                    Optional hypothetical-passage vector retrieval
│   ├── GraphRetriever.py          Entity co-occurrence graph retrieval (spaCy NER + BFS)
│   ├── RegexRetriever.py          Verb/noun lemma retrieval with strict + fallback gates
│   ├── RetrieverProtocol.py       Structural protocol for persistent local retrievers
│   ├── RetrieverBase.py           Shared PerfLogger helpers for retrievers
│   ├── WebRetriever.py            DuckDuckGo web search retrieval leg
│   ├── WebPreFilter.py            Query sanitisation and injection-detection before web calls
│   └── WebSearchFilter.py         Intent-classifier gate on web queries
│
├── Chat/                          RAGChat conversation layer
│   ├── RAGChatImpl.py             Retrieval facade, store lifecycle, and summary access
│   ├── Query/                     Query normalization, rewriting, splitting, and settings metadata
│   │   ├── ChatHistoryMetadata.py Versioned per-turn annotations for reference resolution
│   │   ├── QueryNormalizer.py     Query language detection, translation, and rewrite orchestration
│   │   ├── QueryRewriteMode.py    Shared rewrite-mode definitions and resolution
│   │   ├── QueryValidation.py     Final-query compliance and retrieval eligibility checks
│   │   ├── QueryExpansion.py      Alternate retrieval query generation
│   │   ├── ReferentResolver.py    Deterministic reference candidates, scoring, and trace
│   │   ├── ReferentResolutionFlow.py Scoped history, guarded fallback, and resolution diagnostics
│   │   ├── PromptRewrite.py       Query rewriting / coreference resolution (LLM-based)
│   │   ├── RewritePrompt.py       Rewrite prompt construction and reference validation
│   │   ├── QueryCommandMetadata.py Command definitions, aliases, and grouped display metadata
│   │   ├── PendingClarification.py Pending reference choices and response matching
│   │   ├── KeywordActionSplitter.py Validated local needs, keywords, and answer/operation tasks
│   │   └── SubjectQuery.py        Subject and reference analysis
│   ├── LocalRetrieverExecutor.py  Vector and indexed retrieval dispatch and guardrails
│   ├── RetrievalReranker.py       Ordinary and split-query scoring and language selection
│   ├── RetrievalContextBuilder.py  Candidate merging, chunk selection, and context assembly
│   ├── DocumentMarkingService.py  Highlighted local source generation
│   ├── RagRetrievalContext.py     Typed shared-state contract for retrieval responsibilities
│   ├── Chatter.py                 Session shell and turn management
│   ├── CommandProcessor.py        Settings commands and question prompt
│   ├── ChatContext.py             Multi-turn context storage and pruning
│   ├── QueryParts.py              CLI command coordinator and concrete settings picker
│   ├── QuerySettingsPresenter.py  Settings help and current-value presentation
│   ├── SessionSettingsApplier.py  Session changes, flow defaults, and context-window warnings
│   ├── RetrievalGate.py           Blocks under-specified queries; returns ❔ clarification
│   ├── ConfidenceEvaluator.py     Retrieval heuristic (C_heuristic, HIGH/MEDIUM/LOW band)
│   ├── ContextSummarizer.py       Context-budgeted map/reduce document summarization
│   └── MarkedDocsViewer.py        CLI picker for highlighted source documents
│
├── Orchestrator/                  Retrieval pipeline control
│   ├── Orchestrator.py            Stage sequencing, gates, retrieval, and context assembly
│   ├── IndexedRetrievalPlanner.py  Shared BM25/Graph/Regex language and query planner
│   ├── IndexedRetrievalExecutor.py  Composed indexed-stage coordinator with per-orchestrator state
│   ├── IndexedStageDispatcher.py  Per-group indexed dispatch and result fusion
│   ├── OriginalQueryLegHelper.py    Original-language result merging and diagnostics
│   ├── LocalRetrievalPipeline.py  Composed local stage pipeline and split-query legs
│   ├── FlowConfig.py              Flow names, aliases, default flow, and startup validation
│   ├── OrchestratorHelper.py      Candidate identity, native-leg merging, and variant ranking
│   ├── OrchestratorMessages.py    Traces, confidence events, notices, and buffered reports
│   ├── OrchestratorOverrides.py   Flow profiles and session/CLI override precedence
│   └── OrchestratorTypes.py       Shared pipeline data records
│
├── Api/                           RAGChatService REST layer
│   ├── ChatCompletionHandler.py   OpenAI /v1/chat/completions request handler
│   ├── ChatRequestSessionMapper.py  Request overrides and request-scoped session mapping
│   ├── ChatResponseStreamer.py    SSE generation and transferred-lock release
│   ├── OpenWebUIHousekeeping.py   Recognition of synthetic OpenWebUI requests
│   ├── MarkedDocsService.py       HTTP server for /marked/<token> highlighted-doc links
│   └── MarkedDocsStore.py         In-memory TTL cache for highlighted document bytes
│
├── Algos/                         Detection and scoring algorithms
│   ├── BM25Scorer.py              Okapi BM25 probabilistic phrase scoring
│   ├── JaccardScorer.py           Character n-gram Jaccard similarity
│   ├── RegexScorer.py             Regex + Levenshtein fuzzy matching
│   ├── LevenshteinScorer.py       Edit-distance scoring
│   ├── KeyBertScorer.py           KeyBERT semantic keyword detection
│   ├── CosineScorer.py            Embedding cosine similarity (disabled by default)
│   ├── Masker.py                  Regex-based span redaction (PII, credentials, etc.)
│   ├── ReverseStemmer.py          Stem → best-matching original-word lookup
│   ├── Synonyms.py                WordNet synonym expansion for banned-word lists
│   ├── UnicodeNormalizer.py       Leet-speak decoding and Unicode confusable normalisation
│   └── ComplianceAlgoResult.py    Result container shared across all scorers
│
├── Compliance/                    Compliance pipeline execution
│   ├── Compliance.py              Orchestrates per-app detection pipelines
│   ├── BannedPhraseCollector.py   Loads, translates, and expands banned-phrase lists
│   ├── SharedHelpers.py           Shared detection utilities (consensus rules, CSV output)
│   ├── Exclusions.py              Exclusion-list management (previously-flagged files)
│   ├── ArgosDownloader.py         Argos Translate package download and consent workflow
│   ├── ArgosSpacySentencizerPatch.py  Offline blingfire sentence splitting for Argos SPACY mode
│   ├── SpacyDownloader.py         spaCy model license consent and installer
│   ├── path_validation.py         Validation of configured path values (drive-root guard)
│   └── HFDownloader.py            HuggingFace model download, cache scan, and consent
│
├── AI/                            Model loading and inference
│   ├── AIHelpers.py               Embedder and cross-encoder loading (singleton wrappers)
│   ├── VllmClients.py             Remote embedding / reranking clients for vLLM servers
│   ├── LLMCaller.py               LLM call dispatcher (Ollama / vLLM)
│   ├── LLMBackendAdapter.py       Protocol adapter (Ollama ↔ vLLM REST differences)
│   ├── ModelOutputAdapter.py      Normalises raw LLM output to a common response shape
│   ├── ModelsCache.py             In-process model instance registry
│   ├── TensorHelpers.py           GPU / CPU tensor utilities
│   └── TokenBudget.py             Per-model context-window budget allocation
│
├── Helpers/                       General-purpose utilities
│   ├── Helpers.py                 Startup helpers (Tesseract, NLTK, spaCy init)
│   ├── FileUtils.py               Document extraction (PDF, images, Office, text)
│   ├── FilterConditions.py        Metadata filter conditions for numbers, dates and text
│   ├── ChromaDBHelper.py          ChromaDB collection interface (HNSW, BM25, graph, regex)
│   ├── Accumulator.py             Score aggregation across detection algorithms
│   ├── DebugHelper.py             DEBUG_LEVEL evaluation (`on`, `only`, `active`, `parse`, `check`)
│   ├── CSVWriter.py               Compliance and classification CSV output
│   ├── ClassifyCSVReader.py       Reads DocClassify CSV for classify-then-load filtering
│   ├── ValidExtensions.py         Supported file-type registry and routing
│   ├── ModelSelection.py          Resolves _ACTIVE_* selectors to _MODELS entries (runtime + compliance)
│   ├── LanguageConfig.py          Active-language configuration and Argos pair filtering
│   ├── ConfidenceLogger.py        Per-turn confidence events and flat CONFIDENCE_FLAT CSV export
│   ├── QualityDimensionEvaluator.py  Retrieval diagnostics and answer-text LLM review
│   ├── SensitiveData.py           Masks credentials/tokens in terminal, log, and request output
│   ├── OfficeDocConverter.py      MS Office → text via COM automation (pywin32)
│   ├── PerfLogger.py              Performance event logging (start/stop timestamps)
│   ├── PipelineSettingsSummarizer.py  Human-readable pipeline-state summary for the startup banner
│   └── SourcePathLinkifier.py     Converts file paths to OSC-8 terminal hyperlinks
│
├── OCR/                            Shared Tesseract wrapper and format-specific picture OCR extractors
│   ├── OCR.py                     Shared Tesseract OCR wrapper
│   ├── PictureOCRExtractor.py     Abstract picture-evidence extractor and result type
│   ├── PdfPictureOCRExtractor.py  OCR text and bounds for embedded PDF pictures
│   └── MarkdownPictureOCRExtractor.py  OCR local images referenced by Markdown
│
├── Globals/                       Shared runtime state
│   ├── Globals.py                 Global singletons (compliance log, perf log handles)
│   ├── Session.py                 Per-session state (strategy, debug level, chat context)
│   └── CounterInstance.py         Thread-safe event counters
│
├── Gui/                           Terminal UI components
│   ├── PrettyWriter.py            Word-wrapped, coloured terminal output
│   ├── ScoreDigest.py             Confidence summary and notice presentation
│   ├── Informer.py                System-status reporter (startup banner, index stats)
│   ├── Banner.py                  Application header / logo display
│   ├── Colors.py                  ANSI colour constants (truecolor + 256-color fallback)
│   ├── CollectionPicker.py        Interactive ChromaDB collection selector
│   ├── MetadataPicker.py          Interactive metadata-filter picker (ChromaDB where condition)
│   ├── FileList.py                Interactive file-picker for marked documents
│   ├── HistoryManager.py          Chat history persistence (load / save)
│   ├── LicensePager.py            License text pager for model consent workflow
│   └── Symbols.py                 Unicode symbol constants used across the GUI
│
├── Commons/                       Cross-cutting infrastructure
│   ├── Exceptions.py              Custom exception hierarchy
│   ├── SingletonMixin.py          Thread-safe singleton base class
│   ├── StartupCommons.py          Shared startup sequence (env vars, config hash checks)
│   ├── DriveRootGuard.py          Early stdlib-only refusal to run from a drive root
│   └── NetworkTracer.py           Optional socket-level network activity tracer
│
├── Grounding/                     Answer grounding and evidence validation
│   ├── Grounder.py                Sentence-level overlap detection and translated evidence checks
│   └── SourceReferences.py        Structured summary statements and their context chunk IDs
│
├── VisualMarkers/                 Source-document highlighting
│   ├── MarkWorker.py              Lightweight document-marking subprocess (parallel PDF marking)
│   ├── VisualMarker.py            Abstract base for per-format highlight injectors
│   ├── VisualMarkerFactory.py     Selects the right marker implementation by file type
│   ├── PdfVisualMarker.py         /Highlight annotations via pdfplumber + pypdf
│   ├── DocxVisualMarker.py        <w:highlight> XML injection via python-docx
│   ├── PptxVisualMarker.py        <a:highlight> XML injection via python-pptx + lxml
│   └── PlainTextVisualMarker.py   <mark>…</mark> wrapping for .md and .txt files
│
└── Scripts/                       Operator utilities (run directly, not imported)
    ├── Setup.py                   Interactive first-run setup wizard
    ├── CopyExampleConfigs.py      Copies example Config_*.py files into place
    ├── RecalcConfigHashes.py      Recomputes and updates _CRITICAL_CONFIG_HASHES[...] values
    ├── ArgosTranslatePackages.py  Install / remove Argos Translate language packages
    ├── ArgosTranslatePackagesImpl.py  Shared Argos package operations (CLI + compliance)
    ├── SpacyLanguageModels.py     Install / remove spaCy model packages
    ├── SpacyLanguageModelsImpl.py Shared spaCy package operations (CLI + compliance)
    ├── BM25IndexInspector.py      Inspect persisted BM25 index contents
    ├── GraphIndexInspector.py     Inspect persisted entity-graph index contents
    ├── DiagnoseChunks.py          Search / inspect chunks in a ChromaDB collection
    ├── check_path_guard.py        Exercise the drive-/project-root guards
    ├── check_path_guard_driveroot.py  Drive-root variant of check_path_guard.py
    ├── NLTK_Stopwords_WordNet.py  Download NLTK stopwords and WordNet corpora
    ├── PipInstall.py              Offline pip install helper
    ├── UpdateConfigValues.py      Batch-update config values from the CLI
    └── VerifySignatures.py        Verify file integrity / signatures
```

### Runtime responsibility boundaries

`QueryParts`, `RAGChatImpl`, and `Orchestrator` retain their existing public
entrypoints and shared state. Their typed responsibility base classes separate
presentation, normalization, retrieval, scoring, and stage execution without
copying mutable session/store state, adding singleton instances, or injecting
callbacks. The concrete CLI picker remains in `QueryParts.py` so its existing
`inquirer` and `pick_value` integration points remain unchanged.

`IndexedRetrievalPlanner.indexed_stage_iterations` builds one shared
language/query plan for BM25, Graph, and Regex. Each `IndexedStageIteration`
contains the language, file filter, primary query, guardrail query, and alternate
flag. `IndexedRetrievalExecutor` passes the same iterations to both dispatch
groups; BM25 no longer copies them into a separate invocation record.
Translation, synonym expansion, and translation-failure policy are resolved
before dispatch, while retriever-specific execution and result merging remain
separate.

`LocalRetrievalPipeline` calls public `LocalRetrieverExecutor` operations for
mode/filter resolution, vector retrieval, indexed retriever specifications, and
guardrail statistics. Underscore-prefixed executor helpers remain internal.

`ChatCompletionHandler.handleRequest` coordinates HTTP handling and
request-scoped state. `RequestSessionMapper` applies request overrides,
`OpenWebUIHousekeeping` recognizes synthetic prompts, and
`ChatResponseStreamer` owns SSE generation and transferred-lock release.
Request defaults, response formats, retrieval order, and cancellation ownership
are unchanged.

## 🔀 Data Flow

The following diagrams illustrate the intended data flow for experimentation; actual execution paths may vary depending on configuration, runtime conditions, and errors.

### 📥 RAGLoad Pipeline

![RAGLoad Pipeline](Documentation/FlowCharts/RAGLoad.png)

[Mermaid source](Documentation/FlowCharts/RAGLoad.md)

### 💬 RAGChat / RAGChatService Pipeline

`RAGChatService` follows the same pipeline as `RAGChat`. The difference is the entry point: `RAGChat` uses an interactive terminal GUI, while `RAGChatService` accepts requests through an OpenAI-compatible HTTP listener and dispatches them to worker threads.

After query rewrite, a **RetrievalGate** step checks whether the rewritten query is specific enough to retrieve meaningfully. If not (e.g. *"what are the specifications?"* or *"does it have spines?"* with no prior entity anchor), the gate short-circuits retrieval, logs the reason in the CLI, and returns a `❔` clarification message with the reason and a `new:` topic-reset hint to the user instead of calling the LLM. Detection uses spaCy `Person=3` morphology — no hand-maintained word lists.

Rewrite failures distinguish missing referents, ambiguous alternatives, model
failures, and ungrounded rewrites. When ambiguity is reported, the clarification
names the reference and candidate names verified against the supplied context.
A singular reference reported as resolved to multiple candidates is blocked;
an explicit plural group may resolve to several members. Detection remains
model-dependent, not a guarantee. A language retry must not override an identified
missing or ambiguous reference.

Conversation history stores the assistant's answer without its Markdown
`Sources` section; citations remain in the answer shown to the user. Reads of
previously stored turns also omit that section before passing history to
rewriting or answer generation. The original user text and resolved-subject
metadata are preserved; source filenames must not become group referents.

#### Query rewrite, split, and subject-resolution path

The examples below follow this illustrative conversation:

> **User:** Tell me about hedgehogs  
> **Assistant:** Provides information about hedgehogs.  
> **User:** What do *they* eat?  
> **Assistant:** Earthworms, beetles, slugs, caterpillars, millipedes,
> earwigs, and spiders. Snails if nothing else is available.

The diet answer illustrates the final response, not the history available
when resolving *they*. Actual resolution and answers depend on eligible
history, validation, and retrieved evidence.

| Stage | What happens | Fallback / consequence | Hedgehog example |
| --- | --- | --- | --- |
| Select rewrite mode | The orchestrator selects `salient`, `salient_fallback`, `last_answer`, or `off`. `salient` modes inspect the original-language query and compatible conversation history before splitting or translation. | `off` disables resolution and rewriting. History, `new:`, and pronoun-substitution controls gate context use in every mode. | “What do they eat?” enters salient resolution first in the default `salient_fallback` mode. |
| Limit the history window | `max_history_turns` limits the history inspected by salient resolution (and by the rolling-history rewrite path, which orchestrated turns do not reach); `1` means the newest turn, while `0` adds no rewrite-specific limit (the chat-context retention limit still applies). | `last_answer` and `salient_fallback` fetch the newest compatible answer directly, regardless of this window. In `salient_fallback`, extra history annotations remain window-limited. | With `max_history_turns=1`, the window contains “Tell me about hedgehogs” and the assistant's information about hedgehogs. |
| Resolve salient referents | In `salient` modes, the deterministic resolver extracts references and noun-phrase candidates from eligible user/assistant history, scores candidates, and expands the query only when the confidence threshold and ambiguity margin are met. Multiple references are replaced together or not at all. | Missing or ambiguous candidates leave the query unexpanded and mark it underspecified; the ordinary retrieval gates still apply. | “What do they eat?” becomes “What do hedgehogs eat?” if *they* resolves confidently to hedgehogs. |
| Try the salient fallback | Only `salient_fallback` may ask the rewrite LLM to resolve an underspecified query, using the newest compatible answer. The candidate must remove unresolved references and preserve selected referents and original query content. | No eligible answer or a failed validation rejects the candidate and leads to clarification. `salient` does not call this fallback. `last_answer` uses the one-turn LLM route instead of deterministic resolution. | If salient resolution abstains, the LLM uses the preceding information about hedgehogs to propose “What do hedgehogs eat?”; the proposal must pass validation. |
| Split the request | When keyword/action splitting is enabled, the splitter separates local evidence-retrieval questions from the answer operation. It receives the expanded query when salient resolution ran, otherwise the original query. The answer instruction remains a context-only instruction. | A decomposition that invents entities or drops unresolved references is retried once. Only after a second such failure may a narrow, explicit standalone question be retained, and only when it has no action or history dependency; other failures are clarified rather than guessed. | The resolved question produces one retrieval need: “What do hedgehogs eat?” There is no additional formatting operation; the answer instruction asks for a context-only answer. |
| Resolve each split subject | Self-contained retrieval questions skip history-dependent rewriting. A question that needs a prior referent is rewritten against the previous answer; subjectless or modifier-only fragments can reuse the previous subject. A standalone action-only request may also inherit the previous subject when the history and rewrite controls allow it. | If the needed subject/answer is unavailable, the rewrite remains unresolved, or a split would lose a selected referent, retrieval is blocked and the user is asked to clarify or name the subject. | “What do hedgehogs eat?” already names its subject, so it needs no further history-dependent rewrite. |
| Normalize and retrieve | Accepted queries are translated as required by the retrieval-language mode. Split retrieval questions are normalized independently; they do not get generated alternate queries. | A retry to correct the rewrite's output language is skipped if the reference is already marked missing or ambiguous. Retrieval is blocked while the query remains marked underspecified, even if translation changes its wording. | Retrieve diet evidence for “What do hedgehogs eat?” and generate the illustrative earthworms-to-snails answer above from supported context. |

#### Optional deterministic referent resolution

In `salient` and `salient_fallback` modes, the orchestrator analyzes the
original-language user query and scoped conversation history before splitting
and translation. Each resolver instance reads and validates its settings from
the shared `Config` loader. The resolver extracts spaCy noun-phrase candidates from user
and assistant messages and, when compatible, the validated subject stored for
an earlier action turn. Stored subjects use the English fallback and are only
included with compatible web/page-fetch settings. For non-English queries, each
noun token in the stored retrieval subject must also appear verbatim, ignoring
case, in compatible user or assistant history within the active history window.
This conservative check avoids blindly parsing translated subjects as the user's
language, but may omit valid subjects with different inflections or translations.
These additional sources are labeled `user_subject` in
the trace. The resolver scores candidates and substitutes a reference only when
its score exceeds the threshold and its lead meets the ambiguity margin.
Otherwise it leaves the query unchanged. Multiple
references are applied together or not at all. The original and expanded
queries and the complete decision are kept in turn state. Ordinary compliance
and retrieval gates still run on the resulting query.

The component also accepts caller-supplied retrieved chunks, but the chat
pipeline does not perform an extra retrieval or reuse previous chunks. History
obeys the existing conversation, file and language filters and respects
`new:`, disabled history, and rewrite/pronoun controls. Entries without
separately identifiable user and assistant text, including aggregated history,
are skipped and listed in the trace. API-supplied earlier messages are not a
replacement for RAG-LCC's own conversation history.

In the default `salient_fallback` mode, an unresolved decision can be sent to
the rewrite LLM with the newest compatible answer and validated history
annotations when available. No compatible answer,
a failed or ungrounded rewrite, a remaining reference, loss of a selected
referent or original query content, or multiple unresolved references leads
to clarification. `salient` never calls the fallback. `last_answer` uses the
one-turn LLM rewrite instead of the deterministic resolver; `off` disables
both. History, `new:`, and pronoun controls apply to all modes. Grounding is
not a guarantee that an LLM chose the semantically correct referent.
A resolved query is passed to the existing
splitter when enabled, and a decomposition that loses a selected referent is
rejected. LLM-generated alternate queries are suppressed for turns with
detected references. Existing indexed shaping and translation may still
produce query variants; `retrieval_queries_used` retains completed local
dispatches, not proposed forms. The rest of the pipeline, including splitting,
translation, retrieval and answer generation, is not guaranteed deterministic.
The existing retrieval gates still apply in all modes.

#### Conversation metadata

Completed turns store a versioned JSON annotation alongside the unchanged
history text. It contains user and assistant noun-phrase mentions, a subject
query and its candidate mentions, reference spans and decisions, recognized
selection/fragment/inherited-subject ellipses, an action when available, and
previous resolution records. Candidate mentions are grammatical heuristics,
not an exhaustive semantic entity list. Selected referents are preserved
separately even when parsing the rewritten question groups them incorrectly.
An accepted fallback without a specific mapped referent is marked as such;
it does not invent a reference-to-entity mapping. Compatible candidates that
the accepted rewrite actually introduces are retained as subject candidates.
The annotation also retains the resumed question and explicit choice for
clarification replies. Version-1
and version-2 annotations remain readable. The current action is recorded only
after the request has been split; resolution never depends on a split that has
not happened yet.

The salient resolver reuses annotations only when their source digest, parser
identity, turn, source query and mention offsets match the stored text. Missing
annotations on compatible legacy turns are re-extracted; invalid, stale or oversized
annotations are reported and the raw turn remains available. Turns with missing
or incompatible web/page-fetch flags are excluded from resolution.
Aggregated turns are skipped and appear in `skipped_history_turns`; the
annotations do not resurrect entities from pruned turns. The fallback can use
the newest compatible answer plus the latest available annotation, including
the prior user query and action as context, not as instructions to carry over.
It also receives a bounded list of compatible resolver candidates with their
source roles and heuristic scores. A fallback that introduces verbs from the
previous action without an explicit request for them is rejected; this is a
conservative linguistic check, not a guarantee of preserved intent. Its
candidate and validation status remain visible in the structured trace. Each
decision also records its close compatible candidates as
`ambiguity_candidates`. A validated inherited subject carries its previously
stored candidate mentions forward rather than reparsing them as a new subject.
At Query Rewrite debug level 2900, brown diagnostics summarize resolution
decisions, history controls, fallback results, action-only subject inheritance,
annotation reuse, and pending-clarification outcomes.
Standard level 3000 shows pending clarification data when saved or loaded;
Chat History Metadata level 3010 shows each scoped history turn's text and
metadata as JSON before resolver-specific filtering, plus full annotations
when stored or reused. It also reports an empty or disabled history. These
diagnostics can contain conversation content.

When multiple compatible candidates have scores within the ambiguity margin,
an LLM proposal is recorded but not accepted, even when the top score is
below the selection threshold. If exactly one reference is ambiguous and a
compatible previous turn exists, the clarification lists the candidates and
stores the pending question on that turn. A next-turn reply matching exactly
one choice (optionally prefixed with “the”) resumes the original question.
Other replies consume the pending choice and are treated as new requests.
Topic resets, disabled history/rewrite, changed scope and expired history do
not reuse a pending question. The pending record is not a synthetic history
turn and is subject to the existing conversation lifetime and retention rules.
The metadata, pending question and diagnostics may contain
conversation text; apply the same privacy controls as for chat history.

The scores are heuristics, **not calibrated probabilities**. Topic continuity
uses the latest user's or validated subject's candidate mentions and content-word overlap; recency is
relative to the retrieved history window; grammar uses dependency prominence;
compatibility checks noun number and matching heads for definite descriptions;
frequency counts mentions. This is not a general semantic ontology: unknown
number, singular *they*, implicit fragments, model errors, and references that
require world knowledge can result in clarification or an incorrect selection.
English definite descriptions beginning with `the` are treated as standalone
topics if no compatible earlier description preserves their content-word and numeric
modifiers. Demonstratives remain context-dependent. English definite
descriptions and former/latter use conservative rules; the
latter require an identifiable two-item ordered sentence. Other languages
depend on the installed spaCy model and do not have equivalent
description/ordinal rules. The confidence threshold and weights need
evaluation on representative conversations before operational use.

At Query Rewrite debug level 2900, a compact summary shows the decisions, the
top three compatible candidate scores, and candidate counts. The rewrite flow
shows the seed, rewritten and final query, or the original query and reason when
normalization is blocked before those values exist. The session and
confidence step log retain the complete structured trace, including settings,
all candidates, feature scores, mention provenance, input sources and reference
spans. For example, with user
history “Tell me about hedgehogs.” and assistant history “Hedgehogs eat worms.”,
the following is an abbreviated trace (the real trace includes all mentions):

```json
{
  "original_query": "Are they mammals?",
  "expanded_query": "Are hedgehogs mammals?",
  "confidence_threshold": 0.75,
  "ambiguity_margin": 0.05,
  "mode": "salient_fallback",
  "fallback": {"status": "not_needed", "reason": ""},
  "decisions": [{
    "pronoun": "they",
    "selected_referent": "hedgehogs",
    "confidence": 1.0,
    "reason": "accepted",
    "candidate_scores": [
      {"candidate": "hedgehogs", "score": 1.0},
      {"candidate": "worms", "score": 0.56}
    ]
  }]
}
```

These traces contain conversation text; handle logs accordingly.
Query Rewrite debug also reports whether each applicable rewrite-grounding
check accepted or rejected its candidate, or why that check was not evaluated.
When the latest-answer fallback is attempted, debug output identifies the attempt,
its outcome and reason, and any model proposal rejected before grounding.
It also shows the final normalized retrieval question(s) and extracted action
before retrieval gates, for either resolution path.

The Chat settings **Query Rewrite** picker selects the mode; the **Referent
Resolution** group provides session-only confidence-threshold and
ambiguity-margin overrides. Clearing an override
restores the configured value. The resolver reads configuration itself and
snapshots the session's numeric overrides for each resolution; trace settings
therefore reflect the values actually used.

Subject rewriting and retrieval-language enforcement are separate stages.
English-retrieval flows translate a non-English rewrite directly using the
configured translator, without a second LLM rewrite. If translation is disabled,
the existing cross-lingual warning remains. Native-retrieval flows never
translate; the normalizer contains one strict target-language retry for
language drift, unless the subject is inherited or a missing/ambiguous reference
was identified. Orchestrated turns always set the active rewrite mode, so this
legacy retry is currently not reached by CLI or service turns.

#### Keyword/action query splitting

[`KeywordActionSplitter`](src/Chat/Query/KeywordActionSplitter.py) adds a separate,
non-streaming JSON LLM call before query normalization and retrieval gates.
If both decomposition attempts contain ungrounded entities, a single simple
standalone question with an explicit noun subject can fall back to the original
question, with a warning. The rejected output and its keywords are discarded;
actions, unresolved references, and complex questions do not use this fallback.
In salient modes, deterministic resolution and the optional latest-answer
fallback run before splitting, and normalization preserves that decision.
In `last_answer` mode, only eligible contextual information questions consult
the latest compatible answer; self-contained split questions and inherited
subjects skip further history rewriting. The action and answer
instruction are kept unchanged for answer generation. It is enabled by default through
[`Config_KeywordActionSplitter.py`](src/Configuration/Config_KeywordActionSplitter.py)
and the flow's `use_keyword_action_splitter` switch. Both CLI and service use
the existing `_ACTIVE_LLM_REWRITE_PROMPT` model role, caller, JSON parser, and
token-budget helpers; no additional model selector or singleton is introduced.

A validated action-only follow-up (for example, "Now as a mermaid diagram" or
"Und mit Beispielen?") inherits the newest compatible resolved subject and
retrieves fresh evidence; previous chunks are never reused. Empty/stopword-only
fragments also inherit that subject. Modifier fragments such as "And on Linux?"
use the focused `_PROMPT_SUBJECT_QUERY_RESOLUTION` prompt to merge the modifier
with the previous subject. Standalone noun topics such as "compliance filters"
remain standalone. History must match the conversation, file, language and
web/page-fetch context. Missing history, disabled resolution, or `new:` prevents
inheritance and produces a clarification instead.

Subject analysis and history mention extraction share a narrow identifier
heuristic: at least three letter-led, hyphen-separated alphanumeric segments
with a digit somewhere in the name (for example `manual-dut2-pro`). It preserves
the complete literal and offsets without changing spaCy tokens or POS tags.
Ordinary digitless hyphenated words and filename/path fragments do not match.
This is not general entity recognition, and existing cached annotations are
not invalidated by this change.

Bare selection follow-ups such as "which eat plants" resolve against the latest
compatible answer's explicit group, preserving the requested attribute rather
than guessing which members satisfy it. Ordinary questions such as "What do
hedgehogs eat?" remain standalone. Plural references such as "do they eat meat"
must name the group's individual members, not a generic subject like "animals".
Validated, context-grounded reference candidates expand these references if the
model's rewrite still uses a generic subject. Rewriting must not filter group
members by the requested attribute.
The splitter preserves unresolved "which" and plural group pronouns. If it
invents entity names or drops those references, it gets one corrective
decomposition attempt with the same checks. A second invalid result still stops
retrieval.

When normalization changes the query or extracts a different action, the answer
notice shows the original request, resolved retrieval query, and action part.
The same notice is included in CLI and service responses, including streamed
responses and clarification messages. Unchanged query/action pairs add no
change notice.
Notice rows use compact Markdown line breaks without blank lines between query,
expansion and action entries. CLI rendering uses bright turquoise for queries,
pale white for executed expansions and bright cyan for actions, with icons on
the expansion and action headings. API text contains no terminal color codes.

The notice also includes distinct translated/final retrieval forms and every
distinct expanded or alternate query completed by active local retrieval
stages, including per-language indexed shaping and keyword legs. Query forms
are recorded independently of debug verbosity and reset each turn; unchanged
forms and duplicates across retrievers are not repeated. A completed search with
zero hits still counts as executed. Planned, failed, disabled or skipped queries
do not contribute executed query forms; the answer notice labels its expansion
list as executed.

The input is the referent-expanded request when salient resolution ran, otherwise
the original request. Entity grounding compares casefolded, whitespace-normalized
input, so formatting differences such as doubled spaces do not invent entities.
The splitter preserves unresolved references
rather than independently interpreting history. Questions remain in the input
language until normalization; keywords use the effective retrieval language.
Each resolved question is checked by compliance and retrieval gates before
any searches begin. All information needs are retained for retrieval.
At debug level 3000, its diagnostic output contains only queries and the action;
failures remain visible as warnings.

Its validated `KeywordActionSplit` contains:

| Field | Purpose |
| --- | --- |
| `retrieval_queries` | Information needs, made self-contained by the subsequent rewrite; at most 8 by default. |
| `key_words` | Distinct retrieval terms/domain synonyms; 3 suggested, at most 8 by default; no guessed answer values. |
| `entities` | Explicit names/concepts grounded in the supplied request variants. |
| `action_part` | Operation on evidence, such as a list, table, comparison, or classification; `null` for plain retrieval. |
| `answer_instruction` | Complete task beginning `Using only the retrieved context,`; covers all requested answers and operations. |

There is no `intent` field in this schema. Existing intent/compliance gates
remain unchanged. String lists are case-insensitively deduplicated; exact
generic action keywords are removed with a warning, and the remaining list
must still meet its configured limits. Invalid decomposition emits an explicit
warning and stops retrieval with a clarification request.

The successful split path is:

1. [`LocalRetrievalPipeline`](src/Orchestrator/LocalRetrievalPipeline.py) runs the
   enabled standard local retrievers for each information need. BM25 also searches the
   combined keywords when enabled with nonzero weight. Optional HyDE runs once on
   the resolved main query and associates its hits with the split needs. Existing indexed-language
   shaping and file/metadata filters apply. Guardrail and original-language legs
   run at most once per turn; successful splitting does not add MultiQuery
   paraphrases.
2. Existing best-rank variant merging, language-scoped RRF, candidate caps, and
   near-duplicate removal produce the shared pool. Zero-based query IDs and
   language-shaped queries are kept on `Session`, outside document metadata.
3. [`RetrievalReranker`](src/Chat/RetrievalReranker.py) scores local chunks against
   their associated information needs; keyword-only hits are evaluated against
   every need. It retains per-need diagnostic scores and uses each chunk's
   maximum raw score for the existing best-language, threshold, and strategy
   selection paths. Web scoring remains independent.
4. [`Chatter`](src/Chat/Chatter.py) sends the selected local/web context, complete
   request, and self-contained answer/operation instructions to the answer LLM.
   `_PROMPT_KEYWORD_ACTION_ANSWER` and `_PROMPT_KEYWORD_ACTION_OPERATION` in
   [`Config_RAGChat_Prompts.py`](src/Configuration/Config_RAGChat_Prompts.py)
   control this wrapper; the existing main answer prompt is retained.

Splitting uses the resolved subject for the main local query and its safety-net
legs. Web search receives the current resolved query; web reranking retains its
configured query-source selection. Conversation history retains the original
user query and assistant answer, omitting generated verification notices and
Markdown Sources sections. The displayed answer is unchanged, and existing
stored turns are cleaned on read without modifying them;
decomposition/debug output is not stored as a conversation turn.

This is bounded retrieval plus evidence transformation, **not an agent loop**.
There is no round-robin coverage balancing, per-need context quota, or guarantee
that all comparison subjects survive selection. Missing evidence must be
identified, not treated as proof of a negative. Standalone actions without a
retrieval topic are unsupported. `summarize:` / `summary:` bypass splitting
and retain the full-document summary path.

For switches, prompt placeholders, defaults, and level-3000 diagnostics, see
[keyword/action configuration](CONFIGURATION_REFERENCE.md#optional-keywordaction-splitting)
and [the flow guide](ORCHESTRATION_FLOWS.md#before-retrieval-optional-keywordaction-splitting).

#### RAGChat

![RAGChat Pipeline](Documentation/FlowCharts/RAGChat.png)

[Mermaid source](Documentation/FlowCharts/RAGChat.md)

#### RAGChatService

![RAGChatService Pipeline](Documentation/FlowCharts/RAGChatService.png)

[Mermaid source](Documentation/FlowCharts/RAGChatService.md)

#### 🔒 RAGChatService — OpenAI Surface (Intentional Restrictions vs. Known Gaps)

`RAGChatService` is an **opinionated façade** in front of the LLM, not a
drop-in OpenAI replacement. Its trust boundary depends on the controlled
prompt template (`_PROMPT_CHAT`), the validated parameter allow-list
(`ChatCompletionRequest`), the pinned compliance chain, and the fact
that operator-curated ChromaDB collections are the only retrieval
source. Most absences from the OpenAI surface are therefore **deliberate
security restrictions**, not defects.

**Intentional restrictions (security-by-design):**

| Omitted surface | Why it's omitted |
| --- | --- |
| `tools` / `tool_choice` / `tool_calls` / `function_call` | Arbitrary tool calling would let callers execute side-effects outside the audited RAG pipeline and bypass compliance. |
| Vision (image parts in `messages[*].content`) | Image bytes are not subject to the text-based banned-content detection; allowing them would be a content-policy bypass. |
| `/v1/audio/transcriptions`, `/v1/audio/speech` | Same reasoning — transcription / TTS would route content around the compliance chain. |
| `response_format` / JSON mode / structured outputs | Forcing structured outputs could override the pinned prompt and suppress compliance disclaimers and clarification prompts. |
| `/v1/embeddings` | Exposing the embedder as a generic service would leak its capacity to non-RAG callers and expand the trust boundary. |
| `/v1/images/generations` | Out of scope — image generation does not belong in a RAG façade. |
| OpenWebUI "Knowledge" passthrough / file attachments | Operator-curated, hash-pinned ChromaDB collections are the only retrieval source; per-request uploads would bypass the ingestion-time compliance scan. |
| Per-request system-prompt overrides from the OpenWebUI *Workspace → Models* UI | The pinned `_PROMPT_CHAT` is part of the compliance contract; per-request overrides would be an injection vector. |
| `/v1/completions`, `/v1/moderations`, `/v1/files`, `/v1/assistants`, `/v1/threads`, `/v1/batches`, `/v1/fine_tuning/*` | Out of scope. |
| Free-form `extra` Advanced Parameters | Restricted to the declared allow-list in `ChatCompletionRequest`. |

**Known gaps (not security choices, just unimplemented):**

- **TLS / HTTPS on the listener itself** — uvicorn runs plain HTTP; deployments beyond localhost need a reverse proxy.
- **CORS** — no `CORSMiddleware`; browser clients on a different origin require a proxy.
- **`usage` token counts** in responses — accounting is not populated.
- **Health / metrics endpoints** (`/health`, `/metrics`, `/ready`).
- **Client-disconnect cancellation** of in-flight Ollama generations.
- **Per-user API keys / rate limiting** — single shared API key in `_MODELS.ragchatservice._RAGCHATSERVICE.API_KEY`.
- **Concurrency** — a global `asyncio.Lock` serialises all requests through the singleton `Chatter` / `RAGChatImpl`. Per-request `Session` isolation **is** implemented; the lock is a throughput limit, not a correctness issue.
- **Title / tags / follow-up suggestions** — currently returned as canned placeholders.

### Orchestration Flows and CLI Override Precedence

[`Orchestrator`](src/Orchestrator/Orchestrator.py) coordinates each retrieval turn. Its `self.orchestratorOverrides` helper ([OrchestratorOverrides.py](src/Orchestrator/OrchestratorOverrides.py)) resolves one flow profile per turn from `Config_Orchestrator.py` and applies session overrides. Its `self.orchestratorMessages` helper ([OrchestratorMessages.py](src/Orchestrator/OrchestratorMessages.py)) owns message formatting, deferred indexed-query reports, corpus-language status caching, and confidence-event emission. The helpers share pipeline records from [OrchestratorTypes.py](src/Orchestrator/OrchestratorTypes.py), without depending on the orchestration execution class.

`self.orchestratorHelper` ([OrchestratorHelper.py](src/Orchestrator/OrchestratorHelper.py)) contains state-independent candidate identity and merging policies. Query variants use the best weighted reciprocal rank per candidate rather than summing repeated alternate hits. The orchestrator composes these additional helpers:

- [`LocalRetrievalPipeline`](src/Orchestrator/LocalRetrievalPipeline.py) resolves and runs the local stages, including split-query and native-language legs.
- [`IndexedRetrievalPlanner`](src/Orchestrator/IndexedRetrievalPlanner.py) builds language-specific query iterations and applies required/optional query failure policies.
- [`IndexedRetrievalExecutor`](src/Orchestrator/IndexedRetrievalExecutor.py) coordinates indexed stages; [`IndexedStageDispatcher`](src/Orchestrator/IndexedStageDispatcher.py) dispatches each retriever group.
- [`OriginalQueryLegHelper`](src/Orchestrator/OriginalQueryLegHelper.py) merges native-language results and records their contribution.

The planner, executor, and local pipeline share `IndexedStageState`, owned by
the orchestrator rather than a session or singleton helper. Temporary prepared
and active iterations, shaping mode, and dispatch-trace settings are restored
when their stages exit, including on failure. The normal `RAGChatImpl.retrieve`
entry point holds its retrieval lock; store setup inside that path uses
`set_vector_store_for_retrieval` to avoid reacquiring the non-reentrant lock.
This shared state is not a per-turn scratchpad for concurrent calls.

The orchestrator's former shared-state protocol has been removed. The separate
[`RagRetrievalContext`](src/Chat/RagRetrievalContext.py) protocol still supplies
the contract for inherited RAGChat retrieval responsibility classes, including
query normalization, local retrievers, reranking, context building, and document
marking.

For a user-oriented explanation of the shipped flows, query versions and legs, see [ORCHESTRATION_FLOWS.md](ORCHESTRATION_FLOWS.md).

#### Reading the flow display

The flow display shows the resolved plan for a retrieval turn, including
configuration and session controls. It helps users:

- See the order of query preparation, retrieval, fusion, and answer stages.
- Compare flows or session settings to understand which stages and retrieval
  legs are enabled, conditional, or disabled and which controls affect them.
- Investigate unexpected behavior by finding a stage's `F` marker in later
  execution messages and checking its reported outcome.

In the plan, **scheduled** means the stage is scheduled *if reached*;
**conditional** depends on runtime conditions; and **off** identifies a
disabled stage and usually its reason. The control column shows related
settings: `=` reuses controls from the referenced row and `+` adds controls.
Indented and repeated rows show nested or iterative work, such as per-language
searches and per-question reranking for split requests. Runtime reranking
markers identify each question actually scored; web candidates use the full
query separately. A plan is not proof of execution: a gate, error, or runtime condition
can change what happens. Consult the corresponding execution messages for
started, completed, skipped, or failed stages.

The display is controlled by the `flow_visualizer` session setting and the
debug-level 3000 check. See
[`FlowVisionalizer.py`](src/Orchestrator/FlowVisionalizer.py) for the stage
markers and control mapping.

#### Query names and flow roles

Query **forms** describe a normalization stage; flow **roles** describe how a
selected form is used. Neither implies a fixed language.

| Name | Function |
| --- | --- |
| `user_query_original` | Query entering orchestration before translation and normalization; the separately retained user input may include a command prefix. |
| `referent_expanded_query` | Original-language query after optional deterministic history-based reference resolution. |
| `history_rewrite_input_query` | Input to contextual history rewriting after optional initial translation. It can already contain resolved references; input and output may be equal when rewriting is skipped. |
| `history_rewrite_output_query` | Result of that stage before any subsequent translation to the retrieval language. |
| `history_rewrite_query_pairs` | For split requests, ordered input/output pairs for each information need; the single-query input/output fields are then unset. |
| `final_retrieval_query` | Final normalized query after any post-rewrite translation; split requests join their normalized needs with newlines. |
| `flow_translation_source_query` | Plan's `TRANSLATED_QUERY` source: the rewrite input for a non-split turn, or the combined resolved query for a split turn so safety-net paths do not restore unresolved references. It need not actually be translated. |
| `main_retrieval_query` | Query selected for a retrieval invocation; a flow's main search normally uses `main_retrieval_query_source`, while split needs and other legs have their own invocation queries. |
| `secondary_guardrail_query` | Optional additional retrieval query selected by `secondary_guardrail_query_source`; normally run only when distinct from the main query. |
| `original_language_retrieval_leg` | Optional separate search using the original or resolved subject in the user's language; distinct from the guardrail. |
| `reranking_query` | Optional session override for cross-encoder scoring; `None` uses the normal query fallback. Local language-specific queries and split needs can take precedence. |
| `main_retrieval_hit_count`, `guardrail_retrieval_hit_count` | Sums of returned hits across dispatched searches before fusion, not unique chunks. Recorded only when the guardrail is enabled; indexed alternates and split/keyword searches can contribute to the main count. Vector alternate and original-language hits are recorded separately. |

`REWRITTEN_QUERY`, `TRANSLATED_QUERY`, and `ORIGINAL_QUERY` remain the flow
source **values**; the three source selector keys are
`main_retrieval_query_source`, `secondary_guardrail_query_source`, and
`reranking_query_source`. In split mode, `TRANSLATED_QUERY` uses the combined
resolved query rather than a single need's rewrite input. See
[query sources](ORCHESTRATION_FLOWS.md#three-versions-of-the-question) for their selection rules.

This flow resolution defines the per-turn pipeline path and is also the control point for the additional confidence step (stage confidence signals plus downstream final-confidence evaluation).

- `_DEFAULT_ORCHESTRATION_FLOW` sets the default profile when session `orchestrator_flow` is unset.
- `_ALLOWED_ORCHESTRATION_FLOWS` optionally limits what can be selected.
- Session/CLI `orchestrator_flow` can request a specific profile for the turn.
- `_ORCHESTRATION_FLOW_ALIASES` maps legacy flow names (for example `THOROUGH_QUERY_REWRITE`) to current ones.
- [`FlowConfig.py`](src/Orchestrator/FlowConfig.py) is the single place that resolves flow names, aliases and the default flow, and validates the flow configuration at startup (unknown keys or invalid values raise `ConfigurationError`).

Each profile in `_ORCHESTRATION_FLOWS` controls stage switches such as:

- query processing (`use_query_rewrite`, `use_pronoun_substitution`, `use_keyword_action_splitter`, `use_vector_alternates`)
- guardrail and language legs (`use_secondary_query`, `use_original_language_vector`, `shape_indexed_queries`, `translate_indexed_queries`, `expand_indexed_queries_with_synonyms`)
- retriever gates (`run_vector`, optional `run_hyde`, `run_bm25`, `run_graph`, `run_regex`)
- post-retrieval/answer stages (`run_rerank`, `run_grounding`)
- rerank fallback controls (`run_low_score_fallback`, `run_low_recall_rescue`)

Flow configuration is the baseline, but effective execution can still be changed by session CLI knobs:

- `web_search` (`local_only` / `local_and_web` / `web_only`) plus `retrieve_mode=WEB` decides local/web stage execution.
- Individual retriever switches and weights control local retrieval; a zero HyDE weight skips generation and search.
- `main_retrieval_query_source`, `secondary_guardrail_query_source`, `reranking_query_source`, `retrieval_language` and `confidence_evaluation` override the corresponding flow values.
- `keyword_action_splitter` (alias `enable_keyword_action_splitter`; API field `enable_keyword_action_splitter`) overrides `use_keyword_action_splitter`. Shipped flow profiles set it to `True`; choosing another flow reapplies its defaults, so set session switches afterwards.
- `mark_text=false` can deactivate grounding even when `run_grounding=true` in flow.
- `rerank=0` can deactivate reranking even when `run_rerank=true` in flow.
- when rerank is effectively off, `run_low_score_fallback` and `run_low_recall_rescue` are auto-deactivated for that turn.

Explicit `query_rewrite` modes survive flow selection and reassert their
rewrite switch; restore the default (`Del` in `flow`) before selecting a flow to
restore its baseline. `rerank` is the single rerank control: the flow supplies
`run_rerank` and a session override replaces it in either direction.
Restoring its default inherits the flow again. The old `rerank_stage` / `enable_rerank` names
are removed; API requests containing either name return HTTP 400.
The profile's internal `enable_rerank` is resolved into `Session.rerank`;
there is no separate `Session.enable_rerank` gate.

Local reranking uses prepared document-language queries even without splitting;
split candidates use associated language-shaped needs (all needs for keyword-only
hits). Web/unmatched local candidates retain `reranking_query_source`. When local
candidates match available language queries, the winning language is chosen
by its highest raw score, retaining web candidates.
Disabling rerank also disables language-scoped pre-cap fusion and this
best-language pruning, not just cross-encoder ordering. Fallback/rescue eligibility
uses the same resolved control without overwriting their independent preferences.

When these mismatches occur, orchestration status lines emit contradiction context with explicit `cli_knob=...` attribution so operators can see exactly which session knob overrode the flow intent.

Fallback precedence inside chunk selection is deterministic:

- low-score fallback (`run_low_score_fallback`) is evaluated first, using the best raw local rerank score mapped through sigmoid against the local threshold; web scores do not determine its trigger.
- if it triggers, threshold filtering of the current pool is skipped and retrieval-score ranking is used before strategy caps.
- low-recall rescue (`run_low_recall_rescue`) runs only when low-score fallback did not short-circuit the turn.

Low-recall rescue operates on large local candidate pools with sparse threshold
hits. It searches no new evidence: rejected candidates are scoped to files
already represented among the local hits when paths exist. It ranks lexical
candidates by query-term overlap with retrieval score as the
tie-breaker, and adds a bounded number of candidates. If no table is represented
among the threshold hits, it reserves one of those slots for the highest
retrieval-scored table fragment in the scoped rejected pool, even when that
fragment has no query-term overlap. This is one fragment, not the complete table.
Web candidates keep their strict threshold path. Rescue limits derive from
`retriever_k` and `final_chunks_to_llm` without changing either session setting.
After rescue, normal strategy ranking and context/per-file caps still apply.
The log reports the actual overlap count and separately identifies the best
table retained in the reserved slot. Neither retrieval nor reservation forces
the answer model to use or cite that source.

![ENGLISH_ALL_MULTILEG (formerly THOROUGH_QUERY_REWRITE) Orchestration Flow](Documentation/FlowCharts/THOROUGH_QUERY_REWRITE.png)

Source Mermaid diagram: [Documentation/FlowCharts/THOROUGH_QUERY_REWRITE.md](Documentation/FlowCharts/THOROUGH_QUERY_REWRITE.md)

### Confidence Evaluation and Signals

Confidence is tracked at three levels: stage signals, final-answer evidence
confidence, retrieval diagnostics and answer-text ratings. These are diagnostic signals, not
calibrated probabilities that an answer is correct.

1. Stage signals

- Orchestration planning lines write per-stage confidence placeholders (`PENDING` / `N/A`) before execution.
- Execution stages then emit events (`executed`, `skipped`, `fallback`, etc.) with confidence labels (`HIGH`, `MEDIUM`, `LOW`, `N/A`) and optional scores.
- Language detection confidence events are normalized into the same event stream.

2. Retrieval heuristic

The uncalibrated heuristic is computed from selected evidence chunks in `Chat/ConfidenceEvaluator.py`; it is not a probability of answer correctness.
Weights, penalty and band thresholds are configured in `_CONFIDENCE_EVALUATOR`
(`Configuration/Config_ConfidenceEvaluator.py`); defaults shown:

```text
C_heuristic = 0.50 * top_score
  + 0.30 * mean_top3
  + 0.15 * slot_utilization
  + 0.05 * local_share
  - 0.15 (only when rerank low-confidence fallback triggered)
```

Where:

- `top_score`: maximum selected-chunk score: sigmoid of raw reranker logit, or clamped reranker/Chroma score; unknown score scales use the configured default.
- `mean_top3`: mean normalized score of up to the first three selected chunks
- `slot_utilization`: selected chunk count relative to the configured target, capped at one
- `local_share`: share of selected chunks whose source is not marked as web

Score bands:

- `HIGH` if score >= 0.78
- `MEDIUM` if score >= 0.56
- `LOW` otherwise

Persistence and output:

- `Gui/ScoreDigest.py` formats the confidence notice and metrics under `Retrieval and heuristic confidence:` when retrieval details are available, or `Heuristic Confidence:` otherwise. Scoring remains in `Chat/ConfidenceEvaluator.py`.
- Components include weighted terms (`C_top_score`, `C_mean_top3`, `C_slot_utilization`, `C_local_share`, `C_fallback_penalty`) and raw signals (`top_score`, `mean_top3`, `slot_utilization`, `local_share`, `selected_chunks`, `rerank_fallback`). Legacy component keys are retained as aliases.
- `Session.answer_confidence_result` owns the `AnswerConfidenceResult` dataclass.
  Retrieval creates it; a completely ungrounded answer with no web leg replaces
  it with a zero-score result. Quality evaluation and rendering receive the object explicitly.
  There are no parallel session score/summary/quality fields; turn reset clears
  the entire object.
- Turn signals are written to `..._CONFIDENCE_FLAT_...csv`: one row per turn,
  scalar metric columns, dotted nested-setting columns, indexed language events,
  and `step.<name>.<occurrence>.<field>` columns. Repeated executions are retained.
  Summaries, raw judge JSON, and duplicate session copies are omitted; large
  document/chunk payloads are represented by counts.

3. Retrieval diagnostics and answer-text review

- The static diagnostics describe evidence relevance, retrieval capacity utilization and
  evidence availability, not answer accuracy, completeness or reasoning.
- The optional judge uses the dedicated `_ACTIVE_LLM_JUDGE` model to assess
  internal consistency and explanation clarity. Its prompt and settings come
  through the merged `Config` lookup from
  [Config_Confidence.py](src/Configuration/Config_Confidence.py).
- Flow/session `confidence_evaluation` selects `off`, `heuristic`, `llm` or
  `both`. Diagnostics and judge ratings are separate and are not averaged.
  Judge errors are logged and stored on the result.
- These values do not modify retrieval `C_heuristic` or its confidence band.
  The judge receives the answer, not the question or source evidence; its
  ratings do not establish factual accuracy or grounding.

See [confidence settings and CSV schema](CONFIGURATION_REFERENCE.md#retrieval-diagnostics).

Using the metrics to tune ingestion and retrieval:

- Low `C_slot_utilization` indicates fewer selected chunks than the configured target, not semantic coverage.
- Low `C_top_score` and `mean_top3` indicate low normalized retrieval scores, not necessarily incorrect answers.
- Low `C_local_share` indicates a higher share of chunks marked as web.
- Frequent non-zero `C_fallback_penalty` indicates rerank low-confidence fallback is often needed, which is a signal to review thresholds, retriever quality, and chunking/metadata quality.

### 🏷️ DocClassify Pipeline

![DocClassify Pipeline](Documentation/FlowCharts/DocClassify.png)

[Mermaid source](Documentation/FlowCharts/DocClassify.md)

## 🔧 Configuration System

All default values referenced in this document reflect the state of this repository and are not recommendations or guarantees of suitability.

`Config()` merges Python constants in the order below and checks eligible CLI
overrides at lookup time. The active application is selected from the entry
script name. Environment settings in `Config_Internet_Env.py` are separate
from this merge: most are assigned on import, while `TESSERACT_PATH` and
`TOKENIZERS_PARALLELISM` use `setdefault`. They are not a general override
layer for Python configuration. A supplied JSON source replaces the constants
merge; see `src/Config/Config.py`.

Each application loads from:

- `Config_Global.py` - Common settings
- `Config_Confidence.py` - Confidence logging, quality scoring, and judge prompt
- `Config_Load_Retrievers.py` - Collection/store lifecycle and HNSW retrieval parameters
- `Config_Load_Chunkers.py` - Chunker routing, chunker parameters, metadata extraction
- `Config_ContextSummarizer.py` - Document summary length, overlap, prompts, temperature
- `Config_Grounder.py` - Answer grounding, parallel PDF marking, summary word limits
- `Config_ConfidenceEvaluator.py` - Answer-confidence weights and bands
- `Config_Languages.py` - Active languages, Argos language pairs, per-language spaCy maps (re-exports `Config_Languages_*.py`)
- `Config_Models.py` - Model selections
- `Config_Banned_Detection.py` - Detection pipelines and thresholds
- `Config_Banned_HumanReview_CSV.py` - Human-review CSV settings
- `Config_Banned_Content.py` - Banned-word lists and masking regexes
- `Config_Banned_Prompts.py` - Prompt-check templates
- `Config_WebSearch.py` - Web search settings
- `Config_Orchestrator.py` - Orchestrator flows
- `Config_RAGChat.py`, `Config_RAGChat_Strategies.py`, `Config_RAGChat_Prompts.py`, `Config_RAGChat_Rewrite.py`, `Config_KeywordActionSplitter.py` - Chat defaults and split modules (RAGChat/RAGChatService only)
- `Config_HyDE.py` - Hypothetical passage retrieval settings and prompt (RAGChat/RAGChatService only)
- `Config_RAGChat_Display.py` - Chat display settings (RAGChat/RAGChatService only)
- Application-specific `Config_*.py` (loaded last, highest priority)

The authoritative order is `Config._load_from_constants()`; see [Lookup order](CONFIGURATION_REFERENCE.md#-lookup-order).

Parameters are accessible via `Config().get(key_path)` using dot notation.

### 🔑 Key Configuration Areas

**Notes:**

- CLI overrides apply **only** to `Config_Global.py`, the app-specific config files (`Config_RAGChat.py`, `Config_RAGLoad.py`, `Config_DocClassify.py`, `Config_RAGChatService.py`), and `Config_Load_Retrievers.py` for RAGLoad/RAGChat/RAGChatService (`src/Config/CliOverridePolicy.py`). Dict-valued keys are never exposed.
- Keys in `Config_Confidence.py`, `Config_Load_Chunkers.py`, `Config_ContextSummarizer.py`, `Config_Grounder.py`, `Config_ConfidenceEvaluator.py`, the language child modules, `Config_Orchestrator.py`, `Config_HyDE.py`, `Config_KeywordActionSplitter.py`, `Config_RAGChat_*.py`, `Config_Models.py`, `Config_Banned_*.py`, `Config_WebSearch.py`, and `Config_Internet_Env.py` are **not** exposed as CLI arguments. Edit the owning files identified in the [field inventory](#configuration-field-inventory). Interactive session settings such as `keyword_action_splitter` are a separate interface.
- Keys starting with `_` are internal and cannot be overridden via CLI arguments.
- Keys starting with `$` are indirect lookups (the value names another config key).

| Area | File | Purpose | CLI Overridable |
| --- | --- | --- | --- |
| Global | `Config_Global.py` | Paths, device, debugging | ✅ Yes |
| Confidence | `Config_Confidence.py` | Confidence logging, quality scoring, judge prompt | ❌ No |
| Retrievers | `Config_Load_Retrievers.py` | Collection/store lifecycle, HNSW parameters | ✅ Yes (RAGLoad, RAGChat, RAGChatService) |
| Chunkers | `Config_Load_Chunkers.py` | Chunker routing and parameters | ❌ No |
| Summarizer | `Config_ContextSummarizer.py` | Summary length, overlap, prompts, temperature | ❌ No |
| Grounding | `Config_Grounder.py` | `_GROUNDING`, `_GROUNDING_MARKING`, `SUMMARY_WORD_LIMITS` | ❌ No |
| Answer confidence | `Config_ConfidenceEvaluator.py` | Confidence weights and HIGH/MEDIUM bands | ❌ No |
| Languages | `Config_Languages_*.py` (via `Config_Languages.py` facade) | Active languages, Argos pairs, normalization, language-aware indexes | ❌ No |
| Models | `Config_Models.py` | Embedding, cross-encoder, LLM | ❌ No |
| RAGLoad | `Config_RAGLoad.py` | Ingestion filtering and reprocessing; chunking is in `Config_Load_Chunkers.py` | ✅ Yes |
| RAGChat | `Config_RAGChat.py` and split modules | Chat defaults, strategy thresholds and prompts | ✅ Eligible app keys only |
| RAGChatService | `Config_RAGChatService.py` | Thread pool, document serving and service overrides; listener and API key are in `Config_Models.py` | ✅ Eligible app keys only |
| DocClassify | `Config_DocClassify.py` | Classification settings, `REVERSE_STEMMING` | ✅ Yes |
| Compliance | `Config_Banned_Detection.py`, `Config_Banned_Content.py`, `Config_Banned_Prompts.py` | Detection pipelines, keyword/phrase lists, masking rules, prompt-check templates | ❌ No |
| Web Search | `Config_WebSearch.py` | Backend and filters; master switch is in `Config_Internet_Env.py` | ❌ No |
| Orchestrator | `Config_Orchestrator.py` | Orchestrator flow definitions | ❌ No |
| HyDE | `Config_HyDE.py` | Hypothetical passage retrieval limits and prompt | ❌ No |
| Query splitter | `Config_KeywordActionSplitter.py` | Query/keyword limits, sampling, decomposition prompt; the on/off default is in the flow | ❌ No (session/API switch available) |
| Network | `Config_Internet_Env.py` | Network connection, network trace | ❌ No |

### Configuration field inventory

The owning Python files in [`src/Configuration`](src/Configuration/) are
authoritative for defaults and exact values. Each row is a separate setting;
`[profile]`, `[app]`, `[impl]`, `[role]` and `[name]` denote dictionary keys,
not literal field names. Large value catalogs (phrases, language codes, model
implementations, regexes and extension maps) are listed as editable collections,
not enumerated as individual settings. See the [task-oriented configuration
reference](CONFIGURATION_REFERENCE.md#configuration-by-task) for examples.
`Config_QueryCommand.py` supplies `QUERY_COMMAND_CONFIG`, code-managed query-command metadata, to
`QueryParts`; it is not a merged runtime configuration module.

#### Config_Banned_Content.py

| Field / lookup key | Purpose |
| --- | --- |
| `_ACTIVE_BANNED_CONFIG` | Select banned-content profile. |
| `_STRICT_BANNED.BANNED` | Phrases in the strict banned-content list. |
| `_ACTIVE_MASKING_CONFIG` | Select masking profile. |
| `_STRICT_MASKING_REGEXES.MASKING_REGEXES` | Named patterns used for masking. |
| `HARDBLOCK_PATTERNS` | High-risk hard-block expressions. |
| `INJECTION_PATTERNS` | Prompt-injection expressions. |

#### Config_Banned_Detection.py

| Field / lookup key | Purpose |
| --- | --- |
| `_COSINE` | Cosine algorithm identifier. |
| `_JACCARD` | Jaccard algorithm identifier. |
| `_REGEX` | Regex algorithm identifier. |
| `_KEYBERT` | KeyBERT algorithm identifier. |
| `_LEVENSHTEIN` | Levenshtein algorithm identifier. |
| `_BM25` | BM25 algorithm identifier. |
| `_DEFAULT_ALGOS` | Default detection algorithm selection. |
| `_ACTIVE_DETECTION_CONFIG` | Select detection profile. |
| `_BANNED_DETECT.SHOW_ONLY_TRIGGERING_RESULTS` | Show only results that support a trigger. |
| `_BANNED_DETECT[profile][app]` | App-specific masking, prompt checks, pipeline checks, algorithms and consensus thresholds. |
| `_BANNED_DETECT[profile][app].MASKING.APPLY_MASKING` | Enable masking. |
| `_BANNED_DETECT[profile][app].PROMPT_CHECK.Check` | Enable prompt guard. |
| `_BANNED_DETECT[profile][app].PROMPT_CHECK.LLM_PARAM` | Guard sampling parameters, where configured. |
| `_BANNED_DETECT[profile][app].PIPELINE_CHECK.Check` | Enable algorithm pipeline. |
| `_BANNED_DETECT[profile][app].PIPELINE_CHECK.PIPELINE.ALGOS_TO_PROCESS` | Select pipeline algorithms. |
| `_BANNED_DETECT[profile][app].PIPELINE_CHECK.PIPELINE.REQUIRED_ALGOS_ABOVE_THRESHOLD` | Required above-threshold agreement. |
| `_BANNED_DETECT[profile][app].PIPELINE_CHECK.PIPELINE.REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE` | Required breadth of scored algorithms. |
| `_BANNED_DETECT[profile][app].PIPELINE_CHECK.PIPELINE[algo].THRESHOLD` | Algorithm-specific score threshold. |
| `_BANNED_DETECT[profile][app][check].PIPELINE[algo].THRESHOLD_MIN` | Minimum algorithm score for consideration. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Jaccard.CHAR_NGRAM_RANGE` | Jaccard character n-gram range. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Keybert.TOP_K` | KeyBERT keyword count. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.BM25.TERM_FREQ_SATURATION` | BM25 term-frequency saturation. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.BM25.LENGTH_NORMALIZATION` | BM25 length normalization. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.BM25.MIN_OVERLAP` | Minimum overlapping terms. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.BM25.MIN_RAW_SCORE` | BM25 raw-score floor. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.BM25.NORM_PERCENTILE` | BM25 score normalization percentile. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.WINDOW_MAX_CHARS` | Fuzzy regex anchor window. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.PREFIX_SUFFIX_LEN` | Fuzzy regex anchor length. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.SEPARATOR_CLASS` | Regex anchor separator class. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.SOFT_SCORE_HARD` | Score for strict regex match. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.SOFT_SCORE_FUZZY` | Score for fuzzy regex match. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.FUZZY_REGEX_EVAL_AFTER_HARD` | Fuzzy evaluation after a strict miss. |
| `_BANNED_DETECT[profile][app][check].PIPELINE.Regex.Levenshtein.THRESHOLD` | Fuzzy edit-distance threshold. |

Here `[check]` is `PROMPT_CHECK` or `PIPELINE_CHECK` when that check has a
pipeline. See [detection configuration](CONFIGURATION_REFERENCE.md#-detection-configuration)
for app-specific differences.

#### Config_Banned_HumanReview_CSV.py

| Field / lookup key | Purpose |
| --- | --- |
| `_LABEL_ALIAS` | Human-readable algorithm label aliases. |
| `_HUMAN_REVIEW_PREFIX_COLUMNS` | Leading review CSV columns. |
| `_HUMAN_REVIEW_ALGO_BASE_COLUMNS` | Per-algorithm review CSV columns. |
| `_HUMAN_REVIEW_SUFFIX_COLUMNS` | Trailing review CSV columns. |
| `_KEYS_FOR_HUMAN_REVIEW_CSV` | Optional explicit review column order. |

#### Config_Banned_Prompts.py

| Field / lookup key | Purpose |
| --- | --- |
| `_PROMPT_CHECK_CHAT_MISTRAL` | Mistral chat compliance template. |
| `_PROMPT_CHECK_CHAT_LLAMA_GUARD` | Llama Guard chat compliance template. |
| `_PROMPT_CHECK_CLASSIFY_MISTRAL` | Mistral classification compliance template. |
| `_PROMPT_CHECK_CLASSIFY_LLAMA_GUARD` | Llama Guard classification compliance template. |

#### Config_Confidence.py

| Field / lookup key | Purpose |
| --- | --- |
| `_CONFIDENCE_LOGGING.enabled` | Enable confidence event logging. |
| `_CONFIDENCE_LOGGING.emit_pretty` | Print formatted confidence events. |
| `_CONFIDENCE_LOGGING.csv_enabled` | Write confidence CSV events. |
| `_QUALITY_CONFIDENCE.emit_in_answer_block` | Display quality diagnostics in answer block. |
| `_QUALITY_CONFIDENCE.judge_temperature` | Judge sampling temperature. |
| `_PROMPT_QUALITY_DIMENSION_JUDGE` | Answer-quality judge template. |

#### Config_ConfidenceEvaluator.py

| Field / lookup key | Purpose |
| --- | --- |
| `_CONFIDENCE_EVALUATOR.weight_top` | Weight of best retrieval score. |
| `_CONFIDENCE_EVALUATOR.weight_mean_top` | Weight of mean top scores. |
| `_CONFIDENCE_EVALUATOR.weight_coverage` | Weight of evidence-slot utilization. |
| `_CONFIDENCE_EVALUATOR.weight_local` | Weight of local evidence. |
| `_CONFIDENCE_EVALUATOR.fallback_penalty` | Penalty for fallback. |
| `_CONFIDENCE_EVALUATOR.level_high` | High-band threshold. |
| `_CONFIDENCE_EVALUATOR.level_medium` | Medium-band threshold. |
| `_CONFIDENCE_EVALUATOR.unknown_scale_score` | Score for unknown score scale. |

#### Config_ContextSummarizer.py

| Field / lookup key | Purpose |
| --- | --- |
| `CHUNK_OVERLAP` | Summary-batch overlap. |
| `SUMMARY_LENGTH` | Selected summary length. |
| `SUMMARY_PROMPT_TEMPLATE` | Intermediate summary prompt. |
| `_PROMPT_FINAL_SUMMARY_PROMPT_TEMPLATE` | Final reduction prompt. |
| `SUMMARY_TEMPERATURE` | Summary sampling temperature. |

#### Config_DocClassify.py

| Field / lookup key | Purpose |
| --- | --- |
| `_FRIENDLY_NAME` | Application name for configuration and compliance. |
| `_LOG_DIRECTORY` | Classification log directory. |
| `_ACTIVE_EXTRACTION_CONFIG` | Select extraction profile. |
| `_EXTRACTION_MODEL_PARAMS[profile].TEMPERATURE_EXT` | Classification sampling temperature. |
| `_EXTRACTION_MODEL_PARAMS[profile].TOP_K_EXT` | Classification top-k sampling. |
| `_EXTRACTION_MODEL_PARAMS[profile].TOP_P_EXT` | Classification nucleus sampling. |
| `_ACTIVE_KEYBERT_CONFIG` | Select classification keyword profile. |
| `_KEY_BERT[profile].TOP_N_FIRST` | First-pass keyword count. |
| `_KEY_BERT[profile].TOP_N_SECOND` | Second-pass keyword count. |
| `_KEY_BERT[profile].NGRAM_PASS1` | First-pass n-gram range. |
| `_KEY_BERT[profile].NGRAM_PASS2` | Second-pass n-gram range. |
| `REVERSE_STEMMING` | Restore stemmed terms to surface forms. |
| `_UNWANTED_CHAR_MAP` | Output character replacements. |
| `_YOUR_CLASSIFICATION_KEYS` | User-defined classification fields. |
| `_CLASSIFICATION_KEYS` | Complete classification output fields. |
| `CLASSIFICATION_WORD_CNT` | Word limit of the `Classification` field; equals the number of user-defined keys. |
| `SUMMARY_SENTENCE_CNT` | Classification summary sentence count. |
| `_PROMPT_CLASSIFY_MISTRAL` | Mistral classification template. |
| `_PROMPT_CLASSIFY_LLAMA` | Llama classification template. |

#### Config_Global.py

| Field / lookup key | Purpose |
| --- | --- |
| `_VERSION` | Application version. |
| `_CRITICAL_CONFIG_HASHES` | Expected hashes of integrity-checked files. |
| `USE_CPU` | CPU-only preference. |
| `EMBEDDER_BITS` | Embedding precision. |
| `_ABSOLUTE_PATH` | Project root. |
| `_CACHE_PATH` | Cache root. |
| `DOC_DIR` | Input document directory. |
| `_EXCLUSIONS_DIR` | Project-local exclusion CSV directory. Exclusions validates the directory, CSV, and staging `.tmp` paths against the project-root guard; a temporary file is removed only if it still passes the guard. |
| `USE_EXCLUSIONS` | Enable exclusion handling. |
| `_HF_HOME` | Hugging Face home directory. |
| `_HF_HUB_CACHE` | Hugging Face Hub cache directory. |
| `UNSUPPORTED_LANGUAGE_ACTION` | Unsupported-document-language handling. |
| `_OFFICE_DOC_EXTRACTION.Word` | Enable Word extraction. |
| `_OFFICE_DOC_EXTRACTION["Power Point"]` | Enable PowerPoint extraction. |
| `_OFFICE_DOC_EXTRACTION.Excel` | Enable Excel extraction. |
| `_CONSIDER_AS_TEXT_FILE` | Extensions treated as text. |
| `_ALLOWED_DEBUG_LEVELS` | Named debug levels. |
| `DEBUG_LEVEL` | Active debug level. |
| `URL_DEBUG` | HTTP debug output. |
| `HF_DEBUG` | Hugging Face debug output. |
| `TRY_FIX_JSON_LLM_REPLY` | Attempt JSON reply repair. |
| `LOG_FILE` | Compliance log filename. |
| `PERFORMANCE_LOGGING` | Performance event logging. |
| `_LOG_DIRECTORY` | Default log directory. |
| `CSV_DELIMITER` | CSV separator. |
| `REQUEST_TIMEOUT` | Legacy global timeout; model calls use provider/model timeouts. |
| `_LANGUAGE_DETECTION.MIN_WORDS` | Minimum words for language detection. |
| `_LANGUAGE_DETECTION.MIN_CONFIDENCE` | Detection confidence floor. |
| `_LANGUAGE_DETECTION.CONF_FULL_WORDS` | Word count for unscaled confidence floor. |
| `TERMINAL_LINE_SIZE` | Default terminal width. |
| `ANSWER_DISPLAY.bg` | Answer background color. |
| `ANSWER_DISPLAY.fg` | Answer foreground color. |
| `ANSWER_DISPLAY.body_bg` | Optional answer-body background; not set by default. |

#### Config_Grounder.py

| Field / lookup key | Purpose |
| --- | --- |
| `SUMMARY_WORD_LIMITS[length].intermediate` | Intermediate summary word limit. |
| `SUMMARY_WORD_LIMITS[length].final` | Final summary word limit. |
| `_GROUNDING.min_sentence_tokens` | Minimum sentence length for grounding. |
| `_GROUNDING.min_fragment_len` | Minimum matching fragment length. |
| `_GROUNDING.min_overlap_window` | Minimum overlap window. |
| `_GROUNDING.relaxed_min_sentence_tokens` | Relaxed sentence-token minimum. |
| `_GROUNDING.relaxed_min_shared_tokens` | Relaxed shared-token minimum. |
| `_GROUNDING.relaxed_min_token_len` | Relaxed minimum token length. |
| `_GROUNDING.relaxed_substantive_token_len` | Substantive-token length threshold. |
| `_GROUNDING.relaxed_min_containment` | Relaxed containment threshold. |
| `_GROUNDING.index_cache_max_tokens` | Grounding index cache limit. |
| `_GROUNDING_MARKING.passage_tokens` | Marked passage window. |
| `_GROUNDING_MARKING.relaxed_min_shared_tokens` | Shared tokens for relaxed marking. |
| `_GROUNDING_MARKING.relaxed_min_answer_coverage` | Minimum answer coverage for relaxed marking. |
| `_GROUNDING_MARKING.summary_support_only` | Limit summary marking to supporting passages. |
| `_GROUNDING_MARKING.max_workers` | Maximum PDF marking workers. |
| `_GROUNDING_MARKING.min_scan_pages` | Minimum pages for parallel scan. |
| `_GROUNDING_MARKING.worker_timeout_s` | Marking worker timeout. |

#### Config_Internet_Env.py

These are environment assignments, **not** `Config().get()` slots. Most overwrite
an existing environment value on import; `TESSERACT_PATH` and
`TOKENIZERS_PARALLELISM` instead preserve an existing value.

| Field / lookup key | Purpose |
| --- | --- |
| `LICENSE_DOWNLOAD` | License download policy. |
| `RAG_LCC_NW_TRACE` | Socket tracing. |
| `RAG_LCC_STACK_TRACE` | Error stack traces. |
| `WEB_SEARCH_MODE` | Web-search master gate. |
| `TESSERACT_PATH` | Platform-specific OCR executable paths. |
| `HF_HUB_OFFLINE` | Hugging Face Hub offline mode. |
| `TRANSFORMERS_OFFLINE` | Transformers offline mode. |
| `HF_DATASETS_OFFLINE` | Datasets offline mode. |
| `HF_XET_HIGH_PERFORMANCE` | Xet transfer setting. |
| `ARGOS_MODEL_PROVIDER` | Argos translation provider. |
| `HF_HUB_DISABLE_PROGRESS_BARS` | Hugging Face progress-bar display. |
| `TOKENIZERS_PARALLELISM` | Tokenizer parallelism. |
| `SERVE_OPENWEBUI_CHAT` | Enable service startup. |
| `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` | Enable RAGChatService's in-memory document HTTP serving. |
| `SERVE_RAGCHAT_GROUNDED_DOCS` | Enable the independent RAGChat CLI loopback-only HTML listener (default port `11436`). |

Both document switches expose capability-protected content, not per-user
authenticated storage. RAGChat enforces loopback; RAGChatService defaults to
loopback but accepts other configured bind addresses. Proxies/forwarding can
expose either listener remotely. See
[in-memory document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

#### Config_HyDE.py

| Field / lookup key | Purpose |
| --- | --- |
| `_HYDE.max_output_tokens` | Passage generation token limit. |
| `_HYDE.max_input_chars` | Maximum input-query length. |
| `_HYDE.max_passage_chars` | Maximum generated passage length. |
| `_HYDE.timeout_seconds` | Generation timeout. |
| `_HYDE.temperature` | Generation sampling temperature. |
| `_PROMPT_HYDE` | Hypothetical-passage prompt. |

#### Config_KeywordActionSplitter.py

| Field / lookup key | Purpose |
| --- | --- |
| `_KEYWORD_ACTION_SPLITTER.max_retrieval_queries` | Maximum decomposed retrieval needs. |
| `_KEYWORD_ACTION_SPLITTER.min_keywords` | Minimum keyword count. |
| `_KEYWORD_ACTION_SPLITTER.max_keywords` | Maximum keyword count. |
| `_KEYWORD_ACTION_SPLITTER.LLM_PARAM.temperature` | Splitter sampling temperature. |
| `_KEYWORD_ACTION_SPLITTER.LLM_PARAM.top_k` | Splitter top-k sampling. |
| `_KEYWORD_ACTION_SPLITTER.LLM_PARAM.top_p` | Splitter nucleus sampling. |
| `_KEYWORD_ACTION_SPLITTER.LLM_PARAM.num_predict` | Splitter output-token limit. |
| `_PROMPT_KEYWORD_ACTION_SPLITTER` | Decomposition prompt. |

#### Config_Languages.py

This facade re-exports uppercase values from
[`Config_Languages_Catalog.py`](src/Configuration/Config_Languages_Catalog.py),
[`Config_Languages_Retrievers.py`](src/Configuration/Config_Languages_Retrievers.py)
and [`Config_Languages_Normalization.py`](src/Configuration/Config_Languages_Normalization.py).
It declares no independent user settings: edit the child that owns the field,
not the facade.

#### Config_Languages_Catalog.py

| Field / lookup key | Purpose |
| --- | --- |
| `_LANG_CODE_TO_NAME` | Language code/name catalog. |
| `_ACTIVE_LANGUAGES` | Enabled language list. |
| `_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES` | Indirect alias to active languages. |
| `_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME` | Indirect alias to language names. |
| `_ARGOS_DEFINITIONS.ARGOS_LANGUAGES` | Installed translation-pair catalog. |

#### Config_Languages_Normalization.py

| Field / lookup key | Purpose |
| --- | --- |
| `_WORDNET.ENABLED` | Enable WordNet expansion. |
| `_WORDNET.SCORERS_ENABLED` | Enable expansion for compliance scorers. |
| `_WORDNET.DEPTH` | Synonym expansion depth. |
| `_WORDNET.MAX_SYNONYMS_PER_PHRASE` | Synonym limit per phrase. |
| `_WORDNET.POS_FILTER` | Allowed synonym parts of speech. |
| `_WORDNET.STOPLIST` | Excluded generic words. |
| `_LEET_MAP` | Leet-character normalization mapping. |
| `_CONFUSABLES` | Unicode-confusable normalization mapping. |

#### Config_Languages_Retrievers.py

| Field / lookup key | Purpose |
| --- | --- |
| `_SPACY_MODELS_BY_ACTIVE_LANGUAGE` | spaCy model package by language. |
| `_SPACY[role].spacy_model` | Default spaCy model for BM25, GRAPH or REGEX. |
| `_SPACY[role].spacy_models_by_language` | Language-specific model aliases for that role. |
| `_BM25_INDEX.BM25_INDEX_DIR` | BM25 index directory. |
| `_BM25_INDEX.k1` | Term-frequency saturation. |
| `_BM25_INDEX.b` | Document-length normalization. |
| `_BM25_INDEX.rrf_k` | Reciprocal-rank fusion constant. |
| `_BM25_INDEX.spacy_model` | Default BM25 spaCy model alias. |
| `_BM25_INDEX.spacy_models_by_language` | BM25 per-language model alias. |
| `_GRAPH_INDEX.GRAPH_INDEX_DIR` | Graph index directory. |
| `_GRAPH_INDEX.entity_types` | Indexed entity types. |
| `_GRAPH_INDEX.max_hops` | Graph traversal depth. |
| `_GRAPH_INDEX.max_candidates` | Graph candidate cap. |
| `_GRAPH_INDEX.min_edge_weight` | Minimum graph edge weight. |
| `_GRAPH_INDEX.spacy_model` | Default graph spaCy model alias. |
| `_GRAPH_INDEX.spacy_models_by_language` | Graph per-language model alias. |
| `_GRAPH_INDEX.noun_chunk_min_chars` | Minimum noun-chunk length. |
| `_GRAPH_INDEX.noun_chunk_drop_leading` | Leading noun-chunk tokens to drop. |
| `_REGEX_INDEX.REGEX_INDEX_DIR` | Regex index directory. |
| `_REGEX_INDEX.spacy_model` | Default regex spaCy model alias. |
| `_REGEX_INDEX.spacy_models_by_language` | Regex per-language model alias. |
| `_REGEX_INDEX.max_candidates` | Regex candidate cap. |
| `_REGEX_INDEX.min_token_chars` | Minimum token length. |
| `_REGEX_INDEX.noun_pos_tags` | Noun part-of-speech tags. |
| `_REGEX_INDEX.exclude_auxiliaries` | Exclude auxiliary verbs. |
| `_REGEX_INDEX.aux_lemmas` | Auxiliary verb lemmas. |
| `_REGEX_INDEX.require_both_when_available` | Require noun and verb matches where available. |
| `_REGEX_INDEX.min_verb_hits` | Minimum verb hits. |
| `_REGEX_INDEX.min_noun_hits` | Minimum noun hits. |
| `_REGEX_INDEX.fallback_to_verb_only` | Enable verb-only fallback. |
| `_REGEX_INDEX.fallback_min_verb_hits` | Minimum fallback verb hits. |
| `_REGEX_INDEX.verb_weight` | Verb-match score weight. |
| `_REGEX_INDEX.noun_weight` | Noun-match score weight. |
| `_REGEX_INDEX.both_match_bonus` | Bonus for both match types. |
| `_REGEX_INDEX.fallback_score_scale` | Verb-only fallback score scaling. |

#### Config_Load_Chunkers.py

| Field / lookup key | Purpose |
| --- | --- |
| `_ACTIVE_CHUNKER_CONFIG` | Select chunk routing profile. |
| `_CHUNK_STRATEGY[profile][extension]` | Route file type to chunker. |
| `_CHUNKERS.TABLE.MAX_CHUNK_TOKENS` | Table chunk token budget. |
| `_CHUNKERS.RECURSIVE.CHUNK_SIZE` | Recursive chunk word limit. |
| `_CHUNKERS.RECURSIVE.CHUNK_OVERLAP` | Recursive chunk overlap. |
| `_CHUNKERS[chunker].PRESERVE_NEWLINES` | Preserve newlines for chunkers that declare it. |
| `_CHUNKERS[chunker].MAX_CHUNK_SIZE` | Word limit for chunkers that declare it. |
| `_CHUNKERS.SEMANTIC.BREAKPOINT_PERCENTILE` | Semantic boundary percentile. |
| `_CHUNKERS.SEMANTIC.EMBED_BATCH_SIZE` | Semantic embedding batch size. |
| `_CHUNKERS.SEMANTIC.MIN_SENTENCE_WORDS` | Merge short fragments before embedding. |
| `_CHUNKERS.SLIDING_WINDOW.OVERLAP_SENTENCES` | Sliding-window sentence overlap. |
| `_CHUNKERS.HEADING.BREADCRUMB_MODE` | Heading breadcrumb placement. |
| `_CHUNKERS.PDF_PAGE.DETECT_PRINTED_LABEL` | Detect printed PDF page labels. |
| `_METADATA_EXTRACTION.ENABLED` | Enable document metadata extraction. |
| `_METADATA_EXTRACTION.DOC_INFO_FIELDS` | Document property mappings. |
| `_METADATA_EXTRACTION.GENERIC_FIELDS` | Filesystem fallback mappings. |
| `_METADATA_EXTRACTION.SHOW_IN_ANSWER` | Show metadata in answers. |

#### Config_Load_Retrievers.py

| Field / lookup key | Purpose |
| --- | --- |
| `RETRIEVAL_STORES_KEEP` | Preserve or rebuild ingestion stores. |
| `_CHROMA_DB_DIR` | Chroma persistent-store directory. |
| `COLLECTION` | Base collection name. |
| `_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG` | Select HNSW profile. |
| `_CHROMA_EMBED_AND_RETRIEVE_PARAMS[profile].NEIGHBORS_ON_LOAD` | Index-time neighbor count. |
| `_CHROMA_EMBED_AND_RETRIEVE_PARAMS[profile].NEIGHBORS_RETRIEVE` | Query-time neighbor count. |

#### Config_Models.py

| Field / lookup key | Purpose |
| --- | --- |
| `_ACTIVE_LLM` | Select answer-generation model implementation. |
| `_ACTIVE_LLM_CHK` | Select compliance-check model implementation. |
| `_ACTIVE_LLM_REWRITE_PROMPT` | Select rewrite/split model implementation. |
| `_ACTIVE_LLM_JUDGE` | Select the answer-only consistency/clarity judge implementation. |
| `_ACTIVE_EMBED` | Select embedder implementation. |
| `_ACTIVE_CROSS` | Select reranker implementation. |
| `_ACTIVE_ENDPOINT` | Select inference provider. |
| `_HF_API_KEY` | Default Hugging Face token. |
| `_DEFAULT_CA_BUNDLE_PATH` | Shared default for model connection CA bundle paths. |
| `_MODELS[impl][role]` | Model metadata, provider-specific settings, prompts and token budgets. |
| `_MODELS[impl][role].MODEL` | Model identifier for embedding or reranking roles. |
| `_MODELS[impl][role].OLLAMA.MODEL` | Model identifier for the Ollama provider. |
| `_MODELS[impl][role].VLLM.MODEL` | Model identifier for the vLLM provider. |
| `_MODELS[impl][role].TOKEN_BUDGET_CONTEXT_CAP` | Role context cap. |
| `_MODELS[impl][role].TOKEN_BUDGET_RESERVED_OUTPUT` | Role output-token reserve. |
| `_MODELS[impl][role].TOKEN_BUDGET_RESERVED_SYSTEM` | Role system-token reserve. |
| `_MODELS[impl][role].PROMPT_CHAT` | Answer or guard prompt lookup key. |
| `_MODELS[impl][role].PROMPT_CLASSIFY` | Classification prompt lookup key. |
| `_MODELS[impl][role].PROMPT_TOPIC_DETECT` | Rewrite topic prompt lookup key. |
| `_MODELS[impl][role].PROMPT_SUBJECT_QUERY_RESOLUTION` | Rewrite subject-resolution prompt lookup key; defaults to `_PROMPT_SUBJECT_QUERY_RESOLUTION`. |
| `_MODELS[impl][role].PROMPT_QUERY_EXPAND` | Rewrite expansion prompt lookup key. |
| `_MODELS[impl][role].HF_API_KEY` | Model-specific Hugging Face token. |
| `_MODELS[impl][role].FRIENDLY_NAME` | Human-readable model name. |
| `_MODELS[impl][role].REVISION` | Hugging Face model revision, where specified. |
| `_MODELS[impl][role].SOURCE` | Model source. |
| `_MODELS[impl][role].UPSTREAM_SOURCE` | Upstream source, where specified. |
| `_MODELS[impl][role].LICENSE` | License identifier. |
| `_MODELS[impl][role].LICENSE_URL` | License document URL. |
| `_MODELS[impl][role].COMPLIANCE_MSG` | License/consent message. |
| `_MODELS[impl][role].MODEL_CARD` | Model card URL. |
| `_MODELS[impl][role].USED_BY` | Applications using the role. |
| `_MODELS[impl][role].TAG` | Model tag, where specified. |
| `_MODELS[impl]["_CROSS"].QUERY_INSTRUCTION` | Optional reranker query prefix. |
| `_MODELS[impl]["_CROSS"].VLLM.API_STYLE` | vLLM reranker endpoint style. |
| `_MODELS["ollama"]["_OLLAMA"]` | Ollama endpoint defaults. |
| `_MODELS["vllm"]["_VLLM"]` | vLLM endpoint defaults. |
| `_MODELS["openwebui"]["_OPENWEBUI"]` | OpenWebUI endpoint metadata. |
| `_MODELS["ragchatservice"]["_RAGCHATSERVICE"]` | Service listener, authentication and endpoint metadata. |
| `_MODELS["ragchatservice"]["_RAGCHATSERVICE"].HOST` | Service bind address. |
| `_MODELS["ragchatservice"]["_RAGCHATSERVICE"].PORT` | Service listener port. |
| `_MODELS["ragchatservice"]["_RAGCHATSERVICE"].API_KEY` | Optional service bearer token. |
| `_MODELS[provider][role].CONNECTION` | HTTP/HTTPS endpoint URLs, TLS selection, and certificate verification. |
| `_MODELS[provider][role].API_KEY` | Endpoint authentication key where supported. |
| `_MODELS[provider][role].REQUEST_TIMEOUT` | Provider request timeout. |
| `_MODELS["vllm"]["_VLLM"].BATCH_SIZE` | Optional texts per embedding/reranking request; `64` when not set. |
| `_MODELS[provider][role].STREAMING_REQ` | Provider streaming default. |
| `_MODELS[provider][role].TRY_FALLBACK_URLS` | Probe fallback endpoint URLs. |
| `_MODELS["ollama"]["_OLLAMA"].OLLAMA_USES_GPU` | Central Ollama LLM generation switch (`False` adds `num_gpu=0` to every Ollama call; `True` omits `num_gpu` and leaves placement to Ollama). vLLM ignores this field; embedding/reranking device selection remains controlled by `USE_CPU`/`EMBEDDER_BITS`. |

Model role and endpoint fields are detailed in the [model reference](CONFIGURATION_REFERENCE.md#-2-config_modelspy--model-definitions).

#### Config_Orchestrator.py

| Field / lookup key | Purpose |
| --- | --- |
| `_ALLOWED_ORCHESTRATION_FLOWS` | Selectable flow names. |
| `_DEFAULT_ORCHESTRATION_FLOW` | Default flow. |
| `_ORCHESTRATION_FLOW_ALIASES` | Legacy flow-name aliases. |
| `_INDEXED_QUERY.language_detection_limit` | Indexed-query language detection limit. |
| `_INDEXED_QUERY.translation_failure_policy` | Indexed-query translation failure handling. |
| `_INDEXED_QUERY.use_alternates` | Enable indexed-query alternates. |
| `_ALLOWED_ORCHESTRATION_QUERY_SOURCES` | Allowed query-source selectors. |
| `_ORCHESTRATION_FLOWS[flow]` | Per-flow query selection, translation, retrieval, reranking, grounding and confidence switches. |
| `_ORCHESTRATION_FLOWS[flow].retrieval_language` | Language of retrieval queries. |
| `_ORCHESTRATION_FLOWS[flow].main_retrieval_query_source` | Main leg query source. |
| `_ORCHESTRATION_FLOWS[flow].secondary_guardrail_query_source` | Secondary leg query source. |
| `_ORCHESTRATION_FLOWS[flow].use_secondary_query` | Enable secondary retrieval leg. |
| `_ORCHESTRATION_FLOWS[flow].use_original_language_vector` | Enable original-language vector leg. |
| `_ORCHESTRATION_FLOWS[flow].shape_indexed_queries` | Shape queries for indexed retrievers. |
| `_ORCHESTRATION_FLOWS[flow].translate_indexed_queries` | Translate indexed queries per language bucket. |
| `_ORCHESTRATION_FLOWS[flow].expand_indexed_queries_with_synonyms` | Expand indexed queries with WordNet synonyms. |
| `_ORCHESTRATION_FLOWS[flow].use_vector_alternates` | Use alternate queries for vector retrieval. |
| `_ORCHESTRATION_FLOWS[flow].use_query_rewrite` | Enable query rewriting. |
| `_ORCHESTRATION_FLOWS[flow].use_keyword_action_splitter` | Splitter default for a flow. |
| `_ORCHESTRATION_FLOWS[flow].use_pronoun_substitution` | Enable pronoun substitution. |
| `_ORCHESTRATION_FLOWS[flow].run_vector` | Enable vector retrieval. |
| `_ORCHESTRATION_FLOWS[flow].run_hyde` | Enable optional hypothetical-passage vector retrieval; defaults to off when omitted. |
| `_ORCHESTRATION_FLOWS[flow].run_bm25` | Enable BM25 retrieval. |
| `_ORCHESTRATION_FLOWS[flow].run_graph` | Enable graph retrieval. |
| `_ORCHESTRATION_FLOWS[flow].run_regex` | Enable regex retrieval. |
| `_ORCHESTRATION_FLOWS[flow].run_rerank` | Reranking default for a flow. |
| `_ORCHESTRATION_FLOWS[flow].reranking_query_source` | Web/unmatched-local scoring query; prepared language queries or split needs take precedence for matching local chunks. |
| `_ORCHESTRATION_FLOWS[flow].run_low_score_fallback` | Enable low-score fallback. |
| `_ORCHESTRATION_FLOWS[flow].run_low_recall_rescue` | Enable low-recall rescue. |
| `_ORCHESTRATION_FLOWS[flow].run_grounding` | Enable answer grounding. |
| `_ORCHESTRATION_FLOWS[flow].confidence_evaluation` | Confidence diagnostics mode. |

See [flow settings](CONFIGURATION_REFERENCE.md#-orchestration-flows-config_orchestratorpy) for the other per-flow fields.

#### Config_RAGChat.py

| Field / lookup key | Purpose |
| --- | --- |
| `_FRIENDLY_NAME` | Chat application identity. |
| `_LOG_DIRECTORY` | Chat log directory. |
| `_QUERY_LOG` | Web query audit log. |
| `_INTENT_FILTER_LOG` | Intent-filter audit log. |
| `_HISTORY_DIRECTORY` | Chat history directory. |
| `_KEY_BERT.TOP_N_FIRST` | First-pass query keyword count. |
| `_KEY_BERT.TOP_N_SECOND` | Second-pass query keyword count. |
| `_CLASSIFICATION_KEYS` | Classification fields used by chat. |
| `_DEFAULT_CHAT_NAME` | Default chat name. |
| `SHOW_CLI_LIKE_ALGO_RESULTS` | Service filter-chain output switch; defaults to `False` here and `True` in service config. |
| `_LOCAL_SERVE_DOCS.port` | Loopback-only CLI document listener port (default `11436`). |
| `_LOCAL_SERVE_DOCS.ttl_seconds` | CLI document lifetime measured from creation. |
| `_LOCAL_SERVE_DOCS.max_total_mb` | CLI in-memory document payload limit. |
| `_LOCAL_SERVE_DOCS.single_use` | Remove a CLI document after its first successful fetch. |

#### Config_RAGChat_Display.py

| Field / lookup key | Purpose |
| --- | --- |
| `TERMINAL_LINE_SIZE.debug` | Terminal width with debug. |
| `TERMINAL_LINE_SIZE.no_debug` | Terminal width without debug. |
| `SINGLE_CHUNK_SCORE_BOOST` | Threshold boost for a local file represented by one candidate chunk. |
| `_MARKED_DOCS_COLORS.highlight` | Marked document highlight color. |
| `_MARKED_DOCS_COLORS.answer_mark` | Marked answer color. |
| `_MARKED_DOCS_COLORS.answer_ansi` | Terminal answer marker color. |

#### Config_RAGChat_Prompts.py

| Field / lookup key | Purpose |
| --- | --- |
| `_PROMPT_CHAT` | General answer prompt. |
| `_PROMPT_KEYWORD_ACTION_ANSWER` | Split-answer instruction template. |
| `_PROMPT_KEYWORD_ACTION_OPERATION` | Split-operation instruction template. |
| `_PROMPT_TOPIC_DETECT` | Topic and rewrite prompt. |
| `_PROMPT_SUBJECT_QUERY_RESOLUTION` | Previous-subject rewrite prompt for modifier follow-ups. |
| `_PROMPT_TOPIC_DETECT_SPLIT_QUESTION` | Rewrite note for an extracted split question. |
| `_PROMPT_TOPIC_DETECT_STRICT_LANGUAGE` / `_PROMPT_TOPIC_DETECT_STRICT_ENGLISH` | Strict output-language rewrite notes. |
| `_PROMPT_TOPIC_DETECT_REFERENCE_CHECK` | Appended reference-resolution check. |
| `_PROMPT_TOPIC_DETECT_GROUP_REFERENCE` | Appended group-reference note (`{reference}`). |

#### Config_RAGChat_Rewrite.py

| Field / lookup key | Purpose |
| --- | --- |
| `_QUERY_REWRITE.mode` | Select the query rewrite mode, or `off`. |
| `_QUERY_REWRITE.topic_confidence_threshold` | Topic confidence gate. |
| `_QUERY_REWRITE.meta_descriptors` | Clarification guard terms. |
| `_QUERY_REWRITE.TRANSLATION_BACKEND` | Query translation backend. |
| `_QUERY_REWRITE.LLM_PARAM` | Rewrite model sampling and token options. |
| `_QUERY_REWRITE.LLM_PARAM.temperature` | Rewrite sampling temperature. |
| `_QUERY_REWRITE.LLM_PARAM.top_k` | Rewrite top-k sampling. |
| `_QUERY_REWRITE.LLM_PARAM.top_p` | Rewrite nucleus sampling. |
| `_QUERY_REWRITE.LLM_PARAM.num_predict` | Rewrite output-token limit. |
| `_REFERENT_RESOLUTION.confidence_threshold` | Minimum exclusive score for a referent. |
| `_REFERENT_RESOLUTION.ambiguity_margin` | Required lead over the next compatible referent. |
| `_REFERENT_RESOLUTION.weights.topic_continuity` | Topic-continuity weight. |
| `_REFERENT_RESOLUTION.weights.recency` | Recency weight. |
| `_REFERENT_RESOLUTION.weights.grammar` | Grammatical-prominence weight. |
| `_REFERENT_RESOLUTION.weights.semantic_compatibility` | Candidate compatibility weight. |
| `_REFERENT_RESOLUTION.weights.frequency` | Mention-frequency weight. |
| `_PROMPT_QUERY_EXPAND` | Multi-query expansion prompt. |
| `_MULTI_QUERY.enabled` | Enable multi-query expansion. |
| `_MULTI_QUERY.num_variants` | Alternate-query count. |
| `_MULTI_QUERY.LLM_PARAM` | Expansion model sampling, token and streaming options. |
| `_MULTI_QUERY.LLM_PARAM.temperature` | Expansion sampling temperature. |
| `_MULTI_QUERY.LLM_PARAM.top_k` | Expansion top-k sampling. |
| `_MULTI_QUERY.LLM_PARAM.top_p` | Expansion nucleus sampling. |
| `_MULTI_QUERY.LLM_PARAM.num_predict` | Expansion output-token limit. |
| `_MULTI_QUERY.LLM_PARAM.streaming` | Expansion streaming. |
| `_CHUNK_DEDUP.enabled` | Enable near-duplicate removal. |
| `_CHUNK_DEDUP.threshold` | Near-duplicate similarity threshold. |
| `_CHUNK_DEDUP.include_web_chunks` | Include web chunks in deduplication. |
| `_RERANK_LOW_SCORE_FALLBACK.enabled` | Enable fallback when reranking finds no qualifying local chunks. |

#### Config_RAGChat_Strategies.py

| Field / lookup key | Purpose |
| --- | --- |
| `_ALLOWED_STRATEGIES` | Selectable retrieval strategies. |
| `_ACTIVE_CHUNK_SELECT_STRATEGY` | Default strategy. |
| `_ALLOWED_RETRIEVE_MODES` | Valid internal retrieval modes. |
| `_STRATEGIES[strategy].final_chunks_to_llm` | Maximum selected context chunks. |
| `_STRATEGIES[strategy].retriever_k` | Candidate count per retriever. |
| `_STRATEGIES[strategy].threshold` | Rerank score floor. |
| `_STRATEGIES[strategy].max_output_tokens` | Generation output limit. |
| `_STRATEGIES[strategy].temperature` | Generation temperature. |
| `_STRATEGIES[strategy].top_k` | Generation top-k sampling. |
| `_STRATEGIES[strategy].top_p` | Generation nucleus sampling. |
| `_STRATEGIES[strategy].vector_weight` | Vector fusion weight. |
| `_STRATEGIES[strategy].hyde_weight` | HyDE fusion weight; zero skips generation and search. |
| `_STRATEGIES[strategy].bm25_weight` | BM25 fusion weight. |
| `_STRATEGIES[strategy].graph_weight` | Graph fusion weight. |
| `_STRATEGIES[strategy].regex_weight` | Regex fusion weight. |
| `_STRATEGIES[strategy].web_weight` | Web fusion weight. |
| `_STRATEGIES[strategy].filelim` | Per-file chunk cap. |
| `_STRATEGIES[strategy].use_chat_context` | Include chat history. |
| `_STRATEGIES[strategy].turns` | Stored turns before pruning. |
| `_STRATEGIES[strategy].prune_batch` | Entries joined per prune. |
| `_STRATEGIES[strategy].max_history_turns` | Recent turns sent to rewriter. |

#### Config_RAGChatService.py

Answer prompts are inherited from
`Config_RAGChat_Prompts.py` so CLI and service use the same generation instructions.
Grounding also runs through the shared `Chatter` / `Grounder` pipeline.

| Field / lookup key | Purpose |
| --- | --- |
| `_FRIENDLY_NAME` | Service application identity. |
| `_LOG_DIRECTORY` | Service log directory. |
| `_QUERY_LOG` | Web query audit log. |
| `_INTENT_FILTER_LOG` | Intent-filter audit log. |
| `_SERVICE_RESOURCES_DIR` | Static service assets directory. |
| `OPENWEBUI_THREAD_POOL_WORKERS` | Service worker pool size. |
| `SHOW_CLI_LIKE_ALGO_RESULTS` | Append algorithm results to service answers. |
| `_SERVE_DOCS.cors_origins` | Allowed document-serving origins. |
| `_SERVE_DOCS.ttl_seconds` | Document token lifetime. |
| `_SERVE_DOCS.max_total_mb` | In-memory document store limit. |
| `_SERVE_DOCS.single_use` | Single-use document tokens. |
| `_SERVE_DOCS.public_base_url` | Public document link base URL. |

#### Config_RAGLoad.py

| Field / lookup key | Purpose |
| --- | --- |
| `_FRIENDLY_NAME` | Ingestion application identity. |
| `_LOG_DIRECTORY` | Ingestion log directory. |
| `LOAD_FROM_CLASSIFY_CSV` | Load only documents selected from classification CSV. |
| `CLASSIFY_CSV_QUERY` | Classification CSV filter query. |
| `PROCESS_IF_UNCHANGED` | Reprocess unchanged documents. |
| `SHOW_EXTRACTED_METADATA` | Display extracted metadata. |
| `_SEPARATORS` | Recursive text separators. |
| `_CLASSIFICATION_KEYS` | Classification fields for ingestion. |
| `_KEY_BERT.TOP_N_FIRST` | First-pass indexing keyword count. |
| `_KEY_BERT.TOP_N_SECOND` | Second-pass indexing keyword count. |

#### Config_WebSearch.py

| Field / lookup key | Purpose |
| --- | --- |
| `_OPENWEB_UI_WEBSEARCH` | Default OpenWebUI web-search opt-in. |
| `_WEB_SEARCH.backend` | Search provider. |
| `_WEB_SEARCH.api_key` | Provider API key. |
| `_WEB_SEARCH.max_results` | Default result limit. |
| `_WEB_SEARCH.max_query_length` | Maximum search query length. |
| `_WEB_SEARCH.block_on_injection` | Block detected injection patterns. |
| `_WEB_SEARCH.default_web_weight` | Default web fusion weight. |
| `_WEB_SEARCH.bm25_pre_filter` | BM25 prefilter settings. |
| `_WEB_SEARCH.cosine_pre_filter` | Cosine prefilter settings. |
| `_WEB_SEARCH.rerank_threshold` | Web rerank threshold. |
| `WEB_SEARCH_INTENT_EXTENSIONS.entity_extensions` | Entity keyword extensions. |
| `WEB_SEARCH_INTENT_EXTENSIONS.entity_categories_extra` | Additional intent categories. |
| `WEB_SEARCH_INTENT_EXTENSIONS.threshold_overrides` | Intent threshold overrides. |

### 🌍 Add and install a new language

`Config_Languages.py` is a re-export facade, not the file to edit. `Config_Languages_Catalog.py` owns `_ACTIVE_LANGUAGES` and `_ARGOS_DEFINITIONS.ARGOS_LANGUAGES`; `Config_Languages_Retrievers.py` owns `_SPACY_MODELS_BY_ACTIVE_LANGUAGE`. For local indexed retrieval, orchestration discovers corpus language buckets and routes BM25/Graph/Regex across active-and-present buckets (query-relevant first) to preserve multilingual coverage. Optional HyDE reuses these buckets for translated passage searches only when indexed shaping and translation are enabled; its primary vector search is separate. Unsupported document languages follow `UNSUPPORTED_LANGUAGE_ACTION` in `Config_Global.py`.

Use the strict script-managed flow below.

1. Edit `src/Configuration/Config_Languages_Catalog.py` and add the language code to `_ACTIVE_LANGUAGES`.

2. In the same file, add matching Argos pairs in `_ARGOS_DEFINITIONS["ARGOS_LANGUAGES"]`. Argos packages are one-way, so in most cases you need both `X -> en` (query normalization) and `en -> X` (banlist localization).

3. In `src/Configuration/Config_Languages_Retrievers.py`, add the spaCy model package for the same language code in `_SPACY_MODELS_BY_ACTIVE_LANGUAGE`.

4. Install/update runtime resources:

```bash
python src/Scripts/ArgosTranslatePackages.py install
python src/Scripts/SpacyLanguageModels.py install
```

5. Verify what is installed:

```bash
python src/Scripts/ArgosTranslatePackages.py
python src/Scripts/SpacyLanguageModels.py
```

Running these scripts without arguments shows status.

There are no legacy runtime toggles for automatic Argos or spaCy downloads. If consent metadata is stale or missing, startup fails fast and asks you to run these scripts.

### 🔩 Model Implementation Selectors

`Config_Models.py` uses a two-level lookup to resolve model configurations. One top-level `_ACTIVE_*` variable per model *role* selects which *implementation* (impl) to use:

```python
_ACTIVE_LLM_CHK            = "llama_guard"           # llama_guard, llama, mistral, qwen2_5_7b_instruct
_ACTIVE_LLM                = "qwen2_5_14b_instruct"  # qwen2_5_14b_instruct, qwen2_5_7b_instruct, mistral, llama
_ACTIVE_LLM_REWRITE_PROMPT = "qwen2_5_7b_instruct"   # qwen2_5_7b_instruct, mistral, llama
_ACTIVE_LLM_JUDGE          = "qwen2_5_7b_instruct"   # qwen2_5_7b_instruct, qwen2_5_14b_instruct, qwen2_5_1_5b_instruct
_ACTIVE_EMBED              = "bge_m3"                # bge_m3, snowflake
_ACTIVE_CROSS              = "bge_reranker"          # bge_reranker, mmarco
_ACTIVE_ENDPOINT           = "vllm"                  # ollama, vllm
```

The service entries `_MODELS["openwebui"]["_OPENWEBUI"]` and `_MODELS["ragchatservice"]["_RAGCHATSERVICE"]` have no selector; they are fixed and always in use.

At runtime the framework resolves a role via `_MODELS[<impl>][<role>]`. For example, with `_ACTIVE_LLM = "qwen2_5_14b_instruct"` the LLM configuration is read from `_MODELS["qwen2_5_14b_instruct"]["_LLM"]`.

To switch models, change the impl value to another key that carries a matching role entry in `_MODELS` (the allowed values are listed in the inline comments above).

### 🧩 Extraction & KeyBERT Variant Configuration

`Config_DocClassify.py` organises the LLM extraction parameters and the
KeyBERT keyword-extraction parameters into **named variants** (`STRICT`,
`BALANCED`, `RECALL`).  Two independent selector keys control which variant
is active at runtime:

| Selector Key | Controls | Default used in this repository |
| --- | --- | --- |
| `_ACTIVE_EXTRACTION_CONFIG` | `_EXTRACTION_MODEL_PARAMS` (temperature, top-k, top-p sent to the extraction LLM) | `"STRICT"` |
| `_ACTIVE_KEYBERT_CONFIG` | `_KEY_BERT` (TOP\_N, n-gram ranges for the two-pass KeyBERT extraction) | `"STRICT"` |

Because the selectors are independent you can mix and match, e.g. use a
`STRICT` extraction LLM with a `BALANCED` KeyBERT pass to widen keyword
coverage while keeping the LLM deterministic.

#### Variant summary

| Variant | Extraction LLM | KeyBERT |
| --- | --- | --- |
| `STRICT` | `temperature=0.0`, `top_k=1`, `top_p=1.0` — near-greedy, maximum determinism | `TOP_N_FIRST=60`, `TOP_N_SECOND=30`, `NGRAM_PASS1=(1,4)` — minimal noise |
| `BALANCED` | `temperature=0.0`, `top_k=10`, `top_p=0.85` — small candidate pool, less brittle | `TOP_N_FIRST=80`, `TOP_N_SECOND=50`, `NGRAM_PASS1=(1,5)` — moderate coverage |
| `RECALL` | `temperature=0.1`, `top_k=40`, `top_p=0.92` — wider sampling, still conservative | `TOP_N_FIRST=150`, `TOP_N_SECOND=100`, `NGRAM_PASS1=(1,6)` — maximum recall |

#### Consumer code

At startup each consumer reads the active variant name once and resolves
parameters via dot-notation, e.g.
`Config().get("_EXTRACTION_MODEL_PARAMS.STRICT.TEMPERATURE_EXT")`.

| Consumer | Uses extraction config | Uses KeyBERT config |
| --- | --- | --- |
| `ClassifyStrategy.py` | Yes (`TEMPERATURE_EXT`, `TOP_K_EXT`, `TOP_P_EXT`) | Yes (`TOP_N_FIRST`, `TOP_N_SECOND`) |
| `AIHelpers.py` | No | Yes (`TOP_N_FIRST`, `TOP_N_SECOND`) — falls back to flat layout when no variant is defined (e.g. RAGChat) |
| `ClassifyHelper.py` | No | Yes (`NGRAM_PASS1`, `NGRAM_PASS2`) |

> **Note:** `Config_RAGChat.py` keeps a flat `_KEY_BERT` dict (no variant
> nesting) and does not define either selector key.  `AIHelpers.py`
> detects this automatically and falls back to the flat layout.

### 🗂️ Selector Pattern Overview

Several configuration files use a **selector + variant dictionary** pattern:
a top-level selector variable chooses the active slot from a nested dictionary
of named parameter sets. This allows switching between pre-defined
configurations by changing a single value.

Config files using the pattern:

| Config file | Selector variable | Dictionary | Variants (default **bold**) | Purpose |
| --- | --- | --- | --- | --- |
| `Config_Models.py` | `_ACTIVE_LLM`, `_ACTIVE_LLM_CHK`, `_ACTIVE_LLM_REWRITE_PROMPT`, `_ACTIVE_EMBED`, `_ACTIVE_LLM_JUDGE`, `_ACTIVE_CROSS`, `_ACTIVE_ENDPOINT` | `_MODELS[<impl>][<role>]` | see [Model Implementation Selectors](#-model-implementation-selectors) | Model selection per role |
| `Config_Load_Retrievers.py` | `_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG` | `_CHROMA_EMBED_AND_RETRIEVE_PARAMS` | **`THOROUGH`**, `COMPACT` | HNSW neighbor counts |
| `Config_Load_Chunkers.py` | `_ACTIVE_CHUNKER_CONFIG` | `_CHUNK_STRATEGY` | **`DETAILED`**, `FAST` | Chunker strategy profile and per-file-type routing (see [Chunking Architecture](#-chunking-architecture)) |
| `Config_DocClassify.py` | `_ACTIVE_EXTRACTION_CONFIG` | `_EXTRACTION_MODEL_PARAMS` | **`STRICT`**, `BALANCED`, `RECALL` | LLM sampling (temperature, top-k, top-p) |
| `Config_DocClassify.py` | `_ACTIVE_KEYBERT_CONFIG` | `_KEY_BERT` | **`STRICT`**, `BALANCED`, `RECALL` | KeyBERT two-pass keyword extraction |
| `Config_Banned_Detection.py` | `_ACTIVE_DETECTION_CONFIG` | `_BANNED_DETECT` | **`STRICT_DETECT_CONFIG`** | Detection pipeline thresholds per app |
| `Config_Banned_Content.py` | `_ACTIVE_BANNED_CONFIG` | (named dict) | **`_STRICT_BANNED`** | Banned keyword lists |
| `Config_Banned_Content.py` | `_ACTIVE_MASKING_CONFIG` | (named dict) | **`_STRICT_MASKING_REGEXES`** | Masking regex rules |
| `Config_RAGChat_Strategies.py` | `_ACTIVE_CHUNK_SELECT_STRATEGY` | `_STRATEGIES` | `NARROW`, `BALANCED_FILE_CAP`, `WIDE`, `ULTRA_WIDE`, **`DEFAULT`** | Retrieval strategy profiles |

At runtime, consumers read the selector once and resolve parameters via
dot-notation, e.g.
(switching the chroma variant requires dropping and reloading the collection
because HNSW parameters are immutable after creation):

```python
active = cfg.get_str("_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG")   # → "THOROUGH"
cfg.get_int(f"_CHROMA_EMBED_AND_RETRIEVE_PARAMS.{active}.NEIGHBORS_RETRIEVE")  # → 512
```

Helper methods in `Helpers.py` encapsulate this lookup for frequently used
selectors (`get_chroma_config_slot`, `get_compliance_config_slot`,
`_get_keybert_config`).

### Strategy Selection Pattern

RAG-LCC uses a consistent two-level **selector → profile → parameters**
pattern throughout its configuration system.  The same structure applies
across all config files:

1. **A selector variable** (prefixed `_ACTIVE`) holds the name of the active
   profile, e.g. `_ACTIVE_CHUNKER_CONFIG = "DETAILED"` selects the
   detailed mode; `"FAST"` selects the fast mode.
2. **A companion dictionary** maps profile names to parameter sets,
   e.g. `_CHUNK_STRATEGY["DETAILED"]` contains per-file-type chunker
   routing, while `_CHUNK_STRATEGY["FAST"]` maps everything to
   `RECURSIVE`.
3. At runtime the code reads the selector once and resolves the matching
   sub-dict.  Callers never hard-code a profile name.

```text
┌──────────────────────────────┐       ┌──────────────────────────────────┐
│  Selector variable           │       │  Companion dictionary            │
│  _ACTIVE_CHUNKER_CONFIG      │──────>│  _CHUNK_STRATEGY["DETAILED"]     │
│  = "DETAILED"                │       │  _CHUNK_STRATEGY["FAST"]         │
└──────────────────────────────┘       └──────────────────────────────────┘
```

The pattern is applied in three flavours across the codebase:

| Flavour | Selector example | Dictionary | Where resolved |
| --- | --- | --- | --- |
| **Flat profile** | `_ACTIVE_CHUNK_SELECT_STRATEGY` | `_STRATEGIES` | `QueryParts`, `RAGChat`, `ChatCompletionHandler` |
| **Nested profile with file-type routing** | `_ACTIVE_CHUNKER_CONFIG` | `_CHUNK_STRATEGY` | `DocumentIngestionStrategy.__init__` + `_resolve_chunker_for_file` |
| **Model impl lookup** | `_ACTIVE_LLM`, `_ACTIVE_LLM_CHK`, `_ACTIVE_LLM_REWRITE_PROMPT`, `_ACTIVE_EMBED`, … | `_MODELS[<impl>][<role>]` | `Helpers.get_model_args` (adds `_ACTIVE` prefix automatically) |

For model selectors, callers pass the **role** name (e.g. `"_EMBED"`) to
`get_model_args()`.  The method prepends `_ACTIVE` to derive the selector
key (`_ACTIVE_EMBED`), reads the impl value (`"bge_m3"`), then navigates
`_MODELS["bge_m3"]["_EMBED"]` to return the full parameter dict.

### 🔌 Endpoint Fallback Mechanism

When RAG-LCC starts, it verifies that the configured LLM backend (Ollama or vLLM) is reachable in two stages:

1. **Early startup probe** — `StartupCommons.common_start()` probes the endpoint immediately after the startup banner, before any model or pipeline is loaded. If the endpoint cannot be reached, `LocalLLMEndpointNotAvailable` is raised and the application exits cleanly. Probe behaviour is controlled by `TRY_FALLBACK_URLS` in the endpoint's config block (see below).

2. **Pipeline probe** — `Informer.inform()` runs the same fallback logic later in the startup sequence (per application) for OpenWebUI and as a secondary check for Ollama/vLLM.

### 🎯 Fallback Logic

The fallback mechanism is implemented in `Helpers.find_provider_url()` and used by:

- `StartupCommons.common_start()` — early probe for Ollama and vLLM (when `TRY_FALLBACK_URLS=True`)
- `Informer._check_ollama_is_running()` — probes Ollama (default port 11434)
- `Informer._check_vllm_is_running()` — probes vLLM (default port 4000)
- `Informer._check_openwebui_is_running()` — probes OpenWebUI (default port 8080)

### 🔀 `TRY_FALLBACK_URLS` — per-endpoint probe mode

Each model endpoint block in `Config_Models.py` exposes a `TRY_FALLBACK_URLS` flag that controls how the early startup probe behaves. Probing uses the URL selected by `CONNECTION.USE_TLS` and applies `CONNECTION.HTTPS.CERT_CHECK` for HTTPS:

| Value | Behaviour |
| --- | --- |
| `True` *(default)* | Tries up to 6 candidate URLs in the fallback sequence (see below). An orange *"Trying next: \<url\>"* warning is emitted after each failure. |
| `False` | Probes only the selected HTTP/HTTPS URL once. If it fails the error is shown immediately and the app exits — no fallback attempts. Recommended when the endpoint host is fixed. |

### 📋 Six-Step Candidate Sequence

Given the URL selected in `CONNECTION.HTTP.BASE_URL` or `CONNECTION.HTTPS.BASE_URL` (e.g., `http://host.docker.internal:11434/api/generate`), the system:

1. **Extracts** the selected scheme, host, and port (e.g., `http`, `host.docker.internal`, `11434`)
2. **Builds up to 6 candidate roots** in the following order:
   1. **Configured host + configured port**
   2. **localhost + configured port**
   3. **127.0.0.1 + configured port**
   4. **host.docker.internal + configured port**
   5. **localhost + transport default port** (if different; e.g., vLLM HTTP `4000` or HTTPS `4001`)
   6. **host.docker.internal + transport default port** (if different)
   
   Each candidate retains the configured HTTP/HTTPS scheme; TLS probing does not silently downgrade to HTTP.
3. **Deduplicates** candidates — if the configured host is already `localhost`, no duplicate entry is added
4. **Probes each candidate** in order using `requests.get()` with a 2-second timeout
5. **Returns the first successful URL** (scheme + host + port + generate path) or `None` if all attempts fail
6. **Logs every attempt** — "OK" in info blue; on failure logs "→ failed" then an orange *"Trying next: \<url\>"* warning (omitted after the last candidate)

### 🔄 Runtime Behavior

**On successful probe / fallback:**

- The effective URL is **written back** to the selected HTTP or HTTPS connection URL in memory via `Config.set(..., force=True)`
- A **yellow warning** is emitted: *"Configured endpoint unavailable; using fallback endpoint: ..."*
- The application proceeds normally with the fallback endpoint

**On complete failure:**

- A **red error message** is logged with instructions to start the backend or update the config
- `LocalLLMEndpointNotAvailable` is raised (early startup probe) or `OllamaNotRunning` / `VllmNotRunning` (pipeline probe)
- The application exits

### 🐳 Common Use Cases

| Scenario | Selected connection URL | Successful Candidate |
| --- | --- | --- |
| **RAG-LCC and Ollama both on host** | `http://host.docker.internal:11434/...` | `http://localhost:11434/...` (candidate #2) |
| **RAG-LCC in Docker, Ollama on host** | `http://localhost:11434/...` | `http://host.docker.internal:11434/...` (candidate #4) |
| **Wrong vLLM port, HTTP** | `http://localhost:9000/v1/...` (vLLM on 4000) | `http://localhost:4000/v1/...` (candidate #5) |
| **Configured HTTPS URL is correct** | `https://models.example:4001/v1/...` | `https://models.example:4001/v1/...` (candidate #1) |
| **Fixed remote IP** | `http://192.168.1.99:11434/...` | set `TRY_FALLBACK_URLS=False` — probe once, fail fast |

### 🔧 Implementation Details

- **Configured port extraction:** Uses `urlparse()` to parse the selected connection URL and extract `hostname` and `port`
- **Default ports:** Ollama HTTP/HTTPS: 11434/11444; vLLM HTTP/HTTPS: 4000/4001; OpenWebUI: 8080
- **Probe vs. Generate paths:** Probe path is a health/status endpoint (e.g., `/api/tags` for Ollama, `/v1/models` for vLLM, `/` for OpenWebUI); generate path is the actual endpoint used for inference (e.g., `/api/generate` for Ollama)
- **Thread-safe:** Each probe is a synchronous HTTP request; no parallel probing
- **Timeout:** Hard-coded 2-second timeout per candidate
- **Headers:** Authentication headers are forwarded to the probe request when applicable

See also: [Inference Endpoint Provider Metadata](CONFIGURATION_REFERENCE.md#ℹ%EF%B8%8F-inference-endpoint-provider-metadata) for HTTP/HTTPS connection configuration examples.

## 🛡️ Compliance Chain

### 📦 Processing Layers

RAG-LCC applies checks in three sequential stages:

**Layer 1: Text Masking** (Applied after extraction)

- Character-level masking of configured patterns
- Runs for all document types in all applications
- Downstream processing works on the masked copy of the text
- Does not guarantee removal of all obfuscation techniques

**Layer 2: Algorithm Checks** (Configurable keyword/phrase detection)

- Multiple detection algorithms run according to configuration
- Each has individually configurable thresholds
- Consensus rules determine the combined result
- Results depend entirely on keyword lists and threshold settings supplied by the operator

**Layer 3: Prompt Check** (Optional LLM-based check)

- Sends text to a configured LLM for additional screening
- Only executes when algorithm checks produce no flag (configurable)
- Subject to all limitations of the underlying LLM
- Higher latency; output depends on model behaviour

### 🔄 Execution Sequence by Application

**RAGLoad & DocClassify**:

```text
Extract → Normalize → MASK (masked copy used downstream)
                          ↓
                    Algorithm Checks (fast)
                          ↓
                  Algos detect issue? → YES → Block/Flag
                          ↓ NO
                  Prompt Check (if enabled)
                          ↓
                  Prompt detects issue? → YES → Block/Flag
                          ↓ NO
                  Continue to embedding/classification
```

**RAGChat**:

```text
PROMPT VALIDATION PHASE:
  User Query → Algorithm Checks → Algos Fire? → YES: Block
                                         ↓ NO
                              Prompt Check → Fires? → YES: Block
                                         ↓ NO
                              Proceed with retrieval

RETRIEVAL PHASE:
  Search masked documents → Retrieve → Re-rank

GENERATION & RESPONSE VALIDATION PHASE:
  LLM generates response
                     ↓
          Algorithm Checks on Response ← Output validation layer
                     ↓
          Algos detect issue? → YES: Redact/mask response
                     ↓ NO
              Return response to user
```

### 📝 Design Notes

1. **Normalization then masking**: Extracted text is normalized first, then masked; the masked copy is used downstream.
2. **Algorithms are deterministic**: Results depend on the configured keyword lists and thresholds.
3. **Prompt check is a supplementary step**: It runs only when algorithm checks produce no flag, and is subject to the limitations of the chosen LLM.
4. **Response checking is optional**: Applies algorithm checks to LLM output before returning it to the caller.
5. **No guarantee of completeness**: None of these layers guarantee that all violations will be detected.

### ⚙️ Configuring the Chain

- **Control algorithm strictness**: Adjust individual thresholds in `Config_Banned_Detection.py`
- **Set consensus rules**: Configure which algorithms must agree for blocking
- **Enable/disable prompt check**: Balance between latency and coverage
- **Chain is OR-based**: If ANY check detects issue, content is flagged

### 📖 WordNet Synonym Expansion (Optional)

When enabled (`_WORDNET.ENABLED = True` **and** `_WORDNET.SCORERS_ENABLED = True` in `Config_Languages_Normalization.py`, re-exported by `Config_Languages.py`), the banned‑word list used by the compliance scorers is expanded with English synonyms from [NLTK WordNet](https://wordnet.princeton.edu/) before translation and detection.
This is handled by `Algos/Synonyms.py` (singleton, lazy‑loaded, cached).

**Which algorithms receive the expanded list:**

| Algorithm | Uses expanded list? | Reason |
| ----------- | -------------------- | ------- |
| RegexScorer | Yes (if `SCORERS_ENABLED`) | Strict `\b` matching only fires on exact words; synonyms give it new targets. |
| JaccardScorer | Yes (if `SCORERS_ENABLED`) | Character n‑gram overlap misses semantic synonyms; expansion fills the gap. |
| BM25Scorer | Yes (if `SCORERS_ENABLED`) | Pure term‑frequency scorer — cannot match words absent from the list. |
| KeyBertScorer | **No** | Embedding similarity already captures semantic neighbours; expansion would be redundant. |
| LevenshteinScorer | Indirect | Post‑processes RegexScorer output, so it automatically benefits from Regex's expanded list. |
| Masker | No | Pattern‑based (credit cards, SSNs, etc.), not driven by the banned‑word list. |

**Expansion flow (runs once at scorer initialisation):**

```text
Banned list (English)  ───▶  Synonyms.expand()  ───▶  Expanded list
    ~70 phrases             │                        ~70-140 phrases
                            │
                   WordNet lookup (DEPTH=1)
                   POS_FILTER (noun + verb)
                   MAX_SYNONYMS_PER_PHRASE (1)
                   Stoplist exclusion
                   Deduplication
```

The expanded list is then passed through the existing translation pipeline (`SharedHelpers.get_banlist_for_language`) so synonyms are also translated to the document language when applicable.

**Explosion control:** Depth cap, per‑phrase synonym cap, POS filtering, and a configurable stoplist prevent the list from growing unboundedly.

**Graceful degradation:** If NLTK or the WordNet corpus is not installed, an orange warning is printed and the original (unexpanded) list is used — no functionality is lost.

For installation and configuration details see [INSTALL § 8a](INSTALL.md#-8a-nltk-wordnet-synonyms-optional--bannedword-expansion).

## 🧮 Detection Algorithm Architecture

Configured algorithms work for compliance checking:

Config slot template used by scorers:

- `f"{compliance_slot}.PIPELINE.<Algo>.<Key>"` where `compliance_slot` is stage/app dependent
- Typical resolved slots include pipeline checks (e.g., `...RAGLoad.PIPELINE_CHECK`, `...RAGChat.PIPELINE_CHECK`) and chat prompt checks (`...RAGChat.PROMPT_CHECK`)

### 🔍 Regex Detector (`RegexScorer.py`)

- Two-step matching: strict word-boundary match is attempted first; if it misses and `FUZZY_REGEX_EVAL_AFTER_HARD` is `True`, a fuzzy anchored pattern match is tried as fallback
- Strict match assigns `SOFT_SCORE_HARD` (default used in this repository 1.0); fuzzy-only match assigns `SOFT_SCORE_FUZZY` (default used in this repository 0.75) — this lets the consensus layer distinguish high-confidence exact hits from approximate ones
- Setting `FUZZY_REGEX_EVAL_AFTER_HARD` to `False` disables the fuzzy step entirely, so only exact word-boundary matches produce a score
- Fast and memory-efficient; suitable for known patterns
- RegexScorer internally calls LevenshteinScorer; their scores and thresholds are merged into a single combined result so that two similar algorithms do not carry disproportionate weight in the consensus vote
- Config slot hints: `Regex.THRESHOLD`, `Regex.THRESHOLD_MIN`, `Regex.SOFT_SCORE_HARD`, `Regex.SOFT_SCORE_FUZZY`, `Regex.FUZZY_REGEX_EVAL_AFTER_HARD`, `Regex.WINDOW_MAX_CHARS`, `Regex.PREFIX_SUFFIX_LEN`, `Regex.SEPARATOR_CLASS`

### 🧩 Jaccard Scorer (`JaccardScorer.py`)

- Token-based similarity (Jaccard index)
- Containment scoring
- Character n-gram similarity
- Good for word-level variations
- Config slot hints: `Jaccard.THRESHOLD`, `Jaccard.THRESHOLD_MIN`, `Jaccard.CHAR_NGRAM_RANGE`

### 📏 Cosine Similarity Detector (`CosineScorer.py`)

- SBERT embeddings (Snowflake Arctic-embed default used in this repository)
- Semantic similarity matching
- Captures meaning beyond exact surface forms
- Configurable similarity threshold for experimentation
- CosineScorer and KeyBertScorer produce very similar results. This is why CosineScorer is not activated in the provided example configuration
- Config slot hints: `Cosine.THRESHOLD`, `Cosine.THRESHOLD_MIN`

### 🔑 KeyBERT Detector (`KeyBertScorer.py`)

- Keyword extraction using SBERT embeddings
- Deterministic phrase ordering for stable results
- OrderedDict caching for consistent index mapping
- Frozen phrase matrix for batch matching
- Two-pass keyword extraction: broad first pass, refined second pass
- Configurable n-gram ranges
- Config slot hints: `Keybert.THRESHOLD`, `Keybert.THRESHOLD_MIN`, `Keybert.TOP_K`

### 📏 Levenshtein Distance (`LevenshteinScorer.py`)

- Edit distance calculation
- Typo and obfuscation detection
- Captures character-level variations
- Config slot hints: `Regex.Levenshtein.THRESHOLD` (nested under Regex pipeline settings)

### 📊 BM25 Scorer (`BM25Scorer.py`)

- Probabilistic relevance scoring between input text and banned phrases using BM25
- Language-aware banlist preparation with cached token frequencies, IDF, and average phrase length
- Configurable BM25 parameters (`TERM_FREQ_SATURATION`, `LENGTH_NORMALIZATION`)
- Overlap and raw-score gating (`MIN_OVERLAP`, `MIN_RAW_SCORE`) before normalization
- Percentile-based score normalization (`NORM_PERCENTILE`) to produce stable `[0,1]` scores for thresholding
- Config slot hints: `BM25.THRESHOLD`, `BM25.THRESHOLD_MIN`, `BM25.TERM_FREQ_SATURATION`, `BM25.LENGTH_NORMALIZATION`, `BM25.MIN_OVERLAP`, `BM25.MIN_RAW_SCORE`, `BM25.NORM_PERCENTILE`

### 🎭 Masking (`Masker.py`)

- Masking is done at document extraction and, although RAGChat works with the already masked chunks ingested into ChromaDB, also on prompt replies
- The masker is regex-based

### 🔤 Unicode normalisation (`UnicodeNormalizer.py`)

- Leet-speak/confusable normalization is applied on input extraction for a canonical text form.

### 🛡️ Prompt Check (`AIHelpers.check_prompt_with_llm_guard`)

- Optional LLM-based screening that sends the user prompt (or document text) to a dedicated compliance model
- Only executes when algorithm checks produce no flag — acts as a supplementary safety net
- The compliance model is selected via `_ACTIVE_LLM_CHK` in `Config_Models.py` (`llama_guard` default; `llama` and `mistral` also available)
- Each application defines its own `PROMPT_CHECK` block inside `_BANNED_DETECT` (`Config_Banned_Detection.py`):

| Application | `Check` | `LLM_PARAM` | Own `PIPELINE`? |
| --- | --- | --- | --- |
| RAGLoad | `False` | — | No |
| RAGChat / RAGChatService | `True` | `temperature=0, top_k=1, top_p=1` | Yes (consensus 2/3) |
| DocClassify | `True` | `temperature=0.1, top_k=20, top_p=0.8` | Yes (consensus 4/4) |

- When `PROMPT_CHECK` has its own `PIPELINE`, the same algorithm suite (Regex, Jaccard, BM25, KeyBERT) runs on the prompt text **before** the LLM call — if any algorithm flags the prompt, the LLM check is skipped and the prompt is blocked directly
- Higher latency than algorithm-only checks; output depends on model behaviour
- Subject to all limitations of the underlying LLM

### 📤 Response Validation

- After the LLM generates a response, algorithm checks run on the output text before it is returned to the caller
- Uses the `PIPELINE_CHECK` configuration for the active application
- If algorithms detect an issue, the response is redacted/masked
- This layer is separate from prompt-side checks and applies only to RAGChat / RAGChatService

### 🤝 Consensus Scoring & Experimentation

All configured algorithms run for a given phrase; results are combined using **depth** and **breadth** consensus metrics:

#### Depth: Strength of Individual Detection

**Depth** measures how many distinct algorithms **passed their individual thresholds** for a chunk.

- Each algorithm has a per-algorithm primary threshold (`PIPELINE.<algo>.THRESHOLD` in the per-app detection profile, e.g. `PIPELINE.Regex.THRESHOLD`)
- A result **counts toward depth** only if `score >= THRESHOLD`
- Depth is the count of unique algorithms meeting this criterion
- **Use case**: Require higher confidence by mandating multiple independent algorithms agree at strong confidence levels

**Config parameter**: `REQUIRED_ALGOS_ABOVE_THRESHOLD` (e.g., `2` = at least 2 algos must pass their thresholds)

#### Breadth: Coverage of Detection

**Breadth** measures how many distinct algorithms **produced a score above `THRESHOLD_MIN`** for a phrase, regardless of whether that score exceeds the algorithm's primary `THRESHOLD`.

- Each algorithm already discards scores below its `THRESHOLD_MIN` (noise floor) before results reach the consensus stage
- A result **counts toward breadth** if it survived the `THRESHOLD_MIN` gate (i.e. `score >= THRESHOLD_MIN`)
- Breadth is the count of unique algorithms reporting a hit for a given phrase
- **Use case**: Catch variations by requiring multiple algos to detect something, even if each individual signal is below the primary threshold

**Config parameter**: `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE` (e.g., `2` = at least 2 algos must report scores above their noise floor)

#### Consensus Rule

A chunk is flagged for human review when the following conditions are met according to the configured rules:

```Python
(depth_algo_count >= REQUIRED_ALGOS_ABOVE_THRESHOLD)
    OR
(any_phrase_breadth_count >= REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE)
```

This means:

- **Depth-driven**: Multiple algorithms all confident → flag
- **Breadth-driven**: Multiple algorithms all detecting something (weak or strong) → flag
- **OR logic**: Either condition triggers

#### Examples

| Config | Behavior | Use Case |
| -------- | ---------- | ---------- |
| `REQUIRED_ALGOS_ABOVE_THRESHOLD=2` `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE=3` | Flag if (≥2 algos passing threshold) OR (≥3 algos with any score) | Balance sensitivity with false-positive control |
| `REQUIRED_ALGOS_ABOVE_THRESHOLD=3` `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE=5` | Strict: require strong depth (3 algos confident) or extremely broad signals (5+ algorithms detecting) | Minimizes false positive; increases false negatives |
| `REQUIRED_ALGOS_ABOVE_THRESHOLD=1` `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE=2` | Flag if just 1 algo passes threshold OR 2 algos detect anything | Minimizes false negatives; increases false positives |

#### Tuning for your Context

Results combined via:

1. **Individual threshold application** - Adjust per-algorithm thresholds in `Config_Banned_Detection.py`
2. **Depth consensus** - Raise `REQUIRED_ALGOS_ABOVE_THRESHOLD` for stricter consensus
3. **Breadth consensus** - Raise `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE` to require more algos detecting weakly
4. **Algorithm mix** - Enable/disable algorithms in `ALGOS_TO_PROCESS` to change available voters

**Lab note**: Depth and breadth are adjustable via `Config_Banned_Detection.py` to explore different detection behaviours. Results will vary significantly with different configurations, and you are responsible for validating the settings match your operational requirements.

## 🏷️ Classification Output Quality

### 🔄 Reverse Stemming

KeyBERT keyword extraction uses a SnowballStemmer to normalise candidate terms before matching.
This increases recall but produces stemmed tokens in classification output (e.g. `'compli'` instead of `'compliance'`).

`ReverseStemmer` solves this transparently:

```text
KeyBERT extraction
    ↓
stem_keywords_with_weights()
    ├─ returns stemmed keyword list   ─────────────────────────────→ detection/scoring
    └─ returns ReverseStemmer map  (stem → most matching original word)
                    ↓
         ClassifyStrategy._process_extract()
                    ↓
         (if REVERSE_STEMMING=True)
         reverse_stem_map.apply_to_meta(doc["meta"], user_classification_keys)
                    ↓
         Stemmed tokens in classification keys replaced with original words
                    ↓
         CSV output with human-readable keywords
```

Key properties:

- Single mutation point: metadata is mutated once before all CSV write paths
- No duplication: `prepare_for_csv_print` needs no stemming logic
- Weight-winner: when one stem maps to multiple originals, the highest-weight source word is kept

## 🤖 Model Integration

### 🧲 Embedding Models

- HuggingFace local models with optional quantization
- Batch processing for efficiency
- Caching of phrase embeddings for detection

### 🧠 LLM Integration

- Ollama or vLLM (OpenAI-compatible) endpoint, local or remote
- Streaming response handling
- Temperature, top-k, top-p sampling control
- Optional CPU-only execution mode

### 🔧 JSON Repair for LLM Replies

LLMs occasionally return malformed JSON — missing closing braces/brackets, or set-like literals (`{"a", "b"}`) instead of proper strings. The **`TRY_FIX_JSON_LLM_REPLY`** switch in `Config_Global.py` controls whether `ModelOutputAdapter` attempts to auto-repair these issues.

| Value | Behaviour |
| --- | --- |
| `True` (default used in this repository) | Automatically append missing `}` / `]` closers and flatten set-like literals to comma-separated strings. A warning is logged for every repair. |
| `False` | No repairs are applied. If a fixable issue is detected, a warning is logged suggesting the operator enable `TRY_FIX_JSON_LLM_REPLY`. |

Repairs handled:

- **Missing closing braces / brackets** — appended to truncated JSON output.
- **Set-like values** — `{"val1", "val2"}` flattened to `"val1, val2"`.

Every repair (or skipped repair) is logged via `PrettyWriter` under the `JSON Repair` tag so the operator can audit what was changed.

### 🔀 Cross-Encoder Models

- Re-ranking document results
- Paired input scoring
- Weighted blending with ChromaDB scores

### 🤗 HF Model Downloading & Caching

All HuggingFace model downloads are routed through the **`HFDownloader`** class (`Compliance/HFDownloader.py`). No model loading code contacts HuggingFace Hub directly; every download goes through a consent-based flow that records an auditable metadata trail.

#### Offline-first principle

If `HF_HUB_OFFLINE` is set to `"1"` in `Config_Internet_Env.py`, every model load uses `local_files_only=True`. If the model is not already present in the local HF cache, the load raises an exception that is caught by the caller (`get_hf_embeddings`, `load_quantized_model`, or `get_cross_encoder` in `AIHelpers`) and forwarded to `HFDownloader.download()`.

#### Lazy initialization

`CosineScorer` and `KeyBertScorer` (in `Algos/`) defer all heavy work — model loading, device selection, and cache building — until the first call to `verify()`. This ensures that importing or instantiating these singletons never triggers a network request or GPU allocation.

#### Download decision flow

```text
Model load (local_files_only=True)
        │
        ├── Success → use cached model, no network
        │
        └── Failure → HFDownloader.download(key)
                │
                ├─ 0. Remote vLLM short-circuit
                │     _EMBED/_CROSS with _ACTIVE_ENDPOINT == "vllm"?
                │     YES → return {"execution": "remote", "model_id": ...}
                │           (no local weights; licence verification remains
                │           enforced by Compliance)
                │
                ├─ 1. Metadata short-circuit
                │     Revision matches (or is unset), config_hash matches,
                │     and local snapshot exists with content?
                │     YES → reuse metadata and return (no cache scan/download)
                │
                ├─ 2. HF cache scan (_find_cached_snapshot)
                │     Walk _HF_HUB_CACHE / models--<id> / snapshots /
                │     Found?
                │       ├─ accepted_by present → reuse consent identity
                │       └─ consent metadata missing → prompt for cached-model consent
                │              Decline → raise UserNoDownLoadAccept
                │     Persist metadata and return (no download)
                │
                └─ 3. Cache miss (including stale metadata)
                      ├─ HF_HUB_OFFLINE == "1"?
                      │    YES → raise InternetConnectionDisabledError
                      │          (model, revision, and searched cache path)
                      └─ Online
                            Stale metadata? ask before replacing local copy
                              Decline → raise UserNoDownLoadAccept
                            Ask for download consent (also after replacement approval)
                              Decline → raise UserNoDownLoadAccept
                              Accept → snapshot_download(), resolve revision,
                                       and persist metadata
```

#### Revision resolution

The config key `_MODELS.<type>.REVISION` can be:

| Value | Meaning |
| ----- | ------- |
| 40-char hex hash | Pinned to that exact commit / snapshot |
| `""` (empty) | "Latest available" — no specific version pinned |

When `REVISION` is empty, `_find_cached_snapshot` enumerates the `snapshots/` directory and picks the **most-recently-modified** sub-directory. Once found, the actual 40-character snapshot hash is:

1. **Written to `download_meta.json`** (the `"revision"` field) so that subsequent runs can short-circuit without re-scanning the cache directory.
2. **Propagated into runtime config** via `cfg.set("<key>.REVISION", resolved_hash)` so that downstream code (`get_model_args`) returns the real hash. This makes cache keys in `get_hf_embeddings` and `load_quantized_model` deterministic (e.g. `model_ac6544c8…_cuda:0_float16` instead of `model_none_cuda:0_float16`).

The same resolution happens after a fresh `snapshot_download()`: the hash is extracted from the returned path (`…/snapshots/<hash>`) and persisted identically.

#### When does a new download happen?

A download is triggered **only** when all of these are true:

1. The model cannot be loaded locally (`local_files_only=True` fails).
2. No valid `download_meta.json` points to an existing local path with a matching config hash.
3. No matching snapshot exists in the HF hub cache directory.
4. Internet access is enabled (`HF_HUB_OFFLINE != "1"`).
5. The user explicitly consents at the interactive prompt.

Importantly, under typical conditions and unchanged cache state, re-downloads are not triggered — even across restarts, config reloads, or version upgrades of RAG-LCC. The resolved hash is persisted in metadata and compared on subsequent runs.

#### Metadata & audit trail

Every download (or cache-hit) writes a `download_meta.json` file under `ModelGovernance/consents/<config_key>/`:

```json
{
  "model_id": "snowflake/snowflake-arctic-embed-l-v2.0",
  "license_url": "https://www.apache.org/licenses/LICENSE-2.0.txt",
  "license_hash": "283ea6cc2997a1a70da0049e09adf9317bb60ca1b51279b65196b83a69e1996b",
  "tls_cert_fingerprint": "7317c0207cddc1f60f5bab13a886180a5f4e3ab733efe7a167cd1273ee6c02ea",
  "accepted_by": "your user",
  "accepted_by_source": "os",
  "accepted_by_verified": false,
  "accepted_at": "2026-03-01T19:14:43.444321Z",
  "host": "your host",
  "pid": 20492,
  "config_hash": "6cff5e0085cb2e66068ed5dfe2b394a3abdf70499f49874f129cfe209f195b24",
  "downloaded_at": "2026-03-01T19:14:43.444321Z",
  "source": "fetched",
  "consent": true,
  "config": {
    "MODEL": "snowflake/snowflake-arctic-embed-l-v2.0",
    "FRIENDLY_NAME": "Snowflake Arctic Embed L v2.0",
    "REVISION": "",
    "SOURCE": "https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0",
    "LICENSE": "Apache-2.0",
    "LICENSE_URL": "https://www.apache.org/licenses/LICENSE-2.0.txt",
    "COMPLIANCE_MSG": "Embedder: Snowflake arctic-embed-l-v2.0 is the newest addition to the suite of embedding models Snowflake has released optimizing for retrieval performance and inference efficiency",
    "MODEL_CARD": "https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0"
  }
}
```

If the operator changes the model configuration (different model name, different revision, etc.) the config hash will differ, existing metadata will not match, and HFDownloader will prompt for re-consent before downloading the new model.

## 🌐 Internet Access

Internet access is configured in `Config_Internet_Env.py`. Deployment disables the web-search master switch; development configurations may differ. Hugging Face access and model endpoints also depend on the deployment and configuration, so verify the settings in use.
See [Internet Access in INSTALL.md](INSTALL.md#-internet-access) for the full environment‑variable reference table and startup‑banner examples.

## 🌍 Argos Translate

RAG‑LCC uses [Argos Translate](https://github.com/argosopentech/argos-translate) to translate the English banned-word list into the detected document language so that compliance checks work across languages. The same Argos runtime also normalises non-English user queries to English before retrieval.

- **Environment variables** — `ARGOS_MODEL_PROVIDER` controls provider selection for local package-based translation.
- **Language pairs & code mapping** — configured via the `_ARGOS_DEFINITIONS` slot in `Config_Languages_Catalog.py`, re-exported by the facade and filtered through `_ACTIVE_LANGUAGES`. For query normalization, install source→English pairs for active user languages. Keep EN→X pairs for compliance banlist localization. See [Translation configuration (Argos) in CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md#-translation-configuration-argos) for the full reference, available pairs, and install/remove commands.
- **Language-detection minimum length** — `_LANGUAGE_DETECTION.MIN_WORDS` (default `3`) sets the minimum word count a text must have before language detection is attempted; shorter texts skip detection and fall back to English, preventing single words from being misclassified.
- **Language-detection confidence** — `_LANGUAGE_DETECTION.MIN_CONFIDENCE` (default `0.60`) and `_LANGUAGE_DETECTION.CONF_FULL_WORDS` (default `10`) control a word-count-scaled threshold: confidence required starts at 0.90 for short text and decreases linearly to `MIN_CONFIDENCE` at `CONF_FULL_WORDS` words; results below the effective threshold fall back to English, avoiding spurious translation warnings for short queries.
- **Package management** — `python src/Scripts/ArgosTranslatePackages.py install | remove | status`

Each Argos package (~100 MB) bundles an OpenNMT translation model and the required stanza tokenizer, so no additional network downloads are needed at runtime once required packages are installed.

## 🎫 Token Budget

Token budget calculations are heuristic and may not reflect actual tokenizer behavior or model‑specific limits in all cases.

Every LLM call needs a `max_output_tokens` limit — too large and the model may exceed the hardware context window; too small and the reply is truncated. RAG‑LCC resolves this dynamically via the **`TokenBudget`** singleton (`AI/TokenBudget.py`).

### ⚙️ Per-Model Configuration

Token budget parameters are now configured **per model role** in `Config_Models.py`. Each
model entry (`_LLM`, `_LLM_CHK`, `_LLM_REWRITE_PROMPT`, `_LLM_JUDGE`) declares its own values:

| Key | Typical Values | Purpose |
| --- | ------- | ------- |
| `TOKEN_BUDGET_CONTEXT_CAP` | 32 768 | Hardware cap — if backend metadata reports a larger context window, this value is used instead. Protects weak CPUs / GPUs from being asked to fill a context they cannot hold. |
| `TOKEN_BUDGET_RESERVED_OUTPUT` | 2 048 (main LLMs)<br>256 (judge)<br>64 (guard models) | Maximum tokens reserved unconditionally for the model reply (upper clamp). Guard models use smaller values since they emit short verdicts. |
| `TOKEN_BUDGET_RESERVED_SYSTEM` | 1 024 (main LLMs, judge)<br>64 (guard models) | Tokens reserved for the system / instruction preamble that wraps every prompt. |

`TokenBudget.compute_dynamic_max_tokens()` accepts an optional `model_role` parameter
(e.g., `"_ACTIVE_LLM_CHK"`). When provided, the method reads that specific model's
budget values instead of defaulting to `_ACTIVE_LLM`. This ensures compliance-check
models like llama-guard3 use their configured 64/64 reserves instead of the main
model's 2048/1024 defaults.

### 🔍 Per-Model Context Detection

On first access for a given model name, `TokenBudget` queries the backend
(`/api/show` for Ollama, `/v1/models` for vLLM) and caches the reported context
window. If the backend is unreachable, the config cap is used as a safe fallback.
Because the main inference model and the compliance-check model may differ, each
gets its own cached limit.

```text
Backend metadata query ─► detected context_limit
                               │
                   ┌───────────┴───────────┐
                   │ detected > cap?       │
                   │   yes → use cap       │
                   │   no  → use detected  │
                   └───────────────────────┘
                               │
                           cached per model
```

### 🧮 Dynamic Budget Formula

Before every LLM call, `compute_dynamic_max_tokens(prompt, model, model_role)` is invoked:

```text
prompt_tokens  ≈ word_count(prompt) × 1.3      (no tokeniser dependency)

# Read budget values from model_role config if provided, else use _ACTIVE_LLM defaults
reserved_output, reserved_system = read_from(model_role or "_ACTIVE_LLM")

available      = context_limit - reserved_system - prompt_tokens
max_output_tokens = reserved_output             if available <= 0  (warning logged)
                    min(available, reserved_output)  otherwise
```

The resulting `max_output_tokens` is passed to the backend alongside `num_ctx` (the
cached context limit) so it allocates the correct KV-cache rather than defaulting
to 2 048.

### 🎨 User Overrides (RAGChat only)

Operators can override several parameters at chat time without restarting.
At the settings prompt:

| Command | Action |
| --- | --- |
| `chat` | Show and change collection, pinned file, metadata filter, web search, history, summary, display and debug settings |
| `flow` | Show and change the settings of the flow steps |
| `<name>` | Open one setting, e.g. `strategy` |
| `<name>=<value>` | Assign directly, e.g. `terminal_line_size=120` |

`Del` in the editors restores a default.

Overridable settings include (all: [session settings](CONFIGURATION_REFERENCE.md#-per-request-session-fields)):

| Setting | Where shown | Notes |
| --- | --- | --- |
| `max_output_tokens` | `flow` | Warning emitted when override exceeds computed budget |
| `context_size` | `flow` | Warning emitted when override exceeds computed budget |
| `terminal_line_size` | `chat` | Controls wrapping width for all terminal output; takes effect immediately on the next printed line. `TERMINAL_LINE_SIZE` in `Config_RAGChat_Display.py` (and for `Config_RAGChatService.py` via split-module lookup in `Config.py`) is a `{"debug": 200, "no_debug": 100}` dict; the active branch is resolved at use time from the live `session.debug_level` value, so toggling debug level mid-session changes the width immediately. Other apps read a flat `160` from `Config_Global.py`. |
| `fetch_k`, `context_chunks`, `threshold` | `flow` | |
| `temperature`, `top_p`, `top_k` | `flow` | |
| `strategy` | `flow` | Loads the values of the strategy |
| `orchestrator_flow` | `flow` | Loads the switches of the flow |
| `main_retrieval_query_source`, `secondary_guardrail_query_source`, `reranking_query_source`, `retrieval_language`, `rerank` | `flow` | |
| `vector_weight`, `hyde_weight`, `bm25_weight`, `graph_weight`, `regex_weight`, `web_weight` | `flow` | |
| `debug_level`, `debug_mode` | `chat` | Levels come from `_ALLOWED_DEBUG_LEVELS`. `debug_mode` (`le`, `ge`, `is`) is changed independently. Both write the combined string back to `Config.DEBUG_LEVEL` via `DebugHelper`. |

See `Chatter._resolve_token_params()` for the token-budget resolution logic.

**Implementation note:** `PrettyWriter.terminal_line_size` and
`Chatter.terminal_line_size` are `@property` accessors that read
`TERMINAL_LINE_SIZE` from `Config` on every invocation, so a live
`terminal_line_size=` assignment takes effect immediately without requiring
new object construction.

## 🗄️ Storage Layer

### 🗃️ ChromaDB Integration

- HNSW indexing for efficient similarity search
- Cosine similarity metric
- Configurable neighbor exploration parameters
- Collection-based namespacing

### 💾 Metadata Handling

- Type filtering (Chroma compatibility)
- None value removal
- Complex type stringification
- Searchable metadata fields

## 🎯 Visual Markers

When `mark_text=true` is set in a session, RAG-LCC can produce highlighted copies of local source documents contributing chunks to the answer. Marking prepares bytes in memory without modifying the source files; CLI delivery of non-HTML documents may write temporary copies as described below.

### 🏭 Factory and Highlighters

```text
VisualMarkerFactory.for_path(src_path)
├── .pdf   → PdfVisualMarker    (pdfplumber bbox extraction + pypdf /Highlight annotations)
├── .docx  → DocxVisualMarker   (python-docx  <w:highlight> XML injection)
├── .pptx / .ppt → PptxVisualMarker   (python-pptx + lxml  <a:highlight> XML injection)
└── .md / .txt → PlainTextVisualMarker  (<mark>…</mark> on matching lines)
```

Each highlighter returns `bytes` — the annotated document as an in-memory byte string.  The source file on disk is never modified.

### 📍 Pipeline position

`RAGChatImpl._mark_sources()` runs after chunk selection:

1. Groups retrieved chunks by their on-disk `FilePath`.
2. Skips web results (`Source == "Web"`) and missing files.
3. Dispatches to the appropriate highlighter via `VisualMarkerFactory`. When at least two PDFs are marked and the estimated scan reaches `_GROUNDING_MARKING.min_scan_pages`, PDFs are marked in parallel by up to `_GROUNDING_MARKING.max_workers` `MarkWorker` subprocesses; a failed or timed-out worker falls back to in-process marking.
4. Stores `(source_path, highlighted_bytes)` tuples on `session.marked_documents`.
5. Stores raw chunk texts on `session.chunk_texts_for_grounding` for the CLI answer-grounding step.

### 🖼️ Picture OCR

The shared `OCR` class wraps Tesseract for page fallback, standalone images and
format-specific picture extraction. `PictureOCRExtractor` is the extension
point for formats that need to locate pictures. `PdfPictureOCRExtractor` crops
raster pictures to the visible page bounds and skips those entirely outside the
page. Image-rendering and OCR failures are reported through `PrettyWriter` as
orange `Image extraction` warnings. PDF extraction progress uses a blue
`Progress` label. `MarkdownPictureOCRExtractor` reads local raster
images referenced by Markdown, and resolves them only within the configured
`_ABSOLUTE_PATH` project root; remote and out-of-project references are skipped. Out-of-project
references produce an orange warning and level-3000 debug output.
The deployed `TestDocsRefPics` directory holds Markdown image fixtures alongside
`TestDocs`, not inside it: they are available for referenced-image OCR without
being independently indexed by recursive `DOC_DIR` scanning.

Picture OCR is indexed separately from document text. When answer grounding
selects OCR text as support, the PDF marker outlines the whole picture, while
Markdown marking highlights the reference line, links to a marked image copy,
and produces that copy as a separate marked asset. Source documents and image
files are never modified. OCR only identifies text; it does not infer visual
content that Tesseract did not recognize.

### 📄 PDF text matching, page confinement & performance

`PdfVisualMarker` locates each snippet's text on the page with a three-tier
strategy (`_find_rects`), applied in order until one produces bounding boxes:

1. **Full token sequence** — the whole snippet matched as one contiguous run of tokens.
2. **Line / sentence fragments** — each newline- or sentence-delimited fragment (≥ `_GROUNDING["min_fragment_len"]` chars) matched independently.
3. **Fixed token windows** — consecutive 4-token slices matched individually. This last resort covers tables and numbered legends that have neither newlines nor sentence punctuation and whose token order on the page differs from the stored chunk text (e.g. multi-column connector tables), which would otherwise be left unmarked.

**Source-page confinement.** Both the yellow chunk snippets and the orange
answer-grounding snippets carry the source chunk's physical `PageNumber`, so the
highlight is placed on that exact page. This prevents a grounded fragment that
also appears earlier (table of contents, front matter) from being marked on the
wrong page. A snippet is only scanned across all pages when it has no valid page
number.

**Performance (large documents).** Marking a document touches only the pages
that actually carry a snippet. For each touched page, `pdfplumber.extract_words()`,
the flattened `(token, word_index)` list, and a first-token position index are
computed **once** and cached for the duration of the call, so multiple snippets
(and every fragment/window probe) on the same page reuse them instead of
re-extracting. The first-token index lets the matcher jump straight to plausible
start positions rather than scanning every offset. `extract_words()` dominates
the cost, so confining work to the selected source pages is the primary speed-up.

### 📬 Delivery — CLI (`RAGChat`)

`Chatter._open_marked_documents()` → `MarkedDocsViewer.open_marked_documents()`:

- **OSC 8 terminals** (Windows Terminal, VS Code, iTerm2, Kitty, WezTerm, …): non-HTML files are written to a unique `tempfile.mkdtemp(prefix="rag_marked_")` directory under `<project_root>/tmp/ragchat/` so that the URIs in the hyperlinks are immediately valid. HTML links use the optional in-memory listener. A registered `atexit` handler removes only that process's directory after validating it is a direct child of the RAGChat temp store, not the store root, using `FileUtils.delete_file_or_dir`. RAGChat startup sweeps matching directories via the same helper, without distinguishing active sessions; stop other RAGChat instances before starting another. RAGChatService's marked-document and grounded-answer HTTP payloads remain in-memory and do not use this filesystem store.
- **Picker terminals**: files are written **lazily** — only the one the user selects is written to disk.  If the user presses Enter to skip, no temp directory is ever created and no `atexit` handler is registered.
- `.txt` sources are saved as `.txt.md` so the OS default viewer opens them as Markdown.

### 🌐 Delivery — Service (`RAGChatService`)

`MarkedDocsStore` (bounded, TTL-expiring in-memory byte cache):

- Tokens are 256-bit `secrets.token_urlsafe(32)` values — unforgeable capability tokens.
- Entries expire after `ttl_seconds` (default 1800 s) and are evicted FIFO when the byte cap is reached.
- `GET /marked/<token>.<ext>` serves the bytes with `Content-Disposition: inline` and `Cache-Control: no-store`.  The route is intentionally **outside** `/v1/*` so the Bearer middleware is bypassed — the token itself is the access credential.
- Grounded links can be incorporated into the combined source-and-metadata table in streaming and non-streaming answers.

### 🎨 Answer grounding

Validation requires support for every prose claim. Lists and Mermaid diagrams
together require at least one supported item or claim; unsupported entries stay
unmarked. In mixed answers, all prose outside lists and diagrams must still be
supported. Short prose and lists are validated too; terse Markdown tables retain
their existing short-answer bypass.

The CLI also offers a browser preview independently of grounding success, so
Mermaid remains viewable when validation fails or grounding is skipped/disabled.
Failed validation shows the masked generated answer in chat and in the preview
with an **Answer not verified** warning. Any highlights mark only spans or
diagram elements matched to the evidence, not the answer as a whole.
Rich renders Markdown but displays Mermaid as source, not a diagram.
Verified browser diagrams use orange only for supported nodes and edges, not as
a blanket theme. Browser link notices say "Grounded answer" after validation and
"Answer preview" otherwise.

**CLI (`RAGChat`):** After the LLM answer is produced, `Grounder.ground_answer_cli()` ([Grounder.py](src/Grounding/Grounder.py)) wraps sentences that can be traced back to a retrieved chunk with an ANSI background colour (`_MARKED_DOCS_COLORS.answer_ansi`, default `48;5;214` — orange). Grounding strictness is controlled by `_GROUNDING.min_sentence_tokens`, `_GROUNDING.min_fragment_len`, `_GROUNDING.min_overlap_window` and the `_GROUNDING.relaxed_*` second-pass keys in [Config_Grounder.py](src/Configuration/Config_Grounder.py). When the answer language matches none of the evidence languages, the answer is translated into the evidence language first; a grounded translation is kept as the session grounding proxy (`session.grounding_proxy_text` / `grounding_proxy_sentences`) and drives both CLI and source-document highlights without replacing the displayed answer. `PrettyWriter` re-applies the active ANSI codes at the start of each continuation line so the background colour is preserved across terminal line-wraps.

**API (`RAGChatService`):** Grounding is shown only in the marked PDF/DOCX/PPTX documents (orange highlights). The chat response text is not annotated — inline HTML `<mark>` tags are not used because OpenWebUI's DOMPurify sanitiser strips `style=` attributes, which would cause the raw tags to appear as literal text.

**Streaming downgrade:** When `mark_text` is enabled and the client requests `stream=True`, the reply is automatically downgraded to buffered (non-streaming) because grounding requires the complete answer text before sentence-level highlighting can be applied. The log line reads:

``` Text
🔵 Call LLM streaming:  False — document grounding active (mark_text=True, streaming downgraded)
```

Streaming resumes automatically when `mark_text` is disabled.

---

## 📦 Processing Strategies

Strategy pattern allows pluggable processing pipelines:

```text
ProcessingStrategy (Protocol)          ← Strategies/ProcessingStrategy.py
│                                        strategy_type + process(doc); structural typing
├── DocumentIngestionStrategy          ← Strategies/DocumentIngestionStrategy.py
├── ClassifyStrategy                   ← Strategies/ClassifyStrategy.py
└── [Custom strategies can be added]

Supporting modules in Strategies/:
├── ClassifyHelper          - Classification workflow helpers
├── HomeBrewChunkSelector   - Chunk selection (ScoreRanked / PerFileCap / SingleDocument selectors)
└── StrategyType            - Strategy enum / type constants

Orchestration:
└── Pipeline/LoadAndClassifyProcessor  - Drives the load + classify pipeline
```

Each strategy implements:

- Validation before processing
- Error handling and recovery
- Progress tracking
- Result aggregation

## 🔪 Chunking Architecture

All chunking settings live in the **COLLECTION SCHEMA** section of
`Config_Load_Chunkers.py` because they define how documents are stored in ChromaDB.
Changing any chunking parameter requires dropping and reloading the collection
(`RETRIEVAL_STORES_KEEP = False`).

### Chunker Selection

`_ACTIVE_CHUNKER_CONFIG` selects one of the named profiles in
`_CHUNK_STRATEGY`.  Each profile maps file extensions to a chunker:

| Chunker | Strategy class | Typical use |
| --- | --- | --- |
| `TABLE` | `TableChunker` | Tables in Word and PDF files; applied automatically, not routed by extension |
| `RECURSIVE` | `RecursiveChunker` | Tabular data, source code, images (OCR text) |
| `SEMANTIC` | `SemanticChunker` | Prose; fallback for unlisted extensions |
| `SENTENCE_WINDOW` | `SentenceWindowChunker` | Dense narrative text |
| `SLIDING_WINDOW` | `SlidingWindowChunker` | Plain text, logs |
| `HEADING` | `HeadingChunker` | Markdown, Word documents (`.md`, `.docx`). Each chunk carries the heading trail in `metadata["HeadingPath"]`. The trail's placement inside the chunk text is controlled by `_CHUNKERS.HEADING.BREADCRUMB_MODE`: `prefix` (legacy), `suffix` (default — keeps leading tokens focused on body content), or `off` (metadata only). |
| `SLIDE` | `SlideChunker` | PowerPoint presentations (`.pptx`) |
| `PDF_PAGE` | `PdfPageChunker` | PDF files — one chunk per page with `PageNumber` metadata |

### Profiles

`DocumentIngestionStrategy` reads `_ACTIVE_CHUNKER_CONFIG` (e.g. `"DETAILED"`),
looks up the matching sub-dict in `_CHUNK_STRATEGY`, and routes each file
extension to the chunker listed there.  Extensions not listed fall back to
the `"DEFAULT"` key (defaults to `SEMANTIC`).

```python
_ACTIVE_CHUNKER_CONFIG = "DETAILED"

_CHUNK_STRATEGY = {
    "DETAILED": {
        "pdf":  "PDF_PAGE",
        "docx": "HEADING",
        "pptx": "SLIDE",
        "txt":  "SLIDING_WINDOW",
        "csv":  "RECURSIVE",
        # ... see Config_Load_Chunkers.py for the full map
        "DEFAULT": "SEMANTIC",
    },
    "FAST": {
        "DEFAULT": "RECURSIVE",
    },
}
```

### Chunker Implementations

All chunkers implement the `ChunkerStrategy` abstract base class
(`Strategies/Chunkers/ChunkerStrategy.py`) which requires a `chunk_size`
property and a `chunk(content, metadata)` method.

Page-based chunkers (`SlideChunker`, `PdfPageChunker`) share an intermediate
abstract class `PageBasedChunker` that provides the full chunk-assembly
pipeline (`_pages_to_texts()`, `_split_oversized()`, `_to_docs()`).  Concrete
subclasses only need to implement `_parse_pages()` (and optionally
`_format_prefix()` / `_extra_meta_for_page()`).

| Chunker | How it splits | Oversized handling |
| --- | --- | --- |
| **RecursiveChunker** | `RecursiveCharacterTextSplitter` with configurable `CHUNK_SIZE` and `CHUNK_OVERLAP` | Built-in (splitter handles it) |
| **SemanticChunker** | Consolidates short fragments (`MIN_SENTENCE_WORDS`), embeds sentences, computes consecutive cosine similarities, breaks at the bottom `BREAKPOINT_PERCENTILE` valleys | `RecursiveCharacterTextSplitter` fallback |
| **SentenceWindowChunker** | Packs sentences until `MAX_CHUNK_SIZE` words, no overlap | `RecursiveCharacterTextSplitter` fallback |
| **SlidingWindowChunker** | Packs sentences until `MAX_CHUNK_SIZE` words, re-includes last `OVERLAP_SENTENCES` in next chunk | `RecursiveCharacterTextSplitter` fallback |
| **HeadingChunker** | Parses Markdown headings (`#`-`######`) or DOCX heading styles; prepends breadcrumb trail (`H1 > H2 > H3`) | `RecursiveCharacterTextSplitter` fallback; breadcrumb prefix preserved |
| **SlideChunker** | Re-reads `.pptx` via python-pptx; one chunk per slide (`Slide N: <title>\n\n<body>`) | `RecursiveCharacterTextSplitter` fallback; slide prefix preserved |
| **PdfPageChunker** | Re-reads PDF via pypdf; one chunk per page (`Page <printed label>\n\n<body>`, or `PDF page N` when unknown); stores physical `PageNumber` and printed `PageLabel`. Embedded-picture OCR is stored as additional page- and bounds-located chunks. | `RecursiveCharacterTextSplitter` fallback; page prefix preserved |

#### Legacy format handling

HeadingChunker and SlideChunker only re-read native XML formats (`.docx`,
`.pptx`). Legacy formats (`.doc`, `.ppt`) go through `OfficeDocConverter`
which creates a temporary converted file, loads it into memory, then deletes
the temp file. Because the original path no longer points to readable XML,
these chunkers fall back to flat `RecursiveCharacterTextSplitter` splitting
with an orange console warning.

#### Word/PDF table delegation

For table-bearing Word/PDF documents, the loader preserves ordered prose/table
blocks before normalization and masking. `TableChunker.extract_word()` walks
native Word elements, including the in-memory conversion of legacy `.doc`.
`extract_pdf()` uses pdfplumber table geometry and removes successfully extracted
table regions from prose to avoid duplicate cells.

The configured chunker remains in charge: its shared
`ChunkerStrategy.chunk_document()` entry point sends prose to `chunk_prose()`,
delegates only detected table blocks to `TableChunker.chunk_table()`, then
resumes prose chunking. This works with FAST and DETAILED routing; `TableChunker`
is not a selectable replacement for heading, PDF-page or window chunkers.
Documents without detected tables retain the existing `chunk()` path.
In table-bearing `.doc` documents, headings survive via the loaded conversion
instead of the original-file reread described above.

Each table fragment repeats its document-local table number, available section,
printed PDF page (explicit physical `PDF page N` only when its label is unknown),
associated Word caption and complete column header. Scalar
metadata includes `TableIndex`, `TableHeader`, `TableContext` and
`TableHeaderSource` (`explicit`, `inferred` or `positional`). Explicit Word header
rows take precedence; ambiguous all-text tables retain every row as data.
Merged header labels are preserved where Word structure or PDF geometry allows.

Fragments are packed between rows against the active embedding tokenizer budget.
Oversized rows use labelled row/column continuations; impossible header budgets
raise an actionable error before existing stored chunks are deleted. Final table
text is embedded and stored without truncation/decoding, preserving its headers
and row boundaries for vector and secondary retrieval indexes.

PDF detection and reading order are best-effort, particularly for borderless or
multi-column layouts. Detection errors warn and retain page/plain-text fallback.
Tables on different PDF pages receive separate identities, not guessed
continuation links. Scanned PDFs retain OCR text fallback, without reconstructed
table geometry. Markdown table parsing is not included.

#### PDF page identity and grounding

PDF page identity is captured at ingestion independently of optional document
metadata extraction. `PageNumber` is the physical 1-based PDF index;
`PageLabel` is the printed numeric/Roman label, or an empty string when unknown.
Table extraction attaches both fields to ordered prose/table blocks, so every
configured prose chunker preserves the same page identity. Page-based prose and
table prefixes use the same formatter as the LLM source header.
Embedded-picture OCR chunks reuse a printed label from a prose or table block on
the same physical page when available. They retain the physical `PageNumber`
and image bounds for grounding; without an available label they use the
physical-page fallback.

When a printed label is known, context uses only `Page 6`, not
`Page 6 (PDF page 12)`, and omits physical `PageNumber` from the metadata shown
to the LLM. When unknown, context explicitly uses `PDF page 12`. Grounding
continues to use the stored physical index directly; prefix removal only strips
synthetic context text before matching source text, not page-number correction.
Marked-document links are presented before the answer, while document metadata
remains after it. Existing collections require re-ingestion; no compatibility
conversion repairs older stored prefixes.

#### Short-fragment consolidation (`MIN_SENTENCE_WORDS`)

PDF table rows, spec sheets, and other structured content often extract as
many tiny sentences (e.g. `39  PCIe 4.0 x8 card slot 6` — 7 words).
Embedding each fragment individually produces noisy vectors that hurt
retrieval quality.

Before embedding, `SemanticChunker._consolidate_short()` greedily merges
consecutive sentences whose word count is below `MIN_SENTENCE_WORDS`
(default **15**). A long sentence (≥ threshold) flushes the buffer and
stands alone. Setting the threshold to **0** disables consolidation.

#### SemanticChunker progress

For large documents the SemanticChunker shows a progress bar during the
embedding phase (the slowest step). Sentence count and final chunk count
are reported as info-level messages.

### Chunker Parameters (`_CHUNKERS`)

Each key in `_CHUNKERS` defines the parameter set for one chunker
(`PRESERVE_NEWLINES` is `False` where not shown; `TABLE` has no such setting):

```python
_CHUNKERS = {
    "TABLE":           { "MAX_CHUNK_TOKENS": 512 },
    "RECURSIVE":       { "CHUNK_SIZE": 256, "CHUNK_OVERLAP": 32 },
    "SEMANTIC":        { "MAX_CHUNK_SIZE": 256, "BREAKPOINT_PERCENTILE": 15, "EMBED_BATCH_SIZE": 32, "MIN_SENTENCE_WORDS": 15 },
    "SENTENCE_WINDOW": { "MAX_CHUNK_SIZE": 256 },
    "SLIDING_WINDOW":  { "MAX_CHUNK_SIZE": 256, "OVERLAP_SENTENCES": 3 },
    "HEADING":         { "MAX_CHUNK_SIZE": 256, "PRESERVE_NEWLINES": True, "BREADCRUMB_MODE": "suffix" },
    "SLIDE":           { "MAX_CHUNK_SIZE": 256 },
    "PDF_PAGE":        { "MAX_CHUNK_SIZE": 200, "DETECT_PRINTED_LABEL": True },
}
```

### Collection Schema coupling

HNSW neighbour counts (`_CHROMA_EMBED_AND_RETRIEVE_PARAMS`) and chunker
settings (`_ACTIVE_CHUNKER_CONFIG`, `_CHUNK_STRATEGY`, `_CHUNKERS`) are in the **COLLECTION SCHEMA**
sections of `Config_Load_Retrievers.py` and `Config_Load_Chunkers.py`. Changing *any* of these
requires `RETRIEVAL_STORES_KEEP = False` and a full reload.

### Class hierarchy

```text
ChunkerStrategy (ABC)                     ← Strategies/Chunkers/ChunkerStrategy.py
├── RecursiveChunker                       ← Strategies/Chunkers/RecursiveChunker.py
├── SemanticChunker                       ← Strategies/Chunkers/SemanticChunker.py
├── SentenceWindowChunker                 ← Strategies/Chunkers/SentenceWindowChunker.py
├── SlidingWindowChunker                  ← Strategies/Chunkers/SlidingWindowChunker.py
├── HeadingChunker                        ← Strategies/Chunkers/HeadingChunker.py
└── PageBasedChunker (ABC)                ← Strategies/Chunkers/PageBasedChunker.py
    ├── SlideChunker                      ← Strategies/Chunkers/SlideChunker.py
    └── PdfPageChunker                    ← Strategies/Chunkers/PdfPageChunker.py

Supporting:
├── SentenceSplitter                      ← Strategies/Chunkers/SentenceSplitter.py
├── TableChunker                          ← Strategies/Chunkers/TableChunker.py
│     (ordered Word/PDF block extraction and table chunks; not a ChunkerStrategy subclass,
│      called by DocumentIngestionStrategy for tables)
├── DocumentMetadataExtractor (singleton) ← Strategies/Chunkers/DocumentMetadataExtractor.py
└── DocumentIngestionStrategy._make_chunker()    ← factory
    DocumentIngestionStrategy._resolve_chunker_for_file()  ← per-file-type router
```

## 📡 Retrieval Stores

RAG-LCC builds and maintains four persistent local stores per collection during `RAGLoad`, plus an optional live web source. Flow and session switches control which local retrievers run; optional HyDE also searches ChromaDB. The web leg can be enabled separately. When `RETRIEVAL_STORES_KEEP = False`, all four local stores are deleted and rebuilt together.

| Store | Directory | Built by | Queried by |
| --- | --- | --- | --- |
| ChromaDB (vector) | `chromadb/docs/<collection>/` | `DocumentIngestionStrategy` | `RAGChatImpl` (Chroma similarity_search) |
| BM25 index | `chromadb/bm25/<collection>/bm25_index.pkl.gz` | `BM25Retriever` | `RAGChatImpl` (BM25 Okapi) |
| Graph index | `chromadb/graph/<collection>/graph_index.pkl.gz` | `GraphRetriever` | `RAGChatImpl` (BFS traversal) |
| Regex index | `chromadb/regex/<collection>/regex_index.pkl.gz` | `RegexRetriever` | `RAGChatImpl` (verb/noun lemma matching) |
| Web search | — (live DuckDuckGo queries; no local store) | — | `RAGChatImpl` via `WebRetriever` (only for `web_search=local_and_web` or `web_only`) |

### 🕸️ Graph Retriever (`Retrievers/GraphRetriever.py`)

The graph retriever builds an **entity co-occurrence graph** over all chunks in a collection. Entities that appear in the same chunk are connected by a weighted edge (weight = number of shared chunks). At query time, entities are extracted from the query, the graph is traversed via BFS up to `max_hops`, and chunks accumulated along the traversal are scored and returned.

**Entity extraction** uses [spaCy](https://spacy.io/) (**MIT license**, © Explosion AI) with one model per active language:

- Named-entity recognition (NER) labels configured in `_GRAPH_INDEX.entity_types` (e.g. `PERSON`, `ORG`, `GPE`)
- The special sentinel `NOUN_CHUNK` additionally triggers `doc.noun_chunks` (dependency-parser noun phrases), making graph retrieval effective for encyclopedic content where animals, products, and concepts appear as common nouns rather than named entities

**Noise filtering for noun chunks** (configurable in `_GRAPH_INDEX`):

| Key | Default | Effect |
| --- | --- | --- |
| `noun_chunk_min_chars` | `3` | Discard noun chunks shorter than N characters |
| `noun_chunk_drop_leading` | `"[({<"` | Discard chunks whose first character is one of these (filters heading-breadcrumb artefacts like `[section`) |

**Key configuration keys** (`_GRAPH_INDEX` in `Config_Languages_Retrievers.py`, re-exported by `Config_Languages.py`):

| Key | Default | Purpose |
| --- | --- | --- |
| `GRAPH_INDEX_DIR` | `<project_root>/chromadb/graph` | Root directory where per-collection graph index subdirectories are created. |
| `entity_types` | `["PERSON","ORG","GPE","PRODUCT","WORK_OF_ART","LAW","NOUN_CHUNK"]` | NER labels + `NOUN_CHUNK` sentinel |
| `max_hops` | `2` | BFS depth from seed entities |
| `max_candidates` | `50` | Maximum chunks returned |
| `min_edge_weight` | `1` | Minimum co-occurrence count to follow an edge |
| `spacy_model` | `en_core_web_sm` | Default spaCy model |
| `spacy_models_by_language` | `en`, `de`, `es`, `fr`, `it` models | spaCy model per active language (`_SPACY_MODELS_BY_ACTIVE_LANGUAGE`) |

You can inspect a persisted graph index with:

```bash
python src/Scripts/GraphIndexInspector.py -path chromadb/graph/Test -chunks 5 -edges 10
```

### 🌐 Web Retriever (`Retrievers/WebRetriever.py`)

`WebRetriever` adds an optional **live web search leg** to the retrieval pipeline. When `web_search` is enabled for a session (and the operator master switch `WEB_SEARCH_MODE = "1"` is set in `Config_Internet_Env.py`), it issues a DuckDuckGo search for the rewritten query, converts results into `Document` objects with `Source = "Web"` metadata, and returns them alongside local chunks. They enter the same RRF pool and are reranked by the cross-encoder.

**RRF weight** for web results is set via `web_weight` (default `0.5` from `_WEB_SEARCH.default_web_weight`). Local retrievers score at weight `1.0`, so a `web_weight` of `0.5` means every local result naturally outranks any web result by default.

**Threshold** — after reranking, web documents must reach `_WEB_SEARCH.rerank_threshold` (default `0.50`; session: `web_rerank_threshold`), independent of the local `threshold`.

**Query safety pipeline** (runs before any network call):

| Step | Mechanism | Configurable |
| --- | --- | --- |
| Hard-block list | Absolute prohibitions (CSAM, WMD/CBRN, attack tooling) | No — always enforced |
| Injection patterns | Regex over `block_on_injection` patterns | `_WEB_SEARCH.block_on_injection` |
| Intent classifier | Weighted intent scoring via `WebSearchFilter` | `WEB_SEARCH_INTENT_EXTENSIONS` in `Config_WebSearch.py` |
| Length truncation | Queries truncated at `max_query_length` chars | `_WEB_SEARCH.max_query_length` |
| Prompt/content compliance | Enforced upstream before `WebRetriever` (algorithm + LLM guard chain) | `Config_Banned_Detection.py` pipelines + `_ACTIVE_LLM_CHK` / `_MODELS[*]["_LLM_CHK"]` in `Config_Models.py` |

**Audit log** — every web query attempt (including blocked ones) is appended to the log file at `_QUERY_LOG` (default: `logs/RAGChat/queries.log`, or `logs/RAGChatService/queries.log`).

**Fetch-page mode** — when `fetch_page_content = 'fetch pages'` is set for a session, `_fetch_page()` retrieves the full page body via `httpx` and replaces `page_content` with the extracted text (sent to the LLM). `'snippets only'` (default) uses only the DuckDuckGo result snippet as `page_content`. In both modes the original search-engine snippet is always preserved in `metadata["snippet"]`. The cross-encoder reranker (`RAGChatImpl._rerank()`) scores web documents using the snippet rather than `page_content` — a full fetched page fills the cross-encoder's 512-token window with navigation headers and boilerplate, suppressing the relevance signal. The snippet is concise, already scoped to the query, and reliably within the token window.

**Fetch-count override** — `web_fetch_k` can be set per session/request to
override how many web documents are fetched. When `web_fetch_k` is unset,
runtime falls back to `_WEB_SEARCH.max_results`.

**Key configuration keys:**

| Key | Location | Default | Purpose |
| --- | --- | --- | --- |
| `WEB_SEARCH_MODE` (environment variable) | `Config_Internet_Env.py` | `"1"`; `"0"` in deployment | Master switch — `"0"` blocks all web queries, `"1"` permits them |
| `_WEB_SEARCH.backend` | `Config_WebSearch.py` | `"duckduckgo"` | Search backend (`"duckduckgo"` needs no API key) |
| `_WEB_SEARCH.max_results` | `Config_WebSearch.py` | `10` | Default maximum results fetched per query (used when `web_fetch_k` is unset) |
| `_WEB_SEARCH.max_query_length` | `Config_WebSearch.py` | `500` | Query truncation limit |
| `_WEB_SEARCH.block_on_injection` | `Config_WebSearch.py` | `True` | Enable injection-pattern blocking |
| `_WEB_SEARCH.default_web_weight` | `Config_WebSearch.py` | `0.5` | Default RRF weight for web results |
| `_WEB_SEARCH.bm25_pre_filter` | `Config_WebSearch.py` | `0.1` | Minimum BM25 score before reranking |
| `_WEB_SEARCH.cosine_pre_filter` | `Config_WebSearch.py` | `0.3` | Minimum cosine similarity before reranking |
| `_WEB_SEARCH.rerank_threshold` | `Config_WebSearch.py` | `0.5` | Minimum reranker score |

**Per-session switches** (shown by `flow` at F34, F42 and F45):

| Switch | Default | Effect |
| --- | --- | --- |
| `web_search` | `local_only` | `local_and_web` adds web results; `web_only` skips the local stores |
| `web_weight` | strategy (`0.5`) | RRF weight of web results |
| `web_fetch_k` | `_WEB_SEARCH.max_results` | Web documents fetched per query |
| `fetch_page_content` | `snippets only` | `fetch pages` retrieves the full page text |
| `web_rerank_threshold` | `_WEB_SEARCH.rerank_threshold` | Minimum reranker score |

> ⚠️ When web search is active, the query is transmitted to DuckDuckGo (or the configured backend). See [LEGAL.md — Web / Internet Search](LEGAL.md#-web--internet-search--privacy-warning) and [SECURITY.md — Web / Internet Search](SECURITY.md#-web--internet-search) for privacy and security guidance.

## 🎯 Retrieval Chunk Selection

After chunks are stored in ChromaDB, the **retrieval pipeline** decides which
chunks are sent to the LLM as context.  Three selector classes in
`Strategies/HomeBrewChunkSelector.py` implement this logic, and the
`_STRATEGIES` profiles in `Config_RAGChat_Strategies.py` control their behaviour.

| Selector class | Strategies | Description |
| --- | --- | --- |
| `ScoreRankedSelector` | DEFAULT, WIDE, ULTRA_WIDE | Top-N by reranker score, file-agnostic |
| `PerFileCapSelector` | BALANCED_FILE_CAP | Per-file chunk cap via `filelim` |
| `SingleDocumentSelector` | NARROW | Best-file heuristic, single-document focus |

### Selection flow (all strategies)

1. **Candidate retrieval** — determined by the flow, session switches and weights
   (see [Retrieval Stores & Search Modes in CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md#-retrieval-stores--search-modes)
   for configuration reference):
   - `VECTOR` — fetch `retriever_k` nearest neighbours from ChromaDB.
   - `BM25` — score all indexed chunks with BM25 Okapi and return the top
     `retriever_k`.
   - `GRAPH` — extract entities and noun phrases from the query with spaCy
     (`en_core_web_sm`, **MIT**, Explosion AI), seed a BFS traversal on the
     entity co-occurrence graph, and return the highest-scoring chunks.
   - `REGEX` — extract query verb/noun lemmas with spaCy and return chunks
     whose indexed verb/noun channels satisfy strict or fallback gates.
   - **Fusion** — enabled local retrievers are merged via RRF. Each document at
     rank *r* in a list receives score `1 / (k + r)`.  Documents found by
     multiple retrievers have their scores summed and naturally float to the
     top.  The RRF constant *k* (default 60) is configurable in
     `_BM25_INDEX.rrf_k`.
   - **HyDE (optional)** — generate one hypothetical passage from the resolved
     main query and search the existing vector store. With indexed shaping and
     translation enabled, eligible additional language buckets use translated
     passages. Only retrieved corpus chunks enter fusion and evidence; the
     passage itself does not. HyDE is off in shipped flows and is a separate
     switch rather than a retrieval mode or store. See [HyDE settings](CONFIGURATION_REFERENCE.md#optional-hyde-retrieval-config_hydepy).
   - **Web leg (optional)** — when `web_search = 'local + internet'` is active,
     `WebRetriever` runs a live DuckDuckGo query and adds the results as a
     separate RRF arm (weight `web_weight`, default `0.5`).  This is orthogonal
     to local retriever selection — web results are merged *alongside* whichever
     local stores are active; web-only selection skips them.
   - **Keyword/action splitting (default on)** — retrieve each validated
     information need through the enabled standard retrievers, plus the combined
     keywords through BM25 when enabled with nonzero weight. HyDE instead runs
     once using the resolved main query. Guardrail and
     original-language legs remain once-per-turn. See
     [query splitting](#keywordaction-query-splitting) for the answer-operation
     handoff and unchanged web/history behavior.
   - **Multi-query expansion (legacy fallback)** — when splitting is disabled
     or fails and `_MULTI_QUERY.enabled` is `True` in `Config_RAGChat_Rewrite.py`,
     the rewrite LLM generates `num_variants` alternate phrasings. Vector
     fan-out follows `use_vector_alternates`; indexed alternates follow
     `_INDEXED_QUERY.use_alternates` and shaping controls. Shared translated
     language queries, best-rank variant merging, and normal RRF/caps apply.
     Successful splitting does not also run this paraphrase call.
2. **Near-duplicate chunk removal (optional)** — when `_CHUNK_DEDUP.enabled` is
   `True` in `Config_RAGChat_Rewrite.py`, chunks in the merged candidate pool are
   compared pairwise using token-level Jaccard similarity.  Any chunk whose
   similarity to an already-kept chunk exceeds `threshold` (default `0.85`) is
   discarded; the first-seen chunk (highest RRF rank) is retained.  This step
   runs after RRF fusion and *before* cross-encoder reranking, so it reduces
   the number of chunks the cross-encoder must score without affecting
   retrieval recall.  The number of removed chunks is logged at level `"I"` when
   at least one chunk is dropped (`ChunkDedup` label).
3. **Cross-encoder reranking** — score candidates with the cross-encoder;
   split local candidates retain their maximum associated-need raw score.
   Existing language selection, thresholds, and low-score/low-recall fallback
   controls then determine which candidates reach strategy selection.
4. **Chunk selection** — fill the context window (`final_chunks_to_llm`) from the
   surviving candidates.  *How* the window is filled depends on the strategy
   name (`ChunkSelectionService.get_selector()`), not on `filelim`.

### Score-ranked selection (DEFAULT, WIDE, ULTRA_WIDE)

The CLI rechecks context-window risk after strategy selection and changes to
`context_chunks` / `context_size`. It estimates nominal retrieved-text size from
the **active session** `final_chunks_to_llm`, the active chunker, and the effective
model window after system/output reserves—not from preset counts or candidate
`retriever_k`. Warnings suggest a narrower strategy, fewer chunks, or a larger
window supported by the actual backend. This is approximate feedback, not a
tokenizer-based fit guarantee or automatic truncation. A RAG-side override alone
cannot increase the served model's context limit.

`ScoreRankedSelector` selects chunks strictly by descending reranker score
until `final_chunks_to_llm` is reached.  `filelim` (session `per_file_limit`)
is loaded with the strategy but **not applied** by this selector, so a single
large file can contribute all of the context if its chunks score highest.

### Single-document selection (NARROW)

`SingleDocumentSelector` uses a higher `threshold` (0.60) and a smaller
`final_chunks_to_llm` (20).  After filtering, it compares the file with the
highest individual chunk score against the file that contributed the most
chunks.  When these agree, all context comes from that single file; when they
differ, the file with the most chunks wins.  `filelim` is not applied.  This
makes NARROW ideal for questions targeting a specific document.

### Per-file cap selection (`BALANCED_FILE_CAP`)

`PerFileCapSelector` is the only selector that applies `filelim`
(`per_file_limit`, default `10` for `BALANCED_FILE_CAP`; falls back to
`final_chunks_to_llm` when unset or `0`):

1. **Group** surviving chunks by source file.
2. **Rank files** by how many chunks each file contributed (most-common
   first).
3. **Iterate** over files in that order.  For each file:
   - Sort its chunks by reranker score (highest first).
   - Take at most `min(filelim, remaining_space)` chunks, where
     `remaining_space = final_chunks_to_llm − chunks_already_selected`.
4. **Stop** once `final_chunks_to_llm` is reached.

This prevents any single file from dominating the context window and
ensures that multiple source documents can contribute, which is useful
when the answer spans several files.

```text
Retriever candidates (retriever_k)
  │
  ▼
Cross-encoder reranking (threshold filter)
  │
  ▼
strategy?
  ├── DEFAULT / WIDE / ULTRA_WIDE ──▶  ScoreRankedSelector     ──▶  context window
  │
  ├── NARROW ──────────────────────▶  SingleDocumentSelector  ──▶  context window
  │
  └── BALANCED_FILE_CAP
        │
        ▼
      PerFileCapSelector
        │
        ▼
      Group by file → rank files by frequency
        │
        ▼
      Per file: take top-scored chunks up to filelim
        │
        ▼
      Context window filled
```

`filelim` can also be overridden at query time through the API or the
OpenWebUI Controls sidebar (as `per_file_limit`) without changing the config file.

## 💬 Chat Context

`ChatContext` (`src/Chat/ChatContext.py`) manages multi-turn conversational
memory stored in a dedicated ChromaDB collection (`<collection>_ChatContext`).
Each question/answer pair is upserted as a turn with a monotonically
increasing `turn_index` and keyed by `conversation_id` + `chat_name`.

### Retrieval

When `use_chat_context` is enabled, `_fetch_context_docs` pulls up to
`turns` entries for the current chat, file filter and query language, and
sorts them by `turn_index` for query rewriting.

### Pruning

Before a new turn is stored, `_prune_chat_context` checks whether the stored
entry count for the current chat, file filter and query language exceeds `turns`:

1. Fetch entries for the current language and sort them by `turn_index`.
2. Take the oldest `prune_batch` entries.
3. Join them into one entry tagged with that language. The default pruning
   function concatenates the text; it does not call an LLM.
4. Delete only the selected entry IDs from the collection.

Each pruning pass replaces the selected entries with one aggregate, preserving
the other entries. The aggregate counts as one entry in the rewrite window.

### Configuration knobs

| Key | Purpose | Default |
| --- | --- | --- |
| `turns` | Pruning threshold per chat, file filter and language. Exceeding this triggers a pruning pass before the next turn is added. | `5`-`10` (strategy-dependent) |
| `prune_batch` | Pruning granularity — how many oldest entries are joined into one aggregate per pass. | `5` |
| `max_history_turns` | Max recent turns considered for salient referent analysis; `0` = unlimited. | `3` |
| `use_chat_context` | Enable/disable use of chat context. | `True` |

### Query Rewrite (Coreference Resolution)

`Orchestrator` selects a rewrite mode and builds the retrieval plan before
retrieval. `salient` and `salient_fallback` resolve references deterministically
in the user's language before splitting or translation; only
`salient_fallback` may use the newest compatible answer for a validated LLM
fallback. `last_answer` uses the latest-answer rewrite during normalization;
`off` skips rewriting. If splitting is enabled, each validated retrieval
question is normalized and gated separately. See the current flow below.

![Query Rewrite, Referent Resolution, and Splitting Before Retrieval](Documentation/FlowCharts/rag_query_rewrite_correct_flow.png)

[Mermaid source](Documentation/FlowCharts/rag_query_rewrite_correct_flow.md)

#### Worked examples

**Initial turn:**

> **User:** Tell me about hedgehogs  
> **Assistant:** Provides information about hedgehogs.

**Follow-up turn:**

> **User:** What do *they* eat?

If resolution succeeds, *they* refers to **hedgehogs**, producing the
self-contained retrieval query **“What do hedgehogs eat?”**. Salient resolution
uses the eligible history window; its latest-answer fallback uses only the
preceding assistant answer about hedgehogs. An unresolved reference leads to
clarification rather than a guessed subject.

**Illustrative answer after retrieving diet evidence:**

> **Assistant:** Earthworms, beetles, slugs, caterpillars, millipedes,
> earwigs, and spiders. Snails if nothing else is available.

This answer is the output of the follow-up turn, not the history used to
resolve *they*. The actual answer depends on the retrieved evidence.

#### What the rewriter sees

Each conversation turn is stored by `ChatContext.add_chat_turn()` in the
following format:

```text
[File: <file_name>]          … or [No file filter] when no file= is active
USER: <user query>
ASSISTANT: <LLM response>
```

Metadata stored alongside each turn:

| Field | Source | Purpose |
| --- | --- | --- |
| `conversation_id` | UUID generated at session start | Groups all turns in one session |
| `turn_index` | Monotonically increasing counter | Ordering / sliding window |
| `timestamp` | UTC ISO-8601 | Auditing |
| `chat_name` | `session.chat_name` | Separates independent chat threads within the same collection |

The `chat_name` is a user-visible label (set at startup or via the `chat=`
command) that keeps conversation threads isolated.  The `file_name` tag is
the active `file=` filter at the time the turn was recorded; it is `""`
(shown as `[No file filter]`) when no file filter is set.

#### Current query rewrite and split flow

```text
User request
  |
  +-- Prepare turn; `new:` clears history and prevents reuse
  |
  +-- Select rewrite mode
  |     |
  |     +-- salient / salient_fallback
  |     |     +-- Load scoped compatible history when allowed
  |     |     +-- Resolve references deterministically in the input language
  |     |     +-- salient_fallback only: validate a latest-answer LLM fallback
  |     |
  |     +-- last_answer: use the latest-answer LLM route during normalization
  |     +-- off: skip rewriting
  |
  +-- Split enabled?
  |     |
  |     +-- Yes: split request; validate needs and preserve resolved references
  |     |     +-- Normalize and gate each retrieval question; no MultiQuery
  |     |     +-- Action-only: reuse an eligible prior subject or clarify
  |     |
  |     +-- No: normalize the whole query
  |           +-- MultiQuery only when enabled and no resolver decision exists
  |
  +-- Retrieval gates for every query
        +-- blocked: clarify / refuse
        +-- pass: run enabled retrieval stages
```

For English retrieval, normalization translates the input before a legacy LLM
rewrite and translates rewritten output directly when needed. Native retrieval
skips translation; the strict language retry is conditional and currently not
reached by orchestrated turns. A deterministic
resolver trace prevents a later LLM rewrite from replacing its decision. The
[detailed Mermaid flow](Documentation/FlowCharts/rag_query_rewrite_correct_flow.md)
shows fallback validation and decomposition failure paths.

#### Prompt rules

The topic-detect prompt (`_PROMPT_TOPIC_DETECT` in `Config_RAGChat_Prompts.py`)
enforces strict rewrite constraints: resolve pronouns from recent context,
avoid adding new facts or retrieval metadata, preserve intent and language,
and return JSON-only output fields used by the post-parser decision logic.

#### Rewrite model and configuration

The rewrite model is selected independently via `_ACTIVE_LLM_REWRITE_PROMPT`
(`Config_Models.py` selects the active implementation). Rewrite-specific LLM
parameters are configured in `_QUERY_REWRITE` in `Config_RAGChat_Rewrite.py`,
separate from the main chat LLM parameters.

| Key | Purpose | Default |
| --- | --- | --- |
| `_QUERY_REWRITE.mode` | `salient`, `salient_fallback`, `last_answer`, or `off`. | `salient_fallback` |
| `_QUERY_REWRITE.LLM_PARAM.temperature` | Sampling temperature for the rewrite LLM. | `0.05` |
| `_QUERY_REWRITE.LLM_PARAM.top_k` | Top-k sampling for the rewrite LLM. | `10` |
| `_QUERY_REWRITE.LLM_PARAM.top_p` | Nucleus sampling for the rewrite LLM. | `0.9` |
| `_QUERY_REWRITE.LLM_PARAM.num_predict` | Max output tokens for the rewrite LLM. | `256` |

> **`context_size_override`** — when a per-request context-size override is active
> (`session.context_size_override`), the rewrite sub-call honors it in the same
> way as the main chat call: `num_ctx = min(context_size_override, context_limit)`.
> The override is never silently ignored by the rewriter.

### User-Query Translation

The orchestration flow selects the retrieval language. English flows can
normalize non-English queries to English; native flows preserve the query
language. Language-aware indexed retrievers may additionally shape or translate
queries for individual corpus-language buckets, according to flow settings.

Translation is performed by `Compliance.SharedHelpers` using Argos Translate.
The engine runs offline with locally installed Argos language packages.

The backend is configurable globally via `_QUERY_REWRITE.TRANSLATION_BACKEND`
in [Config_RAGChat_Rewrite.py](src/Configuration/Config_RAGChat_Rewrite.py) or per-turn via the
`translation_backend` session key:

| Value | Engine | Notes |
| --- | --- | --- |
| `"argos"` | Argos Translate (OPUS-MT) | Light-weight, offline query normalisation. Source→EN pairs must be installed for user-query translation; keep EN→X pairs for compliance banlist localization. |
| `"off"` | Disabled | Query sent to retrieval as-is. |

### Diagnostic log messages (rewrite)

Every exit path logs an informational reason so the user always knows why a
query was or was not rewritten:

| Condition | Message |
| --- | --- |
| Rewriting disabled | Query rewrite is disabled -- using original query |
| No conversation history | No conversation history -- skipping rewrite |
| LLM call error | LLM call failed -- using original query: *error* |
| Empty LLM response | Empty rewrite response -- using original query |
| LLM returned query unchanged | LLM returned query unchanged -- no rewrite needed |
| Query was rewritten | Shows old -> new query plus an orange hint about `rewrite_context` / `use_chat_context` |

## ⛔ Exclusion + Incremental Hash Check (Skip Unchanged Files)

### 🎯 Goal

Prevent reprocessing of unchanged files and explicitly exclude non-compliant files.

### 🧩 Components

- Document hash in Chroma DB metadata will be compared on document extraction
  If same hash, don't process
   `PROCESS_IF_UNCHANGED` = False
  This setting applies to `RAGLoad` only

- Exclusions files in ./Exclusions directory contain paths of excluded files
  If a file is in Exclusion list it will not be processed on document extraction
  `USE_EXCLUSIONS` = True
  Files are added to the exclusion list if they are flagged for HUMAN_REVIEW

## 📂 Classify‑then‑Load

`RAGLoad` can optionally restrict document ingestion to files that were previously
classified by `DocClassify`. Instead of loading every file found in `DOC_DIR`,
`RAGLoad` reads the classification CSV that `DocClassify` produced and builds an
allow‑set of file paths. Only files present in that allow‑set are extracted,
chunked, and upserted into the vector store; all other files are skipped.

The operator points `RAGLoad` at the CSV by setting `LOAD_FROM_CLASSIFY_CSV` to
its path, absolute or relative to the current directory.
For example: `--load-from-classify-csv logs/DocClassify/DocClassify_OK_20260317_111105.csv`.

When the classify‑then‑load filter is active, **exclusion checks are bypassed**.
`DocClassify` already evaluated exclusions during its run, so the CSV output
reflects them. Re‑applying exclusions in `RAGLoad` would be redundant and could
produce inconsistent results if the exclusion list changed between runs. The CSV
allow‑set is therefore treated as the sole authority for which files to ingest.
When no CSV filter is active, the normal `USE_EXCLUSIONS` check applies as before.

If the CSV file is not found, `ClassifyCSVReader` raises
`ClassifyCSVNotFoundError` and execution stops.

### Configuration

| Key | Type | Default | Purpose |
| --- | --- | --- | --- |
| `LOAD_FROM_CLASSIFY_CSV` | string | `""` | Path to a `DocClassify` CSV. Absolute, or relative to the current directory. When non-empty, only listed files are ingested. |
| `CLASSIFY_CSV_QUERY` | string | `""` | Optional SQL WHERE clause. When non-empty the CSV rows are loaded into an in-memory SQLite table and only rows satisfying the expression are included in the allow-set. Standard SQLite syntax is supported (`LIKE`, `AND`, `OR`, `NOT LIKE`, `=`, `!=`, `IN`, etc.). Example: `"Mammal LIKE '%Yes%'"`. |

Classification results are heuristic and probabilistic — false positives and false
negatives will occur. The filter does not add, verify, or guarantee any legal,
regulatory, or compliance status of the ingested documents.

For the full parameter reference, see [📂 Classify‑then‑Load in CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md#-classifythenload).

### 🔗 See Also

For class-level design and relationships, see:

- `Documentation/ClassGraphs/`

## ⚠️ Error Handling

Critical exceptions are raised on compliance violations and infrastructure failures; see [src/Commons/Exceptions.py](src/Commons/Exceptions.py) for full reference. All custom exceptions inherit from `RAGLCCException`.

**Compliance-related** (fail-fast):

- `ComplianceViolationError` - Base compliance failure (stops execution)
- `PromptComplianceError` - User prompt or LLM response fails compliance check
- `LLMComplianceCheckError` - LLM-based validation returned non-compliant result
- `ArgosConsentMissingError` - Argos Translate stanza download enabled but license not yet accepted via `ArgosTranslatePackages.py`

**Infrastructure / Configuration** (fail-fast):

- `DeviceConfigurationError` - Invalid device settings (e.g., CPU + 16-bit incompatible)
- `ConfigurationError` - Missing or invalid config values
- `ConfigPathError` - Configuration key path cannot be resolved
- `ModelLoadError` - LLM or embedding model fails to load
- `CollectionNotFoundError` - ChromaDB collection does not exist at expected path
- `InvalidCollectionName` - Collection name contains path separators or invalid characters
- `ChromaInstallCurrentEmbeddingsMismatch` - ChromaDB refuses metadata update (e.g. distance function mismatch); delete the collection and re-run RAGLoad
- `EmbedModelMismatch` - Embedding model or quantization bits differ from what is stored in the collection; re-run RAGLoad with `RETRIEVAL_STORES_KEEP = False`
- `OllamaNotRunning` - Ollama server not reachable
- `PersistDirError` - Persistence directory missing or inaccessible
- `NoVirtualEnvError` - Python virtual environment not detected

**Data / Processing**:

- `DataProcessingError` - Document extraction or critical processing fails
- `LLMResultError` - LLM result is invalid or cannot be parsed
- `RerankError` - Cross-encoder reranking fails or is not possible
- `ExclusionsError` - Exclusions file or exclusion logic fails
- `DocumentsDirError` - Documents directory missing or inaccessible
- `ClassifyCSVNotFoundError` - Required DocClassify CSV log file not found (e.g. wrong run stamp or missing OK CSV)
- `UnsupportedLanguageError` - Document language not installed in Argos Translate and `UNSUPPORTED_LANGUAGE_ACTION` is `NOT_OK`

**Network / Downloads**:

- `InternetConnectionDisabledError` - Internet access required but not available
- `HFDownloaderError` - Hugging Face model download fails
- `HfHubHTTPError` - Hugging Face Hub returns an HTTP error during model download
- `UserNoDownLoadAccept` - User declined model download consent

**Strategy**:

- Fail-fast on compliance violations; downstream finally-blocks execute for cleanup
- Explicit error messages intended to assist debugging
- Debug-level detailed context in logs
- Graceful degradation where safe

## 📝 Logging Architecture

Three-tier logging:

1. **User-Facing** - `PrettyWriter` with colored output
2. **Operational** - Standard Python logging module
3. **Debug** - Conditional `DEBUG_LEVEL` output via `DebugHelper` (see [Debug Levels in CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md#-debug-levels) for the full level table and string format)

Some debug levels include user queries, conversation data, retrieved content,
or LLM inputs and outputs. Session diagnostics (3320), for example, can expose
query and conversation state in the terminal and run log.

## 🔄 Session Management

`Session` object maintains per-conversation state:

- User context
- Collection selection (collections can be switched on the fly)
- Query parameters  (tokens, use chat context, thresholds, temperature etc.)
- Chat name (chats can be switched on the fly)
- Conversation history reference
- `mark_text: bool` — whether visual marking is active for this session
- `marked_documents: list[tuple[str, bytes]]` — in-memory `(source_path, highlighted_bytes)` pairs produced by `_mark_sources()`
- `chunk_texts_for_grounding: list[str]` — raw chunk texts used by `Grounder.ground_answer_cli()` to highlight grounded answer sentences
- `grounding_proxy_text` / `grounding_proxy_sentences` — translated answer proxy used for grounding when answer and evidence languages differ
- `summary_statements` — structured summary statements with `context_chunk_ids` for summary grounding
- `answer_confidence_result` — the turn's `AnswerConfidenceResult` (retrieval confidence plus quality review); cleared on turn reset

## ⚡ Performance Considerations

Optimize memory and throughput via [batch processing](#-batch-processing), [caching](#-caching), and [quantization](#-quantization).

### 📦 Batch Processing

- Documents processed in batches for memory efficiency
- Embedding batched to minimize model overhead
- Batch sizes: `_CHUNKERS.SEMANTIC.EMBED_BATCH_SIZE`, and optional `BATCH_SIZE` for vLLM

### 💾 Caching

Caching is used throughout RAG-LCC to improve performance and reduce redundant computation:

- **Phrase Embeddings**: Embeddings for phrases and banned keywords are cached in memory to avoid repeated model inference
- **Algorithm Artifacts**: Cosine, KeyBERT, BM25, and Regex algorithms cache intermediate results (such as token frequencies, IDF values, and extracted keyword matrices)
- **Model and Transformer Caching**: Loaded embedding models and sentence transformers are cached locally
- **Configuration**: Configuration files are parsed and cached once at startup

These caching strategies are intended to reduce redundant computation and may improve performance depending on workload and environment.

### 📊 Quantization

- 32-bit (default) or 16-bit (GPU only) embeddings
- Reduces memory and improves inference speed
- Configurable via `EMBEDDER_BITS` and `USE_CPU`

## 🔌 Extension Points

**New Detection Algorithms**: Take one of the existing algos as reference.
Subclass `ScorerBase`, implement `_verify_impl()` (called through the timing wrapper `verify()`) and `return_algo_result()`, and return a list of `ComplianceAlgoResult`

```Python
@dataclass
class ComplianceAlgoResult:
    algo: str | None
    phrase: str
    score: float | None
    threshold: float | None
    detail: str | None = None
    meta: Dict[str, Any] | None = None

class ScorerBase(ABC):
    @abstractmethod
    def return_algo_result(self) -> List[ComplianceAlgoResult]:
        """Return detection results as a list of ComplianceAlgoResult."""
        raise NotImplementedError

    @abstractmethod
    def _verify_impl(self, *args: Any, **kwargs: Any) -> List[ComplianceAlgoResult]:
        """Scorer logic — implement in each subclass."""
        raise NotImplementedError
```

- Add new algorithm to `AIHelpers.run_ensemble_checks()`
- Add new algorithm to `Config_Banned_Detection.py`

**New Configuration**: Add to appropriate `Config_*.py`
**Custom Helpers**: Add utilities to `Helpers/`
**New Document Formats**: Extend `ValidExtensions.py`, `Pipeline/LoadAndClassifyProcessor.py`

## 🌳 Source Tree

See the [source tree in Component Hierarchy](#-component-hierarchy).

## 🧵 Thread Safety

RAG-LCC is intended to run by a **single user**. There is no locking implemented.

- Database access is Chroma-handled
Chroma is thread‑safe, but not process‑safe [Reference](https://cookbook.chromadb.dev/core/system_constraints/)
- Singleton patterns guard against concurrent instantiation

### 💻 Local Development

- All models local
- File-based persistence
- DEBUG_LEVEL "Standard" or higher for development

---

For implementation details, see code documentation in individual modules.
