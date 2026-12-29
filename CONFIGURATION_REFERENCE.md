<!-- markdownlint-disable MD033 MD060 MD024 MD022 MD031 -->
# 📚 RAG‑LCC — Configuration Reference

← Back to [README](README.md) · See also: [INSTALL.md](INSTALL.md) · [ARCHITECTURE.md](ARCHITECTURE.md)

Configuration files live under [`src/Configuration/`](src/Configuration/). Use [Configuration by task](#configuration-by-task) to find settings by what you want to change. **For individual fields and their owning modules, see the [architecture configuration field inventory](ARCHITECTURE.md#configuration-field-inventory).** For runtime flow and precedence, see the [architecture configuration guide](ARCHITECTURE.md#-configuration-system); [README](README.md) provides the project overview.

---

## Configuration by task

### 📄 Document Processing & Chunking

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Chunkers** | `TABLE`, `RECURSIVE`, `SEMANTIC`, `HEADING`, `SLIDING_WINDOW`, `SENTENCE_WINDOW`, `SLIDE`, `PDF_PAGE` | Split documents into retrievable chunks. Each chunker uses different strategies: RECURSIVE uses fixed word counts with overlap; SEMANTIC breaks at semantic boundaries using embedding similarity; HEADING preserves document structure; SLIDING_WINDOW overlaps sentences; TABLE/SLIDE/PDF_PAGE are format-specific. |
| **Chunker Profiles** | `DETAILED`, `FAST` | Control chunker routing per file type. DETAILED maps specific chunkers to file extensions (e.g., PDF→PDF_PAGE, .docx→HEADING); FAST uses RECURSIVE for everything. DETAILED provides better quality but slower processing. |
| **Chunk Size** | 200-256 words (configurable per chunker) | Maximum words per chunk. Affects retrieval granularity and context window usage. Larger chunks provide more context but reduce precision. |
| **Semantic Chunking** | `BREAKPOINT_PERCENTILE`: 15%, `MAX_CHUNK_SIZE`: 256 words | Controls semantic boundary detection. Lower percentile = more aggressive splitting. MIN_SENTENCE_WORDS merges short fragments to prevent noisy embeddings. |
| **Office Document Extraction** | `Word`, `Power Point`, `Excel` | Toggles extraction from MS Office formats. Disable if Office components are not installed. |
| **Tesseract OCR** | `TESSERACT_PATH`: configurable paths | Path to Tesseract executable for OCR on image-based PDFs and image files. Platform-specific (`Windows\|Linux`). |
| **Collection Management** | `RETRIEVAL_STORES_KEEP`: True/False | Controls ChromaDB/BM25/Graph/Regex lifecycle. False wipes and rebuilds all four on every RAGLoad run; True preserves existing stores (incremental mode). |
| **Collection Name** | `COLLECTION`: "Test" (default) | Identifies the active ChromaDB collection, BM25 index, graph index, and regex index. Switch collections to maintain separate document sets. |
| **Exclusions** | `USE_EXCLUSIONS`: True/False, CSV files in Exclusions/ | Skip files that previously triggered banned-word detection. Prevents reprocessing rejected documents. |

### 🔍 Retrieval & Search

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Retrieval Strategies** | `NARROW`, `BALANCED_FILE_CAP`, `DEFAULT`, `WIDE`, `ULTRA_WIDE` | Pre-configured retrieval profiles balancing precision/recall. Control final_chunks_to_llm (20-1500), retriever_k (60-3000), threshold (0.45-0.60), and per-file limits. |
| **Retriever selection** | Flow `run_vector`, `run_bm25`, `run_graph`, `run_regex`, `run_hyde`; session switches | Select an orchestration flow and adjust its retriever switches. Use `web_search=web_only` for web-only retrieval. |
| **Optional HyDE** | `run_hyde`, session `hyde`, `_HYDE` settings | Search ChromaDB with a generated hypothetical passage; enabled in `MONSTER`, off in other shipped flows, and not a separate retrieval mode or index. [Details](#optional-hyde-retrieval-config_hydepy). |
| **Orchestration Flows** | `NATIVE_ALL`, `ENGLISH_ALL`, `ENGLISH_ALL_MULTILEG`, `ENGLISH_ALL_WORDNET`, `ENGLISH_ALL_NO_REWRITE`, `ENGLISH_ALL_NO_RERANK`, `ENGLISH_VECTOR`, `ENGLISH_BM25`, `ORIGINAL_VECTOR` | Turn-level flow profiles from `Config_Orchestrator.py` that gate query-source selection, local/web stages, retriever stage switches, reranking, and grounding before final context assembly. |
| **Final Chunks to LLM** | 20-1500 chunks (strategy-dependent) | How many chunks are sent to the LLM after retrieval and selection. Directly affects context window usage and answer quality. |
| **Retriever K** | 60-3000 candidates (strategy-dependent) | How many candidates each retriever fetches before fusion/reranking. Higher = better recall but slower. |
| **File Limit** | `filelim`: 0-20 chunks per file | Maximum chunks allowed from any single file in final selection. Enforces cross-file diversity. 0 = no limit. |
| **Single-Chunk Boost** | `SINGLE_CHUNK_SCORE_BOOST`: 1.25 | Boosts the threshold score of a local file represented by one candidate chunk. |
| **HNSW Parameters** | `THOROUGH` (512 neighbors), `COMPACT` (64 neighbors) | Control ChromaDB vector index structure. THOROUGH explores more neighbors for better recall at cost of speed/memory; COMPACT favors speed and precision. |
| **BM25 Parameters** | `k1`: 1.2, `b`: 0.75, `rrf_k`: 60.0 | Okapi BM25 tuning. k1 controls term-frequency saturation; b controls length normalization; rrf_k is the Reciprocal Rank Fusion constant for combining retrievers. |
| **Graph Index** | Entity types: `PERSON`, `ORG`, `GPE`, `PRODUCT`, `WORK_OF_ART`, `LAW`, `NOUN_CHUNK` | Configures entity extraction for graph-based retrieval. Entities are extracted with spaCy NER during indexing and linked by co-occurrence. NOUN_CHUNK captures domain terminology. |
| **Graph Traversal** | `max_hops`: 2, `max_candidates`: 50, `min_edge_weight`: 1 | Controls graph query expansion. max_hops limits BFS depth; max_candidates caps results before top-k; min_edge_weight filters weak co-occurrences. |
| **Reranking** | Flow `run_rerank`, session `rerank`, selected cross-encoder | Enables/disables neural reranking of candidates. The active cross-encoder is selected by `_ACTIVE_CROSS` in `Config_Models.py`. |
| **Rerank Threshold** | 0.45-0.60 (sigmoid score) | Cross-encoder score floor after reranking. Lower = more permissive. If enabled and the best local raw score mapped through sigmoid is below this floor, fallback bypasses pool thresholding and uses retrieval-score ranking before strategy caps. Web scores do not determine the trigger. |
| **RRF Weights** | `vector_weight`, `hyde_weight`, `bm25_weight`, `graph_weight`, `regex_weight`, `web_weight` | Nonnegative per-retriever Reciprocal Rank Fusion weights. 1.0 = full weight; 0.0 = disabled. |

### Optional keyword/action splitting

[`Config_KeywordActionSplitter.py`](src/Configuration/Config_KeywordActionSplitter.py)
defines `_KEYWORD_ACTION_SPLITTER` and its prompt for both RAGChat and
RAGChatService. It is **on by default**. Disable it per session with
`keyword_action_splitter=false` or `enable_keyword_action_splitter=false`, or per
API request with `"enable_keyword_action_splitter": false`. Selecting another
flow resets session flow switches. Set `"use_keyword_action_splitter": true`
in a flow for a permanent flow-specific setting. The shipped flow defaults are
defined in `_ORCHESTRATION_FLOWS` in `Config_Orchestrator.py`.

These are **session settings**, not application-startup flags:

```text
orchestrator_flow=ENGLISH_ALL
keyword_action_splitter=true
debug_level=3000
keyword_action_splitter?
```

Use `keyword_action_splitter=false` to restore ordinary retrieval and MultiQuery
when otherwise enabled. In an API request, use `enable_keyword_action_splitter`
as a JSON boolean alongside the normal request fields. Session/request settings
override the flow default; picking a different flow reapplies that flow's defaults.

| Setting | Default | Purpose |
| --- | --- | --- |
| `max_retrieval_queries` | `8` | Bound local information-need fan-out. |
| `min_keywords` / `max_keywords` | `3` / `8` | Suggested minimum and enforced maximum for retrieval keywords; fewer valid terms are accepted. |
| `LLM_PARAM` | temperature `0.05`, top_k `10`, top_p `0.9`, num_predict `1024` | Requested decomposition sampling/output parameters; shared model/token-budget resolution determines the effective call limits. GPU use follows the central `OLLAMA_USES_GPU` endpoint switch. |

The JSON result has `subject_query`, `retrieval_queries`, `key_words`, `entities`,
`action_part`, `answer_instruction`, and boolean `requires_previous_context`;
it has **no `intent` field**. For a
follow-up in salient modes, reference resolution runs before splitting and
normalization preserves its decision. In `last_answer` mode, splitting preserves
unresolved references and eligible contextual questions consult the latest
compatible answer. Self-contained split questions skip history rewriting.
Only the questions are normalized; actions and answer
instructions are kept unchanged. Retrieval, compliance, and intent gates
check each resolved question before retrieval.
Enabled Vector, BM25,
Graph and Regex retrievers search the information needs; BM25 also gets a keyword-only
leg when enabled with nonzero weight. Optional HyDE runs once using the resolved main
query, and its hits are associated with the split needs. Existing language shaping and metadata filters still apply. Decomposition
replaces MultiQuery paraphrase generation for that turn rather than multiplying
its fan-out. Decomposition failure stops retrieval and requests clarification.
Generic action verbs accidentally returned as keywords are removed with an
explicit warning. The remaining keywords must still satisfy the configured
count limits; otherwise decomposition fails rather than inventing replacements.
String lists are deduplicated case-insensitively. Entity grounding compares
casefolded, whitespace-normalized supplied text. Invalid JSON, schema or counts
stop splitting with a warning. Ungrounded entities or dropped required references
trigger one corrective attempt. If only ungrounded entities remain and there is
no action or history dependency, a single simple question with an explicit noun
subject and no unresolved reference may use the original question with a warning;
the rejected decomposition and keywords are discarded. Other failures request
clarification rather than guessing replacement fields.
On successful splitting, decomposed needs replace the main local query text;
local reranking uses the corresponding language-shaped needs and keeps the
maximum raw relevance score per chunk. Keyword-only chunks are scored against
all needs; per-need scores remain available for diagnostics. Existing query-source
selectors still govern the guardrail and web paths. Without splitting, prepared
document-language queries also take precedence for matching local rerank
candidates; web and unmatched local candidates use `reranking_query_source`.

The splitter uses `_ACTIVE_LLM_REWRITE_PROMPT` and its `_LLM_REWRITE_PROMPT`
provider/model configuration in [Config_Models.py](src/Configuration/Config_Models.py).
There is no separate splitter model selector. It is a non-streaming JSON call
using shared `LLMCaller`, `TokenBudget`, and `FileUtils.try_parse_json`.
The prompt receives `original_request` and the effective retrieval language.
The optional `translated_request` and `accepted_rewrite` fields are empty in
the split-first orchestration. Translation remains flow-controlled and follows
splitting. In that same call, the multilingual splitter classifies the complete
original request using `requires_previous_context`, before its decomposed
questions are rewritten. No extra translation or model call is needed, and
the decision is reset each turn rather than cached across conversations.
Self-contained requests skip
history-aware rewriting for every question, including native-language retries,
so a question such as "the described animals" cannot inherit an unrelated
previous topic. Genuine follow-ups still resolve previous-turn referents, and
action-only follow-ups can still inherit the previous validated subject.
Within-request pronouns follow `enable_pronoun_substitution`.

Subject-reference checks use the original-language spaCy pipeline. Demonstratives
use `PronType=Dem`; pronominal adverbs also use the pipeline's `PROAV` tag.
Interrogatives and explicit noun/partitive groups are distinguished using
morphology and dependencies, rather than English/German word lists.
For selector forms missing reliable tags, contextual English seeds ("Which one?"
and "Which ones?") are translated locally through `SharedHelpers`' strict,
language-aware Argos cache. A singleton caches the derived surface/lemma forms
by language and spaCy pipeline, with no synonym expansion. No user text or
turn-dependent resolution decision is stored in this vocabulary cache.
Missing or failed seed translations produce a warning and leave grammatical
checks active; failed translations are not cached as successful vocabulary.
This hybrid still requires an appropriate spaCy model and translation packages
for lexical fallback; it does not guarantee support for every language or
correctness of every model parse.

Splitter diagnostics at debug level 3000 contain only `Query:` lines and `Action:`,
using brown text without debug indentation. Inputs, answer instructions,
entities, keywords, and splitter timing are not dumped. Decomposition failures and
keyword-cleanup warnings retain warning styling. Normal writer redaction and
explicit quiet-context suppression still apply.

CLI answers and API responses include the **Rendered user query** in the
query-details block, with a document icon and a literal Markdown code block.
This is the exact `{input}` passed to the answer prompt: the user request,
answer/action instructions, resolved subject and any added evidence instruction.
It excludes the surrounding prompt template and retrieved chunks. Search and
action icons are plain Unicode, with no terminal escape sequences in API
notices. The same rendered query is logged in bright brown when the session's
debug-level-3000 guard is active. It is not shown when retrieval stops for
clarification, an error, or no results.
For API answers, the generated answer body is shown under an **Answer** heading
in a Markdown blockquote; tables and other Markdown are rendered normally, while
query details, source links, and confidence notices remain outside it. Its visual
style depends on the client. RAGChat keeps the chat icon on the first terminal
section and separates subsequent sections with a blank line.

Existing fusion, candidate caps, language selection, deduplication, thresholds
and chunk-selection strategies are preserved; there are no per-query context quotas.
Decomposition can improve comparison retrieval but does not guarantee evidence
for every subject/dimension survives selection.

Final-answer templates live in
[`Config_RAGChat_Prompts.py`](src/Configuration/Config_RAGChat_Prompts.py):
`_PROMPT_KEYWORD_ACTION_ANSWER` wraps `{user_query}`, `{answer_instruction}`
and `{action_instruction}`; `_PROMPT_KEYWORD_ACTION_OPERATION` formats
`{action_part}` only when an operation is present. Customize these to change
the split-answer wording or default list/table formatting. The decomposition
prompt remains in `Config_KeywordActionSplitter.py`. Ordinary unsplit queries
do not use these templates.

| Prompt lookup key | Configuration file | Format placeholders |
| --- | --- | --- |
| `_PROMPT_KEYWORD_ACTION_SPLITTER` | [Config_KeywordActionSplitter.py](src/Configuration/Config_KeywordActionSplitter.py) | `{input_json}`, `{retrieval_language}`, `{pronoun_substitution}`, `{max_retrieval_queries}`, `{min_keywords}`, `{max_keywords}` |
| `_PROMPT_KEYWORD_ACTION_ANSWER` | [Config_RAGChat_Prompts.py](src/Configuration/Config_RAGChat_Prompts.py) | `{user_query}`, `{answer_instruction}`, `{action_instruction}` |
| `_PROMPT_KEYWORD_ACTION_OPERATION` | [Config_RAGChat_Prompts.py](src/Configuration/Config_RAGChat_Prompts.py) | `{action_part}` |

For each **Prompt lookup key**, edit the corresponding **Configuration file**
shown in the table and preserve that prompt's listed format placeholders.
Escape literal JSON braces as `{{` / `}}`. `action_part=null` omits the
operation template, not the answer instruction. These templates supplement the
main answer prompt; the splitter prompt is sent in a separate LLM call.

Standard debug level **3000** reports input variants, validated output, local
queries/hit counts, query associations and the final answer instruction.
No additional splitter turn-summary line is printed. Debug text is not
answer/history content.

Web search and its prefilters still use the existing normalized query; history
still stores the original user text and generated answer. The dedicated
`summarize:` / `summary:` commands bypass splitting and retain full-document
summarization. Standalone operations requiring no retrieval
are explicitly unsupported; this switch does not enable agentic tool execution.

### Retrieval diagnostics

Confidence settings and the judge prompt are defined in
`src/Configuration/Config_Confidence.py`. Quality scoring reads
`_QUALITY_CONFIDENCE` through the merged `Config` lookup,
not directly from a particular configuration module. Each orchestration flow in
`src/Configuration/Config_Orchestrator.py` sets `confidence_evaluation` (default
`both` for every shipped flow). The session parameter of the same name overrides
that default; `flow` shows it at F53 and F55:

| Mode | Evaluation |
| --- | --- |
| `off` | No additional diagnostics or judge call. |
| `heuristic` | Static retrieval diagnostics only; never calls the judge. |
| `llm` | Answer-only text ratings; never computes or substitutes quality heuristics. |
| `both` | Separate retrieval diagnostics and answer-only text ratings; no averaging. |

Set the session mode with `confidence_evaluation=llm`, or enter `confidence_evaluation`
to choose one or return to the flow's default.
The API accepts `"confidence_evaluation": "llm"` (invalid values return HTTP 400).
Selecting a flow resets the override, like other flow settings.
The old `_QUALITY_CONFIDENCE.enabled` and `llm_judge.enabled` switches are removed.
`emit_in_answer_block` controls display after the retrieval-confidence metrics.
The judge template is also resolved through `Config` using
`_PROMPT_QUALITY_DIMENSION_JUDGE`, so configuration overrides apply to the
prompt. Retrieval and review results share one
`Session.answer_confidence_result` object, passed explicitly to evaluation and
answer-rendering helpers. CSV logging reads that object. Judge call failures are logged and stored on
the result. In `both` mode, a failed judge leaves explicitly labelled
heuristic-only scores. In `llm` mode, a failed or invalid judge produces no
quality scores, logs the failure, and sets `quality_mode=llm_failed`; there is no
heuristic fallback. Resetting turn state clears the
entire result.
Retrieval metrics appear under `Retrieval and heuristic confidence:` when
retriever details are available, or `Heuristic Confidence:` otherwise.
When retrievers run, the same table also shows each retriever's best native
score from successful searches before fusion or web pre-filtering, including
query variants. Each row represents a retriever and the retrieved document's
language (normalized using configured language aliases), not the query language
or necessarily a language selected for the final answer. The `Lang` column uses
`?` for missing or unusable language metadata; `n/a` means the retriever returned no
hits. Vector and HyDE use Chroma distance (lower is better); web uses
a search-rank proxy; BM25, Graph and Regex use their own higher-is-better
scores. These scales are not comparable. `no hits` means successful searches
returned nothing; `unavailable` or `partial` indicates missing or invalid
scores. Hits are summed across successful searches, including duplicates.
The side-by-side fusion panel counts local candidates before and after the
cap, before web results are appended; language-scoped counts sum the language
groups. Best RRF is measured before the cap and is unavailable when fusion
does not run. The reranker panel counts candidates with finite raw scores,
and shows their best and top-three mean before language filtering. Selected
is the final evidence count. Skipped and unavailable stages are identified.
These display-only values do not change the heuristic.
The CLI splits the retrieval panels across two tables when the terminal is
narrow; service responses retain a single Markdown table for those panels.
Heuristic explanations appear next to their values. When enabled, static
diagnostics and answer-text LLM review appear side by side below the retrieval
panels, or separately on narrow terminals. The judge header identifies the model.
In the CLI, only the confidence status line is coloured by level; the diagnostic
details below it use the normal answer foreground.

#### What the diagnostics mean

Each displayed value includes an explanation of what it measures and what it
does not establish. All values are uncalibrated diagnostics, not probabilities.

| Static diagnostic | Formula / interpretation | Limitation |
| --- | --- | --- |
| Evidence relevance | `0.55 * top_score + 0.35 * mean_top3 + 0.10 * (not fallback)` | Retrieval scores, not factual accuracy of the answer. |
| Retrieval capacity utilization | `0.70 * selected/target` (ratio capped at 1) plus `0.30 * min(selected/6, 1)` | Evidence quantity, not whether the question was fully answered. |
| Evidence availability | `0.70 * relevance_support + 0.20 * evidence_presence + 0.10 * evidence_quantity` | Does not verify citations or claim-to-source support. |

`relevance_support` is the mean of the top score and top-three mean;
`evidence_presence` is 1 when chunks exist, otherwise 0; `evidence_quantity`
is selected chunk count divided by six, capped at 1. Diagnostics are clamped
to [0, 1], and all three are zero when no evidence chunks exist.
There is no static reasoning-quality score: retrieval statistics cannot measure it.

The answer-only LLM review supports exactly two subjective ratings:

- **Internal consistency:** absence of apparent contradictions within the answer;
  does not verify factual correctness.
- **Explanation clarity:** how understandable the explanation is; does not
  establish reasoning validity.

The judge sees neither the question nor source evidence. It uses the dedicated
`_ACTIVE_LLM_JUDGE` model (Qwen2.5 7B Instruct by default), which must differ from
the `_ACTIVE_LLM` generation model; it can still share the generator's blind spots.
Accuracy, answer completeness, reasoning validity, and citation support are
**not assessed**. The judge can return `null` for an unassessable rating;
that value is displayed as **not assessed** and is not exported as a score.
The prompt requires exactly `internal_consistency` and `explanation_clarity`,
each a number in [0, 1] or `null`. Old four-dimension judge responses are rejected.
An entirely unassessable response is explicitly logged and stored as a review
failure, without inventing ratings.

#### Active controls and defaults

| Lookup key | Current default | Runtime effect |
| --- | --- | --- |
| `_CONFIDENCE_LOGGING.enabled` | `True` | Record pipeline confidence events and enable confidence logging. |
| `_CONFIDENCE_LOGGING.emit_pretty` | `True` | Emit selection-confidence diagnostics; does not hide the answer confidence block. |
| `_CONFIDENCE_LOGGING.csv_enabled` | `True` | Write the flat per-turn CSV. |
| `_ORCHESTRATION_FLOWS.<flow>.confidence_evaluation` | `"both"` | Flow default; session `confidence_evaluation` overrides it. |
| `_ACTIVE_LLM_JUDGE` | `"qwen2_5_7b_instruct"` | Dedicated answer-text review model, selected in `Config_Models.py`; must differ from `_ACTIVE_LLM`. |
| `_QUALITY_CONFIDENCE.emit_in_answer_block` | `True` | Append explained retrieval diagnostics / answer-text review. |
| `_QUALITY_CONFIDENCE.judge_temperature` | `0.0` | Sampling temperature for the judge call; `0.0` keeps ratings reproducible. |
| `_PROMPT_QUALITY_DIMENSION_JUDGE` | JSON-score prompt | Formats the evaluated answer through `{answer}`; literal JSON braces must be doubled. |
| `_CONFIDENCE_EVALUATOR.weight_top` | `0.50` | `C_heuristic` weight of the best selected chunk score. |
| `_CONFIDENCE_EVALUATOR.weight_mean_top` | `0.30` | `C_heuristic` weight of the top-3 mean chunk score. |
| `_CONFIDENCE_EVALUATOR.weight_coverage` | `0.15` | `C_heuristic` weight of slot utilization (selected / `final_chunks_to_llm`). |
| `_CONFIDENCE_EVALUATOR.weight_local` | `0.05` | `C_heuristic` weight of the local (non-web) chunk share. |
| `_CONFIDENCE_EVALUATOR.fallback_penalty` | `0.15` | Subtracted when the low-confidence rerank fallback triggered. |
| `_CONFIDENCE_EVALUATOR.level_high` | `0.78` | Minimum `C_heuristic` for `HIGH`. |
| `_CONFIDENCE_EVALUATOR.level_medium` | `0.56` | Minimum `C_heuristic` for `MEDIUM`; below is `LOW`. |
| `_CONFIDENCE_EVALUATOR.unknown_scale_score` | `0.5` | Chunk score when only RRF/BM25/graph/regex scores exist. |

Except for the session parameter `confidence_evaluation`, these internal keys
are not CLI flags. Edit [Config_Confidence.py](src/Configuration/Config_Confidence.py)
for `_CONFIDENCE_LOGGING`, `_QUALITY_CONFIDENCE`, and the judge prompt; edit
[Config_ConfidenceEvaluator.py](src/Configuration/Config_ConfidenceEvaluator.py)
for `_CONFIDENCE_EVALUATOR`. Application-specific overrides are applied through
the normal configuration merge.
Blend weights and the former unused `csv_enabled`, `dimensions`,
`llm_judge.strict_json`, and `provenance` settings within `_QUALITY_CONFIDENCE`
are removed. CSV output remains gated by `_CONFIDENCE_LOGGING.csv_enabled`.

Quality scores do not change retrieval `C_heuristic` or the baseline
`Confidence: HIGH/MEDIUM/LOW` message, which remains visible even in `off` mode.
Only executed scorers appear in the output and CSV. `quality_mode` is
`heuristic_only`, `llm_only`, or `both` on success. There are no shared dimensions
or `avg` scores. These checks are not a replacement for evidence grounding.

#### Flat CSV layout

Confidence CSV files use the `CONFIDENCE_FLAT` filename suffix to keep the flat
schema separate from older JSON-based files. Each row represents one query turn.
RAGChat and RAGChatService report the CSV path at shutdown if this process
successfully wrote the file; no confidence XLSX is generated.
Nested settings use dotted column paths, language events use
`language_detection.<index>.<field>`, and pipeline events use
`step.<step name>.<occurrence>.<field>` (indices start at 1). Repeated steps are
retained instead of overwritten. Literal dots in keys are escaped as `~1` and
literal tildes as `~0`. Scalar text is not truncated.

The flat export omits duplicate session copies, rendered confidence summaries,
raw judge JSON (parsed scores are exported), and runtime configuration/writer
objects. `answer_confidence_score` is the canonical heuristic score; identical
`answer_confidence_c_heuristic` and legacy `answer_confidence_c_final` columns
are omitted. Renamed component columns are exported alongside legacy aliases:
`c_top_score`/`c_top`, `c_slot_utilization`/`c_coverage`,
`c_local_share`/`c_local`, `slot_utilization`/`coverage`, and
`selected_chunks`/`evidence_chunks`. Selected chunks, grounding texts,
and marked document payloads are represented by numeric count columns rather
than embedded content. Existing legacy files are not rewritten: list placeholders
and truncated JSON in those files cannot recover the original event data.

| Column or column pattern | Contents |
| --- | --- |
| `answer_confidence_level`, `answer_confidence_score` | Retrieval band and canonical heuristic score. |
| `answer_confidence_<component>` | Weighted terms and raw evidence signals; renamed keys and legacy aliases. |
| `quality_evidence_relevance_heuristic`, `quality_retrieval_coverage_heuristic`, `quality_evidence_availability_heuristic` | Static retrieval diagnostics. The legacy `retrieval_coverage` key denotes retrieval capacity utilization. |
| `quality_internal_consistency_llm`, `quality_explanation_clarity_llm` | Assessed subjective answer-text ratings only. |
| `quality_retrieval_<signal>` | Relevance support, evidence presence, and evidence quantity. |
| `quality_mode`, `quality_error`, `quality_judge_model` | Evaluation mode, failure text, and attempted judge model. |
| `step.<name>.<occurrence>.<field>` | Timestamp, source, status, level, score, and non-redundant details per execution. |
| `language_detection.<index>.<field>` | Individual language-detection event fields. |
| `orchestration.<name>` | Planned stage confidence placeholders, separate from execution events. |
| `session_<setting>.<nested path>` | Nested session setting values; scalar settings keep `session_<setting>`. |
| `session_last_chosen_chunks_count`, `session_chunk_texts_for_grounding_count`, `session_marked_documents_count` | Counts instead of source-document payloads. |

Historical accuracy/completeness/reasoning/provenance and `_avg` columns are
not populated by new turns. Existing CSV files retain old columns and rows;
new diagnostic columns have distinct names and must not be interpreted as
equivalent to those historical quality scores.

Column headers grow when new event occurrences or settings appear. Existing rows
receive empty cells for newly added columns. CSV values use the configured
`CSV_DELIMITER` (currently `;`); duplicate-looking query-stage values are retained
where they represent different pipeline stages, even when their text is equal.

### 🌐 Web Search

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Web Search** | `WEB_SEARCH_MODE`: "0" (disabled) / "1" (enabled) | Master switch for internet retrieval. When enabled, adds DuckDuckGo search results to retrieval pipeline via RRF fusion. |
| **Web Search Backend** | `duckduckgo` (only implemented) | Search provider. Brave, Tavily, Bing recognized but not implemented. DuckDuckGo requires no API key. |
| **Web Fetch Count Override** | `web_fetch_k`: integer `>= 1` (session/request) | Overrides how many web documents are fetched for the active session/request. Falls back to `_WEB_SEARCH.max_results` when unset. |
| **Web Search Filters** | `bm25_pre_filter`: 0.10, `cosine_pre_filter`: 0.30, `rerank_threshold`: 0.50 | Multi-stage filtering of web results. BM25 filters by keyword relevance; cosine by semantic similarity; rerank after cross-encoder scoring. |
| **Web Search Weight** | `web_weight`: 0.5 (default), range 0.0-1.0+ | RRF weight for web results relative to local retrievers (1.0). 0.5 means local results naturally outrank web; 1.0 gives equal weight; >1.0 favors web. |
| **Web Intent Filter** | Entity categories, weight thresholds, `block_on_injection`: True | Blocks harmful web queries before they reach the search API. Intent is scored via entity extraction and verb analysis; categories and refuse/warn thresholds are extensible in `WEB_SEARCH_INTENT_EXTENSIONS`. |

### 🤖 Models & Inference

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **LLM — Generation** | `qwen2_5_14b_instruct` (default), `qwen2_5_7b_instruct`, `mistral`, `llama` | Generates answers; selected with `_ACTIVE_LLM`. |
| **LLM — Guard** | `llama_guard` (default), `llama`, `mistral`, `qwen2_5_7b_instruct` | Safety checks; selected with `_ACTIVE_LLM_CHK`. |
| **LLM — Query Rewrite** | `qwen2_5_7b_instruct` (default), `mistral`, `llama` | Topic detection, rewriting and splitting; selected with `_ACTIVE_LLM_REWRITE_PROMPT`. |
| **LLM — Judge** | `qwen2_5_7b_instruct` (default), `qwen2_5_14b_instruct`, `qwen2_5_1_5b_instruct` | Answer-text review; selected with `_ACTIVE_LLM_JUDGE`, must differ from `_ACTIVE_LLM`. |
| **Embedder** | `bge_m3` (default), `snowflake` | Converts text to vectors in RAGLoad and RAGChat; selected with `_ACTIVE_EMBED`. Changing it requires rebuilding the collection. |
| **Cross-Encoder (Reranker)** | `bge_reranker` (default), `mmarco` | Rescores query-chunk candidates. Change `_ACTIVE_CROSS` in `Config_Models.py`; disable per flow with `run_rerank` or per session with `rerank=0`. |
| **Query Translation** | `argos` / `off` | Normalises non-English user queries to English before retrieval using Argos Translate (`argos`) or disables normalization (`off`). HF/M2M runtime translators were removed. |
| **Inference Backend** | `ollama` (local) / `vllm` (networked, OpenAI-compatible) | LLM inference provider. Ollama for local single-machine use; vLLM for high-throughput or remote setups. Each uses a `CONNECTION` block for HTTP/HTTPS URLs and TLS options; vLLM also supports `API_KEY`. |
| **RAGChatService** | `HOST`, `PORT`: 11435, `API_KEY` | Exposes a limited OpenAI-compatible REST API for OpenWebUI and other clients that support the implemented subset. |
| **Token Budgets** | `TOKEN_BUDGET_CONTEXT_CAP`: 32768, `RESERVED_OUTPUT`: 2048, `RESERVED_SYSTEM`: 1024 | Per-model token allocation. The remainder after reserved tokens is available for retrieved chunks. |
| **CPU vs GPU** | `USE_CPU`: True/False, `EMBEDDER_BITS`: 16/32 | Forces CPU-only mode or enables GPU acceleration. Set EMBEDDER_BITS=32 when USE_CPU=True (FP16 requires GPU with accelerate). |
| **License Consent** | `ModelGovernance/licenses/` | Tracks accepted model licenses. Required before model download or first use; updated automatically on consent. |

### 🛡️ Compliance & Content Safety

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Banned Word Algorithms** | `Regex`, `Jaccard`, `BM25`, `KeyBERT`, `Levenshtein` | Multi-algorithm detection pipeline. Regex+Levenshtein catches exact and near-matches; Jaccard uses character n-gram overlap; BM25 uses IR scoring; KeyBERT uses semantic similarity. All run in parallel and a consensus count gates the block decision. |
| **Banned Word Thresholds** | Per-algorithm: 0.2-1.0 (normalized scores) | Minimum score per algorithm to count as a hit. Example: Regex=1.0 (exact), Jaccard=0.75 (75% n-gram overlap), KeyBERT=0.45 (semantic similarity). |
| **Detection Config** | `STRICT_DETECT_CONFIG` with per-app pipelines | Per-application detection profiles (RAGLoad, RAGChat, RAGChatService, DocClassify) with independent thresholds, algorithm sets, and LLM-check parameters. |
| **Masking** | `APPLY_MASKING`: True/False | Replaces matches to configured masking patterns. Detection is incomplete, and streaming can emit tokens before final answer checks. |
| **Required Algorithm Agreement** | `REQUIRED_ALGOS_ABOVE_THRESHOLD`: 2-4 | How many algorithms must agree before a block is triggered. Tune the precision/recall tradeoff for your content domain. |
| **Stage Check Gates** | `PROMPT_CHECK.Check`, `PIPELINE_CHECK.Check` | Startup validation now honors stage gates. If a stage is `Check=False`, consensus-threshold validation for that stage is skipped. |
| **WordNet Synonym Expansion** | `ENABLED`: True, `SCORERS_ENABLED`: False, `DEPTH`: 1, `MAX_SYNONYMS_PER_PHRASE`: 1 | Compliance Regex/Jaccard/BM25 expansion is opt-in. Retrieval expansion remains independently flow-controlled under the master switch. |
| **Leet Speak Normalization** | `_LEET_MAP`: 0→o, 1→i, 3→e, etc. | Decodes configured leet-speak substitutions before detection; other evasions may be missed. |
| **Unicode Confusables** | `_CONFUSABLES`: Cyrillic/Turkish lookalikes | Normalizes configured Unicode lookalikes (Cyrillic а→a, İ→i, ß→ss) before detection; other obfuscations may be missed. |

### 💬 Prompts & Query Processing

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Prompt Templates** | `_PROMPT_CHAT`, `_PROMPT_CLASSIFY_MISTRAL` / `_PROMPT_CLASSIFY_LLAMA`, `_PROMPT_CHECK_CHAT_*` / `_PROMPT_CHECK_CLASSIFY_*`, `_PROMPT_TOPIC_DETECT`, `_PROMPT_QUERY_EXPAND` | Controls LLM behavior. CHAT generates answers; CLASSIFY extracts metadata; CHECK validates safety; TOPIC_DETECT analyzes query context; QUERY_EXPAND creates retrieval variants. |
| **Chat Context** | `use_chat_context`: True, `turns`: 5-10, `max_history_turns`: 3 | Enables conversational memory. `turns` sets max stored turns before pruning; `max_history_turns` limits salient referent history. |
| **Query Rewriting** | `mode`: "salient_fallback", `topic_confidence_threshold`: 0.5, `TRANSLATION_BACKEND`: argos/off | Selects referent resolution and optional latest-answer rewriting. Also normalises non-English queries to English before retrieval. |
| **Meta-Descriptor Guard** | List of noun heads: "specifications", "details", "overview", … | Blocks under-specified queries whose root noun phrase is a generic descriptor without an entity anchor. Returns a clarification prompt instead of retrieving arbitrary chunks. |
| **Multi-Query Expansion** | `enabled`: True, `num_variants`: 3, temperature: 0.5 | Generates N alternate phrasings of the query using the LLM, then merges all retrieval pools. Boosts recall by covering synonyms and domain-specific vocabulary the user didn't type. |
| **Preferred Language** | `preferred_response_language`: an active language, e.g. `german` | Answer language. Unset follows the question. |
| **Chat History Storage** | `turns`: 5-10, `prune_batch`: 5 | When the per-chat, file and language entry count exceeds `turns`, the oldest batch is joined into one entry before the next turn. No LLM summarization occurs. |
| **Chunk Near-Dedup** | `enabled`: True, `threshold`: 0.85 (Jaccard) | Removes near-duplicate chunks from the retrieval pool after RRF fusion and before reranking. Keeps only the higher-ranked copy when chunks share ≥ threshold word-token fraction. |
| **Answer Grounding** | `min_sentence_tokens`: 5, `min_fragment_len`: 12, `min_overlap_window`: 5 | Controls how strictly answer sentences must overlap with retrieved chunk text to be marked as grounded. Lower values accept shorter fragments; higher values require longer contiguous matches. |
| **Answer Colors** | `highlight`, `answer_mark`, `answer_ansi` in `_MARKED_DOCS_COLORS` | Separate color controls for source-chunk highlighting, grounded-answer Markdown/HTML markup, and CLI ANSI terminal output. |
| **KeyBERT Extraction** | `TOP_N_FIRST`: 60-150, `TOP_N_SECOND`: 30-100, profiles: `STRICT`, `BALANCED`, `RECALL` | Controls keyword/phrase extraction volume. Used for query expansion and classification. STRICT minimizes noise; RECALL maximizes coverage. |

### 🌍 Language & Translation

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Language Detection** | `MIN_WORDS`: 3, `MIN_CONFIDENCE`: 0.60, `CONF_FULL_WORDS`: 10 | Lingua-language-detector settings. Texts below MIN_WORDS skip detection and fall back to English. MIN_CONFIDENCE scales linearly upward for short texts; at CONF_FULL_WORDS words the full floor applies. |
| **Supported Languages** | 28 languages (ISO 639-1: en, de, fr, es, it, ja, zh-cn, …) | Documents in unsupported languages are either rejected or processed with English fallback depending on `UNSUPPORTED_LANGUAGE_ACTION`. |
| **Argos Translate Pairs** | `de→en`, `en→de`, `es→en`, `en→es`, `fr→en`, `en→fr`, `it→en`, `en→it` (default enabled set) | Argos pairs are unidirectional. Keep EN→X for banlist localization and install X→EN for user-query translation. |
| **Unsupported Language Action** | `NOT_OK` / `FALLBACK_EN` | `NOT_OK` rejects documents whose language has no installed Argos pair. `FALLBACK_EN` processes with English banlists instead — less safe but more permissive. |
| **Query Translation Backend** | `"argos"` / `"off"` in `_QUERY_REWRITE` | Translation engine when the flow calls for query translation. Argos runs locally once language packages are installed; native flows can preserve the original language. |

### 📊 Classification & Document Analysis

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Classification Keys** | User-defined list (`_YOUR_CLASSIFICATION_KEYS`) | Fields the LLM must extract during classification. Fully customisable — the prompt templates must be updated to match. Example: "Animal", "Mammal", "Language", "Topic". |
| **Extraction Profiles** | `STRICT`, `BALANCED`, `RECALL` | Pre-configured LLM parameter sets for DocClassify. STRICT (temperature=0, top_k=1) for constrained output; RECALL (temperature=0.1, top_k=40) for broader extraction. |
| **Summary Sentence Count** | `SUMMARY_SENTENCE_CNT`: 10 | Maximum sentences in the "Purpose" summary field generated by DocClassify. |
| **Reverse Stemming** | `REVERSE_STEMMING`: True/False | Converts stemmed keywords back to original surface forms before CSV output. Improves readability of extracted classification fields. |
| **CSV-Filtered Load** | `LOAD_FROM_CLASSIFY_CSV` + `CLASSIFY_CSV_QUERY` (SQLite WHERE) | Load only documents satisfying a SQL query on a prior DocClassify CSV output — the classify-then-selectively-load workflow. |
| **Grounding Markers** | Sentence-level grounding references | Answer sentences are marked as grounded only when they overlap with retrieved chunk text. Sensitivity is tunable via `_GROUNDING`. |

### 🐛 Debugging & Logging

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Debug Levels** | `None`: 0, `Basic`: 1000, `Service`: 2000, `Retrieval Orchestration`: 2800, `Query Rewrite`: 2900, `Standard`: 3000, `Chat History Metadata`: 3010, `Prompt Check Input`: 3100, `Chunk Content`: 3200, `Grounding`: 3300, `Session`: 3320, `Summary Details`: 3400, `Algos`: 4000, `Components`: 5500, `Chat Prompt`: 6000, `Extracted Content`: 7000, `LLM Response`: 8000, `TLS`: 8100, `Streaming`: 10000, `Markdown`: 15000 | Debug output is selected by comparison mode. Session (3320) includes selected turn state; Chunk Content (3200) shows full retrieved text; Chat Prompt (6000) shows LLM inputs; Streaming (10000) shows raw token output. |
| **Debug Level Format** | `3000` or `le 3000` (≤3000), `ge 3000` (≥3000), `is 3300` (==3300), `none` (silent) | Select messages above, below, or exactly at a level. |
| **Performance Logging** | `PERFORMANCE_LOGGING`: True/False | Logs operation timings to `logs/Performance/<AppName>_Performance_<timestamp>.log`. The results summary reports the path if a performance log was written. |

### ⚙️ System & Environment

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Request Timeout** | `REQUEST_TIMEOUT`: 600 seconds in `_OLLAMA` / `_VLLM` | Maximum wait for a model response. |
| **JSON Repair** | `TRY_FIX_JSON_LLM_REPLY`: True/False | Attempts to fix malformed JSON from LLM responses by appending missing closing braces. Quick fix for non-strict JSON models. |
| **Internet Access Toggles** | `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE`, `HF_DATASETS_OFFLINE` in Config_Internet_Env | Control Hugging Face Hub access. Offline use also requires local endpoints and models and disabling web search. |

### 🎨 User Interface & Display

| **Component** | **Options/Values** | **Purpose** |
|---------------|-------------------|-------------|
| **Terminal Line Size** | `TERMINAL_LINE_SIZE`: global `160`; RAGChat `{"debug": 200, "no_debug": 100}` | Output line width for PrettyWriter word-wrap. RAGChat auto-switches width by debug state. |
| **Answer Display Colors** | `ANSWER_DISPLAY`: background/foreground colors | Visual styling for LLM answers. Controls RGB values in Colors.py for highlighted answer text. |
| **CSV Delimiter** | `CSV_DELIMITER`: ";" | Character separating fields in output CSVs. Semicolon avoids conflicts with commas in text content. |
| **Leet Speak Normalization** | `_LEET_MAP`: character mapping | Decodes leet speak obfuscation (0→o, 1→i, 3→e, etc.) before banned-word detection. Catches attempts to evade filters. |
| **Unicode Confusables** | `_CONFUSABLES`: character mapping | Normalizes lookalike characters (Cyrillic а→Latin a, İ→i, ß→ss) to catch obfuscation via Unicode substitution. |
| **Grounding Markers** | Sentence-level overlap highlighting | Marks grounded answer fragments based on overlap with retrieved evidence. Not gated by debug level; debug controls diagnostics only. |
| **Single-Chunk Boost** | `SINGLE_CHUNK_SCORE_BOOST`: 1.25 | Boosts the threshold score of a local file represented by one candidate chunk. |
| **License Consent** | Files in ModelGovernance/licenses/ | Tracks user consent for model licenses. Enforced before model download or use. |
| **Internet Access Toggles** | `HF_HUB_OFFLINE`, `TRANSFORMERS_OFFLINE`, `HF_DATASETS_OFFLINE` in Config_Internet_Env | Control Hugging Face Hub access. Offline use also requires local endpoints and models and disabling web search. |

---

## Configuration by Config_ in Configuration

The per-module, individual-field inventory is in [ARCHITECTURE.md: Configuration field inventory](ARCHITECTURE.md#configuration-field-inventory). The task-oriented lookup below remains here.

### Lookup keys by task

### 📄 Document Processing & Chunking

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Version** | `Config_Global.py` | `_VERSION` | Semantic version string shown at startup |
| **Document Directory** | `Config_Global.py` | `DOC_DIR` | Root folder for documents to index |
| **Chunkers - Table** | `Config_Load_Chunkers.py` | `_CHUNKERS["TABLE"]` | MAX_CHUNK_TOKENS |
| **Chunkers - Recursive** | `Config_Load_Chunkers.py` | `_CHUNKERS["RECURSIVE"]` | CHUNK_SIZE, CHUNK_OVERLAP, PRESERVE_NEWLINES |
| **Chunkers - Semantic** | `Config_Load_Chunkers.py` | `_CHUNKERS["SEMANTIC"]` | MAX_CHUNK_SIZE, BREAKPOINT_PERCENTILE, EMBED_BATCH_SIZE, MIN_SENTENCE_WORDS, PRESERVE_NEWLINES |
| **Chunkers - Heading** | `Config_Load_Chunkers.py` | `_CHUNKERS["HEADING"]` | MAX_CHUNK_SIZE, PRESERVE_NEWLINES, BREADCRUMB_MODE |
| **Chunkers - Sliding Window** | `Config_Load_Chunkers.py` | `_CHUNKERS["SLIDING_WINDOW"]` | MAX_CHUNK_SIZE, OVERLAP_SENTENCES, PRESERVE_NEWLINES |
| **Chunkers - Sentence Window** | `Config_Load_Chunkers.py` | `_CHUNKERS["SENTENCE_WINDOW"]` | MAX_CHUNK_SIZE, PRESERVE_NEWLINES |
| **Chunkers - Slide** | `Config_Load_Chunkers.py` | `_CHUNKERS["SLIDE"]` | MAX_CHUNK_SIZE, PRESERVE_NEWLINES (PowerPoint slides) |
| **Chunkers - PDF Page** | `Config_Load_Chunkers.py` | `_CHUNKERS["PDF_PAGE"]` | MAX_CHUNK_SIZE, PRESERVE_NEWLINES, DETECT_PRINTED_LABEL (per-page chunking) |
| **Active Chunker Config** | `Config_Load_Chunkers.py` | `_ACTIVE_CHUNKER_CONFIG` | "DETAILED" or "FAST" |
| **Chunker Strategy Routing** | `Config_Load_Chunkers.py` | `_CHUNK_STRATEGY[profile][extension]` | Maps file extensions to chunkers per profile |
| **Metadata Extraction** | `Config_Load_Chunkers.py` | `_METADATA_EXTRACTION` | ENABLED master switch; DOC_INFO_FIELDS (canonical field → source-property synonyms, PDF + Office); GENERIC_FIELDS (filesystem fallback for other types); SHOW_IN_ANSWER (append metadata section to answers). PDF page identity is always captured at ingestion. |
| **Office Extraction Toggles** | `Config_Global.py` | `_OFFICE_DOC_EXTRACTION["Word"]`, `["Power Point"]`, `["Excel"]` | Per-format extraction enable |
| **Text File Extensions** | `Config_Global.py` | `_CONSIDER_AS_TEXT_FILE` | List of extensions treated as plain text |
| **Tesseract Path** | `Config_Internet_Env.py` | `os.environ["TESSERACT_PATH"]` | OCR executable location |
| **Collection Name** | `Config_Load_Retrievers.py` | `COLLECTION` | Active ChromaDB collection name |
| **Retrieval Stores Keep** | `Config_Load_Retrievers.py` | `RETRIEVAL_STORES_KEEP` | True=preserve, False=wipe on startup |
| **ChromaDB Retrieval Parameters** | `Config_Load_Retrievers.py` | `_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG`, `_CHROMA_EMBED_AND_RETRIEVE_PARAMS` | Selects THOROUGH or COMPACT neighbor counts for indexing and retrieval |
| **Exclusions Directory** | `Config_Global.py` | `_EXCLUSIONS_DIR` | Location of exclusion CSV files; must remain within the project root. Runtime checks guard the directory, CSV, and staging `.tmp` path. The temporary file is deleted only if it still passes the project-root path guard. |
| **Use Exclusions** | `Config_Global.py` | `USE_EXCLUSIONS` | Enable exclusion file processing |
| **Load from Classify CSV** | `Config_RAGLoad.py` | `LOAD_FROM_CLASSIFY_CSV` | Filter loading by CSV |
| **Classify CSV Query** | `Config_RAGLoad.py` | `CLASSIFY_CSV_QUERY` | SQL WHERE clause for CSV filter |
| **Retrieval Strategy** | `Config_RAGChat_Strategies.py` | `_ACTIVE_CHUNK_SELECT_STRATEGY` | "NARROW", "BALANCED_FILE_CAP", "DEFAULT", "WIDE", "ULTRA_WIDE" |
| **Default Orchestration Flow** | `Config_Orchestrator.py` | `_DEFAULT_ORCHESTRATION_FLOW` | Default retrieval orchestration profile when session `orchestrator_flow` is unset |
| **Allowed Orchestration Flows** | `Config_Orchestrator.py` | `_ALLOWED_ORCHESTRATION_FLOWS` | Optional allow-list exposed to `orchestrator_flow` selection |
| **Orchestration Flow Profiles** | `Config_Orchestrator.py` | `_ORCHESTRATION_FLOWS[flow_name]` | Per-flow query-source and stage-gate profile dict |
| **HyDE** | `Config_Orchestrator.py`, `Config_HyDE.py` | `_ORCHESTRATION_FLOWS[flow]["run_hyde"]`, `_HYDE`, `_PROMPT_HYDE` | Optional passage-based vector retrieval; session `hyde` overrides the flow switch. |
| **Query Split Default** | `Config_Orchestrator.py` | `_ORCHESTRATION_FLOWS[flow]["use_keyword_action_splitter"]` | `True` in shipped flows |
| **Strategy Definitions** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy_name]` | Per-strategy parameters dict |
| **Final Chunks to LLM** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["final_chunks_to_llm"]` | Per-strategy chunk count |
| **Retriever K** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["retriever_k"]` | Per-strategy candidate fetch count |
| **Rerank Threshold** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["threshold"]` | Per-strategy sigmoid probability floor |
| **Reranking Enabled** | `Config_Orchestrator.py` | `_ORCHESTRATION_FLOWS[flow]["run_rerank"]` | Flow default; session settings can override it. |
| **Allowed Retrieval Modes** | `Config_RAGChat_Strategies.py` | `_ALLOWED_RETRIEVE_MODES` | List of valid retrieval mode strings |
| **RRF Weights** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["vector_weight"]`, `["hyde_weight"]`, `["bm25_weight"]`, `["graph_weight"]`, `["regex_weight"]`, `["web_weight"]` | Per-retriever RRF fusion weights |
| **File Limit** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["filelim"]` | Max chunks per file (0=unlimited) |
| **Single Chunk Boost** | `Config_RAGChat_Display.py` | `SINGLE_CHUNK_SCORE_BOOST` | Threshold boost for a local file with one candidate chunk |

### 🌐 Web Search

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Web Search Master Switch** | `Config_Internet_Env.py` | `os.environ["WEB_SEARCH_MODE"]` | "0"=disabled, "1"=enabled |
| **Web Search Backend** | `Config_WebSearch.py` | `_WEB_SEARCH["backend"]` | "duckduckgo" (only implemented) |
| **Web Search Max Results** | `Config_WebSearch.py` | `_WEB_SEARCH["max_results"]` | Default fetch limit per query (used when `web_fetch_k` is unset) |
| **Web Search Filters** | `Config_WebSearch.py` | `_WEB_SEARCH["bm25_pre_filter"]`, `["cosine_pre_filter"]`, `["rerank_threshold"]` | Multi-stage filtering |
| **Web Search Weight** | `Config_WebSearch.py` | `_WEB_SEARCH["default_web_weight"]` | RRF weight relative to local retrievers |
| **Web Intent Filter Extensions** | `Config_WebSearch.py` | `WEB_SEARCH_INTENT_EXTENSIONS` | Custom entity categories and thresholds |
| **OpenWebUI Web Default** | `Config_WebSearch.py` | `_OPENWEB_UI_WEBSEARCH` | Auto-enable web search for OpenWebUI |

### 🤖 Models & Inference

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Active LLM** | `Config_Models.py` | `_ACTIVE_LLM` | Implementation key for main generation model |
| **Active LLM Guard** | `Config_Models.py` | `_ACTIVE_LLM_CHK` | Implementation key for safety check model |
| **Active LLM Rewriter** | `Config_Models.py` | `_ACTIVE_LLM_REWRITE_PROMPT` | Shared model for query rewrite, keyword/action splitting, and MultiQuery fallback |
| **Active LLM Judge** | `Config_Models.py` | `_ACTIVE_LLM_JUDGE` | Implementation key for answer-text review model |
| **Active Embedder** | `Config_Models.py` | `_ACTIVE_EMBED` | Implementation key for embedding model |
| **Active Cross-Encoder** | `Config_Models.py` | `_ACTIVE_CROSS` | Implementation key for reranking model |
| **Active Endpoint** | `Config_Models.py` | `_ACTIVE_ENDPOINT` | "ollama" or "vllm" |
| **Model Definitions** | `Config_Models.py` | `_MODELS[impl][role]` | Hierarchical model config: `_MODELS["mistral"]["_LLM"]` etc. |
| **LLM Config** | `Config_Models.py` | `_MODELS[impl]["_LLM"]` | OLLAMA / VLLM provider slots (MODEL), PROMPT_CHAT, TOKEN_BUDGET_* |
| **Embedder Config** | `Config_Models.py` | `_MODELS[impl]["_EMBED"]` | MODEL, HF_API_KEY, LICENSE, SOURCE |
| **Cross-Encoder Config** | `Config_Models.py` | `_MODELS[impl]["_CROSS"]` | MODEL, QUERY_INSTRUCTION, LICENSE |
| **Ollama Endpoint** | `Config_Models.py` | `_MODELS["ollama"]["_OLLAMA"]["CONNECTION"]` | HTTP/HTTPS endpoint URLs, TLS selection, and certificate checking |
| **vLLM Endpoint** | `Config_Models.py` | `_MODELS["vllm"]["_VLLM"]["CONNECTION"]`, `["API_KEY"]` | HTTP/HTTPS endpoint URLs, TLS selection, certificate checking, and auth key |
| **RAGChatService Host/Port** | `Config_Models.py` | `_MODELS["ragchatservice"]["_RAGCHATSERVICE"]["HOST"]`, `["PORT"]` | Service listener address and port (default 11435) |
| **RAGChatService API Key** | `Config_Models.py` | `_MODELS["ragchatservice"]["_RAGCHATSERVICE"]["API_KEY"]` | Bearer token for OpenWebUI/client authentication |
| **HF API Key** | `Config_Models.py` | `_HF_API_KEY` | Global HuggingFace token; per-model `HF_API_KEY` overrides this |
| **CPU vs GPU** | `Config_Global.py` | `USE_CPU`, `EMBEDDER_BITS` | Force CPU mode; EMBEDDER_BITS=32 required when USE_CPU=True |

### 💬 Prompts & Query Processing

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Chat Prompt Template** | `Config_RAGChat_Prompts.py` | `_PROMPT_CHAT` | Shared answer generation prompt for CLI and service (fully replaceable per model) |
| **Topic-Detection Prompt** | `Config_RAGChat_Prompts.py` | `_PROMPT_TOPIC_DETECT` | Conversation-context analysis |
| **Multi-Query Expansion Prompt** | `Config_RAGChat_Rewrite.py` | `_PROMPT_QUERY_EXPAND` | Generate alternate retrieval phrasings |
| **Query Split Limits and Sampling** | `Config_KeywordActionSplitter.py` | `_KEYWORD_ACTION_SPLITTER` | Max 8 needs and 8 distinct keywords; 3 keywords suggested, not required; separate JSON-call parameters |
| **Query Split Prompt** | `Config_KeywordActionSplitter.py` | `_PROMPT_KEYWORD_ACTION_SPLITTER` | Task-only decomposition from original, translated, and accepted-rewrite input |
| **Split Answer Templates** | `Config_RAGChat_Prompts.py` | `_PROMPT_KEYWORD_ACTION_ANSWER`, `_PROMPT_KEYWORD_ACTION_OPERATION` | Answer/operation instructions over retrieved evidence; used only after successful splitting |
| **Chat Context** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["use_chat_context"]`, `["turns"]`, `["max_history_turns"]` | Conversation memory settings per strategy |
| **LLM Parameters** | `Config_RAGChat_Strategies.py` | `_STRATEGIES[strategy]["temperature"]`, `["top_k"]`, `["top_p"]`, `["max_output_tokens"]` | Per-strategy generation sampling params |
| **Query Rewrite Settings** | `Config_RAGChat_Rewrite.py` | `_QUERY_REWRITE["mode"]`, `["topic_confidence_threshold"]`, `["TRANSLATION_BACKEND"]` | Rewrite mode, confidence gate, and translation engine for query normalisation |
| **Deterministic Referent Resolution** | `Config_RAGChat_Rewrite.py` | `_REFERENT_RESOLUTION` | Scored conversation reference resolution in salient rewrite modes; `salient_fallback` is the default |
| **Query Rewrite LLM Params** | `Config_RAGChat_Rewrite.py` | `_QUERY_REWRITE["LLM_PARAM"]` | temperature, top_k, top_p, num_predict |
| **Meta-Descriptor Guard** | `Config_RAGChat_Rewrite.py` | `_QUERY_REWRITE["meta_descriptors"]` | Noun-head list that triggers clarification when no subject is identified; an attached common noun can identify the subject |
| **Multi-Query Expansion** | `Config_RAGChat_Rewrite.py` | `_MULTI_QUERY["enabled"]`, `["num_variants"]` | Toggle and variant count (default 3) for alternate-phrasings retrieval |
| **Multi-Query LLM Params** | `Config_RAGChat_Rewrite.py` | `_MULTI_QUERY["LLM_PARAM"]` | temperature (higher=more diverse), top_k, top_p, num_predict |
| **Chunk Near-Dedup** | `Config_RAGChat_Rewrite.py` | `_CHUNK_DEDUP["enabled"]`, `["threshold"]`, `["include_web_chunks"]` | Jaccard similarity threshold and web-chunk inclusion for near-duplicate removal |
| **Answer Grounding** | `Config_Grounder.py` | `_GROUNDING.min_sentence_tokens`, `_GROUNDING.min_fragment_len`, `_GROUNDING.min_overlap_window` | Sensitivity of sentence-level grounding detection |
| **Answer Colors** | `Config_RAGChat_Display.py` | `_MARKED_DOCS_COLORS["highlight"]`, `["answer_mark"]`, `["answer_ansi"]` | Per-output-mode color for chunk highlight, Markdown/HTML, and CLI ANSI |
| **KeyBERT Chat** | `Config_RAGChat.py` | `_KEY_BERT["TOP_N_FIRST"]`, `["TOP_N_SECOND"]` | Keyword extraction limits for query-time use |
| **RAGLoad KeyBERT** | `Config_RAGLoad.py` | `_KEY_BERT` | TOP_N_FIRST, TOP_N_SECOND for indexing-time keyword extraction |

### 🛡️ Compliance & Content Safety

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Banned Word Detection Config** | `Config_Banned_Detection.py` | `_ACTIVE_DETECTION_CONFIG` | "STRICT_DETECT_CONFIG" (active profile) |
| **Relevant Detection Results** | `Config_Banned_Detection.py` | `_BANNED_DETECT["SHOW_ONLY_TRIGGERING_RESULTS"]` | Default `True`: show only evidence supporting a complete depth or breadth trigger; set `False` to list all matches. Summary columns with no displayed score show `-/-`. |
| **Detection Per App** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]` | Per-app (RAGLoad, RAGChat, RAGChatService, DocClassify) settings |
| **Masking** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["MASKING"]["APPLY_MASKING"]` | Enable/disable redaction |
| **Prompt Check Enabled** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PROMPT_CHECK"]["Check"]` | LLM-based safety check toggle |
| **Pipeline Check Enabled** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PIPELINE_CHECK"]["Check"]` | Pipeline-stage safety check toggle; when `False`, startup skips that stage's consensus-threshold validation |
| **Prompt Check LLM Params** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PROMPT_CHECK"]["LLM_PARAM"]` | temperature, top_k, top_p for guard model |
| **Pipeline Algorithms** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PIPELINE_CHECK"]["PIPELINE"]["ALGOS_TO_PROCESS"]` | Which algorithms to run |
| **Algorithm Thresholds** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PIPELINE_CHECK"]["PIPELINE"][algo]["THRESHOLD"]` | Per-algorithm detection thresholds |
| **Required Algorithm Agreement** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PIPELINE_CHECK"]["PIPELINE"]["REQUIRED_ALGOS_ABOVE_THRESHOLD"]` | Consensus count |
| **Required Breadth Agreement** | `Config_Banned_Detection.py` | `_BANNED_DETECT[profile][app]["PIPELINE_CHECK"]["PIPELINE"]["REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE"]` | Distinct algorithms that must produce non-zero score |
| **Jaccard N-gram Range** | `Config_Banned_Detection.py` | `...["PIPELINE"][algo]["CHAR_NGRAM_RANGE"]` | Character n-grams for Jaccard |
| **BM25 Hyperparameters** | `Config_Banned_Detection.py` | `...["PIPELINE"]["BM25"]["TERM_FREQ_SATURATION"]`, `["LENGTH_NORMALIZATION"]` | k1 and b parameters |
| **Regex Fuzzy Settings** | `Config_Banned_Detection.py` | `...["PIPELINE"]["Regex"]["WINDOW_MAX_CHARS"]`, `["PREFIX_SUFFIX_LEN"]`, `["SOFT_SCORE_FUZZY"]` | Fuzzy matching parameters |
| **Levenshtein Threshold** | `Config_Banned_Detection.py` | `...["PIPELINE"]["Regex"]["Levenshtein"]["THRESHOLD"]` | Edit distance threshold |
| **KeyBERT Top-K** | `Config_Banned_Detection.py` | `...["PIPELINE"]["Keybert"]["TOP_K"]` | Keyword extraction count |
| **Default Algorithms** | `Config_Banned_Detection.py` | `_DEFAULT_ALGOS` | List of algorithms in default pipeline |
| **Algorithm Name Constants** | `Config_Banned_Detection.py` | `_COSINE`, `_JACCARD`, `_REGEX`, `_KEYBERT`, `_LEVENSHTEIN`, `_BM25` | Single source of truth for names |
| **CSV Keys** | `Config_Banned_HumanReview_CSV.py` | `_KEYS_FOR_HUMAN_REVIEW_CSV` | Column names in banned-word detection CSVs |
| **WordNet Enabled** | `Config_Languages_Normalization.py` | `_WORDNET["ENABLED"]` | Toggle synonym expansion |
| **WordNet Depth** | `Config_Languages_Normalization.py` | `_WORDNET["DEPTH"]` | Synonym lookup depth (1-2) |
| **WordNet Max Synonyms** | `Config_Languages_Normalization.py` | `_WORDNET["MAX_SYNONYMS_PER_PHRASE"]` | Per-phrase synonym limit |
| **WordNet POS Filter** | `Config_Languages_Normalization.py` | `_WORDNET["POS_FILTER"]` | Restrict to noun/verb/etc. |
| **WordNet Stoplist** | `Config_Languages_Normalization.py` | `_WORDNET["STOPLIST"]` | Generic words to exclude |
| **Leet Speak Map** | `Config_Languages_Normalization.py` | `_LEET_MAP` | Character substitution dict |
| **Unicode Confusables** | `Config_Languages_Normalization.py` | `_CONFUSABLES` | Lookalike character normalization |
| **Compliance Log** | `Config_Global.py` | `LOG_FILE` | Legal compliance log filename |

### 🌍 Language & Translation

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Language Detection** | `Config_Global.py` | `_LANGUAGE_DETECTION["MIN_WORDS"]`, `["MIN_CONFIDENCE"]`, `["CONF_FULL_WORDS"]` | Lingua detector tuning |
| **Language Code Mapping** | `Config_Languages_Catalog.py` | `_LANG_CODE_TO_NAME`, `_ARGOS_DEFINITIONS["LANG_CODE_TO_NAME"]` | ISO code → NLTK name dict |
| **Argos Language Pairs** | `Config_Languages_Catalog.py` | `_ARGOS_DEFINITIONS["ARGOS_LANGUAGES"]` | List of (from_code, to_code) tuples |
| **Active Languages** | `Config_Languages_Catalog.py` | `_ACTIVE_LANGUAGES`, `_ARGOS_DEFINITIONS["ACTIVE_LANGUAGES"]` | Languages enabled at runtime (filters Argos/spaCy routing) |
| **Unsupported Language Action** | `Config_Global.py` | `UNSUPPORTED_LANGUAGE_ACTION` | "NOT_OK" or "FALLBACK_EN" |
| **Cache Root (NLTK/Argos/spaCy)** | `Config_Global.py` | `_CACHE_PATH` | Shared cache root. Relative values resolve under `_ABSOLUTE_PATH`; NLTK stopwords are expected at `<cache>/nltk/corpora/stopwords`. |

### 📊 Classification & Document Analysis

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **DocClassify Extraction Config** | `Config_DocClassify.py` | `_ACTIVE_EXTRACTION_CONFIG` | "STRICT", "BALANCED", or "RECALL" |
| **DocClassify LLM Params** | `Config_DocClassify.py` | `_EXTRACTION_MODEL_PARAMS[config]` | Per-config temperature, top_k, top_p |
| **DocClassify KeyBERT** | `Config_DocClassify.py` | `_KEY_BERT[config]` | Per-config TOP_N_FIRST, TOP_N_SECOND, NGRAM ranges |
| **Reverse Stemming** | `Config_DocClassify.py` | `REVERSE_STEMMING` | Convert stems back to surface forms |
| **Classification Keys** | `Config_DocClassify.py` | `_YOUR_CLASSIFICATION_KEYS` | Fields to extract |

### 🐛 Debugging & Logging

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Debug Levels** | `Config_Global.py` | `_ALLOWED_DEBUG_LEVELS` | Dict mapping names to numeric levels |
| **Active Debug Level** | `Config_Global.py` | `DEBUG_LEVEL` | Current debug verbosity (0-15000) |
| **URL Debug** | `Config_Global.py` | `URL_DEBUG` | Enable urllib HTTP debugging |
| **HF Debug** | `Config_Global.py` | `HF_DEBUG` | Enable Hugging Face library debugging |
| **Performance Logging** | `Config_Global.py` | `PERFORMANCE_LOGGING` | Enable perf event logging |
| **Log Directory** | `Config_Global.py` | `_LOG_DIRECTORY` | Root logs folder |
| **Network Trace** | `Config_Internet_Env.py` | `os.environ["RAG_LCC_NW_TRACE"]` | Enable socket-level debugging |
| **Stack Trace** | `Config_Internet_Env.py` | `os.environ["RAG_LCC_STACK_TRACE"]` | Enable full error stack traces |

### ⚙️ System & Environment

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Request Timeout** | `Config_Models.py` | `_MODELS[provider][role]["REQUEST_TIMEOUT"]` | Provider timeout; the global value is legacy and is not used by model calls. |
| **JSON Repair** | `Config_Global.py` | `TRY_FIX_JSON_LLM_REPLY` | Attempt JSON fix |
| **HF Home** | `Config_Global.py` | `_HF_HOME`, `_HF_HUB_CACHE` | Hugging Face cache directories |
| **Config Hashes** | `Config_Global.py` | `_CRITICAL_CONFIG_HASHES` | Expected hashes of the pinned configuration files, including load, web and internet settings. |
| **HF Offline Mode** | `Config_Internet_Env.py` | `os.environ["HF_HUB_OFFLINE"]`, `["TRANSFORMERS_OFFLINE"]`, `["HF_DATASETS_OFFLINE"]` | Disable HF Hub access |
| **License Download** | `Config_Internet_Env.py` | `os.environ["LICENSE_DOWNLOAD"]` | Auto-download license files |
| **HF High-Performance Transfer** | `Config_Internet_Env.py` | `os.environ["HF_XET_HIGH_PERFORMANCE"]` | Use Xet protocol for faster downloads |

### 🎨 User Interface & Display

| **Component** | **Config File** | **Slot Name / Path** | **Notes** |
|---------------|----------------|----------------------|-----------|
| **Terminal Line Size (RAGChat)** | `Config_RAGChat_Display.py` | `TERMINAL_LINE_SIZE` | Dict with "debug" (200) and "no_debug" (100) keys — auto-switches based on active debug level |
| **Terminal Line Size (global)** | `Config_Global.py` | `TERMINAL_LINE_SIZE` | Flat integer baseline (160) used by RAGLoad, DocClassify, and fallback |
| **Answer Background/Foreground** | `Config_Global.py` | `ANSWER_DISPLAY["bg"]`, `["fg"]` | Names of `Colors.py` constants for LLM answer background and foreground |
| **Answer Grounding Colors** | `Config_RAGChat_Display.py` | `_MARKED_DOCS_COLORS["highlight"]`, `["answer_mark"]`, `["answer_ansi"]` | Chunk-highlight, grounded-span Markdown/HTML, and CLI ANSI colors |
| **CSV Delimiter** | `Config_Global.py` | `CSV_DELIMITER` | Field separator for all output CSVs (default ";") |

### 🧾 Supplemental Slot Coverage (Split Modules and Runtime Guards)

The following slots are defined in split modules or specialized runtime-guard
configs and are part of the effective configuration surface.

| Config File | Slot Name / Path | Purpose |
| --- | --- | --- |
| `Config_Global.py` | `_ABSOLUTE_PATH` | Canonical project-root absolute path used by path-derived defaults and root-path guards. |
| `Config_Global.py` | `_CACHE_PATH` | Shared project-local cache root for Argos/NLTK/spaCy assets; resolved and validated under project-root guards. |
| `Config_Confidence.py` | `_CONFIDENCE_LOGGING`, `_QUALITY_CONFIDENCE`, `_PROMPT_QUALITY_DIMENSION_JUDGE` | Confidence logging, quality scoring, and judge prompt. |
| `Config_ConfidenceEvaluator.py` | `_CONFIDENCE_EVALUATOR` | Retrieval evidence heuristic (`C_heuristic`) weights, fallback penalty, and level thresholds. |
| `Config_Banned_Content.py` | `HARDBLOCK_PATTERNS` | Always-on hard-block regex patterns for critical unsafe intents (web retrieval guard). |
| `Config_Banned_Content.py` | `INJECTION_PATTERNS` | Prompt-injection / attack signature regex patterns used by injection gating. |
| `Config_Banned_HumanReview_CSV.py` | `_LABEL_ALIAS` | Human-review label alias map (for example Regex -> Regex+Levenshtein). |
| `Config_Banned_HumanReview_CSV.py` | `_HUMAN_REVIEW_PREFIX_COLUMNS` | Prefix columns for derived HUMAN_REVIEW CSV schema. |
| `Config_Banned_HumanReview_CSV.py` | `_HUMAN_REVIEW_ALGO_BASE_COLUMNS` | Base algorithm labels expanded into score/threshold groups. |
| `Config_Banned_HumanReview_CSV.py` | `_HUMAN_REVIEW_SUFFIX_COLUMNS` | Suffix columns for derived HUMAN_REVIEW CSV schema. |
| `Config_Banned_Prompts.py` | `_PROMPT_CHECK_CHAT_MISTRAL`, `_PROMPT_CHECK_CHAT_LLAMA_GUARD` | Prompt-check templates for chat requests. |
| `Config_Banned_Prompts.py` | `_PROMPT_CHECK_CLASSIFY_MISTRAL`, `_PROMPT_CHECK_CLASSIFY_LLAMA_GUARD` | Prompt-check templates for classification keys. |
| `Config_Models.py` | `_DEFAULT_CA_BUNDLE_PATH` | Default CA bundle for HTTPS model connections (`certs/caddy-root.crt`). |
| `Config_Languages_Catalog.py` | `_LANG_CODE_TO_NAME` | ISO language-code to NLTK language-name mapping. |
| `Config_Languages_Retrievers.py` | `_SPACY` | Retriever-role spaCy routing config (`BM25`, `GRAPH`, `REGEX`). |
| `Config_Languages_Retrievers.py` | `_SPACY_MODELS_BY_ACTIVE_LANGUAGE` | Per-active-language spaCy model package map. |
| `Config_Languages_Normalization.py` | `_WORDNET` | WordNet synonym-expansion controls used by banned-word processing. |
| `Config_Languages_Normalization.py` | `_LEET_MAP` | Character substitutions for leet-speak normalization. |
| `Config_Languages_Normalization.py` | `_CONFUSABLES` | Unicode confusable-character normalization map. |
| `Config_RAGChat_Prompts.py` | `_PROMPT_TOPIC_DETECT_SPLIT_QUESTION`, `_PROMPT_TOPIC_DETECT_REFERENCE_CHECK`, `_PROMPT_TOPIC_DETECT_GROUP_REFERENCE`, `_PROMPT_TOPIC_DETECT_STRICT_LANGUAGE`, `_PROMPT_TOPIC_DETECT_STRICT_ENGLISH` | Notes appended to the topic-detection prompt when they apply. |
| `Config_RAGChat_Rewrite.py` | `_RERANK_LOW_SCORE_FALLBACK` | Toggle for low-score rerank fallback behavior. |
| `Config_RAGChat_Strategies.py` | `_ALLOWED_STRATEGIES` | Allow-list of selectable retrieval strategies. |
| `Config_RAGChat.py` | `_HISTORY_DIRECTORY` | Base directory for chat query/settings history files. |
| `Config_RAGChatService.py` | `_SERVICE_RESOURCES_DIR` | Static assets directory for service resources (for example favicon). |

---

## 💡 Common Tasks

### 🤖 Models
**Change the active LLM:**
```python
# Config_Models.py
_ACTIVE_LLM = "qwen2_5_14b_instruct"  # or "qwen2_5_7b_instruct", "mistral", "llama"
```

**Change embedder or cross-encoder:**
```python
# Config_Models.py
_ACTIVE_EMBED = "bge_m3"        # or "snowflake"
_ACTIVE_CROSS = "bge_reranker"  # or "mmarco"
```

### 🔍 Retrieval
**Switch retrieval strategy:**
```python
# Config_RAGChat_Strategies.py
_ACTIVE_CHUNK_SELECT_STRATEGY = "NARROW"  # NARROW, WIDE, BALANCED_FILE_CAP, DEFAULT, ULTRA_WIDE
```

**Select a flow and adjust retrievers (in-chat):**
```text
orchestrator_flow      # Choose a flow
hyde=true              # Enable optional HyDE after selecting the flow
bm25=false             # Disable BM25 for the session
hyde_weight=0.5        # Adjust HyDE fusion contribution
```

Use individual retriever switches to control local retrieval.

**Adjust BM25 parameters:**
```python
# Config_Languages_Retrievers.py
_BM25_INDEX["k1"] = 1.2      # Term-frequency saturation
_BM25_INDEX["b"] = 0.75      # Length normalization
```

### 📄 Document Processing
**Change chunking profile:**
```python
# Config_Load_Chunkers.py
_ACTIVE_CHUNKER_CONFIG = "DETAILED"  # or "FAST"
```

**Adjust chunk sizes:**
```python
# Config_Load_Chunkers.py
_CHUNKERS["RECURSIVE"]["CHUNK_SIZE"] = 256
_CHUNKERS["SEMANTIC"]["MAX_CHUNK_SIZE"] = 256
```

**Rebuild collections from scratch:**
```python
# Config_Load_Retrievers.py
RETRIEVAL_STORES_KEEP = False  # Set to True afterward for incremental mode
```

### 🌐 Web Search
**Enable web search:**
```python
# Config_Internet_Env.py
os.environ["WEB_SEARCH_MODE"] = "1"  # "0" to disable
```

**Adjust web search weight:**
```python
# Config_WebSearch.py
_WEB_SEARCH["default_web_weight"] = 0.5  # 0.0-1.0+
```

### 🛡️ Compliance
**Change banned word detection strictness:**
```python
# Config_Banned_Detection.py
_BANNED_DETECT["STRICT_DETECT_CONFIG"]["RAGChat"]["PIPELINE_CHECK"]["PIPELINE"]["REQUIRED_ALGOS_ABOVE_THRESHOLD"] = 3  # 2-4
```

**Enable/disable masking:**
```python
# Config_Banned_Detection.py
_BANNED_DETECT["STRICT_DETECT_CONFIG"]["RAGChat"]["MASKING"]["APPLY_MASKING"] = True
```

### 🐛 Debugging
**Adjust debug verbosity:**
```python
# Config_Global.py
DEBUG_LEVEL = 3000  # Standard, <=3000; use "ge 3000" or "is 3300"
```

**In-chat debug adjustment:**
```text
debug_level=3000  # Set the named Standard level
debug_mode=ge     # Show levels >=3000
debug_level=0     # Disable debugging
```

---

## 📑 Lookup order

RAG-LCC uses layered configuration modules under `src/Configuration/`. `Config()` merges them in a fixed precedence order (later entries override earlier ones):

> **CLI args** are validated first (`src/Config/CliOverridePolicy.py`) and may
> override only UPPERCASE, non-dict keys from `Config_Global.py`, the active app
> config, and — for RAGLoad/RAGChat/RAGChatService — `Config_Load_Retrievers.py`.
> Keys starting with `_`, `$`, or `INTERNAL_` are rejected.

1. **Config_Global.py**
2. **Config_Confidence.py**
3. **Config_Load_Retrievers.py**
4. **Config_Load_Chunkers.py**
5. **Config_ContextSummarizer.py**
6. **Config_Grounder.py**
7. **Config_ConfidenceEvaluator.py**
8. **Config_Languages.py** (re-exports `Config_Languages_Catalog.py`, `Config_Languages_Retrievers.py`, `Config_Languages_Normalization.py`)
9. **Config_Models.py**
10. **Config_Banned_Detection.py**
11. **Config_Banned_HumanReview_CSV.py**
12. **Config_Banned_Content.py**
13. **Config_Banned_Prompts.py**
14. **Config_WebSearch.py**
15. **Config_Orchestrator.py**
16. **RAGChat split modules** (`Config_RAGChat.py`, `Config_RAGChat_Strategies.py`, `Config_RAGChat_Prompts.py`, `Config_RAGChat_Rewrite.py`, `Config_KeywordActionSplitter.py`, `Config_HyDE.py`, `Config_RAGChat_Display.py`) when the active app is RAGChat/RAGChatService
17. **App-specific config** — `Config_RAGChat.py`, `Config_RAGLoad.py`, `Config_DocClassify.py`, or `Config_RAGChatService.py` (highest file priority)

`Config_Internet_Env.py` is separate from `Config()` merge order: it sets environment variables for internet access, tracing, and offline toggles.

**Notes:**

- All merged files above are loaded as Python modules and therefore require valid Python syntax.
- `Config_Internet_Env.py` contains **only environment variables** (no regular config keys).
- Keys starting with `_` are internal and **cannot** be overridden via CLI arguments.
- Keys starting with `$` are indirect lookups (the value names another config key); the target must live in the same module.
- Top-level settings must be **UPPERCASE**.
- CLI overrides apply **only** to `Config_Global.py`, the **app-specific** config (`Config_RAGChat.py`, `Config_RAGLoad.py`, `Config_DocClassify.py`, or `Config_RAGChatService.py`), and `Config_Load_Retrievers.py` for RAGLoad/RAGChat/RAGChatService. Dict-valued keys are never exposed. All other modules (`Config_Confidence.py`, `Config_Load_Chunkers.py`, `Config_ContextSummarizer.py`, `Config_Grounder.py`, `Config_ConfidenceEvaluator.py`, `Config_Languages*.py`, `Config_Models.py`, `Config_Banned_*.py`, `Config_WebSearch.py`, `Config_Orchestrator.py`, `Config_KeywordActionSplitter.py`, `Config_HyDE.py`, `Config_RAGChat_*.py`, `Config_Internet_Env.py`) are **not** exposed as CLI arguments. The interactive session switch `keyword_action_splitter` is distinct from a startup argument.

## 🌐 1. Config_Global.py — Shared Defaults

### 💻 Hardware and Device

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `USE_CPU` | `False` | Force CPU-only mode. Set `EMBEDDER_BITS = 32` when enabled. |
| `EMBEDDER_BITS` | `32` | Quantisation for embeddings. Use `32` on CPU; `16` on GPU (requires `accelerate`). |

### 📁 Paths

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `DOC_DIR` | `<project>/TestDocs` | Root folder for documents to load or classify. Searched recursively (subdirectories are included). |
| `_EXCLUSIONS_DIR` | `<project>/Exclusions` | Directory for per-collection exclusion CSVs. Custom paths must remain within the project root. Exclusions checks the directory and file paths before access, and checks the staging `.tmp` path before writing or deleting it. |
| `_CHROMA_DB_DIR` | `<project>/chromadb/docs` | ChromaDB persistent storage; defined in `Config_Load_Retrievers.py`. |
| `TESSERACT_PATH` (env var) | `C:/Program Files/Tesseract-OCR/tesseract.exe\|/usr/bin/tesseract` | OS-aware Tesseract OCR path. Format: `"windows_path\|linux_path"`. The framework automatically selects the appropriate path based on the current platform. Set in `Config_Internet_Env.py`. |

### 🦙 Ollama

The Ollama endpoint, streaming mode, and GPU flag have moved into `_MODELS["ollama"]["_OLLAMA"]`
in `Config_Models.py` (see the "Inference Endpoint Provider Metadata" section below).
The remaining Ollama-related setting in `Config_Global.py` is:

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `REQUEST_TIMEOUT` | `600` | Legacy global value; LLM/embedder/reranker calls do **not** read it. The effective timeout is `REQUEST_TIMEOUT` in `_MODELS["ollama"]["_OLLAMA"]` (`600.0`) / `_MODELS["vllm"]["_VLLM"]` (`600.0`), or a per-model `"OLLAMA"`/`"VLLM"` slot. |

### 🎫 Token Budget

Token budget settings are now configured **per model role** in `Config_Models.py`.
Each model entry (`_LLM`, `_LLM_CHK`, `_LLM_REWRITE_PROMPT`, `_LLM_JUDGE`) declares its own
`TOKEN_BUDGET_CONTEXT_CAP`, `TOKEN_BUDGET_RESERVED_OUTPUT`, and
`TOKEN_BUDGET_RESERVED_SYSTEM` values.

`TokenBudget` reads these values from the active model role at runtime. When
`model_role` is provided (e.g., `"_ACTIVE_LLM_CHK"` for compliance checks), the
corresponding model's specific budget values are used.

**Typical values:**

| Model Role | Context Cap | Reserved Output | Reserved System | Purpose |
| --- | --- | --- | --- | --- |
| Main LLM (`_LLM`) | `32768` | `2048` | `1024` | Standard chat/classify responses |
| Rewrite (`_LLM_REWRITE_PROMPT`) | `32768` | `2048` | `1024` | Query expansion/topic detection |
| Check (`_LLM_CHK`) | `32768` | `2048` | `1024` | General compliance checks |
| Judge (`_LLM_JUDGE`) | `32768` | `256` | `1024` | Answer-text ratings |
| Guard (`llama_guard._LLM_CHK`) | `32768` | `64` | `64` | Short safe/unsafe verdicts |

- **Context Cap**: Hardware limit. If the backend reports a larger context window,
  this cap is enforced instead.
- **Reserved Output**: Maximum tokens allocated for model reply.
- **Reserved System**: Tokens reserved for system/instruction preamble.

See `Config_Models.py` for model-specific values.

### 🗄️ ChromaDB and Chunking

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `RETRIEVAL_STORES_KEEP` | `False` | `True` = preserve existing collection, BM25 index, and graph index on startup. `False` = wipe and recreate. Defined in `Config_Load_Retrievers.py`; applies to `RAGLoad.py` **only**. |
| `COLLECTION` | `"Test"` | Base name of the active ChromaDB collection. Defined in `Config_Load_Retrievers.py` (or `--collection`). Names are case-sensitive: RAGChat and RAGChatService abort during startup if the configured document collection is missing, before opening the CLI prompt or service listener. After startup, a missing collection produces a recoverable warning for the current turn, without terminating the CLI or service; select an existing collection and retry. Failed lookups never create document collections; RAGLoad retains collection creation. The active embedder is appended (`"Test"` -> `"Test_embedder_bge_m3"` with `_ACTIVE_EMBED = "bge_m3"`); names already ending with `_embedder_<impl>` of any `_EMBED` model (e.g. `"Test_embedder_snowflake"`) are used unchanged. The RAGChat collection picker (`collection`) and the OpenWebUI model list (`GET /v1/models`) show only collections of the active embedder. |

All collection-defining settings — HNSW neighbour counts, chunker selection,
chunk sizes, and file-type routing — are grouped under the **COLLECTION SCHEMA**
section in `Config_Load_Retrievers.py` and `Config_Load_Chunkers.py`. They live
here (not in `Config_RAGLoad.py`) so that RAGLoad and RAGChat both refer to the same values
([Lookup order](#-lookup-order)).
Switching any value requires dropping and reloading the collection
(`RETRIEVAL_STORES_KEEP = False`).

```python
_ACTIVE_CHROMA_EMBED_AND_RETRIEVE_PARAMS_CONFIG = "THOROUGH"   # selector: "THOROUGH" or "COMPACT"

_CHROMA_EMBED_AND_RETRIEVE_PARAMS = {
    "THOROUGH": {
        "NEIGHBORS_ON_LOAD": 512,     # HNSW neighbours explored at index time (RAGLoad)
        "NEIGHBORS_RETRIEVE": 512,    # HNSW neighbours explored at query time (RAGChat)
    },
    "COMPACT": {
        "NEIGHBORS_ON_LOAD": 64,
        "NEIGHBORS_RETRIEVE": 64,
    },
}
```

Chunking strategy, per-file-type routing, and chunker parameters are configured
via `_ACTIVE_CHUNKER_CONFIG`, `_CHUNK_STRATEGY`, and `_CHUNKERS` in `Config_Load_Chunkers.py`.
`_CHUNKERS.SEMANTIC.MIN_SENTENCE_WORDS` (default **15**) merges
consecutive short fragments before embedding, which improves retrieval for
PDF tables and spec sheets. For the full reference and chunker descriptions, see
[Chunking Architecture in ARCHITECTURE.md](ARCHITECTURE.md#-chunking-architecture).

> **Note:** The following chunk sizes were observed during experimentation:

- technical papers: 256-512
- short articles: 128-256
- long documents: 512-1024.

The `PDF_PAGE` chunker (used when `_CHUNK_STRATEGY` maps `"pdf"` to `"PDF_PAGE"`) exposes three tunable parameters in `_CHUNKERS.PDF_PAGE`:

| Key | Default | Purpose |
| --- | --- | --- |
| `MAX_CHUNK_SIZE` | `200` | Maximum words per page chunk. Dense pages are split at sentence boundaries until every sub-chunk is at or below this limit. Reducing this value improves retrieval precision for documents where multiple unrelated topics are packed onto a single page (e.g. safety notices followed immediately by environmental specifications). |
| `PRESERVE_NEWLINES` | `False` | When `True`, newlines in the extracted PDF text are kept, which can help tables and bulleted lists stay legible in the chunk. |
| `DETECT_PRINTED_LABEL` | `True` | When `True`, the chunker recovers the **printed** page number from each page's footer/header text (numeric or Roman, e.g. `iii`, `12`) when the PDF's `/PageLabels` metadata does not declare it, and stores it in `PageLabel`. Detection is language-aware — the "page"/"of" keywords are translated for non-English documents via the cached translator. Set `False` to trust `/PageLabels` only. |

#### Tables in Word and PDF

Chroma ingestion splits document writes using the client's reported maximum
record batch size. This limits records per write, not tokens or words per chunk.
Write failures propagate; a document spanning multiple batches is not atomic.
Incremental BM25, graph, and regex updates refresh the saved collection count
before persistence so subsequent chat requests do not rebuild solely because
the saved count predates newly ingested files.

Table handling is automatic for detected Word/PDF tables under both FAST and
DETAILED profiles. Keep selecting the normal document chunker; it delegates only
table blocks to the shared `TableChunker`, while retaining surrounding prose.
No `TABLE` routing entry or extra extraction dependency is needed.

Table fragments repeat identity and complete column headers in their actual
embedded/stored text, independently of `HEADING.BREADCRUMB_MODE`. Explicit Word
header rows are preferred; conservative inference is recorded in
`TableHeaderSource`, and uncertain tables retain data with positional column
labels. `TableIndex` distinguishes tables even when both contain `birth_date`.

`_CHUNKERS.TABLE.MAX_CHUNK_TOKENS` (default **512**) controls table splitting
and final ingestion validation independently of prose chunk sizes. The effective
limit is capped by the embedding tokenizer's maximum input length. Identity,
headers and special tokens count toward this budget. This setting does not
change prose chunking or require a `TABLE` routing entry.
Oversized rows become labelled continuations. If the complete header leaves
insufficient room, ingestion raises an error asking for a larger table budget
rather than silently truncating columns.

PDF extraction is best-effort; page continuations are not automatically merged,
and OCR fallback does not reconstruct scanned tables. Markdown tables are not
parsed by this feature. Table detection skips constructing unused prose blocks
when no usable tables are detected anywhere in a PDF. Mixed documents retain
prose from every page, including table-free pages and page-level fallbacks.
Document metadata and PDF page counts share one reader; the text-extraction,
OCR, and page-chunking parsers remain unchanged.
PDF extraction displays page progress for text extraction, table detection,
block assembly, page chunking, and OCR when those stages run. All stages show
an increasing page counter, elapsed time, and processing rate, without bars or
percentages (for example, `PDF text extraction: 357 page [00:10, 32.58page/s]`).
Embedded-picture extraction has its own `PDF picture OCR` counter, with the
current physical `page=N picture=M/K` shown while an image is processed. The
page counter advances after a page is completed; a slow individual OCR call
can leave it unchanged temporarily.
Reload affected documents after adopting this change;
existing chunks are not rewritten automatically. If unchanged files would be
skipped, enable `PROCESS_IF_UNCHANGED` for reingestion.

### 🏷️ Document Metadata Extraction

The `_METADATA_EXTRACTION` slot in `Config_Load_Chunkers.py` controls extra metadata harvested from source files at load time and attached to **every** chunk of that file. Extraction runs once in the ingestion pipeline via the singleton `DocumentMetadataExtractor` (in `src/Strategies/Chunkers/`), so all chunkers benefit regardless of file type. Formats with readable document properties — PDF (pypdf) and the modern Office XML formats docx, pptx, xlsx — yield the rich `DOC_INFO_FIELDS`; **every other type** (images, text, csv, code, legacy Office, …) falls back to the generic filesystem `GENERIC_FIELDS`. Because chunk metadata is baked into the ChromaDB collection, changing any value requires a reload (`RETRIEVAL_STORES_KEEP = False`). ChromaDB only accepts scalar metadata, so all extracted values are coerced to strings and empty/missing fields are skipped.

| Key | Default | Purpose |
| --- | --- | --- |
| `ENABLED` | `True` | Master switch for extra document metadata. PDF page identity is captured separately. |
| `DOC_INFO_FIELDS` | Author, DocTitle, Subject, Creator, Producer, DocCreated, DocModified, LastModifiedBy, Keywords | Maps each **canonical** chunk-metadata field to an ordered list of raw source-property **synonyms** searched across formats (case-insensitive; first non-empty wins). Different formats name the same concept differently — e.g. `DocCreated` resolves from PDF `creation_date` **or** Office `created`. Truly ambiguous names are pre-normalised in `DocumentMetadataExtractor` (e.g. openpyxl's `creator`, which means *author*, is emitted as `author`). Remove a key to skip that field. |
| `GENERIC_FIELDS` | FileSizeBytes→`size`, FileModified→`modified` | Fallback fields for file types **without** a document-info reader. Sourced from the filesystem: `size` (bytes) and `modified` (mtime). Applied to images, plain text, csv, source code, legacy Office, etc. |
| `SHOW_IN_ANSWER` | `True` | Append a combined **Grounded docs, sources and metadata** table with clickable web/source links, marked-source links labelled **🟢 Grounded** when available, and metadata including page labels to CLI (RAGChat) and HTTP (RAGChatService) answers. Grounded sources appear first, with the original source on a separate line in the same cell. When the path is unavailable, the filename is shown. Set `False` to omit the combined source and metadata footer. |

PDF page identity is independent of extra metadata extraction. Page-located
chunks retain the physical 1-based `PageNumber` for grounding and use
`PageLabel` for a known printed label. Embedded-picture OCR chunks reuse a
label available from prose or table blocks on the same physical page. Source
headers display `Page iii` when the label is known, or `PDF page 7` when it is
not; the physical page number is omitted from LLM context when a label exists.
Re-ingest affected PDFs to update existing picture chunks; enable
`PROCESS_IF_UNCHANGED` if unchanged files would otherwise be skipped.

A `Pages` field (integer page/slide count) is also attached for PDFs and PPTX decks (`0`, and therefore skipped, for formats without pages such as images). At **load** time, `Config_RAGLoad.py` → `SHOW_EXTRACTED_METADATA` (default `True`) prints the harvested fields for each ingested file in magenta so you can verify extraction.

#### Filter by metadata

In `RAGChat`, every stored field can limit the search. Enter one of these at the settings prompt:

| Command | Effect |
| --- | --- |
| `metadata` | List the fields of the collection with their values. `Enter` opens a field, and `Enter` picks a value. For numbers and dates, pick a condition such as `>=` first. The list also removes one or all filters. |
| `metadata=Field:Value` | Set a filter directly, such as `metadata=Language:en`. |
| `metadata=Field>Value` | Compare numbers or dates with `>`, `>=`, `<` or `<=`. |

- **Common fields:** `Language` (a code such as `en`), `FileType`, `Author`, `DocTitle`, `Pages`, `PageNumber`.
- **Several filters:** set them one after another. A chunk must match all of them, and a pinned
  `file` or `path` too. A second value for the same field replaces the first.
- **Numbers:** `metadata=WordCount>500`, or a range such as `metadata=WordCount>=100 <=500`.
  In the list, enter a range under **type a value**.
- **Dates:** enter a year, month, day or time, such as `metadata=DocCreated>=2026-04`. A date covers
  its whole period: `DocCreated:2026-04-15` is that day, and `>2026-04-15` starts the day after.
  Time zones are ignored.
- **Exact match:** other values must match completely, including upper and lower case. If no
  document matches, RAGChat says so before it answers.
- **Scope:** filters apply to vector, HyDE, BM25, graph and regex search, but not to web results
  or `summarize:`. OpenWebUI has no metadata filter.
- **Reset:** changing the collection or chat name removes all filters.

Active filters are shown at the question prompt.

### 🔗 Retrieval Stores & Search Modes

RAG‑LCC maintains four retrieval stores per collection:

| Store | Persisted at | Purpose |
| --- | --- | --- |
| **ChromaDB** (vector) | `chromadb/docs/<collection>/` | Dense embedding nearest-neighbour search |
| **BM25 index** | `chromadb/bm25/<collection>/bm25_index.pkl.gz` | Keyword Okapi BM25 scoring |
| **Graph index** | `chromadb/graph/<collection>/graph_index.pkl.gz` | Entity co-occurrence graph traversal |
| **Regex index** | `chromadb/regex/<collection>/regex_index.pkl.gz` | Verb/noun lemma matching with strict + fallback gates |

BM25, graph, and regex indexes are built automatically during `RAGLoad` and loaded on demand during `RAGChat`. When `RETRIEVAL_STORES_KEEP = False` all four local stores are deleted together before a reload.

**Graph index and spaCy**
The graph retriever uses [spaCy](https://spacy.io/) (`en_core_web_sm`, **MIT license**, © Explosion AI) for named-entity recognition (NER) and noun-phrase extraction. The `en_core_web_sm` model is installed as a separate step (`python src/Scripts/SpacyLanguageModels.py install`); it is not bundled with this project. Running `python src/Scripts/SpacyLanguageModels.py` without arguments shows install status. Settings and defaults of `_GRAPH_INDEX` in `Config_Languages_Retrievers.py`: see [Retrieval Stores](ARCHITECTURE.md#-retrieval-stores).

Language-specific model routing for Graph/Regex retrieval is optional:

- `_GRAPH_INDEX.spacy_model` and `_REGEX_INDEX.spacy_model` define the default model.
- `_GRAPH_INDEX.spacy_models_by_language` and `_REGEX_INDEX.spacy_models_by_language` can override per language (keys accept code or name, e.g. `"de"` or `"german"`).
- Configure only installed model package names (for example `"de_core_news_sm"`).
- `python src/Scripts/SpacyLanguageModels.py install` installs the union of default and per-language model entries.
- `python src/Scripts/SpacyLanguageModels.py` (no arguments) shows status.

The `_REGEX_INDEX` slot in `Config_Languages_Retrievers.py` controls the verb/noun regex retriever:

| Key | Default | Purpose |
| --- | --- | --- |
| `REGEX_INDEX_DIR` | `<project_root>/chromadb/regex` | Index storage root |
| `max_candidates` | `50` | Candidates kept before the final top-k cap |
| `min_token_chars` | `3` | Ignore shorter lemmas (verbs and nouns) |
| `noun_pos_tags` | `["NOUN", "PROPN"]` | POS tags forming the noun channel |
| `exclude_auxiliaries` | `True` | Drop auxiliary verbs from the verb channel |
| `aux_lemmas` | `be, do, have, can, could, may, might, must, shall, should, will, would` | Lemmas treated as auxiliaries |
| `require_both_when_available` | `True` | Strict gate: require verb **and** noun hits when the query has both |
| `min_verb_hits` / `min_noun_hits` | `1` / `1` | Minimum hits per channel for the strict gate |
| `fallback_to_verb_only` | `True` | If the strict gate finds nothing, allow verb-only matches |
| `fallback_min_verb_hits` | `1` | Minimum verb hits in fallback mode |
| `verb_weight` / `noun_weight` | `2.0` / `1.0` | Coverage score weights |
| `both_match_bonus` | `0.25` | Bonus when both channels match |
| `fallback_score_scale` | `0.6` | Damps fallback scores so strict matches rank first |

The `_BM25_INDEX` slot in `Config_Languages_Retrievers.py` controls BM25 Okapi scoring and
Reciprocal Rank Fusion (RRF) parameters:

```python
_BM25_INDEX = {
    "BM25_INDEX_DIR": "<project_root>/chromadb/bm25",
    "k1": 1.2,      # BM25 term-frequency saturation
    "b":  0.75,     # BM25 document-length normalisation
    "rrf_k": 60.0,  # RRF fusion constant (ALL and fused local modes)
}
```

| Key | Default | Purpose |
| --- | --- | --- |
| `BM25_INDEX_DIR` | `<project_root>/chromadb/bm25` | Root directory where per-collection BM25 index subdirectories are created. |
| `k1` | `1.2` | Controls how fast term-frequency gains saturate. Higher values give more weight to repeated terms. |
| `b` | `0.75` | Document-length normalisation factor (0 = no normalisation, 1 = full normalisation). |
| `rrf_k` | `60.0` | Reciprocal Rank Fusion constant. A large value (e.g. 60) favours agreement between lists over individual rank position; a small value (e.g. 1) favours top-ranked items. 60 is the standard value from the original RRF paper. |

The flow and session switches select local retrievers independently. Use
`web_search=web_only` to skip local stores; this requires `WEB_SEARCH_MODE = "1"`.

Optional [HyDE](#optional-hyde-retrieval-config_hydepy) searches the existing
ChromaDB store as an additional retriever, not a mode or a fifth store. The
flow and session switches control it; web-only retrieval does not run HyDE.

> **When to use Graph:** The graph retriever seeds traversal from entities and noun phrases extracted from the query. It excels at pulling in thematically connected chunks (e.g. "hedgehog diet" → co-occurring anatomy or habitat chunks). For generic summary queries, vector or BM25 may carry the load.

You can inspect the persisted indexes with the included utilities:

```bash
python src/Scripts/BM25IndexInspector.py   -path chromadb/bm25/Test   -chunks 5
python src/Scripts/GraphIndexInspector.py  -path chromadb/graph/Test  -chunks 5 -edges 10
```

### 📎 Office Document Extraction

```python
_OFFICE_DOC_EXTRACTION = {
    "Word": True,
    "Power Point": True,
    "Excel": True,
}
```

Set a value to `False` if the corresponding Microsoft Office component is not installed.

Microsoft Office is a separately licensed product and is **not** provided by RAG‑LCC.

### ⛔ Exclusion

These settings control whether excluded files are skipped during processing. For the full design, see [Exclusion + Incremental Hash Check in ARCHITECTURE.md](ARCHITECTURE.md#-exclusion--incremental-hash-check-skip-unchanged-files).

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `USE_EXCLUSIONS` | `False` | Skip files listed in the per-collection exclusion CSV. Excluded files are those flagged for human review. `RAGLoad` and `DocClassify`. |

### 🐛 Debug Levels

```python
DEBUG_LEVEL = 3000    # Default used in this repository (Standard, <= 3000).
                      # Format: 3000, ge 3000, is 3000, or none (silent)
```

`DEBUG_LEVEL` is a **single combined key** — the comparison mode is encoded in the
string alongside the numeric level.  There is no separate `DEBUG_MODE` config key;
mode is embedded as an optional prefix: `"ge 3000"` means ≥ 3000, `"le 3000"` means ≤ 3000,
and `"is 3000"` means == 3000. Comparisons apply to the message's level.

Each former nonzero debug level is multiplied by 100, leaving room for future
insertions. Update existing CLI, API and configuration values accordingly;
old numeric values are not automatically converted.
`ge` activates the selected level **and all levels above it**.
`is` activates **only the exact level specified** — useful for isolating
one subsystem without the noise from higher levels.
`le` (the default) activates the selected level **and all levels below it** — useful for
capping output to a maximum verbosity.

Bare numeric or string `3000` defaults to `le 3000`, selecting levels 3000 and below
in configuration, chat commands, and API requests without an explicit mode.
The API takes the mode separately: `"debug_level": 3000, "debug_mode": "ge"`.
Use explicit `ge 3000` to select levels 3000 and above. Higher-level output can
include full prompts, chunk text, and raw responses.
Unconditional debug guards are not affected by the comparison mode.
Network debug logging is refreshed when the chat debug setting changes. It is
enabled when level 5500 is selected or when `URL_DEBUG` is `True`.

| Level | Label | What it shows |
| --- | --- | --- |
| 0 | None | Silent — no diagnostic output |
| 1000 | Basic | High-level pass/fail outcomes across all subsystems |
| 2000 | Service | API request dump, service lifecycle events |
| 2800 | Retrieval Orchestration | Stage progress, flow settings, indexed query plans and dispatch details. Warnings and errors remain visible when this level is not selected. |
| 2900 | Query Rewrite | Rewrite mode, referent decisions and fallback results, history controls, action-only subject inheritance, topic-detect results, original-query spaCy tokens, technical identifier detection (yes/no and literal matches), and context supplied to the rewriter (may contain conversation content) |
| 3000 | Standard | **Default.** Pipeline flow: session state, retrieval decisions, compliance outcomes, and pending clarification data |
| 3010 | Chat History Metadata | Scoped history turn text and metadata as JSON before resolver filtering, and full conversation annotations when stored or reused. Includes conversation content. |
| 3100 | Prompt Check Input | Text fed to the banned-phrase filter chain + system-message hint (skipped, not checked) |
| 3200 | Chunk Content | Full text and metadata of every chunk selected for the LLM context window (file, chunk_id, FileHash, all scores, retriever sources, raw `page_content`) |
| 3300 | Grounding | Answer-grounding / source-reference matching details |
| 3320 | Session | Selected session state at turn reset, query planning, and local retrieval; may include queries and conversation-derived data |
| 3400 | Summary Details | Intermediate batch and aggregation summaries |
| 4000 | Algos | Scorer internals, masker rules, accumulator, keyword extraction |
| 5500 | Components | Synonym detail, argostranslate, transformers, URL logging |
| 6000 | Chat Prompt | Full prompt text sent to the LLM |
| 7000 | Extracted Content | Raw document content from classification |
| 8000 | LLM Response | Raw LLM request/response details across supported providers |
| 8100 | TLS | Provider HTTPS verification settings, CA certificates, and connection failures |
| 10000 | Streaming | Per-chunk raw streaming output |
| 15000 | Markdown | markdown-it parser debug output |

Use `--debug-level "is 8100"` at startup to isolate provider TLS diagnostics,
including startup probes. The output shows the endpoint host and port, verification
setting, local CA certificate fingerprints and validity, OpenSSL version, UTC time,
which proxy/CA environment variables are set, and nested TLS verification errors.
It does not print credentials, request bodies, or environment variable values and
does not initiate a separate TLS connection. An HTTP response confirms that the
HTTPS request completed, not that authentication or inference succeeded.

In Python, `session.debug(show_all=True)` displays all instance attributes and
`session.debug(["query", "keyword_action_split.retrieval_queries.0"])`
displays selected paths. When session debugging is enabled, callers must pass
either paths or `show_all=True`, but not both. Dotted components access attributes, dictionary
keys, and nonnegative list indices; missing paths are reported. This output
can contain user queries, conversation state, and retrieved content and may
be written to the run log. Enable it only when that disclosure is appropriate.

The interactive prompt also accepts the string form:

| String form | Equivalent | Meaning |
| --- | --- | --- |
| `"3000"` | `debug_level=3000, mode=le` | Standard (≤ 3000), default mode |
| `"ge 3000"` or `">= 3000"` | `debug_level=3000, mode=ge` | Explicit greater-equal |
| `"is 3000"` or `"== 3000"` | `debug_level=3000, mode=is` | Exact level only |
| `"le 3000"` or `"<= 3000"` | `debug_level=3000, mode=le` | This level and all below (≤ 3000) |
| `"none"` | `debug_level=0, mode=is` | Alias for `is 0` — no debug output; the selected flow explanation remains visible during retrieval |

The `DebugHelper` class (`src/Helpers/DebugHelper.py`) provides a thin wrapper
around these checks: `dbg.on(level)`, `dbg.only(level)`, `dbg.active(level)`, and
the static `DebugHelper.parse(raw)` parser.  Two mode-aware static helpers are the
primary consumer API — `DebugHelper.check(cfg, level)` (respects `debug_mode`)
and `DebugHelper.check_session(session, level)` (reads `session.debug_level` and
`session.debug_mode`). The combined string format is parsed in one place.

`debug_level` and `debug_mode` are also **live-settable** at the settings prompt: enter
`chat` or the name, or set them directly, such as `debug_level=3000` and `debug_mode=ge`.
RAGChat settings and queries share one session. Startup debug guards use that
session's level and mode: the level-4000 configuration dump is hidden with
`le 3000`, even if global configuration selects `ge 3000`. Startup runs before the
interactive settings prompt; later changes cannot remove output already printed.
The values are not printed at startup: `chat` shows collection, pinned file, web search,
history, summary, display and debug settings, and `flow` those of the flow steps. Both
change them in place. `help` explains all settings. See
[Change settings](ORCHESTRATOR.md#change-settings).

- `URL_DEBUG` (`False`) enables `urllib` HTTP debug output.
- `HF_DEBUG` (`False`) enables Hugging Face debug logging.

For individual configuration switches such as `TRY_FIX_JSON_LLM_REPLY` (automatic JSON repair for LLM responses), see [JSON Repair for LLM Replies in ARCHITECTURE.md](ARCHITECTURE.md#-json-repair-for-llm-replies).

### 📟 Terminal

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `TERMINAL_LINE_SIZE` | `{"debug": 200, "no_debug": 100}` in `Config_RAGChat_Display.py`; global fallback `160` in `Config_Global.py` | Line width used when wrapping terminal output. RAGChat resolves the dict at runtime by debug level (the debug branch widens tables; the no-debug branch is narrower). Also settable live via `terminal_line_size=N`, `terminal_line_size!`, and `terminal_line_size?` in the chat prompt. |

### 🔤 Unicode Normalisation & Leet-Speak Detection

The first two keys are defined in `Config_Languages_Normalization.py` and
re-exported by `Config_Languages.py`; the remaining keys are in `Config_Global.py`.

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_LEET_MAP` | See config file | Character mapping for leet-speak normalization (e.g. `0`→`o`, `1`→`i`, `3`→`e`). Used to detect obfuscated banned words. |
| `_CONFUSABLES` | See config file | Unicode confusable character mapping (e.g. Cyrillic `а`→`a`, `е`→`e`). Used to detect visually similar character substitutions. |
| `CSV_DELIMITER` | `;` | Delimiter used in CSV output files. |
| `LOG_FILE` | `compliance.log` | Path to the compliance log file. |
| `_CONSIDER_AS_TEXT_FILE` | `["txt", "md", "py", "c", "h", "cpp", "csv", "log"]` | File extensions considered as plain text for processing. |

### 🌐 NLP Resources

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_CACHE_PATH` | `.caches` (resolved as `<project>/.caches`) | Shared cache root for NLTK stopwords and Argos/spaCy script assets. Startup and consumers use the same resolver. Use a direct path (no `$...` indirection); the normalized path must stay within the project root. This check is lexical and does not prevent links from pointing outside it. |

### 📚 WordNet Synonym Expansion (Optional)

Compliance banned-word expansion requires both `_WORDNET.ENABLED = True` and
`_WORDNET.SCORERS_ENABLED = True` in `Config_Languages_Normalization.py` (re-exported
by `Config_Languages.py`). `SCORERS_ENABLED` defaults to `False`: Regex, Jaccard,
and BM25 scorers use configured phrases without automatic synonyms, while keeping
existing language translation. KeyBERT remains unchanged. Retrieval WordNet
expansion is unaffected by this scorer switch and retains its flow controls.
Restart the application after changing this setting because scorer banlists are
built at initialization. This switch does not change unordered token matching:
disabling synonyms alone does not resolve multiword false positives such as
separate occurrences of "card" and "number".

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_WORDNET.ENABLED` | `True` | Master switch. Set to `False` to skip synonym expansion entirely. |
| `_WORDNET.SCORERS_ENABLED` | `False` | Opt in to WordNet expansion for compliance Regex/Jaccard/BM25 scorers only; also requires the master switch. Does not affect retrieval. |
| `_WORDNET.DEPTH` | `1` | Synonym hop depth. `1` = direct synonyms only (recommended). `2` adds synonyms-of-synonyms. |
| `_WORDNET.MAX_SYNONYMS_PER_PHRASE` | `1` | Maximum synonyms added per original banned phrase. Prevents list explosion. |
| `_WORDNET.POS_FILTER` | `["n", "v"]` | Restrict to these WordNet parts of speech: `n`(oun), `v`(erb), `a`(dj), `r`(adv), `s`(at-adj). Empty list = accept all. |
| `_WORDNET.STOPLIST` | `["word", "number", "figure", ...]` | Words excluded from expansion even if they appear as WordNet synonyms. Case-insensitive. |

### 🌍 Argos Translate Definitions

Defined in `Config_Languages_Catalog.py` and re-exported by
`Config_Languages.py`. The catalog groups active-language selection,
language-code mapping, and translation pairs. Used for banned-word translation
(EN→X), query normalization (X→EN), and language detection. See
[Argos Translate in INSTALL.md](INSTALL.md#-7-install-argos-translate) for
installation instructions.

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES` | `$_ACTIVE_LANGUAGES` | Runtime language enable-list consumed across Argos and spaCy-aware retrievers. |
| `_ARGOS_DEFINITIONS.LANG_CODE_TO_NAME` | See config file | ISO-639-1 language codes mapped to NLTK human-readable names (e.g. `"de"`→`"german"`). |
| `_ARGOS_DEFINITIONS.ARGOS_LANGUAGES` | `[("de", "en"), ("en", "de"), ("es", "en"), ("en", "es"), ("fr", "en"), ("en", "fr"), ("it", "en"), ("en", "it")]` | List of (from_code, to_code) tuples for Argos Translate language pairs. Keep EN→X for banlist localization and X→EN for query normalization. |

## 🛡️ 2b. Config_Banned_* — Detection & Compliance

These modules define detection algorithms, thresholds, banned-word lists, masking rules, prompt-check templates and human-review CSV columns used by RAGLoad, RAGChat and DocClassify. After editing hash-pinned `Config_Banned_Detection.py`, `Config_Banned_Content.py` or `Config_Banned_Prompts.py`, update `_CRITICAL_CONFIG_HASHES` in `Config_Global.py` (recommended: run `python src/Scripts/RecalcConfigHashes.py`).

### 🔤 Algorithm Constants (Single Source of Truth)

These constants are used throughout the pipeline for consistent algorithm labeling:

| Constant | Value | Purpose |
| --- | --- | --- |
| `_COSINE` | `"Cosine"` | Cosine similarity algorithm (currently disabled by default) |
| `_JACCARD` | `"Jaccard"` | Jaccard character n-gram similarity |
| `_REGEX` | `"Regex"` | Regex pattern matching (includes Levenshtein fuzzy fallback) |
| `_KEYBERT` | `"Keybert"` | KeyBERT keyword extraction via embeddings |
| `_LEVENSHTEIN` | `"Levenshtein"` | Edit distance for fuzzy matching |
| `_BM25` | `"BM25"` | Okapi BM25 probabilistic scoring |

### 📋 Label Aliases

Used for CSV headers and CLI summaries to combine related algorithms:

| Original Label | Alias | Purpose |
| --- | --- | --- |
| `"Regex"` | `"Regex+Levenshtein"` | Regex and Levenshtein are reported together as a single combined label |
| `"Score Regex"` | `"Score Regex+Levenshtein"` | Score column alias |
| `"Threshold Regex"` | `"Threshold Regex+Levenshtein"` | Threshold column alias |
| `"Detail Regex"` | `"Details Regex+Levenshtein"` | Detail column alias |

### 🎯 Default Algorithms

The default algorithms run when no custom selection is provided:

```python
_DEFAULT_ALGOS = [
    _JACCARD,
    _BM25,
    _REGEX,
    _KEYBERT,
    # _COSINE,  # intentionally disabled
]
```

### 📊 CSV Columns for Human Review

`_KEYS_FOR_HUMAN_REVIEW_CSV` is empty by default. The columns are then built in this order:

1. `_HUMAN_REVIEW_PREFIX_COLUMNS`: Status, Time, Stage, Skip Status, Skipped Chunks, Inserted Chunks, Phrase, Max Score, Matched Algos Count, Algos Matched
2. For each `_HUMAN_REVIEW_ALGO_BASE_COLUMNS` entry (Jaccard, Regex+Levenshtein, BM25, Keybert): the name, `Score <name>`, `Threshold <name>`
3. `_HUMAN_REVIEW_SUFFIX_COLUMNS`: WordCount, Temperature, FilePath, FileType, Language, CreationDate, Chunk, FileHash

A nonempty `_KEYS_FOR_HUMAN_REVIEW_CSV` replaces this list. Changing the columns can break scripts that read the CSV.

### 🧩 Detection Configuration

The top-level container for per-app rules is `_ACTIVE_DETECTION_CONFIG`, which selects the active detection profile from `_BANNED_DETECT`.

#### Active Detection Profile Selector

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_ACTIVE_DETECTION_CONFIG` | `"STRICT_DETECT_CONFIG"` | Selector for the active detection profile. Options: `"STRICT_DETECT_CONFIG"` |

#### Per-App Detection Profiles

Each app (RAGLoad, RAGChat, RAGChatService, DocClassify) has its own detection profile with:

- **MASKING**: Runtime masking toggles
- **PROMPT_CHECK**: Whether to run prompt-level LLM checks and params
- **PIPELINE_CHECK**: The retrieval/matching pipeline configuration

##### RAGLoad Profile

| Key | Value | Purpose |
| --- | --- | --- |
| `MASKING.APPLY_MASKING` | `True` | If `True`, redact/mask matched spans before storage |
| `PROMPT_CHECK.Check` | `False` | No LLM prompt-level check during load (content-only) |

##### RAGChat and RAGChatService Profiles

| Key | Value | Purpose |
| --- | --- | --- |
| `MASKING.APPLY_MASKING` | `True` | If `True`, redact/mask matched spans |
| `PROMPT_CHECK.Check` | `True` | Enable LLM prompt-level check |
| `PROMPT_CHECK.LLM_PARAM.temperature` | `0` | Deterministic LLM parameters for prompt checking |
| `PROMPT_CHECK.LLM_PARAM.top_k` | `1` | |
| `PROMPT_CHECK.LLM_PARAM.top_p` | `1` | |

##### DocClassify Profile

| Key | Value | Purpose |
| --- | --- | --- |
| `MASKING.APPLY_MASKING` | `True` | If `True`, redact/mask matched spans |
| `PROMPT_CHECK.Check` | `True` | Enable LLM prompt-level check |
| `PROMPT_CHECK.LLM_PARAM.temperature` | `0.1` | Slightly increased variability for classification |
| `PROMPT_CHECK.LLM_PARAM.top_k` | `20` | |
| `PROMPT_CHECK.LLM_PARAM.top_p` | `0.8` | |

### 🔍 Pipeline Configuration (Per-App)

Each app has its own pipeline configuration with algorithm-specific thresholds and consensus rules.

#### Consensus Rules

A chunk is flagged for human review when **either** condition is met:

```python
(depth_algo_count >= REQUIRED_ALGOS_ABOVE_THRESHOLD)
    OR
(any_phrase_breadth_count >= REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE)
```

#### Startup validation (Check-aware)

At startup, configuration guards now validate consensus settings per stage:

- Validation is evaluated for both `PROMPT_CHECK` and `PIPELINE_CHECK`.
- If a stage has `Check=False`, threshold-consistency validation for that stage is skipped.
- If a stage has `Check=True`, startup enforces: `REQUIRED_ALGOS_ABOVE_THRESHOLD >= 1`, `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE >= 1`, and enabled algorithms in `ALGOS_TO_PROCESS` are not fewer than either required count.
- Violations fail fast at startup with remediation guidance.

| Check | `REQUIRED_ALGOS_ABOVE_THRESHOLD` | `REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE` |
| --- | --- | --- |
| RAGLoad pipeline | `3` | `4` |
| RAGChat / RAGChatService prompt check | `2` | `3` |
| RAGChat / RAGChatService pipeline | `4` | `4` |
| DocClassify prompt check | `4` | `4` |
| DocClassify pipeline | `2` | `3` |

Lower values flag more content: more violations are caught, with more false positives.

#### Algorithm Thresholds

Each algorithm has individually configurable thresholds. See the config file for the full table of per-algo settings (Jaccard, BM25, Regex, KeyBERT, Cosine).

### 🎭 Masking Configuration

The masking configuration (`_ACTIVE_MASKING_CONFIG`) controls regex-based pattern masking (credit cards, SSNs, etc.). See the config file for the full `_STRICT_MASKING_REGEXES` pattern list.

### 📚 Banned Word Lists

The banned word lists (`_ACTIVE_BANNED_CONFIG`) are organized by language and application. See the config file for the full `_STRICT_BANNED` list structure.

## 🤖 2. Config_Models.py — Model Definitions

This file defines model roles and implementations used by RAG-LCC. After editing it, update `_CRITICAL_CONFIG_HASHES["Config_Models"]` in `Config_Global.py` (the new hash is printed at startup). For details on how model implementations are selected, see [Model Implementation Selectors in ARCHITECTURE.md](ARCHITECTURE.md#-model-implementation-selectors) and the [Strategy Selection Pattern](ARCHITECTURE.md#strategy-selection-pattern).

`LICENSE_URL` entries should point to canonical upstream license texts (for example Apache, MIT, or upstream repository LICENSE files), consistent with the setup scripts that fetch native package licenses directly from upstream sources.

Descriptive per-model keys (shown in license consent and compliance output): `FRIENDLY_NAME`, `SOURCE` (where the weights are pulled from), optional `UPSTREAM_SOURCE` (original publisher when `SOURCE` is a mirror, e.g. Ollama → Hugging Face for `llama_guard`), `LICENSE`, `LICENSE_URL`, `COMPLIANCE_MSG`, optional `TAG` (attribution line such as `"Built with Meta Llama 3."`), `MODEL_CARD`, and `USED_BY` (apps that require consent).

### 🔩 Implementation Selectors

`Config_Models.py` uses a two-level dictionary `_MODELS[<impl>][<role>]` to resolve model configurations. Top-level selector variables choose which implementation (impl key) to use for each model role:

```python
_ACTIVE_LLM_CHK            = "llama_guard"          # impl for _LLM_CHK role. llama_guard, llama, mistral, qwen2_5_7b_instruct
_ACTIVE_LLM                = "qwen2_5_14b_instruct" # impl for _LLM role. qwen2_5_14b_instruct, qwen2_5_7b_instruct, mistral, llama
_ACTIVE_LLM_REWRITE_PROMPT = "qwen2_5_7b_instruct"  # impl for _LLM_REWRITE_PROMPT role. qwen2_5_7b_instruct, mistral, llama
_ACTIVE_LLM_JUDGE          = "qwen2_5_7b_instruct"  # impl for _LLM_JUDGE role (must differ from _ACTIVE_LLM). qwen2_5_7b_instruct, qwen2_5_14b_instruct, qwen2_5_1_5b_instruct
_ACTIVE_EMBED              = "bge_m3"               # impl for _EMBED role. bge_m3, snowflake
_ACTIVE_CROSS              = "bge_reranker"         # impl for _CROSS role. bge_reranker, mmarco
_ACTIVE_ENDPOINT           = "vllm"                 # active inference endpoint: ollama or vllm
```

The service entries `_MODELS["openwebui"]["_OPENWEBUI"]` and `_MODELS["ragchatservice"]["_RAGCHATSERVICE"]` have no selector: they are fixed and always in use (license consent still follows their `USED_BY`).

| Selector | Default used in this repository | Resolves to | Allowed values |
| --- | --- | --- | --- |
| `_ACTIVE_EMBED` | `"bge_m3"` | `_MODELS["bge_m3"]["_EMBED"]` | `bge_m3`, `snowflake` |
| `_ACTIVE_CROSS` | `"bge_reranker"` | `_MODELS["bge_reranker"]["_CROSS"]` | `bge_reranker`, `mmarco` |
| `_ACTIVE_LLM` | `"qwen2_5_14b_instruct"` | `_MODELS["qwen2_5_14b_instruct"]["_LLM"]` | `qwen2_5_14b_instruct`, `qwen2_5_7b_instruct`, `mistral`, `llama` |
| `_ACTIVE_LLM_CHK` | `"llama_guard"` | `_MODELS["llama_guard"]["_LLM_CHK"]` | `llama_guard`, `llama`, `mistral`, `qwen2_5_7b_instruct` |
| `_ACTIVE_LLM_REWRITE_PROMPT` | `"qwen2_5_7b_instruct"` | `_MODELS["qwen2_5_7b_instruct"]["_LLM_REWRITE_PROMPT"]` | `qwen2_5_7b_instruct`, `mistral`, `llama` |
| `_ACTIVE_LLM_JUDGE` | `"qwen2_5_7b_instruct"` | `_MODELS["qwen2_5_7b_instruct"]["_LLM_JUDGE"]` | `qwen2_5_7b_instruct`, `qwen2_5_14b_instruct`, `qwen2_5_1_5b_instruct` (small judge); must differ from `_ACTIVE_LLM` |
| `_ACTIVE_ENDPOINT` | `"vllm"` | `_MODELS["ollama"]["_OLLAMA"]` or `_MODELS["vllm"]["_VLLM"]` | `ollama`, `vllm` |

With `_ACTIVE_ENDPOINT = "vllm"`, embedding and cross-encoder inference runs
remotely, including embedding calls used by compliance scoring and KeyBERT
keyword extraction. Startup skips local embedding/reranker weight downloads,
and no local SentenceTransformer is loaded. Model licence verification and
acceptance records remain enforced by `Compliance`, independently of downloads.
Local Hugging Face tokenizer files are still allowed for ingestion truncation.
The configured remote model must be provisioned by the server operator.

To switch models, change the selector value to another key that carries a matching role entry in `_MODELS`.

### 🧲 Embedding Model (`_MODELS["snowflake"]["_EMBED"]`)

Creates vector representations for semantic search. Used during RAGLoad (once per document), DocClassify (once per document), and RAGChat (every query). The impl key is selected by `_ACTIVE_EMBED` (`"bge_m3"` default used in this repository, or `"snowflake"`).

```python
"snowflake": {
    "_EMBED": {
        "MODEL": "snowflake/snowflake-arctic-embed-l-v2.0",
        "LICENSE": "Apache-2.0",
        ...
    },
},
```

### 🔄 _LLM/_LLM_CHK Model Combinations

`_ACTIVE_LLM` and `_ACTIVE_LLM_CHK` can be combined freely; the
[selector table](#-implementation-selectors) lists the allowed values. The default is
`qwen2_5_14b_instruct` with the dedicated guard model `llama_guard`.

### _LLM_JUDGE Model

| `_ACTIVE_LLM_JUDGE` | Ollama | vLLM | Notes |
| --- | --- | --- | --- |
| `qwen2_5_7b_instruct` | `qwen2.5:7b` | `qwen2_5_7b_instruct` | Default. |
| `qwen2_5_14b_instruct` | `qwen2.5:14b` | `qwen2_5_14b_instruct` | Only if `_ACTIVE_LLM` is another model. |
| `qwen2_5_1_5b_instruct` | `qwen2.5:1.5b` | `qwen2_5_1_5b_instruct` | For experiments; missed direct contradictions in tests. |

Provision the model on the active endpoint. The judge must differ from `_ACTIVE_LLM`, has
its own token budget and uses `_QUALITY_CONFIDENCE.judge_temperature`. A lower session
`context_size` also applies to it. All three models are Apache-2.0 and need the usual
license consent.

### ✏️ _LLM_REWRITE_PROMPT Model Options

The `_ACTIVE_LLM_REWRITE_PROMPT` selector chooses which model rewrites follow-up queries for coreference resolution (e.g. resolving "they" or "it" using conversation history). The rewrite model is independent of the generation and compliance models.

| `_ACTIVE_LLM_REWRITE_PROMPT` | Rewrite Model | Notes |
| --- | --- | --- |
| `qwen2_5_7b_instruct` | Qwen2.5 7B Instruct | Default configuration used in this repository. |
| `mistral` | Mistral 7B | Apache-2.0. |
| `llama` | Llama 3.1 8B | Available alternative. Follows multi-rule instructions reliably. |

The rewrite LLM can be combined with any `_ACTIVE_LLM` / `_ACTIVE_LLM_CHK`.

> **Note:** `llama_guard` is only valid for `_ACTIVE_LLM_CHK` — it is a dedicated safety model and cannot serve the `_ACTIVE_LLM` (generation) role. For details on the model selector mechanism, see [Model Implementation Selectors in ARCHITECTURE.md](ARCHITECTURE.md#-model-implementation-selectors).
>
> **Attribution:** Llama 3.1 and Llama Guard 3 — Built with Meta Llama 3. Licensed under the Llama 3.1 Community License Agreement, Copyright © Meta Platforms, Inc. All Rights Reserved. By downloading and using these models, operators are bound by the model license terms.
>
> **Operator responsibility:** Each model has its own license. The operator is responsible for reviewing, accepting, and complying with the license terms of every model used. RAG-LCC does not warrant that any model is suitable for a particular purpose. See [License Consent](INSTALL.md#-license-consent) and [Model permission requirement](INSTALL.md#-model-permission-requirement).

---

### 🔀 Cross-Encoder Model (`_MODELS["mmarco"]["_CROSS"]`)

Re-ranks search results retrieved from ChromaDB to improve relevance ordering. The impl key is selected by `_ACTIVE_CROSS` (`"bge_reranker"` default used in this repository, or `"mmarco"`). Used by `RAGChat.py`.

```python
"mmarco": {
    "_CROSS": {
        "MODEL": "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
        "QUERY_INSTRUCTION": "",   # optional prefix prepended to the query
        "LICENSE": "Apache-2.0",
        ...
    },
},
```

| Key | Default | Purpose |
| --- | --- | --- |
| `MODEL` | `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` | HuggingFace model ID for the cross-encoder. |
| `QUERY_INSTRUCTION` | `""` | Optional string prepended to the **query** (not the chunk) before scoring. Useful for instruction-tuned rerankers that expect a task prefix (e.g. `"Represent this sentence for searching relevant passages: "`). Leave empty for standard cross-encoders like mmarco. |

### 🧠 Inference LLM (`_MODELS["mistral"]["_LLM"]`)

Generates responses (RAGChat) or classification labels (DocClassify). Runs locally via Ollama or vLLM (depending on `_ACTIVE_ENDPOINT`). The impl key is selected by `_ACTIVE_LLM = "qwen2_5_14b_instruct"` (default used in this repository), `"qwen2_5_7b_instruct"`, `"mistral"`, or `"llama"`.

```python
"mistral": {
    "_LLM": {
        "OLLAMA": {"MODEL": "mistral:7b"},
        "VLLM": {"MODEL": "mistral_7b"},
        "PROMPT_CHAT": "_PROMPT_CHAT",
        "PROMPT_CLASSIFY": "_PROMPT_CLASSIFY_MISTRAL",
        ...
    },
},
```

To switch models, change the `_ACTIVE_LLM` selector variable in `Config_Models.py` (e.g. `_ACTIVE_LLM = "llama"` resolves to `_MODELS["llama"]["_LLM"]` for Llama 3.1 8B). See the [selector table](#-implementation-selectors) for all values.

**Provider slots.** Model settings that differ between Ollama and vLLM live in the nested `"OLLAMA"` and `"VLLM"` dicts of a role entry. Model-specific values always supersede the global ones: first the model's slot for the active `_ACTIVE_ENDPOINT`, then the model's role-level keys, then the generic endpoint entry (`_OLLAMA`, `_VLLM`) and globals such as `_HF_API_KEY`. For example, `"OLLAMA": {"HF_API_KEY": "hf_..."}` in the `_LLM_REWRITE_PROMPT` entry of `llama` uses that key for this model only while Ollama is active. With `_ACTIVE_ENDPOINT = "vllm"` the entry above resolves to `MODEL = "mistral_7b"`; adding e.g. `"REQUEST_TIMEOUT": 300.0` to its `"VLLM"` slot overrides the endpoint timeout for this model only. Per-model connection overrides use a complete `"CONNECTION"` block in the provider slot, replacing the provider's whole connection block atomically so a model cannot mix its URL with another TLS mode. A partial override such as `"VLLM": {"CONNECTION": {"HTTP": {"BASE_URL": "http://host/..."}}}` does not inherit the provider's `USE_TLS`, HTTPS URL, certificate setting, or CA bundle path; it fails configuration validation. When HTTPS certificate checking is enabled, include an existing `HTTPS.CA_BUNDLE_PATH` PEM bundle in that complete block. Embedder and cross-encoder entries work the same way: the role-level `MODEL` is the Hugging Face id (used for local loading and the tokenizer), `"VLLM": {"MODEL": "snowflake-embedder"}` is the alias served by vLLM/LiteLLM. They share the `_VLLM` connection by default; without an own `"CONNECTION"` block in their `"VLLM"` slot they use the provider's configured server root. Cross-encoders also set `"API_STYLE"` (`"rerank"` or `"score"`) in that slot.

**Embedding compatibility.** Chroma collections store `embed_model` (the effective model name), `embed_alias` (the `_ACTIVE_EMBED` key, e.g. `snowflake`) and `embed_bits` (`EMBEDDER_BITS`). Matching alias and bits allow reuse across hosts and endpoints even when Hugging Face and backend-served model names differ. Keep each alias tied to the same underlying embedder; use a different key for a different model. Nonempty collections missing alias or bits are rejected: there is no legacy-name fallback or automatic migration. Rebuild such collections with RAGLoad / DocClassify. New empty collections are stamped on ingestion. For remote embeddings, `EMBEDDER_BITS` must describe the precision configured on the server; it does not change or verify the server's precision.

### ✏️ Query Rewrite LLM (`_MODELS["llama"]["_LLM_REWRITE_PROMPT"]`)

A dedicated LLM used to rewrite follow-up queries for coreference resolution in multi-turn chat. When chat context is enabled, ambiguous references (e.g. "are they mammals?") are rewritten into self-contained questions (e.g. "which of cats, hedgehogs, and dogs are mammals") before retrieval. Previous answers and subjects are reused only when the newest turn matches the current file filter, query language and web/page-fetch settings; after a file change, prior entities are not carried over. The impl key is selected by `_ACTIVE_LLM_REWRITE_PROMPT = "qwen2_5_7b_instruct"` (default used in this repository), `"mistral"`, or `"llama"`. Rewrite parameters (`temperature`, `top_k`, `top_p`, `num_predict`, `topic_confidence_threshold`, `TRANSLATION_BACKEND`) are configured separately in `_QUERY_REWRITE` in `Config_RAGChat_Rewrite.py`.

The topic-detection JSON includes `reference_resolution` (`status`, `reference`,
`candidates`) to distinguish missing referents from ambiguous alternatives.
Candidate names must occur in the supplied context; clarification messages
include the specific reason in both CLI and service output. Existing custom
responses without this field retain the legacy grounding checks.
`_PROMPT_SUBJECT_QUERY_RESOLUTION` in `Config_RAGChat_Prompts.py` handles
modifier-only follow-ups using the previous validated subject and the same model
and token settings; a model role can select another template through
`PROMPT_SUBJECT_QUERY_RESOLUTION`. Rewrite responses with invalid fields (for
example a non-numeric or out-of-range `confidence`, non-string
`salient_referents`, an explicit `null` in any field except
`contextual_rewrite`, or a blank `standalone_rewrite`) are rejected with a
warning and the original query is kept. Omitted fields keep their defaults. Action-only follow-ups inherit a compatible previous subject
without another rewrite call, but always perform fresh retrieval. `new:`, disabled
history/resolution, or a context mismatch prevents inheritance.

```python
"mistral": {
    "_LLM_REWRITE_PROMPT": {
        "OLLAMA": {"MODEL": "mistral:7b"},
        "VLLM": {"MODEL": "mistral_7b"},
        "PROMPT_TOPIC_DETECT": "_PROMPT_TOPIC_DETECT",
        "PROMPT_SUBJECT_QUERY_RESOLUTION": "_PROMPT_SUBJECT_QUERY_RESOLUTION",
        ...
    },
},
```

### 🛡️ Compliance-Check LLM (`_MODELS["llama_guard"]["_LLM_CHK"]`)

A separate LLM used to validate prompts and outputs against compliance rules. Defaults to Llama Guard 3. The impl key is selected by `_ACTIVE_LLM_CHK`: `llama_guard` (default), `llama`, `mistral`, or `qwen2_5_7b_instruct`.

```python
"llama_guard": {
    "_LLM_CHK": {
        "OLLAMA": {"MODEL": "llama-guard3:8b"},
        "VLLM": {"MODEL": "llama_guard3_8b"},
        "PROMPT_CHAT": "_PROMPT_CHECK_CHAT_LLAMA_GUARD",
        "PROMPT_CLASSIFY": "_PROMPT_CHECK_CLASSIFY_LLAMA_GUARD",
        ...
    },
},
```

### ℹ️ Inference Endpoint Provider Metadata

Records runtime provider details. Not a model itself. Active provider is selected by `_ACTIVE_ENDPOINT`.

**⚠️ Specifying the `<host>` for endpoint URLs:**

When configuring the HTTP/HTTPS URLs for Ollama or vLLM, replace `<host>` with the actual hostname or IP address where the backend or its reverse proxy is reachable. Enable TLS when a TLS-terminating reverse proxy is configured. Check the selected provider's `USE_TLS` and `CERT_CHECK` values: they can differ between providers and deployments.

RAG-LCC automatically tries up to **6 fallback candidates** when the configured endpoint is unavailable (configured host, localhost, 127.0.0.1, host.docker.internal, plus localhost and host.docker.internal with the default port if it differs from the configured port). See [ARCHITECTURE.md § Endpoint Fallback Mechanism](ARCHITECTURE.md#-endpoint-fallback-mechanism) for the complete probe sequence and behavior.

Common scenarios:

| Scenario | Use as `<host>` |
| --- | --- |
| **Same machine as RAG-LCC** | `localhost` or `127.0.0.1` |
| **RAG-LCC in Docker, backend on host (Docker Desktop for Windows/Mac)** | `host.docker.internal` |
| **RAG-LCC in Docker, backend on host (Linux)** | `172.17.0.1` (bridge gateway) or host's network IP |
| **Backend on another server** | Server's IP address (e.g., `192.168.1.100`) |

**Container → Host connectivity:** TCP access from Docker container to host is **not blocked by default**—it works natively. The issue is hostname resolution: `localhost` inside a container refers to the container itself, not the host. Use `host.docker.internal` (Docker Desktop) or `172.17.0.1` (Linux bridge gateway) to reach the host.

**Test connectivity before configuring:**

```bash
# Ollama (Docker Desktop):
curl -v http://host.docker.internal:11434/api/tags

# Ollama (Linux):
curl -v http://172.17.0.1:11434/api/tags

# vLLM (Docker Desktop):
curl -v http://host.docker.internal:4000/v1/models

# vLLM (Linux):
curl -v http://172.17.0.1:4000/v1/models
```

If curl returns JSON, connectivity is working—use that hostname/IP in the matching HTTP URL. For HTTPS, ensure the reverse proxy is listening on the configured TLS port and the certificate is valid for the hostname.

#### TLS and server certificates

The Ollama and vLLM provider `CONNECTION` blocks select the endpoint and how
RAG-LCC verifies its **server** certificate. TLS verification settings and
level-8100 diagnostics are implemented together
in `src/Helpers/TLS.py`; provider clients remain responsible for their requests.

To configure verification:

1. Set `USE_TLS` to `True` and `HTTPS.BASE_URL` to the proxy's HTTPS URL.
   Setup suggests port `4443` for Ollama and vLLM; use the port your proxy
   actually listens on.
   The certificate's subject alternative name (SAN) must match the URL's
   hostname, or contain the IP address as an IP SAN when connecting by IP.
2. Set `HTTPS.CERT_CHECK` to `True`. Set `HTTPS.CA_BUNDLE_PATH` to an existing
   PEM-format certificate or bundle of trusted CA certificates, for example
   the root CA that issued the HTTPS server or reverse proxy certificate.
   Setup requires this path explicitly; `certs/caddy-root.crt` is only an
   example. In correction mode, a path entered earlier in the same run can be
   kept. The chosen file must exist and contain the appropriate trusted certificate.
   Relative paths are joined to the configured
   `_ABSOLUTE_PATH` project root. Absolute paths are allowed only if they pass
   the same project path guard; paths outside the project root are rejected.
   Home-directory shorthand (`~`) is not expanded.
3. The server normally sends its leaf certificate and intermediates; the bundle
   must contain the trusted root needed to verify that chain. For Caddy's local
   CA, use its root CA certificate, not the server's private key. Alternatively,
   an independently verified self-signed **server** certificate can be trusted
   directly. Obtain the certificate through a trusted channel and verify its
   fingerprint independently before trusting it.
4. Restart the application after updating the certificate or configuration.
   Renewing a directly trusted self-signed server certificate requires updating
   the bundle; a CA-issued server certificate can be renewed without replacing
   the trusted root, provided the same CA remains trusted.

On Windows, inspect a local certificate with
`certutil -dump certs\caddy-root.crt` and compare its SHA-256 certificate hash
with the value obtained through a separate trusted channel. To test a server
connection with the same bundle, for example:

```powershell
curl.exe --cacert certs\caddy-root.crt https://<host>:<port>/v1/models
```

Use the actual hostname and port; choose a route supported by the server.
Fallback hosts must also match the server certificate. Set `TRY_FALLBACK_URLS`
to `False` when only the configured endpoint should be used.

`CERT_CHECK = False` keeps HTTPS encryption but disables server certificate
and hostname verification, allowing impersonation; avoid it even for private or
self-signed certificates. The configured bundle is used for model requests
and endpoint probes, including remote vLLM embedding and reranking calls. It
does not configure mutual TLS: client certificates and private keys are not
configured by this setting.

The root `certs/` directory is ignored by Git, but not by an SVN ignore rule.
Git ignore rules do not untrack files already in Git, and SVN requires an
explicit add before an unversioned certificate is committed. Never store
private keys in a repository.

#### Ollama (`_MODELS["ollama"]["_OLLAMA"]`)

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `CONNECTION.USE_TLS` | `False` | Select the HTTPS endpoint when `True`; defaults to HTTP. |
| `CONNECTION.HTTP.BASE_URL` | `http://<host>:11434/api/generate` | Plain HTTP endpoint. |
| `CONNECTION.HTTPS.BASE_URL` | `https://<host>:11444/api/generate` | TLS reverse-proxy endpoint. |
| `CONNECTION.HTTPS.CERT_CHECK` | `False` | Verify the HTTPS certificate when `True`. Only used when TLS is enabled; enable it for authenticated connections. |
| `CONNECTION.HTTPS.CA_BUNDLE_PATH` | `certs/caddy-root.crt` | PEM CA bundle used for HTTPS verification. Required to exist when TLS and certificate checking are enabled; relative paths resolve from the project root, and the resolved path must remain within it. Include the trusted roots needed by that endpoint. |
| `STREAMING_REQ` | `False` | Enable streamed responses from Ollama. |
| `TRY_FALLBACK_URLS` | `True` | `True` — try up to 6 fallback candidates on failure. `False` — probe the selected HTTP/HTTPS URL once and exit immediately on failure (use for fixed remote IPs). |
| `OLLAMA_USES_GPU` | `True` | Central GPU switch for **all Ollama LLM generation calls**. `False` sends `num_gpu=0` (CPU-only) on every Ollama call; `True` omits `num_gpu` and lets the Ollama server decide. vLLM calls ignore this setting. This switch does not control local embedding or reranking devices; use `USE_CPU` and `EMBEDDER_BITS` for those workloads. |
| `PROVIDER` | `"ollama"` | Provider identifier. |
| `REQUEST_TIMEOUT` | `600.0` | Seconds per request (per-model `"OLLAMA"` slot may override). |
| `MODEL_LICENSES_NOTE` | ``"Each model has its own license—see `ollama list`"`` | Informational note shown with provider license. |

#### vLLM (`_MODELS["vllm"]["_VLLM"]`)

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `CONNECTION.USE_TLS` | `True` | Select the HTTPS endpoint when `True`. |
| `CONNECTION.HTTP.BASE_URL` | `http://<host>:4000/v1/chat/completions` | Plain HTTP endpoint. |
| `CONNECTION.HTTPS.BASE_URL` | `https://<host>:4443/v1/chat/completions` | TLS reverse-proxy endpoint. Embeddings and reranking use this server root. |
| `CONNECTION.HTTPS.CERT_CHECK` | `True` | Verify the HTTPS certificate. Only used when TLS is enabled. |
| `CONNECTION.HTTPS.CA_BUNDLE_PATH` | `certs/caddy-root.crt` | PEM CA bundle used for HTTPS verification. Required to exist when TLS and certificate checking are enabled; relative paths resolve from the project root, and the resolved path must remain within it. Include the trusted roots needed by that endpoint. |
| `STREAMING_REQ` | `False` | Enable streamed responses from vLLM. |
| `TRY_FALLBACK_URLS` | `True` | `True` — try up to 6 fallback candidates on failure. `False` — probe the selected HTTP/HTTPS URL once and exit immediately on failure (use for fixed remote IPs). |
| `PROVIDER` | `"vllm"` | Provider identifier. |
| `API_KEY` | `""` (set your LiteLLM/vLLM key) | Bearer key for the server; shared by LLM, embedder and cross-encoder calls. |
| `REQUEST_TIMEOUT` | `600.0` | Seconds per request (per-model `"VLLM"` slot may override). |
| `BATCH_SIZE` | not set (`64`) | Optional. Texts per embedding or reranking request. |
| `MODEL_LICENSES_NOTE` | `"Model licenses depend on the served checkpoint."` | Informational note shown with provider license. |

Set `_ACTIVE_ENDPOINT = "vllm"` to switch to vLLM and make sure the selected models (`"VLLM": {"MODEL": ...}` of the active LLM, embedder and cross-encoder entries) are available on that endpoint.

If you want to run models locally behind a [LiteLLM](https://github.com/BerriAI/litellm) proxy (which exposes an OpenAI-compatible endpoint on port 4000), see [HarinezumIgel/harinezumigel-llm-stack](https://github.com/HarinezumIgel/harinezumigel-llm-stack) — a unified LiteLLM + vLLM launcher for managing LLM deployments in Docker with configuration-driven orchestration.

> **Important:** RAG-LCC does **not** download Ollama LLM models. You must install Ollama and pull models yourself, eg. `ollama pull mistral:7b`.

### 🌐 OpenWebUI Provider Metadata (`_MODELS["openwebui"]["_OPENWEBUI"]`)

Records the OpenWebUI provider details (license, BASE_URL). Used by `RAGChatService`. Fixed service entry without selector.

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `BASE_URL` | `"http://<openwebui host>:8080"` | URL where OpenWebUI is running. Used by Informer to verify OpenWebUI is reachable at RAGChatService startup. Must be accessible from RAGChatService (use `host.docker.internal` or `172.17.0.1` when RAGChatService runs in Docker and OpenWebUI is on the host). `Setup.py` requires a non-empty value. |

#### 📡 `ragchatservice` — RAGChatService HTTP Listener Configuration

Records the RAGChatService listener configuration (host, port, API key). Fixed service entry without selector.

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `HOST` | `"127.0.0.1"` | Bind address for the HTTP listener. Loopback still accepts requests from reachable local clients/relays. `0.0.0.0` binds all interfaces; standard Docker publishing needs a non-loopback container bind, but VS Code forwarding can reach loopback. `Setup.py` requires a non-empty value. |
| `PORT` | `11435` | Port for the HTTP listener. |
| `BASE_URL` | `"http://localhost:11435"` | Full service URL (derived from HOST and PORT). |
| `API_KEY` | `""` | Bearer token for authenticating incoming requests from OpenWebUI. Must match the API key configured in OpenWebUI. |

> **Note:** RAGChatService configuration is centralized in `Config_Models.py` under the `ragchatservice` section. Both HOST and PORT are configurable during `Setup.py` to accommodate different deployment scenarios and port conflicts. See [Config_RAGChatService.py — HTTP Service Configuration](#-4-config_ragchatservicepy--http-service-configuration) for additional service settings.
>
> **Inbound SSL/TLS:** RAGChatService uses a plain-HTTP Uvicorn listener; there
> are no built-in `ssl_certfile` or `ssl_keyfile` settings. For HTTPS exposure,
> terminate TLS in Caddy, nginx, Traefik, or another trusted reverse proxy, then
> route `/v1/` and `/marked/` to the private HTTP listener. The proxy certificate
> must cover the public hostname, and `_SERVE_DOCS.public_base_url` should use
> that public `https://` origin. See [SSL/TLS for remote RAGChatService access](INSTALL.md#ssltls-for-remote-ragchatservice-access).
>
> **URL configuration:** These settings are independent:
>
> - **RAGChatService → OpenWebUI connectivity:** `_MODELS.openwebui._OPENWEBUI.BASE_URL` (Informer checks if OpenWebUI is reachable)
> - **OpenWebUI → RAGChatService connectivity:** `_MODELS.ragchatservice._RAGCHATSERVICE.HOST` and `_MODELS.ragchatservice._RAGCHATSERVICE.PORT` (where RAGChatService binds its listener)
> - **Browser → `/marked` endpoint:** Browsers fetch from RAGChatService's `/marked` endpoint using the same host:port as the RAGChatService API
>
> **Docker port-forwarding note:** If you change the listener port from `11435`, update `.devcontainer/devcontainer.json` (`forwardPorts` and related port attributes), recreate/rebuild and reopen the container, then rerun `Setup.py`.

## 🌐 3b. Config_WebSearch.py — Web Search Configuration

This file contains all web-search-specific settings shared across RAGChat and RAGChatService. After editing it, update `_CRITICAL_CONFIG_HASHES["Config_WebSearch"]` in `Config_Global.py`.

### 🔑 Web-Search Switch Reference

| Switch | Where | Effect |
| --- | --- | --- |
| `WEB_SEARCH_MODE` (environment variable) | `Config_Internet_Env.py` | **MASTER SWITCH.** Overrides all other web-search settings. Values: `"0"` — web search disabled; `"1"` — internet search enabled. |
| `_OPENWEB_UI_WEBSEARCH` | `Config_WebSearch.py` | Default web-search state for new OpenWebUI sessions. Has **no effect** when `WEB_SEARCH_MODE` is not `"1"`. |
| `web_search` (session) | per-request | Caller opt-in. Ignored when `WEB_SEARCH_MODE` is `"0"`. |
| `web_fetch_k` (session/request) | per-request | Override web results fetched for the current session/request. Must be an integer `>= 1`. |

### 📊 Web Search Backend Configuration (`_WEB_SEARCH`)

Controls the optional internet retrieval leg added to the RRF pipeline at query time when `WEB_SEARCH_MODE = "1"`.

| Key | Default | Purpose |
| --- | --- | --- |
| `backend` | `"duckduckgo"` | Web search backend. The `ddgs` client may automatically use multiple search engines. Only `"duckduckgo"` is implemented; `"brave"`, `"tavily"`, and `"bing"` raise `NotImplementedError`. Results without valid absolute HTTP(S) URLs are skipped with a warning. |
| `api_key` | `""` | Reserved for future brave/tavily/bing backends. Leave empty for duckduckgo. |
| `max_results` | `10` | Maximum web results fetched per query when `web_fetch_k` is not set. |
| `max_query_length` | `500` | Queries longer than this are truncated before sending. |
| `block_on_injection` | `True` | Block queries that match prompt-injection / attack patterns. |
| `default_web_weight` | `0.5` | Default RRF weight for web results relative to local retrievers (Vector/BM25/Graph = 1.0). `0.5` means every local result naturally outranks any web result; raise to `1.0+` for equal or higher web influence. Overridable per-session with `web_weight=<value>`. |
| `bm25_pre_filter` | `0.10` | Minimum BM25 score (against the query) a web result must reach to survive before entering the rerank pool. `0.0` = disabled (all results pass). Typical useful range: `0.05–0.30`. Only active for `web_search=local_and_web` or `web_only`. |
| `cosine_pre_filter` | `0.30` | Minimum cosine similarity (query embedding vs. snippet embedding) a web result must reach to survive. `0.0` = disabled. Runs after `bm25_pre_filter` when both are set. Typical useful range: `0.20–0.50`. Requires the embedding model to be loaded (always true in RAGChat). |
| `rerank_threshold` | `0.50` | Minimum `sigmoid(raw_rerank_score)` probability for web chunks to survive post-rerank filtering. `0.50` = neutral (sigmoid(0) = 50 % relevance probability) — the `cosine_pre_filter` (`0.30`) is the primary admission gate so this default is intentionally permissive. Lower toward `0.0` to keep weak-scoring web results; raise toward `1.0` for stricter filtering. |

### 🎯 Intent-Filter Extensions (`WEB_SEARCH_INTENT_EXTENSIONS`)

Additive-only extensions to the baseline WebSearchFilter entity catalogue and thresholds.

| Key | Type | Purpose |
| --- | --- | --- |
| `entity_extensions` | `dict[str, list[str]]` | Add entity terms to existing baseline categories (e.g. `"illicit_substances": ["new_scheduled_compound"]`) |
| `entity_categories_extra` | `dict[str, dict]` | Add entirely new entity categories (may NOT shadow baseline category names). Each category has `weight` (int) and `entities` (list[str]). |
| `threshold_overrides` | `dict[str, int]` | May only LOWER (tighten) the baseline refuse/warn thresholds; higher values are silently ignored. |

The shipped configuration contains one demo category, `demo_watchlist` (weight `70`, entity
`zeta-9`). It blocks only that made-up name. Example:

```python
WEB_SEARCH_INTENT_EXTENSIONS = {
    "entity_extensions": {"illicit_substances": ["new_scheduled_compound"]},
    "entity_categories_extra": {"demo_watchlist": {"weight": 70, "entities": ["zeta-9"]}},
    "threshold_overrides": {"refuse": 45, "warn": 20},  # baseline: 60 / 30
}
```

Baseline categories and thresholds: `src/Retrievers/WebSearchFilter.py`. After editing, run
`python src/Scripts/RecalcConfigHashes.py`.

## 💬 3. Config_RAGChat.py — Retrieval and Response

Chat settings are split among `Config_RAGChat.py`, `Config_RAGChat_Strategies.py`,
`Config_RAGChat_Prompts.py`, `Config_RAGChat_Rewrite.py`, and
`Config_RAGChat_Display.py`; the strategy settings below are owned by
`Config_RAGChat_Strategies.py`.

### 🎯 Chunk Selection Strategy

```python
_ACTIVE_CHUNK_SELECT_STRATEGY = "DEFAULT"   # One of: "NARROW", "BALANCED_FILE_CAP", "WIDE", "ULTRA_WIDE", "DEFAULT"
```

Each strategy is a complete parameter set defined in `_STRATEGIES` (see [Strategy Selection Pattern in ARCHITECTURE.md](ARCHITECTURE.md#strategy-selection-pattern)). The key differences:

| Strategy | `final_chunks_to_llm` | `retriever_k` | `threshold` | `max_output_tokens` | `filelim` | Use case |
| --- | --- | --- | --- | --- | --- | --- |
| DEFAULT | 50 | 100 | 0.50 | 14 366 | 15 | General-purpose, score-ranked (default) |
| NARROW | 20 | 80 | 0.60 | 8 192 | 5 | Precise, answer-focused |
| BALANCED_FILE_CAP | 40 | 60 | 0.55 | 14 366 | 10 | Balanced with per-file chunk cap |
| WIDE | 60 | 160 | 0.50 | 14 366 | 20 | Exploratory, high recall |
| ULTRA_WIDE | 1 500 | 3 000 | 0.45 | 14 366 | 0 | Broad diagnostic retrieval; no coverage guarantee |

The CLI warns immediately after a strategy is selected when the estimated retrieved text exceeds the effective
model window after system/output reserves. Calculation uses the **active session**
`final_chunks_to_llm` (`context_chunks`), not the preset value or candidate
`retriever_k` (`fetch_k`). Changing `context_chunks` or `context_size` rechecks it.
This is a word-based estimate using the active chunker's nominal size, not a
tokenizer-based fit check; indexed chunk sizes and prompt overhead can differ.
The warning does not change the selected strategy or chunk count, and recommends
a narrower strategy, fewer chunks, or a larger supported LLM context window.
Absence of a warning does not guarantee that the eventual prompt fits.
A larger `context_size` setting is useful only when the backend actually supports
that window; update the served model configuration and its model caps/metadata
as required. Increasing the RAG-side setting alone cannot extend a vLLM engine's
maximum context length. Splitting adds its own call and a short final task wrapper,
but broad chunk selection is still the main source of final-prompt growth.

> `DEFAULT` uses `ScoreRankedSelector` — chunks are selected strictly by descending reranker score.
> `BALANCED_FILE_CAP` uses `PerFileCapSelector` — caps each source file to at most `filelim` chunks, preventing any single file from dominating the context window.
> `NARROW` uses `SingleDocumentSelector` — a tighter threshold and smaller context window focus retrieval on the single best-matching document.  Graph retrieval is disabled (`graph_weight=0`) because the selector discards all cross-file results anyway.
> See [Retrieval Chunk Selection in ARCHITECTURE.md](ARCHITECTURE.md#-retrieval-chunk-selection) for the full selection algorithm and flow diagram.

| Key | Default | Purpose |
| --- | --- | --- |
| `SINGLE_CHUNK_SCORE_BOOST` | `1.25` | During strict threshold filtering, add `ln(boost)` to the raw reranker logit of a non-web chunk when its file has exactly one candidate in the pool. Values at or below 1 add no boost. The low-score fallback decision uses unboosted local scores. |

Strategy parameters explained:

| Parameter | Purpose |
| --- | --- |
| `final_chunks_to_llm` | Maximum number of chunks passed to the LLM after reranking and threshold filtering. |
| `retriever_k` | Number of candidate chunks each retriever fetches before filtering and reranking. |
| `threshold` | Local `sigmoid(raw_rerank_score)` floor; single-chunk boosts can affect strict filtering. Values are in `[0, 1]`, not calibrated correctness probabilities; `0.50` is sigmoid(0). Normalized `rerank_score` is for intra-query ordering. **Low-score fallback:** when enabled and the best unboosted local raw score mapped through sigmoid is below the local threshold, bypass threshold filtering of the current pool and use retrieval-score ranking before strategy caps. Web scores do not determine the trigger. An orange `Rerank skipped` message is emitted; scoring already happened, and rescue is skipped. |
| `max_output_tokens` | Output token ceiling for this strategy (may be further reduced by the token budget). |
| `temperature` | LLM sampling temperature. Lower = more deterministic. |
| `top_k` | Limit sampling to the top-k most likely next tokens. |
| `top_p` | Nucleus sampling probability threshold. |
| `filelim` | Max chunks per contributing file. `0` = unlimited. Exposed as `per_file_limit` in the API / OpenWebUI Controls. |
| `vector_weight` | RRF weight for the vector (Chroma) retriever. `0` disables vector retrieval entirely. |
| `hyde_weight` | HyDE RRF weight; `0` skips generation and search. Defaults to `1.0` in each strategy. |
| `bm25_weight` | RRF weight for the BM25 retriever. `0` disables BM25 retrieval entirely. |
| `graph_weight` | RRF weight for the entity-graph retriever. `0` disables graph retrieval entirely. NARROW defaults to `0` because `SingleDocumentSelector` discards cross-file graph results anyway. |
| `regex_weight` | RRF weight for the regex verb/noun retriever. `0` disables regex retrieval entirely. |
| ⚠️ `web_weight` | Default RRF weight applied to web search results when this strategy is loaded (e.g. `0.5`). Overridable per-session. Only takes effect when `web_search` is enabled. |
| `use_chat_context` | Include previous conversation turns in the prompt. |
| `turns` | Pruning threshold per chat, file filter and query language. Exceeding this triggers pruning before the next turn is stored. |
| `prune_batch` | Pruning granularity — number of oldest entries joined into one entry per pruning pass. |
| `max_history_turns` | Max recent turns considered for salient referent analysis. `0` = unlimited. |

### 🧭 Orchestration Flows (`Config_Orchestrator.py`)

**Migration:** Remove `force_retrieve_mode` from custom flows and requests;
use the individual retriever switches or `web_search=web_only`. Old flow keys
are rejected, and API requests with the removed parameter return HTTP 400.
Move any custom `_HYDE.weight` value to `hyde_weight` in each strategy.

Flow profiles are loaded from `Config_Orchestrator.py` and selected by session knob `orchestrator_flow`.
The top of `Config_Orchestrator.py` contains a beginner glossary (query versions,
retrieval language, retrievers, *legs*, rerank/fallback/rescue, grounding,
confidence) and each flow has a human-readable baseline explanation. The selected
explanation is displayed at the start of retrieval regardless of debug level;
session overrides and runtime gates may change what
actually runs. For a narrative walkthrough of the same material (with
experiment recipes), see [ORCHESTRATION_FLOWS.md](ORCHESTRATION_FLOWS.md).

#### Optional HyDE retrieval (`Config_HyDE.py`)

HyDE uses `_ACTIVE_LLM_REWRITE_PROMPT` to generate one hypothetical passage
from the resolved main query, embeds it with the active embedder, and searches
the existing Chroma collection. Only corpus results enter fusion, reranking,
and evidence. A zero `hyde_weight` skips HyDE; web-only mode skips local
retrieval entirely. Set the weight per strategy or override it in the session
with `hyde_weight=0.5` or the API field `hyde_weight`. API values are clamped
to `[0, 1]`; negative and non-finite HyDE values are rejected.
Retriever result tables use a colored initial for each source and show a
legend; `-` means absent and `+` indicates another source. Log files retain
the same spaced initials without terminal color codes. Reranking and score
selection show up to 60 characters of each chunk or scored snippet.
HyDE displays the Chroma score table for each successful search leg at debug
level 1000, with its language and leg type identified.
At standard debug level 3000, the pre-fusion V / HyDE analysis reports unique
V-only, H-only and shared chunks and their 1-based positions in each combined
candidate list. These positions are before fusion and may combine language legs.
The summary lists query languages for completed Vector and HyDE searches, even
when a search returns no hits. Vector and primary HyDE languages are detected
and may be `unknown`; translated HyDE legs use their target language. These
are query languages, not a breakdown of the languages of returned documents.
Skipped translations and failed searches are not included; `none` means no
search completed. Vector searches may be unrestricted by document language.
An empty list can also indicate a disabled, skipped or failed retriever.
When HyDE is enabled, the pre-rerank `counts[V/H/B/G/R]` line reports H as
unique HyDE chunks retrieved across its search legs, before fusion and deduplication.
V/B/G/R remain the separate original-query-leg additions; H is not an
original-query-leg count. A zero H count can also mean HyDE was skipped or failed.

| `_HYDE` key | Default | Meaning |
| --- | --- | --- |
| `max_output_tokens` | `128` | Maximum generation output tokens. |
| `max_input_chars` | `12000` | Maximum input-query characters; longer queries are skipped. |
| `max_passage_chars` | `4000` | Maximum generated passage characters; longer outputs are rejected. |
| `timeout_seconds` | `60.0` | Generation request timeout. |
| `temperature` | `0.0` | Generation sampling temperature. |

When indexed shaping and translation are enabled, additional searches use
active, present document-language buckets and installed Argos pairs. The
primary search covers the detected source language; missing pairs and uncertain
or mixed passage language are reported and skipped. The best rank per chunk
across HyDE legs is used so repetition does not inflate its contribution.
Expect additional model latency, tokens and embedding/search calls. HyDE
generation and searches report failures without preventing other retrievers;
invalid settings fail explicitly. Debug level 3000 displays the hypothetical
passage and successful translations, labeled as search aids rather than
evidence. These messages can be written to application logs. The passage is
not cached by the query-translation cache; external model and embedding services
may have their own retention or logging.

Selector slots:

| Slot | Default used in this repository | Purpose |
| --- | --- | --- |
| `_DEFAULT_ORCHESTRATION_FLOW` | `"NATIVE_ALL"` | Default flow profile when session does not request a specific flow. Used by both RAGChat and RAGChatService; `Config_RAGChatService.py` may override it for the service only (commented out by default). |
| `_ALLOWED_ORCHESTRATION_FLOWS` | `[]` (empty) | Optional allow-list; when empty, all keys from `_ORCHESTRATION_FLOWS` are exposed. |
| `_ALLOWED_ORCHESTRATION_QUERY_SOURCES` | `REWRITTEN_QUERY`, `TRANSLATED_QUERY`, `ORIGINAL_QUERY` | Valid values for `main_retrieval_query_source` / `secondary_guardrail_query_source` / `reranking_query_source`. |
| `_ORCHESTRATION_FLOW_ALIASES` | `BGE_ENC_XENC`→`NATIVE_ALL`, `THOROUGH_QUERY_REWRITE`→`ENGLISH_ALL_MULTILEG`, `ORIGINAL_LANGUAGE_VECTOR_ONLY`→`ORIGINAL_VECTOR` | Legacy flow names accepted everywhere (CLI, API, default/allow-list slots) and mapped to the current name. |
| `_ORCHESTRATION_FLOWS` | 9 profiles | Profile dictionary that controls stage gates and query-source selection. |

Flow catalog (profiles can change several related controls):

| Flow | Retrieval language | Retrievers | Differs from `ENGLISH_ALL` by |
| --- | --- | --- | --- |
| `NATIVE_ALL` (default) | native | all four | native query normalization; indexed queries can still be translated per document language |
| `ENGLISH_ALL` (baseline) | english | all four | — |
| `ENGLISH_ALL_MULTILEG` | english | all four | adds secondary and original-language legs for enabled retrievers |
| `ENGLISH_ALL_WORDNET` | english | all four | WordNet synonym expansion of indexed queries |
| `ENGLISH_ALL_NO_REWRITE` | english | all four | no LLM query rewrite / pronoun substitution |
| `ENGLISH_ALL_NO_RERANK` | english | all four | no cross-encoder, language-scoped candidate fusion, best-language selection or fallback/rescue |
| `ENGLISH_VECTOR` | english | vector only | BM25/Graph/Regex off |
| `ENGLISH_BM25` | english | BM25 only | Vector/Graph/Regex off |
| `ORIGINAL_VECTOR` | english | vector only | selects `ORIGINAL_QUERY`; split local retrieval uses normalized information questions instead |

Running the English experiments multilingually: keep the flow and set
`retrieval_language=native` (CLI: after selecting the flow, because selecting a
flow resets it; API: request field `retrieval_language`), or copy the flow
under a new name with `"retrieval_language": "native"`. This requires a
multilingual embedder and reranker (`_ACTIVE_EMBED` = `bge_m3` / `snowflake`,
`_ACTIVE_CROSS` = `bge_reranker` / `mmarco`). `ENGLISH_ALL` in native mode is
`NATIVE_ALL`; the per-flow effects are listed in the
"MAKING A FLOW MULTILINGUAL" section of `Config_Orchestrator.py`.

Validation: flow configuration is checked at startup. Unknown or misspelled
keys, invalid explanations, non-boolean on/off switches, query
sources, `retrieval_language`, `confidence_evaluation`, alias targets and an
unknown default flow raise `ConfigurationError`. A *missing* on/off key is
treated as enabled (`True`), except `run_hyde`, which defaults to `False`.

Side-by-side flow slot check (configuration slot vs runtime field):

| Flow profile slot (`_ORCHESTRATION_FLOWS.<flow>.<slot>`) | Runtime field (`_OrchestrationFlowProfile`) | Effect |
| --- | --- | --- |
| `explanation` | `explanation` | Optional nonempty baseline description shown when retrieval starts regardless of debug level; it does not control execution. |
| `main_retrieval_query_source` | `main_retrieval_query_source` | Selects primary query leg (`REWRITTEN_QUERY` / `TRANSLATED_QUERY` / `ORIGINAL_QUERY`). |
| `secondary_guardrail_query_source` | `secondary_guardrail_query_source` | Selects secondary query leg when enabled. |
| `reranking_query_source` | `reranking_query_source` | Web/unmatched-local scoring query; prepared language queries or split needs take precedence for matching local chunks. Session/CLI/API override: `reranking_query_source`. |
| `retrieval_language` | `retrieval_language_mode` | `english` (translate to English) or `native` (stay in the user's language). Session/CLI/API override: `retrieval_language`. |
| `confidence_evaluation` | `confidence_evaluation` | `off` / `heuristic` / `llm` / `both`. Session/CLI/API override: `confidence_evaluation`. |
| `use_secondary_query` | `enable_guardrail_leg` | Enables dual-query guardrail retrieval leg. |
| `use_original_language_vector` | `enable_original_language_vector_leg` | Enables the original-language leg for active vector and indexed retrievers. |
| `shape_indexed_queries` | `enable_indexed_query_shaping` | Enables language-aware indexed query shaping for BM25/Graph/Regex. |
| `translate_indexed_queries` | `enable_indexed_query_translation` | Enables indexed-stage query translation (for example EN→DE) during shaping. |
| `expand_indexed_queries_with_synonyms` | `enable_indexed_query_wordnet_expansion` | Appends English WordNet synonyms to indexed-stage queries before optional translation. |
| `use_vector_alternates` | `enable_vector_alternate_queries` | Enables MultiQuery alternate vector fan-out usage. |
| `use_query_rewrite` | `enable_query_rewrite` | Enables query rewrite stage for the turn. |
| `use_keyword_action_splitter` | `enable_keyword_action_splitter` | Decomposition before retrieval gates; session `keyword_action_splitter` / API `enable_keyword_action_splitter` overrides it. Successful splitting uses the resolved subject for local retrieval and suppresses MultiQuery. |
| `use_pronoun_substitution` | `enable_pronoun_substitution` | Enables pronoun/coreference substitution in rewrite stage. |
| `run_vector` | `enable_vector_retriever` | Gates vector retriever stage. |
| `run_hyde` | `enable_hyde_retriever` | Optional hypothetical-document vector search; enabled in `MONSTER`, `False` in other shipped flows and when omitted. Session: `hyde=true` or `hyde=false`. |
| `run_bm25` | `enable_bm25_retriever` | Gates BM25 retriever stage. |
| `run_graph` | `enable_graph_retriever` | Gates graph retriever stage. |
| `run_regex` | `enable_regex_retriever` | Gates regex retriever stage. |
| `run_rerank` | `enable_rerank` | Flow default resolved with the single session/API override `rerank`; the resolved value governs execution. |
| `run_low_score_fallback` | `enable_low_score_fallback` | If the best local raw rerank score mapped through sigmoid is below the local threshold, skip pool thresholding and rank by retrieval score. |
| `run_low_recall_rescue` | `enable_low_recall_rescue` | Bounded rescue of already-retrieved local misses for sparse surviving hits; ordinary candidates need query overlap, with a reserved-table exception. |
| `run_grounding` | `enable_grounding` | Gates grounding/marking stage. |

Side-by-side contradiction checks (flow intent vs CLI/session knobs):

| Flow-controlled stage | Session/CLI knob that can override effective behavior | Runtime contradiction attribution |
| --- | --- | --- |
| `run_rerank` | `rerank=0` disables; `rerank=1` enables, overriding the flow default | `cli_knob=rerank=0` or `cli_knob=rerank=1` |
| `run_low_score_fallback`, `run_low_recall_rescue` | dependent on the resolved `rerank` state and their own switches | `cli_knob=rerank=0` when rerank is disabled in session CLI |
| `run_grounding` | `mark_text=false` | `cli_knob=mark_text=false` |

`web_search` (`local_only` / `local_and_web` / `web_only`), not the flow, decides whether
local and web stages run.

`rerank` is the only session/API rerank control (`true`/`false` or `1`/`0`).
Unset inherits `run_rerank`; a supplied override replaces the flow default,
including enabling a flow whose default is off. Restoring the default of `rerank` inherits the flow again.
The former `rerank_stage` / `enable_rerank` names are no longer supported;
API requests containing either name return HTTP 400. Flow selection resets
the rerank control to that flow's default.

`run_low_score_fallback` and `run_low_recall_rescue` are evaluated only when rerank is effective for the turn. Inside chunk selection, low-score fallback runs first; if it fires, low-recall rescue is not executed for that turn.
Disabling rerank suppresses both actions without erasing their independent
preferences; enabling it again restores eligibility only where their own
switches allow it.
Web scores do not determine the fallback trigger. Rescue is scoped to files
represented by surviving local hits when paths exist, performs no new search,
and still passes through normal strategy ranking and caps.

Flow selection reapplies defaults but preserves an explicit `query_rewrite`
mode (`salient`, `salient_fallback`, `last_answer`, `off`), including its rewrite
enable/disable state. Restore its default before selecting the flow
to restore the flow's rewrite baseline.

> See [Chat Context](ARCHITECTURE.md#-chat-context) in the architecture guide
> for details on how multi-turn memory, retrieval, and incremental pruning work.

#### Multilingual indexed queries

`_INDEXED_QUERY` in `src/Configuration/Config_Orchestrator.py` controls the shared
BM25/Graph/Regex query plan:

| Key | Default | Behavior |
| --- | --- | --- |
| `language_detection_limit` | `0` | Read metadata for the whole scoped collection. A positive integer caps the read and may miss languages beyond that sample. Other file/metadata filters remain in effect. |
| `translation_failure_policy` | `"skip_language"` | Skip an affected language's indexed searches and warn about incomplete coverage. `"stop"` aborts before local retrieval if the primary query cannot be translated. |
| `use_alternates` | `True` | Run generated alternatives separately through all enabled indexed retrievers when indexed query shaping is enabled and the primary source is `REWRITTEN_QUERY`. Independent of `use_vector_alternates`; overridable with the session command `indexed_queries_alternatives`. |

Order: salient modes resolve references before splitting; each split need is
then normalized and checked by retrieval gates before searching. Invalid
decomposition requests clarification, except for the splitter's guarded,
validated original-question fallback; it does not fall through to MultiQuery.
With splitting disabled, ordinary MultiQuery expansion remains subject to its
rewrite/reference gates. Discover scoped document languages and prepare query
forms before local searches. Split retrieval reuses this planning per need,
plus one combined-keyword BM25 leg when keywords exist and BM25 is enabled with
nonzero weight; there is no additional MultiQuery fan-out. For ordinary queries,
prepare one shared query matrix before local searches. Native retrieval flows (for example `NATIVE_ALL`)
keep rewriting and alternatives in the user's language. Existing English-mode
flows retain their English normalization behavior. Same-language forms are reused
without translation. Indexed translation uses the configured local Argos backend;
missing packages, disabled backends, empty translations, and runtime failures do
not fall back to wrong-language text when translation is requested.

A failed alternative or guardrail translation only removes that optional query
for that language, under either policy. Successful unchanged translations are
accepted (names and identifiers may legitimately stay unchanged). With
`skip_language`, multilingual vector and web paths remain independent. If no
indexed language queries or other retrieval paths remain, retrieval reports an
explicit error.

Each variant is searched separately, with the document-language filter and
language-specific NLP. Within each indexed retriever, variants are deduplicated
by chunk identity and ordered by their best weighted reciprocal rank (original
weight `1.0`, alternative weight `0.9`); repeated paraphrase hits do not accumulate
extra votes. Existing cross-retriever fusion and reranking follow.

Debug level **3000** prints `QueryPlan` steps for language detection, rewrite,
alternative generation, document-language discovery (including the configured
limit), prepared query forms, per-retriever results, and variant merging.
Translation failures remain visible even without debug output.
Warnings are deduplicated per turn, document language, and query category
(primary, guardrail, alternative). Debug level 3000 retains each failed query's
details; a later turn reports failures again. Retrieval uses the separate
`SharedHelpers.translate_query_text` API and cache. Compliance wordlists retain
the existing `translate_text` fallback and warning semantics.
Incomplete-coverage notices are also included in CLI/API answer notices.
Strict-policy failures return a retrieval-error message, not a no-results or
content-compliance refusal.

### Deterministic referent resolution (`_REFERENT_RESOLUTION`)

Configure the feature in `Config_RAGChat_Rewrite.py`, for example:

```python
_REFERENT_RESOLUTION = {
    "confidence_threshold": 0.75,
    "ambiguity_margin": 0.05,
    "weights": {
        "topic_continuity": 0.30,
        "recency": 0.25,
        "grammar": 0.15,
        "semantic_compatibility": 0.20,
        "frequency": 0.10,
    },
}
```

Choose `_QUERY_REWRITE["mode"]` as `salient`, `salient_fallback` (default),
`last_answer`, or `off`. The weighted score must **exceed** the
threshold, and its lead over the next compatible candidate must be at least
the ambiguity margin. All numeric values must be finite and in `[0, 1]`; the
five weights must sum to 1. Scores are heuristic, not probabilities.
English definite noun phrases headed by proper names are treated as named
subjects, not references requiring an earlier turn. A phrase beginning with
`the` is also treated as a standalone topic when no compatible earlier
description preserves its content-word and numeric modifiers. Demonstratives and
pronouns still require an antecedent.
The former `_QUERY_REWRITE.enabled` and `_REFERENT_RESOLUTION.enabled` flags
are no longer read; migrate their settings to `mode`.
In `salient_fallback`, unresolved references may be rewritten using only the
newest compatible answer; failed, ungrounded, incomplete, or unverifiable
rewrites lead to clarification. Multiple unresolved references fail closed.
History and pronoun controls
still apply. For scoring details, trace output, privacy considerations and
language limitations, see [Optional deterministic referent resolution](ARCHITECTURE.md#optional-deterministic-referent-resolution).

Completed chat turns now store per-turn conversation annotations without a
separate switch. The former `_QUERY_REWRITE["conversation_metadata"]` setting
is no longer read; annotations and guarded clarification are active by default.
In salient modes the resolver reuses validated subject and source mentions;
the fallback additionally receives a compact record of the latest compatible
question, entities, references, recognized ellipses, prior resolutions and
action, plus bounded resolver candidates. The fallback rejects an earlier
action's verbs if the current request did not ask for them; this heuristic
does not guarantee intent preservation. Close competing candidates still require clarification even if
the LLM proposes a rewrite. A choice consisting of one listed candidate can
resume the pending question on the next turn. Pending choices are scoped to
the conversation, chat, file, language and web/page-fetch settings.
Legacy turns without compatible source flags and aggregated turns are skipped.
Version-1 and version-2 annotations remain readable; turns without annotations
are re-parsed. Invalid or stale annotations are reported and the
original eligible turn is re-parsed. Metadata and debug traces can contain
conversation content; protect them like chat history.

`preferred_response_language=german` sets the answer language for the session;
its default follows the language of the question. The
choices come from the active languages.

Enter `query_rewrite` (flow steps F03, F06 and F07) to choose `salient`,
`salient_fallback`, `last_answer` or `off`. Direct values are
`query_rewrite=salient`, `salient_fallback`, `off`, or `last_answer`.
`query_rewrite=true` enables the configured mode (or `salient_fallback` when
the configured mode is `off`);
`query_rewrite=false` disables both paths. The flow's rewrite switch applies
unless overridden for the session.

At flow step F03, set `referent_confidence_threshold=0.75` and
`referent_ambiguity_margin=0.05`.
Each also supports `!` to edit, `?` to show the effective value, and `-` to
clear the override and inherit configuration again. Overrides persist between
turns, do not change global configuration, and accept finite numbers from 0 to 1.
History, query rewrite, and pronoun-substitution controls still govern whether
history is available to the resolver.

### 🔀 Multi-Query Expansion (`_MULTI_QUERY` in `Config_RAGChat_Rewrite.py`)

Controls the optional alternate-query recall-broadening pass that runs during retrieval.
It is the legacy path when keyword/action splitting is disabled;
successful splitting does not also generate paraphrases.

```python
_MULTI_QUERY: dict[str, Any] = {
    "enabled": True,
    "num_variants": 3,
    "LLM_PARAM": {
        "temperature": 0.5,
        "top_k": 40,
        "top_p": 0.95,
        "num_predict": 256,
        "streaming": False,
    },
}
```

| Key | Default | Purpose |
| --- | --- | --- |
| `enabled` | `True` | Enable legacy multi-query expansion. When `False` and no successful split is active, no paraphrase fan-out runs; existing main/guardrail/original-language paths remain. |
| `num_variants` | `3` | Number of alternate phrasings to generate after rewriting. Vector fan-out is flow-controlled; BM25/Graph/Regex fan-out is controlled by `_INDEXED_QUERY.use_alternates` and indexed shaping. |
| `LLM_PARAM.temperature` | `0.5` | Sampling temperature for the expansion LLM call. Higher values produce more varied phrasings. |
| `LLM_PARAM.top_k` | `40` | Top-k sampling limit for the expansion call. |
| `LLM_PARAM.top_p` | `0.95` | Nucleus sampling threshold for the expansion call. |
| `LLM_PARAM.num_predict` | `256` | Max output tokens for the expansion call (the response is a compact JSON array). |
| `LLM_PARAM.streaming` | `False` | Must be `False` — the JSON response must be parsed in full. |

The prompt template for the expansion call is `PROMPT_QUERY_EXPAND`, configured in every `_LLM_REWRITE_PROMPT` entry of `Config_Models.py`:

```python
"PROMPT_QUERY_EXPAND": "_PROMPT_QUERY_EXPAND",
```

The actual template string is `_PROMPT_QUERY_EXPAND` in `Config_RAGChat_Rewrite.py`.
It instructs the LLM to return a JSON array of `num_variants` strings. Empty,
invalid, or failed responses emit a warning and retain the original query;
partial valid results retain the available distinct alternatives.

Alternate-query hits are folded into the main RRF candidate pool before the merge step.  Duplicate chunks (same `doc_id`) are discarded; only the first occurrence (highest-ranked from any query variant) is kept.  The generated variants are logged at debug level 2900.

See [Multi-query expansion in ARCHITECTURE.md](ARCHITECTURE.md#selection-flow-all-strategies) for the full pipeline description.

### 🧹 Chunk Near-Duplicate Removal (`_CHUNK_DEDUP` in `Config_RAGChat_Rewrite.py`)

Controls the optional post-RRF deduplication pass that collapses near-identical chunks before cross-encoder reranking.

```python
_CHUNK_DEDUP: dict[str, Any] = {
    "enabled": True,
    "threshold": 0.85,
    "include_web_chunks": True,
}
```

| Key | Default | Purpose |
| --- | --- | --- |
| `enabled` | `True` | Enable chunk deduplication. When `False`, the full candidate pool is passed to the cross-encoder unchanged. |
| `threshold` | `0.85` | Jaccard similarity threshold (token-level, on lowercased word tokens). Chunks with similarity ≥ `threshold` to an already-kept chunk are discarded. `1.0` removes only exact duplicates; `0.7` removes near-paraphrases. |
| `include_web_chunks` | `True` | Also remove near-duplicate web chunks. |

Deduplication runs **after** RRF fusion and **before** cross-encoder reranking.  The highest-ranked chunk (lowest RRF rank, i.e. best retrieval position) is always retained; later candidates that are near-duplicates of it are dropped.  This reduces the number of chunks the cross-encoder must score and prevents the LLM from receiving the same passage multiple times.

When at least one chunk is removed, a log entry is written at level `"I"` with the `ChunkDedup` label showing the count removed, the threshold, and the number of chunks kept.

See [Near-duplicate chunk removal in ARCHITECTURE.md](ARCHITECTURE.md#selection-flow-all-strategies) for the full pipeline description.

### 🚨 Web Search — Admin Knobs

| Key | Location | Default | Purpose |
| --- | --- | --- | --- |
| `WEB_SEARCH_MODE` (environment variable) | `Config_Internet_Env.py` | `"1"`; `"0"` in deployment | **Master switch.** Controls whether web search is permitted. Overrides all other web-search settings, including `_OPENWEB_UI_WEBSEARCH`. Values: `"0"` — web search disabled; `"1"` — internet search enabled (user queries may be sent to DuckDuckGo). Review `LEGAL.md § Web Search` and `SECURITY.md`. |
| `_QUERY_LOG` | `Config_RAGChat.py` / `Config_RAGChatService.py` | `logs/RAGChat/queries.log` | Append-only audit log written for every web search attempt, including blocked ones. Each app writes to its own log subdirectory. Set to `""` to disable logging. |
| `_INTENT_FILTER_LOG` | `Config_RAGChat.py` / `Config_RAGChatService.py` | `logs/RAGChat/intent_filter.log` | Append-only log for `WebSearchFilter` intent-classifier decisions (ALLOW, BLOCK, ESCALATE). Written for both web and local queries. Each app writes to its own log subdirectory. Set to `""` to disable. |

These settings control web retrieval for the active session:

| Switch | Values | Effect |
| --- | --- | --- |
| `web_search` | `'local_only'` / `'local_and_web'` / `'web_only'` | `local_only` — local indexes only (default). `local_and_web` — DuckDuckGo + local retrieval. `web_only` — skip local indexes entirely. Requires `WEB_SEARCH_MODE = "1"`. Session-persistent. |
| `web_weight` | `None` (config default) / float | RRF weight for web results relative to local retrievers (Vector/BM25/Graph = 1.0). Default `0.5` — every local result naturally outranks any web result. Set to `1.0` for equal influence. Pre-set per strategy via `web_weight` in `_STRATEGIES`. |
| `web_fetch_k` | `None` (use `_WEB_SEARCH.max_results`) / integer `>= 1` | Override web documents fetched for this session/request. When unset, runtime uses `_WEB_SEARCH.max_results` (default `10`). |
| `web_rerank_threshold` | `None` (use `_WEB_SEARCH.rerank_threshold`) / float | Minimum reranker score for web chunks. |
| `fetch_page_content` | `'snippets only'` / `'fetch pages'` | `'snippets only'` uses only the DuckDuckGo snippet. `'fetch pages'` fetches the full page body via `httpx` — richer context at higher latency. In both modes the original snippet is kept in `metadata["snippet"]` for cross-encoder scoring; the full page (when fetched) goes only to the LLM prompt. Session-persistent. |

RAGChat and RAGChatService show a local-only notice in answers when web search
is off. If the administrator's master switch disables web search, the
administrator-disabled notice is shown instead. Web-enabled answers retain the
service's internet-access warning.

`chat` shows `web_search`; `flow` shows all of these at F34 (`web_search`, `web_fetch_k`, `fetch_page_content`), F42
(`web_weight`) and F45 (`web_rerank_threshold`).

#### Topic (context) switch

To start a new topic and clear the conversation history without disabling `use_chat_context`, prefix your query with **`new:`** (or `new topic:`):

```text
new: tell me about fish
new topic: what is photosynthesis?
```

The prefix is stripped before translation and retrieval — the rewriter LLM is skipped for that turn only, so the next turn resumes normal coreference resolution.

See [ARCHITECTURE.md § Query Rewrite](ARCHITECTURE.md#query-rewrite-coreference-resolution) for the full rewrite-flow diagram.

### ⚠️ OpenWebUI Service Knob (`Config_WebSearch.py`)

| Key | Default | Purpose |
| --- | --- | --- |
| `_OPENWEB_UI_WEBSEARCH` | `True`; `False` in deployment | Default web-search state for new OpenWebUI sessions. `WEB_SEARCH_MODE` is the **master switch** and overrides this knob: when `WEB_SEARCH_MODE = "0"`, web queries are blocked regardless of this value; when `WEB_SEARCH_MODE = "1"`, `True` auto-enables web search for requests that do not pass an explicit `web_search` parameter. A startup warning is printed at **RAGChatService** startup when this is `True` but the master switch is not `"1"`. |

### 🎯 Visual Markers (`mark_text`)

When `mark_text` is enabled, RAG-LCC can prepare highlighted copies of local
source documents in memory. When available, grounded links appear before the
original source in the **Grounded docs, sources and metadata** table; web
results appear in the same table, with a compact host label linking to the full
URL. Original source links do not indicate verified
answer support. CLI delivery of non-HTML marked documents may use temporary
files; see [Visual Markers](ARCHITECTURE.md#-visual-markers).

#### Per-session toggle

```text
🛠️  Settings> mark_text=true     # enable for this session
🛠️  Settings> mark_text=false    # disable
```

#### Highlight colours

Colours are configured in one grouped slot in `Config_RAGChat_Display.py`:

| Key | Default | Purpose |
| --- | --- | --- |
| `_MARKED_DOCS_COLORS.highlight` | `"yellow"` | Highlight inside source PDF / DOCX / PPTX (relevant source chunks). CSS-style colour name or hex string. |
| `_MARKED_DOCS_COLORS.answer_mark` | `""` | Grounded/effective snippet color for marked-source HTML/MD output. Empty value uses runtime fallback color selection. |
| `_MARKED_DOCS_COLORS.answer_ansi` | `"48;5;214"` | Grounded/effective answer sentences in CLI terminal (ANSI SGR parameter string without `\033[` and `m`). Pass `""` to disable CLI answer grounding. |

```python
_MARKED_DOCS_COLORS = {
    "highlight": "yellow",      # source-chunk highlight in marked docs
    "answer_mark": "",          # grounded/effective snippets (HTML/MD), empty = fallback color
    "answer_ansi": "48;5;214",  # grounded sentences (CLI terminal)
}
```

#### Answer grounding sensitivity

Grounding behaviour is configured in [Config_Grounder.py](src/Configuration/Config_Grounder.py)
and read through the merged `Config` lookups:

| Key | Default | Purpose |
| --- | --- | --- |
| `_GROUNDING.min_sentence_tokens` | `5` | Minimum token count for sentence highlighting. Shorter prose and list claims are still validated using their full token sequence. |
| `_GROUNDING.min_fragment_len` | `12` | Minimum fragment length extracted from chunks for overlap matching. Lower values increase matches. |
| `_GROUNDING.min_overlap_window` | `5` | Contiguous token window size for lexical grounding. |
| `_GROUNDING.relaxed_min_sentence_tokens` | `4` | Second pass (paraphrased/translated answers): minimum unique tokens a sentence needs. |
| `_GROUNDING.relaxed_min_shared_tokens` | `3` | Second pass: minimum tokens shared with one evidence text. |
| `_GROUNDING.relaxed_min_token_len` | `3` | Second pass: only tokens with at least this many characters count. |
| `_GROUNDING.relaxed_substantive_token_len` | `5` | Second pass: at least one shared token must be this long. |
| `_GROUNDING.relaxed_min_containment` | `0.60` | Second pass: shared tokens must cover this share of the smaller token set. |
| `_GROUNDING.index_cache_max_tokens` | `500_000` | Upper bound of the per-chunk token/n-gram index cache reused by validation, CLI marks and source marks within one turn. |

Grounding is active whenever `mark_text` is enabled for a session. There is no separate `enabled` switch — set `answer_ansi: ""` to disable CLI terminal highlights, and `mark_text=false` to disable document marking entirely.

```python
_GROUNDING = {
    "min_sentence_tokens": 5,
    "min_fragment_len": 12,
    "min_overlap_window": 5,
    "relaxed_min_sentence_tokens": 4,
    "relaxed_min_shared_tokens": 3,
    "relaxed_min_token_len": 3,
    "relaxed_substantive_token_len": 5,
    "relaxed_min_containment": 0.60,
    "index_cache_max_tokens": 500_000,
}
```

#### Parallel PDF marking

PDF marking (pdfplumber/pypdf) is CPU-bound, so several PDFs can be marked in
parallel in separate lightweight worker processes
([MarkWorker.py](src/VisualMarkers/MarkWorker.py), run as
`python -m VisualMarkers.MarkWorker`; it imports only `VisualMarkers`). Each
worker costs roughly a second to start, so workers are used only when at least
two PDFs are marked and the estimated number of pages to scan reaches
`min_scan_pages` (a snippet without a page number counts as a full-document
scan). A failed or timed-out worker falls back to in-process marking for that file.

| Key | Default | Purpose |
| --- | --- | --- |
| `_GROUNDING_MARKING.max_workers` | `4` | Maximum parallel marking workers; `<= 1` disables parallel marking. |
| `_GROUNDING_MARKING.min_scan_pages` | `12` | Minimum estimated pages to scan before workers are started. |
| `_GROUNDING_MARKING.worker_timeout_s` | `300` | Per-worker timeout in seconds before falling back to in-process marking. |

#### Summary context chunk IDs and passage marking

Summary creation displays counters for chunk and batch preparation, batch
summaries, reduction passes and the final merge, rather than graphical progress
bars. The summary batch counter starts at zero before the first model call.
Batch preparation counts input parts, including split chunks, only once.

Summary inputs and model outputs share a structured JSON format:

```json
{"statements": [{"text": "The stack stores local variables.", "context_chunk_ids": [12, 13]}]}
```

In the first pass, each input statement contains indexed chunk text and its
turn-local, 1-based position in the selected document list (`SummaryChunkId`
metadata). Intermediate and final statements carry the same integer IDs
separately from their text. These identify grounding context, not document
provenance citations. The displayed summary contains only plain text; the
grounder receives structured statements via `session.summary_statements`.
There is no regex extraction of inline chunk labels.

The summarizer requests schema-constrained JSON (`format: <schema>` for Ollama,
`response_format: {"type": "json_schema", "json_schema": ...}` for
vLLM/OpenAI-compatible endpoints). The endpoint must support structured outputs;
unsupported formats fail explicitly rather than falling back to plain text.
Malformed JSON, empty statements, missing fields, and non-positive or non-integer
IDs fail explicitly. IDs absent from that call's input are removed with a warning;
statement text remains subject to independent grounding. Empty ID lists are
allowed; a final summary with no IDs warns and searches all context chunks.
Split chunks and reduction statements retain their IDs. All serialized JSON,
including escaped text and repeated ID lists, counts against the context budget.

Chunk IDs are hints, not proof: referenced chunks must independently match a bounded
source passage. Incorrect hints fall back to searching other chunks. Summary
marking accepts either a contiguous overlap with at least two substantive words,
or a conservative token-overlap paraphrase. Numbers and explicit negation must
agree. This is lexical support, not semantic entailment or factual verification.
CLI and PDF summary marks use the same passage matcher, including translated
proxies. If no supporting passage is found, the masked summary is still shown
with an unverified warning and zero grounding confidence, without source
highlights. Normal question-answer marking keeps its existing matching policy.

| Key | Default | Purpose |
| --- | --- | --- |
| `_GROUNDING_MARKING.summary_support_only` | `True` | Mark verified support passages and related PDF images whose OCR shares coordinated terms with nearby summary text, including simple plurals and reordered terms. Related image outlines use the retrieval color and do not verify the claim. Negation and conjunction terms are translated with Argos and cached by language; unknown or inactive languages, unconfigured or unavailable language pairs, and failed translations are skipped with a warning. `False` also marks input chunks in the retrieval color. |
| `_GROUNDING_MARKING.passage_tokens` | `48` | Maximum whitespace-separated words per summary support passage; long sentences use half-overlapping windows. |
| `_GROUNDING_MARKING.relaxed_min_shared_tokens` | `4` | Minimum distinct shared tokens of at least three characters for paraphrase marking. |
| `_GROUNDING_MARKING.relaxed_min_answer_coverage` | `0.60` | Minimum share of answer tokens covered by one source passage. |

PDF highlights use separate rectangles for each text line and separated columns.
Marking reports the **new** highlight count and physical, 1-based page numbers,
not printed page labels. Zero matches produce an explicit warning. PDF metadata
`RAGHighlightCount` and `RAGHighlightPages` carry these diagnostics back from
parallel workers; existing PDF annotations are not included in the new count.

#### Streaming downgrade

When `mark_text` is enabled and a client requests `stream=True`, the service automatically downgrades to a buffered (non-streaming) reply because grounding requires the complete answer text before sentence highlighting can be applied. The log emits:

``` text
🔵 Call LLM streaming:  False — document grounding active (mark_text=True, streaming downgraded)
```

Streaming is restored automatically as soon as `mark_text` is disabled.

#### Supported document types

| Extension | Highlighter | Mechanism |
| --- | --- | --- |
| `.pdf` | `PdfVisualMarker` | `/Highlight` annotations via pdfplumber + pypdf |
| `.docx` | `DocxVisualMarker` | `<w:highlight>` XML injected into matching paragraph runs |
| `.pptx` / `.ppt` | `PptxVisualMarker` | `<a:highlight>` XML injected via python-pptx + lxml |
| `.md` / `.txt` | `PlainTextVisualMarker` | `<mark>…</mark>` HTML wrapper on matching lines |

#### CLI delivery

Before enabling document links, review
[in-memory document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation),
including capability-URL leakage and port-forwarding exposure.

Set `SERVE_RAGCHAT_GROUNDED_DOCS="1"` in `Config_Internet_Env.py` (or enable it in
`Setup.py`) to serve RAGChat's highlighted HTML sources and verified grounded
HTML answers for normal chat turns through a loopback-only listener on
`127.0.0.1`, using port `11436` by default. `summarize:` keeps its
summary in the terminal without a grounded-answer HTTP preview; marked source
documents remain available through their normal file links.
Clicking a link opens the browser; generating an answer never launches it.
The switch is shown at startup, in orange when enabled, and is independent of
RAGChatService's `SERVE_RAGCHATSERVICE_GROUNDED_DOCS`. Deployment forces it to `"0"`.
RAGChatService continues serving grounded documents and answers over its own
listener for remote clients.

This mode reuses RAGChatService's bounded, unguessable-token `MarkedDocsStore` and
HTTP responses. No HTML temp files are written: HTML remains in memory, expired
entries are periodically removed even without requests, and shutdown stops the
listener and clears all entries. `_LOCAL_SERVE_DOCS` in `Config_RAGChat.py`
configures `port` (11436), `ttl_seconds` (1800), `max_total_mb` (200), and
`single_use` (False). Setup offers `11436` as the default port and persists the
chosen value, including when correcting answers. An occupied port causes startup
to fail explicitly rather than silently switching to an unforwarded port.
Expiry is measured from document creation, not the last click. Links may also
expire earlier through capacity eviction or single-use consumption. In VS Code,
disable `workbench.browser.openLocalhostLinks` if localhost links open in the
integrated browser rather than your external default browser. Remote/SSH and
dev-container terminals require forwarding the configured listener port to the
same local port. The Dev Container configuration forwards `11435` for
RAGChatService and `11436` for CLI document links; `requireLocalPort` on `11436`
prevents silent remapping that would break generated links. If the CLI port is
changed in Setup, update `forwardPorts` and the matching `portsAttributes` entry
in `.devcontainer/devcontainer.json`, retaining `requireLocalPort: true`, then
rebuild/reopen the container (or forward the same port manually for immediate use).
Every link also carries a random per-listener session capability in `?token=`.
Requests missing either capability return 404; restarting invalidates all links.

Non-HTML documents (`.md`, `.txt`, `.docx`, PDF, etc.) retain their file links or
picker regardless of the listener setting, so VS Code/OS associations can handle
them as before. When the user selects a document from the numbered picker,
**only that file** is written to a short-lived temp directory; other documents
remain in RAM. If the user skips the prompt entirely, no file is written at all.
Temp files are deleted on normal process exit. At RAGChat startup, matching
`rag_marked_*` directories under `tmp/ragchat` are removed with the guarded
deletion helper. The sweep cannot distinguish active sessions from leftovers;
stop other RAGChat sessions before starting another instance.
Paths supplied to the project must use explicit home directories rather than
leading `~` shorthand. Guarded deletion rejects that shorthand before use.
The guard checks path containment lexically and does not resolve symbolic links
or junctions; such links can point outside the project root.

Terminals that support OSC 8 hyperlinks (Windows Terminal, VS Code, iTerm2, Kitty, WezTerm, …) display clickable links instead of a picker; all files are written up-front in that case so the links are ready to click.

HTML is never offered as a `file://` link. When the listener is disabled,
RAGChat reports how to enable it rather than printing a non-working HTML link.
Development configuration enables the listener; Setup defaults to disabled and
deployment always forces it off. Restart RAGChat after changing the setting.

Browser previews retain evidence-supported highlights even when whole-answer
grounding fails, matching the CLI's partial marking. The page title and heading
say **Not fully grounded**, with an orange warning triangle and
**Answer not completely verified** when some answer parts match evidence.
When no parts match, the warning remains **Answer not verified**; supported
spans or diagram elements may be orange while unsupported claims stay unmarked.
Highlights do not promote the answer to verified status or validate source
references. Partially grounded answers retain their calculated confidence
instead of being forced to LOW/0; local-only answers with no grounded support
still receive LOW/0. If grounding is disabled or skipped, the preview remains unmarked.

#### Service delivery (`RAGChatService`)

**Security:** A remote proxy or forwarded port can expose documents even when
RAGChatService binds to loopback. `/marked` uses capability links, not the
OpenWebUI login or `/v1/` API key. See
[in-memory document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

In service mode, highlighted bytes are stored in the `MarkedDocsStore` in-memory cache and served as short-lived URLs (`GET /marked/<document-token>.<ext>?token=<session-token>`). The link block is appended to the LLM answer. Runtime behavior is configured in `_SERVE_DOCS` in `Config_RAGChatService.py` and gated by `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` in `Config_Internet_Env.py`.

The document HTTP routes are encapsulated by `DocumentServing.MarkedDocsServer`
and share the existing API listener (default `127.0.0.1:11435`), not a second
port. See [INSTALL.md](INSTALL.md) for listener host/port choices, Docker port
publishing, and Dev Container forwarding. For exposure risks and safe operation,
see [SECURITY.md](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

The session capability is generated with `secrets.token_urlsafe(24)` at service
startup; document tokens remain independently random and TTL-limited. Both are
added automatically, so browsers need no login or manual token configuration.
Missing, invalid, duplicate, or previous-startup session capabilities return 404
without consuming single-use documents. Links are bearer credentials: anyone
with a complete link can access its document until expiry. Responses use
`Referrer-Policy: no-referrer` and `Cache-Control: private, no-store`; the built-in
listeners avoid logging document credentials. Configure reverse-proxy access
logs to redact the entire document path and query too.

### 🎨 Answer Display Style (`ANSWER_DISPLAY`)

The CLI answer block can be styled with a background and foreground colour. Configure in `Config_Global.py`:

```python
ANSWER_DISPLAY = {
    "bg": "ANSWER_BG",   # name of a constant in Gui/Colors.py
    "fg": "ANSWER_FG",   # name of a constant in Gui/Colors.py
}
```

`ANSWER_BG` and `ANSWER_FG` are resolved from `Gui/Colors.py`. They use fixed
256-color sequences (`48;5;238` / `38;5;252`) for a dark gray background and
light gray text, without terminal capability detection. The answer body and
confidence/diagnostics section use the same background.

Set either key to `""` or `None` to disable that colour. An optional `body_bg` sets a separate
background for the answer body.

### 💾 Chat and Settings History

Chat and settings history are stored in the `history/` directory. The fallback chat identifier is `_DEFAULT_CHAT_NAME = "MyFirstChat"`. Two history files are created:

- `<collection>_<chat name>_Query.txt`
- `<collection>_<chat name>_Settings.txt`

## 📝 3c. Config_ContextSummarizer.py — Document Summarization

`summarize:` (alias `summary:`, in RAGChat also `s:`) summarizes one indexed document. It reads
**all** chunks of the document; top-k, thresholds, reranking, web search and metadata filters
do not apply. Reload the document if its index is incomplete or outdated.

### Select the document

| Input | RAGChat | OpenWebUI |
| --- | --- | --- |
| `summarize: name or path` | Uses this document once; the pinned file stays | Same |
| `summarize:` with a pinned `file` or `path` | Uses the pinned file | Same; set `file` or `path` in Advanced Parameters |
| `summarize:` without a pin | Lists all files in the collection, those used in this session first; your choice is pinned | Uses the sources of earlier answers; with several, reply with a number or `cancel` |

- Quotes around a name with spaces are optional.
- If several files have the same name, enter the full path. Another folder is never used instead.
- In OpenWebUI, set only one of `file` and `path`. They also limit normal questions, and must be
  sent with every request.
- With chat context on, the summary becomes part of the conversation.

### Set the length

`summary_length`, `summary_temperature` and `chunk_overlap` are session settings in `chat`, and
API fields of the same names in OpenWebUI. The word limits below are instructions to the model,
not guarantees.

### How it works

- Long documents are summarized in batches, whose summaries are then combined. A progress bar
  shows each pass.
- Batch sizes follow the model's context size. Tokens are estimated from the UTF-8 length, so
  batches can be smaller than necessary, but no text is cut off.
- The question check is skipped. The summary still passes the answer compliance check, grounding
  and the confidence evaluation. An unsupported summary is replaced with a no-evidence message.
- By default, only supporting passages are highlighted. See `_GROUNDING_MARKING.summary_support_only`
  in [passage marking](#summary-context-chunk-ids-and-passage-marking).

If a structured summary is invalid, its error retains the parsing or schema
failure. Incomplete output due to the output-token limit is one possible cause,
not a confirmed diagnosis. Try `summary_length=short`; if the problem persists,
check the backend response's `finish_reason` and JSON schema.

Summary calls use `summary_temperature` (or `SUMMARY_TEMPERATURE`), not the
ordinary chat `temperature`. Session `top_p`, `top_k`, and extra API passthrough
options are not forwarded by `ContextSummarizer`. The session context-size
override still participates in summary token budgeting.

| Key | Default | Purpose |
| --- | --- | --- |
| `SUMMARY_LENGTH` | `"medium"` | `short`, `medium`, `long`, or `very_long`; selects a row of `SUMMARY_WORD_LIMITS` |
| `CHUNK_OVERLAP` | `5` | Whole chunks shared between consecutive summary batches (≥ 0) |
| `SUMMARY_TEMPERATURE` | `0.3` | Temperature for chunk, reduction, and final summary calls (0.0–1.0) |
| `SUMMARY_PROMPT_TEMPLATE` | `"Please summarize the following text in at most {max_words} words. Do not pad:"` | Per-batch prompt; `{max_words}` = intermediate limit |
| `_PROMPT_FINAL_SUMMARY_PROMPT_TEMPLATE` | Combine partial summaries … `{max_words}` words | Final reduction prompt; `{max_words}` = final limit |

`SUMMARY_WORD_LIMITS` (defined in `Config_Grounder.py`):

| Length | Intermediate | Final |
| --- | --- | --- |
| `short` | 150 | 400 |
| `medium` | 300 | 1000 |
| `long` | 600 | 2000 |
| `very_long` | 1000 | 4000 |

## 📥 5. Config_RAGLoad.py — Document Ingestion

This is the simplest app-specific config:

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_FRIENDLY_NAME` | `"RAGLoad"` | Internal identifier (do not change). |
| `_SEPARATORS` | `["\n", " ", "."]` | Text splitter separators in priority order. |
| `_CLASSIFICATION_KEYS` | `["Status", "Time", "Stage", ...]` | Columns written to the compliance CSV during ingestion. |
| `_KEY_BERT.TOP_N_FIRST` | `100` | Keywords from the first KeyBERT pass. |
| `_KEY_BERT.TOP_N_SECOND` | `60` | Keywords from the second KeyBERT pass. |
| `SHOW_EXTRACTED_METADATA` | `True` | Print the metadata found in each file. |

### 🔍 Classify‑then‑Load

When a classify CSV path is provided, `RAGLoad` reads the classification CSV produced by a prior `DocClassify` run and limits ingestion to the file paths listed therein. All other files in `DOC_DIR` are skipped.

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `LOAD_FROM_CLASSIFY_CSV` | `""` | Path to a `DocClassify` CSV. Absolute, or relative to the current directory. `DocClassify` writes to `logs/DocClassify/`. When non-empty, only documents listed in the CSV are ingested. |
| `CLASSIFY_CSV_QUERY` | `""` | Optional SQL WHERE clause applied to the loaded CSV rows. The CSV is loaded into an in-memory SQLite table; only rows satisfying the expression are included. Supports `LIKE`, `AND`, `OR`, `NOT LIKE`, `=`, `!=`, `IN`, etc. Example: `"Mammal LIKE '%Yes%' AND Language = 'English'"`. |

CLI example:

```bash
python src/Apps/RAGLoad.py --load-from-classify-csv logs/DocClassify/DocClassify_OK_20260317_111105.csv
```

With a query filter:

```bash
python src/Apps/RAGLoad.py --load-from-classify-csv logs/DocClassify/DocClassify_OK_20260317_111105.csv --classify-csv-query "Mammal LIKE '%Yes%'"
```

When the classify‑then‑load filter is active, exclusion checks (`USE_EXCLUSIONS`) are bypassed because `DocClassify` already evaluated exclusions during its run.

Classification results are heuristic and probabilistic — false positives and false negatives will occur. The classify‑then‑load filter does not add, verify, or guarantee any legal, regulatory, or compliance status of the ingested documents.

### 🔄 Incremental Hash Check

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `PROCESS_IF_UNCHANGED` | `True` | Re-process files even when their hash has not changed. Set to `False` to skip unchanged files. File hash is stored in Chroma DB. CLI override (RAGLoad): `--process-if-unchanged true/false`. |

## 🏷️ 6. Config_DocClassify.py — Document Classification

### 🧩 Extraction Model Parameters (LLM)

Controlled by `_ACTIVE_EXTRACTION_CONFIG` (default used in this repository `"STRICT"`). Each variant is a nested dict inside `_EXTRACTION_MODEL_PARAMS`:

```python
_ACTIVE_EXTRACTION_CONFIG = "STRICT"   # Options: "STRICT", "BALANCED", "RECALL"
_EXTRACTION_MODEL_PARAMS: dict[str, dict[str, float | int]] = {
    # ==========================
    # Variant: STRICT
    # ==========================
    # Intended for highly constrained extraction scenarios where the model
    # is expected to abstain when confidence is low.
    "STRICT": {
        "TEMPERATURE_EXT": 0.0,  # Minimal sampling variability (backend-dependent)
        "TOP_K_EXT": 1,  # Very small candidate set
        "TOP_P_EXT": 1.0,  # Neutral nucleus value to avoid interaction effects
    },

    # ==========================
    # Variant: BALANCED
    # ==========================
    # Intended for cases where extremely tight constraints lead to unstable
    # formatting or incomplete outputs.
    "BALANCED": {
        "TEMPERATURE_EXT": 0.0,
        "TOP_K_EXT": 10,  # Small but non-minimal candidate pool
        "TOP_P_EXT": 0.85,  # Restricts low-probability tokens
    },

    # ==========================
    # Variant: RECALL
    # ==========================
    # Intended for scenarios requiring broader token exploration while still
    # remaining within a constrained sampling regime.
    "RECALL": {
        "TEMPERATURE_EXT": 0.1,  # Slightly increased variability
        "TOP_K_EXT": 40,
        "TOP_P_EXT": 0.92,
    },
}

```

### 🔑 KeyBERT Keyword Extraction

Controlled by `_ACTIVE_KEYBERT_CONFIG` (default used in this repository `"STRICT"`). Each variant is a nested dict inside `_KEY_BERT`:

```python
_ACTIVE_KEYBERT_CONFIG = "STRICT"      # Options: "STRICT", "BALANCED", "RECALL"

_KEY_BERT: dict[str, dict[str, int | tuple[int, int]]] = {
    # ==========================
    # Variant: STRICT
    # ==========================
    # Intended for low-noise extraction pipelines where candidate volume
    # should be tightly controlled.
    "STRICT": {
        "TOP_N_FIRST": 60,  # Limited phrase candidate set
        "TOP_N_SECOND": 30,  # Restricted unigram list
        "NGRAM_PASS1": (1, 4),  # Constrains phrase length
        "NGRAM_PASS2": (1, 1),  # Unigrams only
    },

    # ==========================
    # Variant: BALANCED
    # ==========================
    # Intended for moderate expansion of candidate space while retaining
    # some control over noise.
    "BALANCED": {
        "TOP_N_FIRST": 80,
        "TOP_N_SECOND": 50,
        "NGRAM_PASS1": (1, 5),
        "NGRAM_PASS2": (1, 1),
    },

    # ==========================
    # Variant: RECALL
    # ==========================
    # Intended for broader candidate generation, with the expectation that
    # downstream filtering or scoring will be applied.
    "RECALL": {
        "TOP_N_FIRST": 150,
        "TOP_N_SECOND": 100,
        "NGRAM_PASS1": (1, 6),
        "NGRAM_PASS2": (1, 1),
    },
}
```

The two selectors are independent — you can mix variants (e.g. `STRICT` extraction with `BALANCED` KeyBERT). `Config_RAGChat.py` and `Config_RAGLoad.py` use a **flat** `_KEY_BERT` dict (no variant nesting); `Helpers._get_keybert_config()` detects the layout automatically.

### 🏷️ Classification Keys

`_YOUR_CLASSIFICATION_KEYS` defines which fields the LLM must return in its JSON response. The default set used in this repository is:

```python
_YOUR_CLASSIFICATION_KEYS = [
    "Classification",   # Category labels
    "Purpose",          # Brief summary
    "Topic",            # Short topic phrase
    "Animal",           # What animals are discussed
    "Mammal",           # Is the animal a mammal
    "Language",         # Detected language
]
```

> **Important:** If you change these keys, you must also update the classification prompt templates (`_PROMPT_CLASSIFY_MISTRAL`, `_PROMPT_CLASSIFY_LLAMA`) so the LLM is instructed to return the matching key names in its JSON response.

`_CLASSIFICATION_KEYS` is the full column list written to CSV and includes both system columns (`Status`, `Time`, `FilePath`, etc.) and the user-defined keys above.

`CLASSIFICATION_WORD_CNT` is automatically derived from `len(_YOUR_CLASSIFICATION_KEYS)`. `SUMMARY_SENTENCE_CNT` default used in this repository is `10`.

`REVERSE_STEMMING = True` post-processes classification values to replace stems with their most matching original surface word.

### 🔁 Character Replacement Mapping

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `_UNWANTED_CHAR_MAP` | `{"ß": "ss"}` | Map of characters to replace in extracted text to normalize tokens. Used before KeyBERT extraction and classification. |

### 📝 Prompt Templates

Two prompt templates are included — `_PROMPT_CLASSIFY_MISTRAL` and `_PROMPT_CLASSIFY_LLAMA`. Both instruct the LLM to return a single JSON object with the keys listed in `_YOUR_CLASSIFICATION_KEYS`. Edit the prompt text and key list together to add or remove classification fields.

The compliance check for classification uses `_PROMPT_CHECK_CLASSIFY_MISTRAL` or `_PROMPT_CHECK_CLASSIFY_LLAMA_GUARD` in `Config_Banned_Prompts.py`.

## 💬 4. Config_RAGChatService.py — HTTP Service Configuration

`Config_RAGChatService.py` adds service-specific configuration for the OpenAI-compatible REST API, while the shared RAGChat split modules are loaded directly by the config loader.

### 🔧 Service-Specific Settings

> **Note:** The listener configuration (HOST, PORT, API_KEY) is defined in `Config_Models.py` under `_MODELS.ragchatservice._RAGCHATSERVICE`. See [ragchatservice — RAGChatService HTTP Listener Configuration](#-ragchatservice--ragchatservice-http-listener-configuration) for details.

| Key | Default | Purpose |
| --- | --- | --- |
| `_QUERY_LOG` | `<project>/logs/RAGChatService/queries.log` | Audit log path for web-search attempts (separate from RAGChat logs) |
| `_INTENT_FILTER_LOG` | `<project>/logs/RAGChatService/intent_filter.log` | Intent classifier decision log |
| `OPENWEBUI_THREAD_POOL_WORKERS` | `2` | Maximum workers in the ThreadPoolExecutor |
| `SHOW_CLI_LIKE_ALGO_RESULTS` | `True` for service; `False` for RAGChat | Include filter-chain summaries in service responses. RAGChat displays available query and answer summaries after sources; confidence follows last. Passing query and answer summaries appear side by side; failed checks remain stacked. Service answers use a Markdown blockquote; source metadata and links follow outside it. |
| `_SERVE_DOCS.cors_origins` | `[]` | Allowed browser origins for the `/marked` endpoint |
| `_SERVE_DOCS.ttl_seconds` | `1800` | TTL for highlighted documents in cache (30 min) |
| `_SERVE_DOCS.max_total_mb` | `200` | Maximum total size of cached documents in MB |
| `_SERVE_DOCS.single_use` | `False` | Destroy cache entry after first fetch |
| `_SERVE_DOCS.public_base_url` | `""` | Externally-reachable base URL for `/marked` links |

### 📨 Per-request Session Fields

RAGChat commands and API fields change the same session settings. Enter a name to open the
setting, or `name=value` to set it. Invalid API values return HTTP 400 or 422.

| Command | API field | Default |
| --- | --- | --- |
| `collection` | `model` | `COLLECTION` |
| `chat_name` | `chat_name`, else `chat_id` | `_DEFAULT_CHAT_NAME` |
| `file`, `path` | same; only one of them | — |
| `metadata` | — | — |
| `strategy` | same | `_ACTIVE_CHUNK_SELECT_STRATEGY` |
| `orchestrator_flow` | same | `_DEFAULT_ORCHESTRATION_FLOW` |
| `fetch_k` | same or `retriever_k` | strategy `retriever_k` |
| `context_chunks` | same or `final_chunks_to_llm` | strategy `final_chunks_to_llm` |
| `threshold` | same or `chroma_threshold` | strategy `threshold` |
| `file_cap` | same or `per_file_limit` | strategy `filelim`; needs `BALANCED_FILE_CAP` |
| `vector_weight`, `hyde_weight`, `bm25_weight`, `graph_weight`, `regex_weight` | same, clamped to 0–1 | strategy |
| `web_weight` | same | strategy, else `_WEB_SEARCH.default_web_weight` |
| `temperature`, `top_p`, `top_k` | same | strategy |
| `max_output_tokens` | same or `max_tokens` | strategy and token budget |
| `context_size` | same or `num_ctx` | model limit |
| `use_chat_context` | same | strategy |
| `history_keep`, `history_prune`, `rewrite_context` | — | strategy `turns`, `prune_batch`, `max_history_turns` |
| `preferred_response_language` | — | language of the question |
| `web_search` | same, or a boolean | `local_only`; service: `_OPENWEB_UI_WEBSEARCH` |
| `web_fetch_k` | same | `_WEB_SEARCH.max_results` |
| `web_rerank_threshold` | — | `_WEB_SEARCH.rerank_threshold` |
| `fetch_page_content` | same, boolean only | snippets only |
| `main_retrieval_query_source`, `secondary_guardrail_query_source`, `reranking_query_source`, `retrieval_language`, `confidence_evaluation` | same | flow |
| `rerank` | same | flow `run_rerank` |
| `referent_confidence_threshold`, `referent_ambiguity_margin` | — | `_REFERENT_RESOLUTION` |
| `indexed_queries_alternatives` | — | `_INDEXED_QUERY.use_alternates` |
| `rerank_low_score_fallback` | — | `_RERANK_LOW_SCORE_FALLBACK.enabled` |
| `summary_length`, `summary_temperature`, `chunk_overlap` | same | `SUMMARY_LENGTH`, `SUMMARY_TEMPERATURE`, `CHUNK_OVERLAP` |
| `mark_text` | — | on in RAGChat; service: `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` |
| `flow_visualizer` | — | on |
| `terminal_line_size` | — | `TERMINAL_LINE_SIZE` |
| `debug_level`, `debug_mode` | same; `debug_level` is a number | `DEBUG_LEVEL` |

Flow switches (default: the flow):

| Command | API field |
| --- | --- |
| `query_rewrite` | `enable_query_rewrite` |
| `keyword_action_splitter` | `enable_keyword_action_splitter` |
| `pronoun_subst` | `enable_pronoun_substitution` |
| `vector`, `hyde`, `bm25`, `graph`, `regex` | `enable_<name>_retriever` |
| `secondary_query` | `enable_guardrail_leg` |
| `orig_lang_vector` | `enable_original_language_vector_leg` |
| `vector_alternates` | `enable_vector_alternate_queries` |
| `per_language_indexed_query` | `enable_indexed_query_shaping` |
| `indexed_translate` | `enable_indexed_query_translation` |
| `indexed_wordnet` (alias `indexed_synonyms`) | `enable_indexed_query_wordnet_expansion` |
| `low_score_fallback` | `enable_low_score_fallback` |
| `low_recall_rescue` | `enable_low_recall_rescue` |
| `grounding` | `enable_grounding` |

API only, passed to the model:

| Endpoint | Fields |
| --- | --- |
| Ollama and vLLM | `seed`, `stop`, `min_p`, `frequency_penalty`, `presence_penalty`, `repeat_penalty`, `think`, `keep_alive`, `format` |
| Ollama only | `mirostat`, `mirostat_eta`, `mirostat_tau`, `repeat_last_n`, `tfs_z`, `use_mmap`, `use_mlock`, `num_keep`, `num_batch`, `num_thread`, `num_gpu` |

`logit_bias` and `stream_options` are accepted but ignored. `file` takes a filename, `path` a
full path. Switching the collection clears both, and any metadata filter.

### 📋 RAGChat-Derived Settings in Service Mode

Shared RAGChat settings are also available in service mode via split-module loading:

- `_STRATEGIES` (NARROW, WIDE, BALANCED_FILE_CAP, ULTRA_WIDE, DEFAULT)
- `_ALLOWED_RETRIEVE_MODES`
- `_KEY_BERT` (flat structure)
- `_QUERY_REWRITE` parameters
- `_KEYWORD_ACTION_SPLITTER`, `_PROMPT_KEYWORD_ACTION_SPLITTER`, and the split-answer/operation templates
- `_MARKED_DOCS_COLORS`, `_GROUNDING`, and `_GROUNDING_MARKING`
- All other RAGChat configuration

### 🔄 Relationship to Config_RAGChat.py

`Config_RAGChatService.py` does not import `Config_RAGChat.py` via wildcard. Instead, `Config()` loads the RAGChat split configuration modules directly for service mode, and `Config_RAGChatService.py` contributes service-only overrides/additions. This keeps CLI and service behavior aligned while preserving endpoint-specific knobs.

## 🚧 7. Config_Banned_* — Detection, Thresholds, and Masking

After editing any `Config_Banned*` file, run `python src/Scripts/RecalcConfigHashes.py` to update `_CRITICAL_CONFIG_HASHES` in `Config_Global.py`.

### 🧮 Detection Algorithms

Five algorithms are available:

| Constant | Algorithm | Description |
| --- | --- | --- |
| `_JACCARD` | Jaccard | Character n-gram overlap similarity. |
| `_BM25` | BM25 | Term-frequency / inverse-document-frequency scoring. |
| `_REGEX` | Regex+Levenshtein | Two-step pattern matching: strict word-boundary match first, then optional fuzzy anchored match with Levenshtein edit-distance scoring. |
| `_KEYBERT` | KeyBERT | Keyword-based semantic detection. |
| `_COSINE` | Cosine | Embedding-based semantic similarity (disabled because Cosine and Keybert scorers produce similar values. Having both in the pipeline would put too much emphasis on cosine similarity). |

`_DEFAULT_ALGOS` selects which algorithms are active by default used in this repository:

```python
_DEFAULT_ALGOS = [_JACCARD, _BM25, _REGEX, _KEYBERT]
```

### 📋 Per-App Detection Profiles

Detection is configured per application inside `_BANNED_DETECT[_ACTIVE_DETECTION_CONFIG]`. Each app (RAGLoad, RAGChat, RAGChatService, DocClassify) has three sections:

- **MASKING** — whether to redact matched spans before processing (`APPLY_MASKING`).
- **PROMPT_CHECK** — whether to run an LLM-based compliance check on the prompt (`Check`), and with which LLM parameters.
- **PIPELINE_CHECK** — the retrieval/content pipeline with per-algorithm thresholds.

The global `_BANNED_DETECT["SHOW_ONLY_TRIGGERING_RESULTS"]` setting controls only
which result rows are displayed. By default, depth-trigger output shows the
strongest threshold-passing result per algorithm, while breadth-trigger output
shows the positive-score results for phrases meeting the breadth requirement.
Detection decisions and per-app thresholds are unchanged. Set the option to
`False` to display all matched rows.

Example: RAGLoad disables prompt checking (`"Check": False`) but enables masking and pipeline checks. RAGChat enables all three.

### 📊 Algorithm Thresholds

Each algorithm entry in the `PIPELINE` dict has:

| Key | Purpose |
| --- | --- |
| `THRESHOLD` | Primary trigger threshold. |
| `THRESHOLD_MIN` | Noise floor — only scores above this value are kept; anything below is discarded as noise. |

Algorithm-specific parameters:

- **Jaccard**: `CHAR_NGRAM_RANGE` — character n-gram range for similarity (default used in this repository `(4, 6)`).
- **BM25**: `TERM_FREQ_SATURATION` (k1), `LENGTH_NORMALIZATION` (b), `MIN_OVERLAP`, `MIN_RAW_SCORE`, `NORM_PERCENTILE`.
- **Regex**: Two-step matching controlled by three scoring keys. `SOFT_SCORE_HARD` is the score assigned on a strict (exact word-boundary) match. `SOFT_SCORE_FUZZY` is the lower score assigned when only the fuzzy anchored pattern matches. `FUZZY_REGEX_EVAL_AFTER_HARD` (`True`/`False`) controls whether the fuzzy step runs at all — when `False`, only strict matching is used. Additional parameters: `WINDOW_MAX_CHARS`, `PREFIX_SUFFIX_LEN`, `SEPARATOR_CLASS`, and a nested `Levenshtein.THRESHOLD`.
- **KeyBERT**: `TOP_K` — number of keywords extracted per check (larger at load time, smaller at chat time).
- **Cosine**: No additional parameters beyond `THRESHOLD` and `THRESHOLD_MIN`. Disabled by default; enable if embedding vectors are available (commented out in `Config_Banned_Detection.py`).

### 🤝 Consensus Rules

Two parameters control how algorithms vote together (see [Consensus Scoring & Experimentation in ARCHITECTURE.md](ARCHITECTURE.md#-consensus-scoring--experimentation) for details):

Values per app: see [Consensus Rules](#consensus-rules).

- **`REQUIRED_ALGOS_ABOVE_THRESHOLD`** (Depth) — how many algorithms must score a phrase **above their individual `THRESHOLD`**. Measures strength of signal: a phrase is flagged only when enough algorithms independently consider it a strong match.
- **`REQUIRED_DIFFERENT_ALGOS_HAVE_A_SCORE`** (Breadth) — how many distinct algorithms must produce a score **above `THRESHOLD_MIN`** for a phrase, regardless of whether that score exceeds the algorithm's primary `THRESHOLD`. Each algorithm already discards scores below its `THRESHOLD_MIN` (noise floor), so only meaningful signals reach the breadth count. Use case: catch variations by requiring multiple algorithms to detect something, even if each individual signal is below the primary threshold.

RAGChat checks prompts (`PROMPT_CHECK`) and retrieved content (`PIPELINE_CHECK`) separately.

Higher values flag less (fewer false positives, more misses); lower values flag more.

### 🚫 Banned Words

`_ACTIVE_BANNED_CONFIG` points to the active banned-word list. The default used in this repository `_STRICT_BANNED` contains terms covering personal identifiers (SSN, passport, IBAN), credentials (API keys, JWTs, passwords), health and biometric data, protected attributes, and security-related terms. Add or remove entries to match your use case.

### 🎭 Masking Regexes

`_ACTIVE_MASKING_CONFIG` points to the active masking configuration. Each rule in `_STRICT_MASKING_REGEXES["MASKING_REGEXES"]` has:

| Field | Purpose |
| --- | --- |
| `pattern` | Python regex pattern to match. |
| `mask` | Replacement action — a literal string like `"[SSN]"` or a named handler like `"mask_credit_card"`. |
| `enabled` | `True` / `False` toggle. |
| `priority` | Higher priority rules are evaluated first. |
| `desc` | Human-readable description. |

Built-in rules cover credit cards, emails, SSNs, IBANs, IP addresses, MAC addresses, UUIDs, JWTs, AWS keys, passwords, and more. Rules marked `enabled: False` (e.g. CVV, IBAN, phone numbers) can be turned on when needed.

Masking is applied on document ingestion and on RAGChat query output.

To define a custom masking profile, create a new dictionary (for example, `MY_MASKING_REGEXES`) and point `_ACTIVE_MASKING_CONFIG` to it.

### 🌐 Web-Search Intent Filter Extensions

See [Intent-Filter Extensions](#-intent-filter-extensions-web_search_intent_extensions).

## 🌐 8. Config_Internet_Env.py — Internet Access and Network Tracing

This file controls all internet connectivity and diagnostic toggles. It is described in detail in the [Internet Access](INSTALL.md#-internet-access) section. The key environment variables are:

| Environment Variable | Configuration value | Purpose |
| --- | --- | --- |
| `LICENSE_DOWNLOAD` | `"0"` | Controls online license fetching. When `"0"`, the Compliance module prompts for per-fetch consent. Defined in `Config_Internet_Env.py`. |
| `RAG_LCC_NW_TRACE` | `"0"` | Socket-level network tracing (debug). |
| `RAG_LCC_STACK_TRACE` | `"1"`; `"0"` in deployment | Stack traces on errors. |
| `WEB_SEARCH_MODE` | `"1"`; `"0"` in deployment | **Master web-search switch.** `"0"` = disabled; `"1"` = internet search enabled (user queries may be sent to DuckDuckGo). Review `LEGAL.md § Web Search` and `SECURITY.md`. |
| `TESSERACT_PATH` | `r"C:/Program Files/Tesseract-OCR/tesseract.exe\|/usr/bin/tesseract"` | OS-aware Tesseract OCR path. Format: `"windows_path\|linux_path"`. The framework selects the appropriate half at runtime. Set via `os.environ.setdefault` (only applied when not already set in the environment). |
| `HF_HUB_OFFLINE` | `"0"`; `"1"` in deployment | Disable Hugging Face Hub downloads when `"1"`; `"0"` allows model downloads. |
| `TRANSFORMERS_OFFLINE` | `"1"` | Disable transformers library hub access when `"1"`. |
| `HF_DATASETS_OFFLINE` | `"1"` | Disable HF datasets hub access when `"1"`. |
| `HF_XET_HIGH_PERFORMANCE` | `"1"` | Faster Hugging Face downloads through Xet. |
| `ARGOS_MODEL_PROVIDER` | `"OPENNMT"` | Force Argos Translate to use local packages only. |
| `SERVE_OPENWEBUI_CHAT` | `"1"` in development; `"0"` in Setup/deployment | Permit RAGChatService startup, binding its configured host/port and accepting incoming API requests (default port `11435`). Turning off document delivery does not stop this listener. |
| `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` | `"1"` in development; `"0"` in Setup/deployment | Enable `/marked/<document-token>.<ext>?token=<session-token>` document requests on RAGChatService's existing API listener. `"0"` disables document delivery, not the API. See `_SERVE_DOCS` in `Config_RAGChatService.py` for TTL and size limits. Review [security risks and mitigations](SECURITY.md#in-memory-document-servers-risks-and-safe-operation) before enabling. |
| `SERVE_RAGCHAT_GROUNDED_DOCS` | `"1"` in development; `"0"` in Setup/deployment | Running RAGChat opens a separate loopback-only HTTP listener accepting HTML document/answer requests. Other formats keep file links; no automatic browser launch. `_LOCAL_SERVE_DOCS` in `Config_RAGChat.py` controls the port (default `11436`), TTL and cache size. Independent of both service switches. Review [security risks and mitigations](SECURITY.md#in-memory-document-servers-risks-and-safe-operation) before enabling. |
| `HF_HUB_DISABLE_PROGRESS_BARS` | `"0"` | Show Hugging Face Hub progress bars during model downloads. Set to `"1"` to suppress progress bar output for cleaner log output. |
| `TOKENIZERS_PARALLELISM` | `"false"` | Prevent tokenizer parallelism warnings from HuggingFace tokenizers. Set via `os.environ.setdefault` (only applied when not already set). |

NLTK stopwords corpora are script-managed via `python src/Scripts/NLTK_Stopwords_WordNet.py install`; there is no runtime auto-download toggle.

**Inbound and outbound settings are independent.** Disabling downloads or web
search does not prevent either application from binding and accepting HTTP
requests. Loopback binding limits direct reachability; it does not mean that no
listener exists. The three `SERVE_*` flags above apply when the corresponding
application starts; changing configuration does not stop an existing listener.
See [document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

## 💻 CLI Parameter Override

You can override eligible uppercase non-dictionary keys from `Config_Global.py` and the app-specific
config file (`Config_RAGChat.py`, `Config_RAGLoad.py`, `Config_DocClassify.py`,
`Config_RAGChatService.py`) via the command line. Keys that start with `_` or `$`
or `INTERNAL_` are rejected. `Config_Load_Retrievers.py` is also in scope for
RAGLoad, RAGChat and RAGChatService. Keys in `Config_Load_Chunkers.py`,
`Config_Models.py` and all other modules are not available as CLI arguments; edit those
files directly.

```bash
python ./src/Apps/RAGLoad.py --doc-dir MyDocs --debug-level 3000
python ./src/Apps/RAGChat.py --debug-level 3000
python ./src/Apps/RAGChatService.py --debug-level 3000
python ./src/Apps/DocClassify.py --doc-dir MyDocs --debug-level 3000
```

Run with `--help` to see all overridable parameters.

## 📝 Language detection configuration

Language detection tuning lives in a dedicated `_LANGUAGE_DETECTION` slot in
`Config_Global.py`, separate from Argos Translate settings.
The top-level `UNSUPPORTED_LANGUAGE_ACTION` key (also in `Config_Global.py`) controls what happens when a document language is not supported by the installed Argos translation packages:

| Value | Behaviour |
| --- | --- |
| `"NOT_OK"` | Reject the document — compliance check fails for unsupported languages (default, safe). |
| `"FALLBACK_EN"` | Treat the document as English and continue processing. Use only when non-English content is not a concern. |

```python
UNSUPPORTED_LANGUAGE_ACTION = "NOT_OK"   # "NOT_OK" | "FALLBACK_EN"
```

| Key | Type | Purpose |
| --- | --- | --- |
| `MIN_WORDS` | `int` | Minimum number of words a text must contain before language detection is attempted. Texts shorter than this threshold skip detection and fall back to `"en"`. Prevents single words or very short strings from being misclassified (e.g. `"igel"` detected as Danish instead of German). Default: `3`. |
| `MIN_CONFIDENCE` | `float` | Confidence floor (0–1) applied when a text is at least `CONF_FULL_WORDS` words long. For shorter texts the effective threshold is scaled up linearly toward `0.90`, so ambiguous short queries naturally fall back to `"en"`. Default: `0.60`. |
| `CONF_FULL_WORDS` | `int` | Word count at which `MIN_CONFIDENCE` is used without any upward scaling. Below this count the threshold rises linearly toward `0.90`. Default: `10`. |

## 🌍 Translation configuration (Argos)

Argos Translate settings live in `_ARGOS_DEFINITIONS` in
`Config_Languages_Catalog.py` (re-exported by `Config_Languages.py`). It contains
three keys:

| Key | Type | Purpose |
| --- | --- | --- |
| `ACTIVE_LANGUAGES` | `list[str]` | Runtime language enable-list shared across Argos and spaCy-aware retrievers. Entries can be ISO codes (e.g. `"de"`) or language names (e.g. `"german"`). |
| `LANG_CODE_TO_NAME` | `dict` | Maps ISO-639-1 codes (e.g. `"de"`) to NLTK / human-readable names (e.g. `"german"`). Used for language detection, stopword lookup, and the reverse mapping (name → code) in `SharedHelpers`. |
| `ARGOS_LANGUAGES` | `list[tuple]` | Translation pair catalog `(from_code, to_code)` used by install and startup consent checks. Keep `(en, X)` for Compliance banlist localization and `(X, en)` for query normalization when `_QUERY_REWRITE.TRANSLATION_BACKEND="argos"`. Runtime only activates pairs that intersect with `ACTIVE_LANGUAGES`. |

> Note: The legacy HF/M2M translator path (`HfTranslator` / `ArgosThenM2MTranslator`) was removed. Query translation backends now support only `"argos"` and `"off"`.

```python
_ARGOS_DEFINITIONS = {
    "ACTIVE_LANGUAGES": "$_ACTIVE_LANGUAGES",
    "LANG_CODE_TO_NAME": "$_LANG_CODE_TO_NAME",
    "ARGOS_LANGUAGES": [
        # Uncomment the pairs you need — each pair downloads ~100 MB.
        # Keep EN→X for banlist localization and X→EN for query normalization.
        # ("ar", "en"),  # Arabic → English
        # ("en", "ar"),  # English → Arabic
        ("de", "en"),    # German → English
        ("en", "de"),    # English → German
        ("es", "en"),    # Spanish → English
        ("en", "es"),    # English → Spanish
        ("fr", "en"),    # French → English
        ("en", "fr"),    # English → French
        ("it", "en"),    # Italian → English
        ("en", "it"),    # English → Italian
        # ("ja", "en"),  # Japanese → English
        # ("en", "ja"),  # English → Japanese
        # … 48 pairs available, see Config_Languages_Catalog.py for the full list
    ],
}
```

After changing `ARGOS_LANGUAGES`, run the install script to download the
newly enabled packages:

```bash
python src/Scripts/ArgosTranslatePackages.py install
```

To show current Argos package status, run without arguments:

```bash
python src/Scripts/ArgosTranslatePackages.py
```

To remove all installed packages and consent metadata:

```bash
python src/Scripts/ArgosTranslatePackages.py remove
```

## 🔧 Troubleshooting

| Issue | Cause | Solution |
| --- | --- | --- |
| `Detected modification of Configuration.Config_Models` / `Reference hash _CRITICAL_CONFIG_HASHES["Config_Models"] ...` | Edited `Config_Models.py` without updating hash | Copy the new hash from the startup message into `_CRITICAL_CONFIG_HASHES["Config_Models"]` in `Config_Global.py`. See [Update the hashes](INSTALL.md#-update-the-hashes). |
| `Detected modification of Configuration.Config_Banned_*` / `Reference hash _CRITICAL_CONFIG_HASHES["Config_Banned_..."] ...` | Edited one of `Config_Banned_Detection.py`, `Config_Banned_Content.py`, or `Config_Banned_Prompts.py` without updating hash | Copy the new hash from the startup message into the matching `_CRITICAL_CONFIG_HASHES[...]` entry in `Config_Global.py`. See [Update the hashes](INSTALL.md#-update-the-hashes). |
| `ModuleNotFoundError` for `Configuration.Config_Banned_Detection` / `Configuration.Config_Banned_Content` / `Configuration.Config_Banned_Prompts` | One of the split banned config modules is missing or renamed | Restore the missing file under `src/Configuration/` and restart. |
| `ModuleNotFoundError: No module named 'Configuration.Config_Models'` | Configuration module is missing or renamed | Restore `src/Configuration/Config_Models.py` from the project and restart. |
| `Execution stopped due to compliance check` | Config hash not updated after editing a pinned config file | Update the corresponding entries in `_CRITICAL_CONFIG_HASHES` (for example `Config_Models`, `Config_Banned_Detection`, `Config_Banned_Content`, `Config_Banned_Prompts`, `Config_Load_Retrievers`, `Config_Load_Chunkers`, `Config_WebSearch`, `Config_Internet_Env`) and restart. See [Update the hashes](INSTALL.md#-update-the-hashes). |
| Embeddings seem wrong | Changed embedding model without re-embedding | Set `RETRIEVAL_STORES_KEEP = False` and re-run RAGLoad or delete the collection manually (`./chromadb/docs`) |
| RAGChat is slow | Too many `NEIGHBORS_RETRIEVE` or large `CHUNK_SIZE` | Reduce `NEIGHBORS_RETRIEVE` in `Config_Load_Retrievers.py` and `CHUNK_SIZE` in `Config_Load_Chunkers.py` |
| Detection not working | Phrases not in banned list | Add to `Config_Banned_Content.py` and [update the hash](INSTALL.md#-update-the-hashes) |
| Low retrieval quality | Bad chunk settings | Test `CHUNK_SIZE`: 128, 256, 512. Regenerate (load) the collection |
| `RequestsDependencyWarning: urllib3 … or chardet … doesn't match a supported version!` | `chardet` ≥ 6 installed but `requests` requires `chardet < 6` | Run `pip install "chardet<6,>=3.0.2"` to downgrade to a compatible version (e.g. 5.2.0) |
| `Language en package default expects mwt, which has been added` | Stanza (used by Argos Translate) auto-adds the Multi-Word Token processor for the English model | Harmless informational warning — no action required |
| Cursor displaced / misaligned in RAGChat terminal prompts (VS Code) | `pyreadline3` uses low-level Win32 console APIs (`windll.kernel32`) that conflict with VS Code's xterm.js terminal emulator. Known upstream issues: [#40](https://github.com/pyreadline3/pyreadline3/issues/40), [#43](https://github.com/pyreadline3/pyreadline3/issues/43). No upstream fix exists. | RAG‑LCC replaced `pyreadline3` with `prompt_toolkit` for interactive input history. If you still experience cursor issues, run `python test_cursor.py prompt_toolkit` vs `python test_cursor.py pyreadline3` in a fresh VS Code terminal to confirm the cause. Ensure `pyreadline3` is not imported anywhere in your environment. See also `tests/test_cursor.py`. |

## ⚡ Performance Tuning Checklist

- [ ] Set `PROCESS_IF_UNCHANGED = False` to skip re-processing unchanged files
- [ ] Set `RETRIEVAL_STORES_KEEP = True` to preserve embeddings between runs
- [ ] Use `EMBEDDER_BITS = 16` on GPU for speed (slight quality loss)
- [ ] Reduce `CHUNK_SIZE` to reduce document processing time
- [ ] Reduce `REQUEST_TIMEOUT` in `_OLLAMA` / `_VLLM` to fail faster on slow responses
- [ ] Use a smaller LLM model

## ℹ️ Further Information

- Architecture overview: [ARCHITECTURE.md](ARCHITECTURE.md)
- Legal and governance: [LEGAL.md](LEGAL.md)
- Security policy: [SECURITY.md](SECURITY.md)
- Example usages and CLI examples: [HANDS_ON_TOUR.md](HANDS_ON_TOUR.md)
- Configuration deep-dive: see this document
- Troubleshooting: [Troubleshooting](#-troubleshooting)

## 📌 Constraints

- RAG-LCC is an experimental lab tool and may contain errors.
- RAG-LCC does not send an `HF_TOKEN` to Hugging Face.
- RAG-LCC does **not** provide access controls.
- RAG-LCC is intended for single-operator usage. No thread safety.

---
