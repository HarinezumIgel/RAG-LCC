"""Retrieval orchestration flow presets.

A *flow* is a named recipe that tells the orchestrator, for every user turn,
which version of the question to search with, which search engines to run and
which post-processing steps (rerank, rescue, grounding, ...) to apply.

Users pick one flow per session (CLI: ``orchestrator_flow`` / API field
``orchestrator_flow``).  Individual knobs of the selected flow can still be
overridden per session afterwards (CLI ``<knob>=value``, API request fields).
Flows are defined only here; the GUI picker never invents new flows.

The user guide is in ORCHESTRATOR.md; ORCHESTRATION_FLOWS.md provides a
guided comparison of the shipped profiles.

===============================================================================
INTRODUCTION - the words used in this file
===============================================================================

Query sources and rewrite order (what text is sent to a search engine)
----------------------------------------------------------------------
The keys main_retrieval_query_source, secondary_guardrail_query_source and reranking_query_source
select among up to three query sources. Their creation depends on rewrite
mode, splitting and retrieval language:

    User request
      ├─ salient / salient_fallback: resolve references in the user's language
      │    salient_fallback may use a guarded, validated latest-answer fallback
      └─ last_answer / off: skip deterministic reference resolution
      ↓
    Optional split: normalize the full request or each retrieval question
      ↓
    English retrieval: translate input, then apply any eligible contextual rewrite;
      translate a non-English rewrite output
    Native retrieval: skip translation and apply any eligible rewrite in the
      user's language

Contextual rewriting depends on mode: last_answer uses the latest answer
when context is needed and available; off skips rewriting; salient modes keep
the deterministic result without a second LLM rewrite. Native rewrite language
retry runs only when needed.

ORIGINAL_QUERY
    The original request or resolved subject, depending on reference resolution
    and splitting. With splitting enabled, local main retrieval fans out over
    the normalized information questions instead.
TRANSLATED_QUERY
    Input to contextual rewriting, translated when English retrieval requires it.
    In salient modes it can already contain deterministic reference resolution.
    For split requests it is the combined normalized information questions.
REWRITTEN_QUERY
    The mode-specific result. It can equal TRANSLATED_QUERY when no rewrite runs.

The rewrite mode comes from _QUERY_REWRITE.mode unless overridden per session.
When the keyword/action splitter is enabled, salient modes resolve references
before splitting; each information question is then normalized separately.
The action remains available for answer generation. Invalid decomposition
stops retrieval with a clarification request. Each turn retrieves fresh chunks.
The configured prompt filter chain and LLM guard run on the final normalized
retrieval query before local or web retrieval. The web retriever additionally
applies its own intent and safety checks.

Retrieval language (key "retrieval_language")
---------------------------------------------
english  The input is translated to English before contextual rewriting; if a
         rewrite returns another language, it is translated before retrieval.
         Best with English-only models.
native   Translation is skipped and rewriting stays in the user's language.
         Needs a multilingual embedder and reranker,
         e.g. embedder bge_m3 or snowflake (arctic-embed-l-v2.0) with
         reranker bge_reranker or mmarco (_ACTIVE_EMBED / _ACTIVE_CROSS in
         Config_Models.py; any combination works).  WordNet expansion is
         skipped for non-English text because WordNet is English-only.

Retrievers (the search engines)
-------------------------------
vector   Semantic search: finds chunks with similar *meaning* (embeddings in
         ChromaDB).  Works across wording differences.
bm25     Keyword search: finds chunks that contain the same *words*.
graph    Entity co-occurrence search: finds chunks that mention the same
         people/places/things together.
regex    Verb/noun pattern search: finds chunks with matching word patterns.
BM25, graph and regex are called *indexed retrievers*.  Their indexes are
built per document language ("language bucket"), so the query has to be
prepared ("shaped") per bucket: stop words removed, stemmed for that
language and - if allowed - translated into that bucket's language.

Leg (a single retrieval pass with one query version)
----------------------------------------------------
A *leg* is a retrieval pass with one query source. A turn can use the main,
secondary and original-language legs; split requests and alternate queries
may cause additional local searches. Results are combined before reranking:
  main leg       Uses "main_retrieval_query_source" and enabled retrievers when retrieval
                 passes its gates. Split requests instead run the normalized
                 information questions through the local retrievers.
  secondary leg  Optional safety net ("guardrail").  Runs the same retrievers
                 again with "secondary_guardrail_query_source".  Typical use: if the LLM
                 rewrite drifts away from the question, the un-rewritten
                 TRANSLATED_QUERY may find other chunks. It is skipped when
                 its text is empty or identical to the main query. Split
                 requests use the normalized query as their seed, which can
                 cause this leg to be skipped.
  original-language leg
                 Optional. The use_original_language_vector switch enables a
                 search with the original or resolved subject query. Enabled
                 vector and indexed retrievers run it; indexed retrievers use
                 the original language bucket without query shaping. Skipped
                 when the language is English or unknown, or the query equals
                 the main or secondary query.

Alternate queries (MultiQuery paraphrases)
-------------------------------------------
The MultiQuery LLM proposes alternate phrasings of the REWRITTEN_QUERY; these
are not WordNet synonym expansion. With
"use_vector_alternates" each eligible paraphrase runs as an extra vector search
inside the main leg. Indexed retrievers use paraphrases too when
_INDEXED_QUERY["use_alternates"] (or its session override
indexed_queries_alternatives) is True, query shaping is on and the main leg uses
the REWRITTEN_QUERY. Alternates are suppressed for split requests and when
deterministic reference resolution records a decision.

After retrieval
---------------
rerank             A cross-encoder re-scores every merged candidate against
                   "reranking_query_source" and keeps the best ones.
low-score fallback If every rerank score is below the threshold, keep the
                   retrieval order instead of returning nothing.
low-recall rescue  If the reranker keeps too few chunks, add local chunks that
                   share words with the query from already represented files.
                   If no table survived, reserve one slot for the best
                   retrieval-ranked table fragment, even without word overlap.
grounding          Ties answer sentences back to source chunks and (with
                   mark_text) highlights them in the PDFs.
confidence_evaluation
                   Quality scoring of the answer only (off | heuristic | llm |
                   both).  Does NOT change which chunks are retrieved.

===============================================================================
FLOW KEYS - every flow below lists all keys explicitly
===============================================================================
Text keys:

  Key                     Allowed values                      Default
  ----------------------  ----------------------------------  ----------------
  explanation             nonempty text (optional)            none
  retrieval_language      english | native                    english
  main_retrieval_query_source       ORIGINAL_QUERY | TRANSLATED_QUERY   REWRITTEN_QUERY
                          | REWRITTEN_QUERY
  secondary_guardrail_query_source  same three query versions           TRANSLATED_QUERY
  reranking_query_source     same three query versions           REWRITTEN_QUERY
  confidence_evaluation   off | heuristic | llm | both        both

  explanation             Human-readable flow baseline shown at the start of
                          retrieval. Session overrides and runtime gates can
                          change actual execution.
  retrieval_language      Language the question is searched in (see
                          "Retrieval language" above).
  main_retrieval_query_source       Query version used by the main leg.
  secondary_guardrail_query_source  Query version used by the secondary leg.
  reranking_query_source     Query version the reranker compares chunks with.
                          Use ORIGINAL_QUERY only with a multilingual
                          reranker.
  confidence_evaluation   See "After retrieval".

On/off keys (True / False).  A key that is MISSING counts as True; a
misspelled key is rejected at startup with a ConfigurationError.

  Key                                  Meaning when True
  -----------------------------------  ---------------------------------------
  use_query_rewrite                    allow rewriting according to the
                                       selected mode; False forces mode "off"
  use_keyword_action_splitter          split requests into information questions
                                       and an answer action
  use_pronoun_substitution             allow contextual reference resolution
  use_secondary_query                  run the secondary leg
  use_original_language_vector         enable the original-language leg for
                                       active vector and indexed retrievers
  use_vector_alternates                MultiQuery paraphrases for the vector
                                       search; independent of indexed alternates,
                                       which use _INDEXED_QUERY["use_alternates"]
  shape_indexed_queries                per-language query shaping for
                                       BM25/Graph/Regex
  translate_indexed_queries            allow translation into each bucket
                                       language
  expand_indexed_queries_with_synonyms add English WordNet synonyms to shaped
                                       BM25/Graph/Regex queries, not vector search
  run_vector                           run the vector retriever
  run_hyde                             run hypothetical-document retrieval (default False)
  run_bm25                             run the BM25 retriever
  run_graph                            run the graph retriever
  run_regex                            run the regex retriever
  run_rerank                           baseline rerank state (session
                                       "rerank" wins)
  run_low_score_fallback               see "After retrieval"
  run_low_recall_rescue                see "After retrieval"
  run_grounding                        see "After retrieval"

The control keys and on/off keys can be overridden for one session:
CLI  "<key>=value" (on/off keys use their enable_* or friendly names),
API  request fields (main_retrieval_query_source, reranking_query_source, ...).

===============================================================================
HOW TO EXPERIMENT
===============================================================================
ENGLISH_ALL is the reference ("baseline"). ENGLISH_ALL_* flows change one
feature group: MULTILEG enables two legs, NO_REWRITE also disables pronoun
substitution, and NO_RERANK also disables its dependent fallback and rescue.
ENGLISH_VECTOR / ENGLISH_BM25 / ORIGINAL_VECTOR are single-retriever
baselines. NATIVE_ALL is the multilingual-model setup. MONSTER combines all
flow switches, including HyDE, extra legs and WordNet; runtime gates still apply.

===============================================================================
MAKING A FLOW MULTILINGUAL (running the ENGLISH_* experiments natively)
===============================================================================
The ENGLISH_* flows translate every question to English first.  To run the
same experiment in the user's own language, change ONE thing:
retrieval_language from "english" to "native".

Prerequisite: a multilingual embedder AND reranker must be active
(_ACTIVE_EMBED = bge_m3 | snowflake, _ACTIVE_CROSS = bge_reranker | mmarco in
Config_Models.py).  Changing the embedder requires re-indexing.

Three ways to switch, from quick test to permanent:
  1. One session, CLI:  pick the flow FIRST, then override the language
                          orchestrator_flow=ENGLISH_BM25
                          retrieval_language=native
                        (picking a flow resets retrieval_language to the
                        flow's value, so the order matters).
  2. One request, API:  "orchestrator_flow": "ENGLISH_BM25",
                        "retrieval_language": "native"
  3. Permanently:       copy the flow below, give it a new name (e.g.
                        NATIVE_BM25) and set "retrieval_language": "native".
                        Keep everything else identical so the comparison
                        with the English flow stays clean.

What each flow does in native mode:

  Flow                    With retrieval_language = native
  ----------------------  ---------------------------------------------------
  ENGLISH_ALL             identical to NATIVE_ALL
  ENGLISH_ALL_MULTILEG    secondary and original-language legs are enabled,
                          but may be skipped when their queries duplicate
                          the main query or otherwise fail their gates
  ENGLISH_ALL_WORDNET     WordNet only expands English questions; for other
                          languages it behaves like NATIVE_ALL
  ENGLISH_ALL_NO_REWRITE  rewriting is off; splitting may still produce
                          normalized information questions
  ENGLISH_ALL_NO_RERANK   works unchanged, in the user's language
  ENGLISH_VECTOR          works unchanged, in the user's language
  ENGLISH_BM25            works unchanged; the query is translated into each
                          document bucket's language
  ORIGINAL_VECTOR         selects ORIGINAL_QUERY; split local retrieval uses
                          normalized information questions instead
"""

# -----------------------------------------------------------------------------
# Flow selector
# -----------------------------------------------------------------------------
# Restrict which flows users may pick.  Empty list = all flows defined in
# _ORCHESTRATION_FLOWS below.
_ALLOWED_ORCHESTRATION_FLOWS: list[str] = []

# Flow used when the session/request does not pick one.  The service config
# (Config_RAGChatService.py) inherits this value unless it overrides it.
_DEFAULT_ORCHESTRATION_FLOW = "NATIVE_ALL"

# Old flow names that still work (CLI, API, saved scripts).  They are resolved
# to the new name before validation.  Removed flows have no alias.
_ORCHESTRATION_FLOW_ALIASES: dict[str, str] = {
    "BGE_ENC_XENC": "NATIVE_ALL",
    "THOROUGH_QUERY_REWRITE": "ENGLISH_ALL_MULTILEG",
    "ORIGINAL_LANGUAGE_VECTOR_ONLY": "ORIGINAL_VECTOR",
}

# -----------------------------------------------------------------------------
# Indexed retriever (BM25/Graph/Regex) query preparation - applies to all flows
# -----------------------------------------------------------------------------
_INDEXED_QUERY: dict[str, str | int | bool] = {
    # How many chunk metadata records are scanned to discover which document
    # languages (buckets) exist.  0 = scan the whole (filtered) collection;
    # a positive number caps the scan for speed on huge collections.
    "language_detection_limit": 0,
    # What to do when translating the query into a bucket language fails:
    #   "stop"          abort retrieval for this turn with an error
    #   "skip_language" skip that bucket and continue with the others
    "translation_failure_policy": "skip_language",
    # True: MultiQuery paraphrases also run against BM25/Graph/Regex (only when
    # the main leg uses REWRITTEN_QUERY and shape_indexed_queries is on).
    # Session override: indexed_queries_alternatives.
    "use_alternates": True,
}

# Query versions a flow or a session override may choose from.
_ALLOWED_ORCHESTRATION_QUERY_SOURCES = [
    "REWRITTEN_QUERY",
    "TRANSLATED_QUERY",
    "ORIGINAL_QUERY",
]

# -----------------------------------------------------------------------------
# Flow profiles
# -----------------------------------------------------------------------------
_ORCHESTRATION_FLOWS: dict[str, dict[str, str | bool]] = {
    # =========================================================================
    # NATIVE_ALL
    # For: a multilingual embedder (bge_m3 or snowflake) + a multilingual
    #      reranker (bge_reranker or mmarco), in any combination.
    # Native query normalization; vector, BM25, graph and regex are enabled.
    # Indexed queries can be shaped and translated per language bucket.
    # No WordNet or extra legs; reranking, fallback, rescue and grounding
    # are enabled. Actual execution depends on the rewrite mode and gates.
    # Compare with ENGLISH_ALL to measure "native multilingual vs. translate
    # everything to English".
    # =========================================================================
    "NATIVE_ALL": {
        "explanation": (
            "Keep query normalization in the user's language; enable splitting and "
            "reference resolution and rewriting according to the active rewrite mode. "
            "Search with vector, BM25, graph and regex; vector alternates are enabled "
            "when eligible. Shape and translate indexed queries per language bucket "
            "without WordNet. No secondary or original-language leg. Enable "
            "reranking against the rewritten query, fallback, rescue and grounding."
        ),
        "retrieval_language": "native",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_ALL  - the experiment baseline
    # For: English-only embedder/reranker, or as the reference for ablations.
    # English normalization; enable all local retrievers, indexed query shaping
    # and translation, reranking, fallback, rescue and grounding. No WordNet
    # or extra legs. Rewrite behavior depends on the selected rewrite mode.
    # Multilingual version: NATIVE_ALL (identical except
    # retrieval_language=native).
    # =========================================================================
    "ENGLISH_ALL": {
        "explanation": (
            "Normalize queries to English; enable splitting and reference resolution "
            "and rewriting according to the active rewrite mode. Search with vector, "
            "BM25, graph and regex; vector alternates are enabled when eligible. "
            "Shape and translate indexed queries per language bucket without WordNet. "
            "No secondary or original-language leg. Enable reranking against "
            "the rewritten query, fallback, rescue and grounding."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_ALL_MULTILEG
    # = ENGLISH_ALL + two extra legs.
    # Enables the translated-query secondary leg and original-language leg for
    # active vector and indexed retrievers. Either can be skipped by its runtime
    # gates; splitting can cause the secondary seed to coincide with the main query.
    # Compare with ENGLISH_ALL to measure what the extra legs add.
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top).
    # =========================================================================
    "ENGLISH_ALL_MULTILEG": {
        "explanation": (
            "Normalize queries to English and search with vector, BM25, graph and "
            "regex. Enable the translated-query secondary leg and original-language "
            "leg for active vector and indexed retrievers; runtime gates may skip them. "
            "Splitting may make the secondary seed identical to the main query. "
            "Enable indexed query shaping and translation, reranking, fallback, "
            "rescue and grounding; WordNet is off."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": True,
        "use_original_language_vector": True,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_ALL_WORDNET
    # = ENGLISH_ALL + WordNet synonym expansion for BM25/Graph/Regex.
    # Enables WordNet synonym expansion for eligible English indexed queries;
    # vector search is unchanged.
    # Compare with ENGLISH_ALL to measure synonym expansion on keyword recall.
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top); WordNet then only helps English questions.
    # =========================================================================
    "ENGLISH_ALL_WORDNET": {
        "explanation": (
            "Normalize queries to English and search with vector, BM25, graph and "
            "regex. Enable WordNet expansion for eligible English indexed queries; "
            "vector search is unchanged. No extra legs. Enable reranking, fallback, "
            "rescue and grounding."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": True,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_ALL_NO_REWRITE
    # = ENGLISH_ALL without the LLM rewrite (and therefore without pronoun
    # substitution).
    # Disables rewriting and pronoun substitution. Splitting and English
    # normalization remain enabled, so the retrieved text need not be verbatim.
    # Compare with ENGLISH_ALL to measure what the rewrite step is worth
    # (especially on multi-turn conversations).
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top); splitting may still change retrieval questions.
    # =========================================================================
    "ENGLISH_ALL_NO_REWRITE": {
        "explanation": (
            "Disable query rewriting and pronoun substitution, while keeping splitting "
            "and English query normalization. Search with vector, BM25, graph and "
            "regex, without extra legs or WordNet. Enable reranking, fallback, rescue "
            "and grounding."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": True,
        "use_query_rewrite": False,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": False,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_ALL_NO_RERANK
    # = ENGLISH_ALL without the cross-encoder rerank.
    # Reranking, low-score fallback and low-recall rescue are disabled;
    # grounding remains enabled.
    # Compare with ENGLISH_ALL to measure what the reranker is worth.
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top).
    # =========================================================================
    "ENGLISH_ALL_NO_RERANK": {
        "explanation": (
            "Normalize queries to English and search with vector, BM25, graph and "
            "regex, without extra legs or WordNet. Disable reranking, low-score "
            "fallback and low-recall rescue; grounding remains enabled."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": False,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": False,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": False,
        "run_low_recall_rescue": False,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_VECTOR  - classic dense-retrieval baseline
    # Vector-only local retrieval with alternates and extra legs disabled.
    # Reranking, fallback, rescue and grounding are enabled.
    # Compare with ENGLISH_ALL to measure what the hybrid (keyword/graph/regex)
    # retrievers add; compare with ENGLISH_BM25 for dense vs. sparse.
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top).
    # =========================================================================
    "ENGLISH_VECTOR": {
        "explanation": (
            "Normalize queries to English and enable splitting and vector retrieval "
            "only, without vector alternates or extra legs. Reranking, fallback, "
            "rescue and grounding are enabled."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": False,
        "translate_indexed_queries": False,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": False,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_hyde": False,
        "run_vector": True,
        "run_bm25": False,
        "run_graph": False,
        "run_regex": False,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ENGLISH_BM25  - classic keyword baseline
    # BM25-only local retrieval with indexed shaping and translation enabled.
    # No extra legs; reranking, fallback, rescue and grounding are enabled.
    # Compare with ENGLISH_VECTOR for keyword vs. semantic search.
    # Multilingual: set retrieval_language=native (see MAKING A FLOW
    # MULTILINGUAL at the top).
    # =========================================================================
    "ENGLISH_BM25": {
        "explanation": (
            "Normalize queries to English and enable splitting and BM25 retrieval "
            "only. Shape and translate indexed queries per language bucket, without "
            "WordNet or extra legs. Enable reranking, fallback, rescue and grounding."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": False,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_hyde": False,
        "run_vector": False,
        "run_bm25": True,
        "run_graph": False,
        "run_regex": False,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # ORIGINAL_VECTOR  (formerly ORIGINAL_LANGUAGE_VECTOR_ONLY)
    # Selects ORIGINAL_QUERY for vector retrieval without alternates; when
    # splitting is enabled local retrieval instead uses normalized split
    # questions. Reranking selects REWRITTEN_QUERY.
    # Differs from ENGLISH_VECTOR only in main_retrieval_query_source.
    # =========================================================================
    "ORIGINAL_VECTOR": {
        "explanation": (
            "Select ORIGINAL_QUERY for vector-only retrieval without alternates or "
            "extra legs. With splitting enabled, local retrieval uses normalized "
            "information questions instead. English normalization, reranking, "
            "fallback, rescue and grounding are enabled."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "ORIGINAL_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": False,
        "use_original_language_vector": False,
        "shape_indexed_queries": False,
        "translate_indexed_queries": False,
        "expand_indexed_queries_with_synonyms": False,
        "use_vector_alternates": False,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_hyde": False,
        "run_vector": True,
        "run_bm25": False,
        "run_graph": False,
        "run_regex": False,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
    # =========================================================================
    # MONSTER - all compatible flow switches, with runtime gates preserved.
    # English normalization makes WordNet useful for non-English requests too.
    # =========================================================================
    "MONSTER": {
        "explanation": (
            "Normalize queries to English; enable splitting, reference resolution "
            "and rewriting according to the active rewrite mode. Search with vector, "
            "HyDE, BM25, graph and regex. Enable secondary and original-language "
            "legs, eligible vector alternates, indexed query shaping, translation "
            "and English WordNet expansion. Enable reranking, low-score fallback, "
            "low-recall rescue, grounding and both confidence modes. Runtime gates "
            "still suppress duplicate legs, alternates after splitting or reference "
            "decisions, and rescue when fallback fires. Expect extra model calls "
            "and retrieval latency."
        ),
        "retrieval_language": "english",
        "main_retrieval_query_source": "REWRITTEN_QUERY",
        "secondary_guardrail_query_source": "TRANSLATED_QUERY",
        "use_secondary_query": True,
        "use_original_language_vector": True,
        "shape_indexed_queries": True,
        "translate_indexed_queries": True,
        "expand_indexed_queries_with_synonyms": True,
        "use_vector_alternates": True,
        "use_query_rewrite": True,
        "use_keyword_action_splitter": True,
        "use_pronoun_substitution": True,
        "run_vector": True,
        "run_hyde": True,
        "run_bm25": True,
        "run_graph": True,
        "run_regex": True,
        "run_rerank": True,
        "reranking_query_source": "REWRITTEN_QUERY",
        "run_low_score_fallback": True,
        "run_low_recall_rescue": True,
        "run_grounding": True,
        "confidence_evaluation": "both",
    },
}
