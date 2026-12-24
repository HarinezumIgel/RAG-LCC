# Query Output Example

## Historical confidence display

This transcript predates the confidence metric rename and the query-naming refactor.
The current names are `C_heuristic`, `C_top_score`, `C_slot_utilization`,
`C_local_share`, `slot_utilization`, and `selected_chunks`; the formula is unchanged.
Flow selector and LangDrift
labels shown below use the former names; see [Query names and flow roles](ARCHITECTURE.md#query-names-and-flow-roles) for current names.

Please note that the **actual output includes more colors**; copying and pasting from the VS Code terminal may reduce it.

First query at debug level **Grounding**, showing the retrieved chunks and the grounding.

Second query at debug level **Standard**.

You can choose between 18 debug levels to gain insights in the pipeline.

```text
(.venv) PS D:\RAG-LCC> python .\src\Apps\RagChat.py
🔵 Config path                    Checking configured filesystem path slots (root guard + presence check).
🔵 Config path                    For file-like slots, present means the containing directory exists.
🔵 Config path                    DOC_DIR                                                -> D:\RAG-LCC\TestDocs                       present                 : YES
🔵 Config path                    LOG_FILE                                               -> D:\RAG-LCC\compliance.log                 present (containing dir): YES
🔵 Config path                    _ABSOLUTE_PATH                                         -> D:\RAG-LCC                                present                 : YES
🔵 Config path                    _EXCLUSIONS_DIR                                        -> D:\RAG-LCC\Exclusions                     present                 : YES
🔵 Config path                    _HF_HOME                                               -> C:\Users\pfm\.cache                       present                 : YES
🔵 Config path                    _HF_HUB_CACHE                                          -> C:\Users\pfm\.cache\.hf-cache             present                 : YES
🔵 Config path                    _LOG_DIRECTORY                                         -> D:\RAG-LCC\logs\RAGChat                   present (containing dir): YES
🔵 Config path                    _CHROMA_DB_DIR                                         -> D:\RAG-LCC\chromadb\docs                  present                 : YES
🔵 Config path                    _BM25_INDEX.BM25_INDEX_DIR                             -> D:\RAG-LCC\chromadb\bm25                  present                 : YES
🔵 Config path                    _GRAPH_INDEX.GRAPH_INDEX_DIR                           -> D:\RAG-LCC\chromadb\graph                 present                 : YES
🔵 Config path                    _REGEX_INDEX.REGEX_INDEX_DIR                           -> D:\RAG-LCC\chromadb\regex                 present                 : YES
🔵 Config path                    _DEFAULT_CA_BUNDLE_PATH                                -> D:\RAG-LCC\certs\caddy-root.crt           present (containing dir): YES
🔵 Config path                    _MODELS.ollama._OLLAMA.CONNECTION.HTTPS.CA_BUNDLE_PATH -> D:\RAG-LCC\certs\caddy-root.crt           present (containing dir): YES
🔵 Config path                    _MODELS.vllm._VLLM.CONNECTION.HTTPS.CA_BUNDLE_PATH     -> D:\RAG-LCC\certs\caddy-root.crt           present (containing dir): YES
🔵 Config path                    _INTENT_FILTER_LOG                                     -> D:\RAG-LCC\logs\RAGChat\intent_filter.log present (containing dir): YES
🔵 Config path                    _QUERY_LOG                                             -> D:\RAG-LCC\logs\RAGChat\queries.log       present (containing dir): YES
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3


🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔
🦔                                                                      🦔
🦔                 HarinezumIgel RAGChat                                🦔
🦔          An **experimental** lab environment                         🦔
🦔           to test settings and filter chains                         🦔
🦔              Version v0.6/1760 2026-12-23                            🦔
🦔                                                                      🦔
🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔


🔵 Environment variable           HF_HUB_OFFLINE=0
🔵 Environment variable           HF_DATASETS_OFFLINE=1
🔵 Environment variable           TRANSFORMERS_OFFLINE=1
🔵 Environment variable           LICENSE_DOWNLOAD=0
🔵 Environment variable           RAG_LCC_NW_TRACE=0
🔵 Environment variable           RAG_LCC_STACK_TRACE=1
🔵 Environment variable           ARGOS_MODEL_PROVIDER=OPENNMT
🔵 Environment variable           HF_HUB_DISABLE_PROGRESS_BARS=0
🔵 Environment variable           WEB_SEARCH_MODE=1
🔵 Environment variable           SERVE_RAGCHAT_GROUNDED_DOCS=1

🟢 Outbound downloads             One or more settings allow outbound model/data downloads Set the relevant offline flags if you want to prevent network access.
🟡 Web search                     Web search is ENABLED (WEB_SEARCH_MODE="1"). User queries may be sent to the internet. Review LEGAL.md § Web Search
↳                                 and SECURITY.md before deploying.


🔵 VLLM                           Access to vLLM OpenAI-compatible Provider is enabled. https://192.168.100.50:4443/v1/chat/completions streaming: False
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 HF cache                       HF home: C:\Users\pfm\.cache HF hub cache: C:\Users\pfm\.cache\.hf-cache

                                  Running RAGChat. Good luck!
↳
   ⚪ Argos Translate                Lang: Installed English                  (en   )
   ⚪ Argos Translate                Lang: Installed French                   (fr   )
   ⚪ Argos Translate                Lang: Installed German                   (de   )
   ⚪ Argos Translate                Lang: Installed Italian                  (it   )
   ⚪ Argos Translate                Lang: Installed Spanish                  (es   )
   ⚪ spaCy                          Pkg:  Installed de_core_news_sm          (de   ) German
   ⚪ spaCy                          Pkg:  Installed en_core_web_sm           (en   ) English
   ⚪ spaCy                          Pkg:  Installed es_core_news_sm          (es   ) Spanish
   ⚪ spaCy                          Pkg:  Installed fr_core_news_sm          (fr   ) French
   ⚪ spaCy                          Pkg:  Installed it_core_news_sm          (it   ) Italian

🟢 Configuration.Config_Models           No change detected in config file D:\RAG-LCC\src\Configuration\Config_Models.py
🟢 Configuration.Config_Banned_Detection No change detected in config file D:\RAG-LCC\src\Configuration\Config_Banned_Detection.py
🟢 Configuration.Config_Banned_Content   No change detected in config file D:\RAG-LCC\src\Configuration\Config_Banned_Content.py
🟢 Configuration.Config_Banned_Prompts   No change detected in config file D:\RAG-LCC\src\Configuration\Config_Banned_Prompts.py
🟢 Configuration.Config_Load_Retrievers  No change detected in config file D:\RAG-LCC\src\Configuration\Config_Load_Retrievers.py
🟢 Configuration.Config_Load_Chunkers    No change detected in config file D:\RAG-LCC\src\Configuration\Config_Load_Chunkers.py
🟢 Configuration.Config_WebSearch        No change detected in config file D:\RAG-LCC\src\Configuration\Config_WebSearch.py
🟢 Configuration.Config_Internet_Env     No change detected in config file D:\RAG-LCC\src\Configuration\Config_Internet_Env.py

🔵 License                        Checking license consent for active models: llama_guard._LLM_CHK, qwen2_5_14b_instruct._LLM, qwen2_5_7b_instruct._LLM_REWRITE_PROMPT, qwen2_5_7b_instruct._LLM_JUDGE,
↳                                 bge_m3._EMBED, bge_reranker._CROSS, vllm._VLLM
🟢 License                        All LICENSE.txt files for active models in Config_Models.py (see _MODELS) are consented
🟢 Argos License                  Consent valid for 8 configured language pair(s)
🟢 spaCy License                  Consent valid for 5 configured model(s)
🔵 HF Download                    _MODELS._EMBED: using remote vLLM model; skipping local weight download. Model licence verification remains required by Compliance.
🔵 HF Download                    _MODELS._CROSS: using remote vLLM model; skipping local weight download. Model licence verification remains required by Compliance.
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 BM25Scorer                     Initialized BM25 Scorer (algo=BM25) with 80 base phrase(s)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'qwen2_5_14b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=32768 for qwen2_5_14b_instruct via vllm adapter
🔵 TokenBudget                    Model 'qwen2_5_14b_instruct': context_limit=32768 (below cap 32768 — using detected value)
🔵 vLLM                           Using vLLM cross-encoder 'bge-reranker' at https://192.168.100.50:4443/v1
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Regex                          Aux-lemma cache built for 5 active language(s)
→ Loaded defaults for 'DEFAULT':

  ▶ Chat settings
    ▶ Debug                 : debug_level=3000  debug_mode='le'
    ▶ Chat Context          : use_chat_context=True  history_keep=10  history_prune=5
    ▶ Query Rewrite         : query_rewrite='salient_fallback'  rewrite_context=3
    ▶ Referent Resolution   : referent_confidence_threshold=0.75  referent_ambiguity_margin=0.05
    ▶ Talk with             : collection='Test_embedder_bge_m3'  chat_name='MyFirstChat'
    ▶ File Input            : file=None  path=None  metadata=None  file_cap=15
    ▶ Visual                : mark_text=True
    ▶ Response              : preferred_response_language=None

  ▶ Summarize settings
    ▶ Summary               : summary_length='medium'  summary_temperature=0.3  chunk_overlap=5

  ▶ Retrieval settings
    ▶ Retrieval strategy    : retrieval strategy='DEFAULT'
    ▶ Strategy overrides    :
    ▶ LLM                   : temperature=0.1  top_p=0.92  top_k=40
    ▶ Retriever tuning      : fetch_k=100  context_chunks=50  threshold=0.5
    ▶ Retriever weights     : vector_weight=1.0  hyde_weight=1.0  bm25_weight=1.0  graph_weight=1.0  regex_weight=1.0  web_weight=0.5
    ▶ Context/session       : file_cap=15  use_chat_context=True  history_keep=10  history_prune=5  rewrite_context=3
    ▶ Output                : max_output_tokens='14366'  context_size='32768'  terminal_line_size=200
    ▶ API passthrough       : extraOllamaOptions=None  ollamaTopLevelParams=None
    ▶ Web                   : web_search='local_only'  fetch_page_content='snippets only'  web_fetch_k=10  bm25_pre_filter=0.1  cosine_pre_filter=0.3  web_rerank_threshold=0.5

  ▶ Orchestration settings
    ▶ Orchestration strategy: orchestrator_flow='NATIVE_ALL'  flow_visualizer=True
    ▶ Orchestrator overrides:
    ▶ Confidence            : confidence_evaluation='both'
    ▶ Flow selectors        : main_retrieval_query_source=None  secondary_guardrail_query_source=None  reranking_query_source=None  retrieval_language=None  rerank=None
    ▶ Flow stages           : secondary_query=None  per_language_indexed_query=None  indexed_translate=None  indexed_wordnet=None  orig_lang_vector=None  vector_alternates=None  indexed_queries_alternatives=True
    ▶ Flow retrievers       : vector=None  hyde=None  bm25=None  graph=None  regex=None
    ▶ Flow runtime          : query_rewrite='salient_fallback'  keyword_action_splitter=None  pronoun_subst=None  low_score_fallback=None  rerank_low_score_fallback=True  low_recall_rescue=None  grounding=None

🔵 Masker                         Loaded _MASKING_REGEXES from configuration
🟢 Banned Word Check              *** Banned word check status by stage and algorithm:
🟢 Banned Word Check              - PROMPT_CHECK  : Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Prompt Check: ✅
🟢 Banned Word Check              - PIPELINE_CHECK: Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Pipeline Check: ✅
🟢 Banned Word Check              - MASKING       : ✅ applied on final result

🟢 Banned Words                   ✅ Current banned words: 80
🟢 Masking regexes                ✅ Current masking regexes: 23
Sleeping for 1 seconds .
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 VLLM                           VLLM is reachable on: https://192.168.100.50:4443/v1/models streaming: False
🟢 GPU                            GPU is available
🔵 GPU                            Number of GPUs: 1
🔵 GPU                            GPU Name: Tesla T4
   -                              ----------------------
🔵 LLM for prompt compliance      llama_guard3_8b (Built with Meta Llama 3.)
🔵 LLM for prompt compliance      Llama Guard 3 is licensed under the Llama 3.1 Community License Agreement, Copyright © Meta Platforms, Inc. All Rights Reserved.
🔵 LLM for user chat              LLM: Qwen2.5-14B-Instruct is licensed under the Apache License, Version 2.0.
🔵 LLM for user chat              qwen2_5_14b_instruct (LLM: Qwen2.5 14B Instruct)
Chat with your documents


  ▶ Chat settings
    ▶ Debug                 : debug_level=3000  debug_mode='le'
    ▶ Chat Context          : use_chat_context=True  history_keep=10  history_prune=5
    ▶ Query Rewrite         : query_rewrite='salient_fallback'  rewrite_context=3
    ▶ Referent Resolution   : referent_confidence_threshold=0.75  referent_ambiguity_margin=0.05
    ▶ Talk with             : collection='Test_embedder_bge_m3'  chat_name='MyFirstChat'
    ▶ File Input            : file=None  path=None  metadata=None  file_cap=15
    ▶ Visual                : mark_text=True
    ▶ Response              : preferred_response_language=None

  ▶ Summarize settings
    ▶ Summary               : summary_length='medium'  summary_temperature=0.3  chunk_overlap=5

  ▶ Retrieval settings
    ▶ Retrieval strategy    : retrieval strategy='DEFAULT'
    ▶ Strategy overrides    :
    ▶ LLM                   : temperature=0.1  top_p=0.92  top_k=40
    ▶ Retriever tuning      : fetch_k=100  context_chunks=50  threshold=0.5
    ▶ Retriever weights     : vector_weight=1.0  hyde_weight=1.0  bm25_weight=1.0  graph_weight=1.0  regex_weight=1.0  web_weight=0.5
    ▶ Context/session       : file_cap=15  use_chat_context=True  history_keep=10  history_prune=5  rewrite_context=3
    ▶ Output                : max_output_tokens='14366'  context_size='32768'  terminal_line_size=200
    ▶ API passthrough       : extraOllamaOptions=None  ollamaTopLevelParams=None
    ▶ Web                   : web_search='local_only'  fetch_page_content='snippets only'  web_fetch_k=10  bm25_pre_filter=0.1  cosine_pre_filter=0.3  web_rerank_threshold=0.5

  ▶ Orchestration settings
    ▶ Orchestration strategy: orchestrator_flow='NATIVE_ALL'  flow_visualizer=True
    ▶ Orchestrator overrides:
    ▶ Confidence            : confidence_evaluation='both'
    ▶ Flow selectors        : main_retrieval_query_source='REWRITTEN_QUERY'  secondary_guardrail_query_source='TRANSLATED_QUERY'  reranking_query_source='REWRITTEN_QUERY'  retrieval_language='NATIVE'  rerank=True
    ▶ Flow stages           : secondary_query=False  per_language_indexed_query=True  indexed_translate=True  indexed_wordnet=False  orig_lang_vector=False  vector_alternates=True  indexed_queries_alternatives=True
    ▶ Flow retrievers       : vector=True  hyde=False  bm25=True  graph=True  regex=True
    ▶ Flow runtime          : query_rewrite='salient_fallback'  keyword_action_splitter=True  pronoun_subst=True  low_score_fallback=True  rerank_low_score_fallback=True  low_recall_rescue=True  grounding=True

help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
flow: show the current flow  ·  clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>  flow:

🔵 Flow                           Flow NATIVE_ALL: ✓ scheduled if reached; ? conditional; – off
🔵 Flow                           Control: = row reuses its controls; + adds controls (unqualified names use the last source).
🔵 Flow                           Step                                                | Status                                        | Control
🔵 Flow                           [F01] Prepare turn                                  | ✓ scheduled                                   | –
🔵 Flow                           [F02] Detect input language                         | ✓ scheduled                                   | –
🔵 Flow                           [F03] Resolve references                            | ? conditional: if rewrite mode is eligible    | session: query_rewrite
🔵 Flow                           [F04] Split request                                 | ✓ scheduled                                   | session: keyword_action_splitter
🔵 Flow                           For each question (if split; otherwise once):
🔵 Flow                               [F05] * Translate input query                   | ? conditional: if needed                      | session: retrieval_language
🔵 Flow                               [F06] * Contextual query rewrite                | ? conditional: if eligible                    | = F03
🔵 Flow                               [F07] * Retry native-language rewrite           | ? conditional: if needed                      | = F03
🔵 Flow                               [F15] * Translate rewritten query               | ? conditional: if needed                      | = F05
🔵 Flow                           [F08] Generate alternate queries                    | – off: alternates disabled for split requests | config: _MULTI_QUERY.enabled; session: keyword_action_splitter
🔵 Flow                           For each final query:
🔵 Flow                               [F09] * Query compliance filter chain           | ✓ scheduled                                   | –
🔵 Flow                               [F10] * Query guard model                       | ✓ scheduled                                   | –
🔵 Flow                               [F11] * Service intent check                    | ? conditional: service only                   | –
🔵 Flow                               [F12] * Pronoun-resolution gate                 | ✓ scheduled                                   | –
🔵 Flow                               [F13] * Local intent check                      | ✓ scheduled                                   | –
🔵 Flow                           [F14] Select vector store                           | ✓ scheduled                                   | –
🔵 Flow                           For each question (if split; otherwise once):
🔵 Flow                               For each indexed language (xy), before local searches:
🔵 Flow                                   [F20] * main Indexed WordNet expansion      | – off: disabled by flow or session            | session: indexed_wordnet, per_language_indexed_query
🔵 Flow                                   [F20] * secondary Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main + secondary_query
🔵 Flow                                   [F20] * alternate Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main + keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F20] * keyword Indexed WordNet expansion   | – off: disabled by flow or session            | = F20/main + keyword_action_splitter
🔵 Flow                                   [F21] * main Indexed query translation      | ? conditional: if needed                      | session: indexed_translate, per_language_indexed_query
🔵 Flow                                   [F21] * secondary Indexed query translation | – off: secondary query disabled               | = F21/main + secondary_query
🔵 Flow                                   [F21] * alternate Indexed query translation | – off: alternates disabled for split requests | = F21/main + keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F21] * keyword Indexed query translation   | ? conditional: if needed                      | = F21/main + keyword_action_splitter
🔵 Flow                               [F22] * main Vector search                      | ✓ scheduled                                   | session: vector, vector_weight
🔵 Flow                               [F22] * secondary Vector search                 | – off: secondary query disabled               | = F22/main + secondary_query
🔵 Flow                               [F22] * alternate Vector search                 | – off: alternates disabled for split requests | = F22/main + vector_alternates, keyword_action_splitter
🔵 Flow                               [F22] * original Vector search                  | – off: original query disabled                | = F22/main + orig_lang_vector
🔵 Flow                               For each BM25 language and query variant (xy):
🔵 Flow                                   [F23] * main BM25 search                    | ? conditional: per language / query           | session: bm25, bm25_weight
🔵 Flow                                   [F23] * secondary BM25 search               | – off: secondary query disabled               | = F23/main + secondary_query
🔵 Flow                                   [F23] * alternate BM25 search               | – off: alternates disabled for split requests | = F23/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F23] * original BM25 search                | – off: original query disabled                | = F23/main + orig_lang_vector
🔵 Flow                                   [F23] * keyword BM25 search                 | ? conditional: per language / query           | = F23/main + keyword_action_splitter
🔵 Flow                               For each Graph/Regex language and query variant (xy):
🔵 Flow                                   [F24] * main Graph search                   | ? conditional: per language / query           | session: graph, graph_weight
🔵 Flow                                   [F24] * secondary Graph search              | – off: secondary query disabled               | = F24/main + secondary_query
🔵 Flow                                   [F24] * alternate Graph search              | – off: alternates disabled for split requests | = F24/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F24] * original Graph search               | – off: original query disabled                | = F24/main + orig_lang_vector
🔵 Flow                                   [F25] * main Regex search                   | ? conditional: per language / query           | session: regex, regex_weight
🔵 Flow                                   [F25] * secondary Regex search              | – off: secondary query disabled               | = F25/main + secondary_query
🔵 Flow                                   [F25] * alternate Regex search              | – off: alternates disabled for split requests | = F25/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F25] * original Regex search               | – off: original query disabled                | = F25/main + orig_lang_vector
🔵 Flow                               [F26] * Vector Fuse main and secondary results  | – off: disabled by flow or session            | session: secondary_query, vector, vector_weight
🔵 Flow                               [F26] * BM25 Fuse main and secondary results    | – off: disabled by flow or session            | session: secondary_query, bm25, bm25_weight
🔵 Flow                               [F26] * Graph Fuse main and secondary results   | – off: disabled by flow or session            | session: secondary_query, graph, graph_weight
🔵 Flow                               [F26] * Regex Fuse main and secondary results   | – off: disabled by flow or session            | session: secondary_query, regex, regex_weight
🔵 Flow                               [F27] * Vector Merge original-query results     | – off: disabled by flow or session            | session: orig_lang_vector, vector, vector_weight
🔵 Flow                               [F27] * indexed Merge original-query results    | – off: disabled by flow or session            | session: orig_lang_vector, bm25, graph, regex
🔵 Flow                               [F28] * Merge indexed alternate variants        | – off: indexed alternates disabled            | session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                           [F29] Merge split-question results                  | ? conditional: if split                       | = F04
🔵 Flow                           [F30] Generate hypothetical passage                 | – off: disabled by flow or session            | session: hyde, hyde_weight
🔵 Flow                               [F31] primary HyDE vector search                | – off: disabled by flow or session            | = F30
🔵 Flow                               For each additional HyDE language (xy):
🔵 Flow                                   [F32] * Translate hypothetical passage      | – off: disabled by flow or session            | = F30 + indexed_translate, per_language_indexed_query
🔵 Flow                                   [F31] * translated HyDE vector search       | – off: disabled by flow or session            | = F30 + session: indexed_translate, per_language_indexed_query
🔵 Flow                               [F33] Merge HyDE variants                       | – off: disabled by flow or session            | = F30
🔵 Flow                           [F34] Web search                                    | – off: web search disabled                    | session: web_search; env: WEB_SEARCH_MODE
🔵 Flow                               [F35] Web BM25 prefilter                        | – off: web search disabled                    | config: _WEB_SEARCH.bm25_pre_filter
🔵 Flow                               [F36] Web cosine prefilter                      | – off: web search disabled                    | config: _WEB_SEARCH.cosine_pre_filter
🔵 Flow                           [F40] overall Local candidate fusion                | ? conditional                                 | –
🔵 Flow                           [F40] * per-language Local candidate fusion         | ? conditional                                 | session: rerank
🔵 Flow                           [F47] Cap local candidates                          | ? conditional                                 | –
🔵 Flow                           [F48] Append web candidates                         | – off: web search disabled                    | = F34
🔵 Flow                           [F41] Chunk deduplication                           | ? conditional: if enabled and candidates      | config: _CHUNK_DEDUP.enabled
🔵 Flow                           [F42] Reranking                                     | ✓ scheduled                                   | session: rerank
🔵 Flow                           [F45] Chunk selection                               | ✓ scheduled                                   | –
🔵 Flow                               [F43] Low-score fallback                        | ? conditional: if threshold conditions hold   | session: low_score_fallback, rerank, rerank_low_score_fallback
🔵 Flow                               [F44] Low-recall rescue                         | ? conditional: if eligible                    | session: low_recall_rescue, rerank
🔵 Flow                           [F46] Build context                                 | ✓ scheduled                                   | –
🔵 Flow                               [F49] Compute retrieval confidence              | ✓ scheduled                                   | –
🔵 Flow                           [F50] Generate answer                               | ? conditional                                 | –
🔵 Flow                           [F51] Answer compliance                             | ? conditional                                 | –
🔵 Flow                           [F52] Verify grounding                              | ? conditional: if mark_text and eligible      | session: grounding, mark_text
🔵 Flow                           [F55] LLM answer-text review                        | ? conditional: if enabled                     | session: confidence_evaluation
🔵 Flow                           [F53] Heuristic diagnostics                         | ? conditional: if enabled                     | = F55
🔵 Flow                           [F54] Mark answer evidence                          | ? conditional: if eligible                    | = F52
🔵 Flow                           [F56] Mark source documents                         | ? conditional: if eligible                    | = F52
help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
flow: show the current flow  ·  clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>  where do hedgehogs live?

🔵 Retrieval Orchestration        Chosen orchestration flow: NATIVE_ALL
🔵 Orchestration Flow             ----------------------------------------------------
↳                                 NATIVE_ALL baseline: Keep query normalization in the user's language; enable splitting and reference resolution and rewriting according to the active rewrite mode.
↳                                 Search with vector, BM25, graph and regex; vector alternates are enabled when eligible. Shape and translate indexed queries per language bucket without WordNet. No
↳                                 secondary or original-language leg. Enable reranking against the rewritten query, fallback, rescue and grounding.
↳                                 Session overrides and runtime gates may change what runs.
↳                                 ----------------------------------------------------
🔵 Retrieval Orchestration        start retrieval turn
🔵 Retrieval Orchestration        prepare session context
🔵 Flow                           Flow NATIVE_ALL: ✓ scheduled if reached; ? conditional; – off
🔵 Flow                           Control: = row reuses its controls; + adds controls (unqualified names use the last source).
🔵 Flow                           Step                                                | Status                                        | Control
🔵 Flow                           [F01] Prepare turn                                  | ✓ scheduled                                   | –
🔵 Flow                           [F02] Detect input language                         | ✓ scheduled                                   | –
🔵 Flow                           [F03] Resolve references                            | ? conditional: if rewrite mode is eligible    | session: query_rewrite
🔵 Flow                           [F04] Split request                                 | ✓ scheduled                                   | session: keyword_action_splitter
🔵 Flow                           For each question (if split; otherwise once):
🔵 Flow                               [F05] * Translate input query                   | ? conditional: if needed                      | session: retrieval_language
🔵 Flow                               [F06] * Contextual query rewrite                | ? conditional: if eligible                    | = F03
🔵 Flow                               [F07] * Retry native-language rewrite           | ? conditional: if needed                      | = F03
🔵 Flow                               [F15] * Translate rewritten query               | ? conditional: if needed                      | = F05
🔵 Flow                           [F08] Generate alternate queries                    | – off: alternates disabled for split requests | config: _MULTI_QUERY.enabled; session: keyword_action_splitter
🔵 Flow                           For each final query:
🔵 Flow                               [F09] * Query compliance filter chain           | ✓ scheduled                                   | –
🔵 Flow                               [F10] * Query guard model                       | ✓ scheduled                                   | –
🔵 Flow                               [F11] * Service intent check                    | ? conditional: service only                   | –
🔵 Flow                               [F12] * Pronoun-resolution gate                 | ✓ scheduled                                   | –
🔵 Flow                               [F13] * Local intent check                      | ✓ scheduled                                   | –
🔵 Flow                           [F14] Select vector store                           | ✓ scheduled                                   | –
🔵 Flow                           For each question (if split; otherwise once):
🔵 Flow                               For each indexed language (xy), before local searches:
🔵 Flow                                   [F20] * main Indexed WordNet expansion      | – off: disabled by flow or session            | session: indexed_wordnet, per_language_indexed_query
🔵 Flow                                   [F20] * secondary Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main + secondary_query
🔵 Flow                                   [F20] * alternate Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main + keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F20] * keyword Indexed WordNet expansion   | – off: disabled by flow or session            | = F20/main + keyword_action_splitter
🔵 Flow                                   [F21] * main Indexed query translation      | ? conditional: if needed                      | session: indexed_translate, per_language_indexed_query
🔵 Flow                                   [F21] * secondary Indexed query translation | – off: secondary query disabled               | = F21/main + secondary_query
🔵 Flow                                   [F21] * alternate Indexed query translation | – off: alternates disabled for split requests | = F21/main + keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F21] * keyword Indexed query translation   | ? conditional: if needed                      | = F21/main + keyword_action_splitter
🔵 Flow                               [F22] * main Vector search                      | ✓ scheduled                                   | session: vector, vector_weight
🔵 Flow                               [F22] * secondary Vector search                 | – off: secondary query disabled               | = F22/main + secondary_query
🔵 Flow                               [F22] * alternate Vector search                 | – off: alternates disabled for split requests | = F22/main + vector_alternates, keyword_action_splitter
🔵 Flow                               [F22] * original Vector search                  | – off: original query disabled                | = F22/main + orig_lang_vector
🔵 Flow                               For each BM25 language and query variant (xy):
🔵 Flow                                   [F23] * main BM25 search                    | ? conditional: per language / query           | session: bm25, bm25_weight
🔵 Flow                                   [F23] * secondary BM25 search               | – off: secondary query disabled               | = F23/main + secondary_query
🔵 Flow                                   [F23] * alternate BM25 search               | – off: alternates disabled for split requests | = F23/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F23] * original BM25 search                | – off: original query disabled                | = F23/main + orig_lang_vector
🔵 Flow                                   [F23] * keyword BM25 search                 | ? conditional: per language / query           | = F23/main + keyword_action_splitter
🔵 Flow                               For each Graph/Regex language and query variant (xy):
🔵 Flow                                   [F24] * main Graph search                   | ? conditional: per language / query           | session: graph, graph_weight
🔵 Flow                                   [F24] * secondary Graph search              | – off: secondary query disabled               | = F24/main + secondary_query
🔵 Flow                                   [F24] * alternate Graph search              | – off: alternates disabled for split requests | = F24/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F24] * original Graph search               | – off: original query disabled                | = F24/main + orig_lang_vector
🔵 Flow                                   [F25] * main Regex search                   | ? conditional: per language / query           | session: regex, regex_weight
🔵 Flow                                   [F25] * secondary Regex search              | – off: secondary query disabled               | = F25/main + secondary_query
🔵 Flow                                   [F25] * alternate Regex search              | – off: alternates disabled for split requests | = F25/main + session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                                   [F25] * original Regex search               | – off: original query disabled                | = F25/main + orig_lang_vector
🔵 Flow                               [F26] * Vector Fuse main and secondary results  | – off: disabled by flow or session            | session: secondary_query, vector, vector_weight
🔵 Flow                               [F26] * BM25 Fuse main and secondary results    | – off: disabled by flow or session            | session: secondary_query, bm25, bm25_weight
🔵 Flow                               [F26] * Graph Fuse main and secondary results   | – off: disabled by flow or session            | session: secondary_query, graph, graph_weight
🔵 Flow                               [F26] * Regex Fuse main and secondary results   | – off: disabled by flow or session            | session: secondary_query, regex, regex_weight
🔵 Flow                               [F27] * Vector Merge original-query results     | – off: disabled by flow or session            | session: orig_lang_vector, vector, vector_weight
🔵 Flow                               [F27] * indexed Merge original-query results    | – off: disabled by flow or session            | session: orig_lang_vector, bm25, graph, regex
🔵 Flow                               [F28] * Merge indexed alternate variants        | – off: indexed alternates disabled            | session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives
🔵 Flow                           [F29] Merge split-question results                  | ? conditional: if split                       | = F04
🔵 Flow                           [F30] Generate hypothetical passage                 | – off: disabled by flow or session            | session: hyde, hyde_weight
🔵 Flow                               [F31] primary HyDE vector search                | – off: disabled by flow or session            | = F30
🔵 Flow                               For each additional HyDE language (xy):
🔵 Flow                                   [F32] * Translate hypothetical passage      | – off: disabled by flow or session            | = F30 + indexed_translate, per_language_indexed_query
🔵 Flow                                   [F31] * translated HyDE vector search       | – off: disabled by flow or session            | = F30 + session: indexed_translate, per_language_indexed_query
🔵 Flow                               [F33] Merge HyDE variants                       | – off: disabled by flow or session            | = F30
🔵 Flow                           [F34] Web search                                    | – off: web search disabled                    | session: web_search; env: WEB_SEARCH_MODE
🔵 Flow                               [F35] Web BM25 prefilter                        | – off: web search disabled                    | config: _WEB_SEARCH.bm25_pre_filter
🔵 Flow                               [F36] Web cosine prefilter                      | – off: web search disabled                    | config: _WEB_SEARCH.cosine_pre_filter
🔵 Flow                           [F40] overall Local candidate fusion                | ? conditional                                 | –
🔵 Flow                           [F40] * per-language Local candidate fusion         | ? conditional                                 | session: rerank
🔵 Flow                           [F47] Cap local candidates                          | ? conditional                                 | –
🔵 Flow                           [F48] Append web candidates                         | – off: web search disabled                    | = F34
🔵 Flow                           [F41] Chunk deduplication                           | ? conditional: if enabled and candidates      | config: _CHUNK_DEDUP.enabled
🔵 Flow                           [F42] Reranking                                     | ✓ scheduled                                   | session: rerank
🔵 Flow                           [F45] Chunk selection                               | ✓ scheduled                                   | –
🔵 Flow                               [F43] Low-score fallback                        | ? conditional: if threshold conditions hold   | session: low_score_fallback, rerank, rerank_low_score_fallback
🔵 Flow                               [F44] Low-recall rescue                         | ? conditional: if eligible                    | session: low_recall_rescue, rerank
🔵 Flow                           [F46] Build context                                 | ✓ scheduled                                   | –
🔵 Flow                               [F49] Compute retrieval confidence              | ✓ scheduled                                   | –
🔵 Flow                           [F50] Generate answer                               | ? conditional                                 | –
🔵 Flow                           [F51] Answer compliance                             | ? conditional                                 | –
🔵 Flow                           [F52] Verify grounding                              | ? conditional: if mark_text and eligible      | session: grounding, mark_text
🔵 Flow                           [F55] LLM answer-text review                        | ? conditional: if enabled                     | session: confidence_evaluation
🔵 Flow                           [F53] Heuristic diagnostics                         | ? conditional: if enabled                     | = F55
🔵 Flow                           [F54] Mark answer evidence                          | ? conditional: if eligible                    | = F52
🔵 Flow                           [F56] Mark source documents                         | ? conditional: if eligible                    | = F52
🔵 Retrieval Orchestration        normalize user query
🔵 Flow                           [F01] Prepare turn: started
🔵 UserQuery                      Original user query: 'where do hedgehogs live?'
   ⚪ QueryRewrite                   Rewrite mode=salient_fallback: run deterministic referent resolution before splitting.
🔵 Flow                           [F02] Detect input language: started
🔵 LangDetect                     Detected language: English (en) — confidence: 23% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (raw_user_query): LOW (confidence: 23%, threshold: 86%)
   ⚪ QueryRewrite                   Original query: 'where do hedgehogs live?'
   ↳                                 spaCy analysis (english):
   ↳                                 'where':     POS=SCONJ TAG=WRB DEP=advmod MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux    MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'hedgehogs': POS=NOUN  TAG=NNS DEP=nsubj  MORPH=Number=Plur
   ↳                                 'live':      POS=ADV   TAG=RB  DEP=ROOT   MORPH=
   ↳                                 '?':         POS=PUNCT TAG=.   DEP=punct  MORPH=PunctType=Peri
   ⚪ QueryRewrite                   Technical identifier detection: identified=False; matches=[]; query='where do hedgehogs live?'
🔵 Flow                           [F03] Resolve references: started
   ⚪ QueryRewrite                   Referent resolution: not_needed  mode=salient_fallback  fallback=not_needed  sources=0  history_allowed=True  skipped_turns=0  threshold=0.75  margin=0.05
   ↳                                 input='where do hedgehogs live?'  output='where do hedgehogs live?'  use_chat_context=True  force_skip_rewrite=False  enable_query_rewrite=True
   ↳                                 enable_pronoun_substitution=True
   ↳                                 History annotations: cached_turns=[], reparsed_turns=[], skipped_turns=[], cached_mentions=0
   ↳                                 References: none
🔵 Flow                           [F02] Detect input language: started
🔵 Flow                           [F04] Split request: started
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'qwen2_5_7b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=8192 for qwen2_5_7b_instruct via vllm adapter
🔵 TokenBudget                    Model 'qwen2_5_7b_instruct': context_limit=8192 (below cap 32768 — using detected value)
🔵 TokenBudget                    Authoritative budget=2048 vs caller estimate=1024; using authoritative value
🔵 TokenBudget                    [qwen2_5_7b_instruct] num_ctx=8192 prompt≈2471 → num_predict=2048
🔵 Call LLM                       Stage: Keyword/action splitting
🔵 Call LLM                       Model: qwen2_5_7b_instruct prompt template: _PROMPT_KEYWORD_ACTION_SPLITTER purpose: Local retrieval decomposition
🔵 Call LLM                       options: {'temperature': 0.05, 'top_k': 10, 'top_p': 0.9, 'num_predict': 2048, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_7b_instruct took 00:01
🔵 KeywordActionSplitter          Query: Where do hedgehogs live?
↳                                 Action: (none)
   ⚪ QueryRewrite                   Self-contained request; skipping conversation history for all decomposed retrieval questions.
🔵 Flow                           [F02] Detect input language: question=1 started
   ⚪ QueryPlan                      Step 1: detected query language=english; query='Where do hedgehogs live?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='Where do hedgehogs live?'
🔵 LangDrift                      raw_query_language=english  history_rewrite_input_query='Where do hedgehogs live?'
🔵 LangDrift                      rewrite_language=english  history_rewrite_output_query='Where do hedgehogs live?'
🔵 LangDrift                      final_retrieval_query='Where do hedgehogs live?'
🔵 FinalQuery                     Final query for retrieval: 'Where do hedgehogs live?' (was: 'where do hedgehogs live?')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryRewrite                   Rewrite mode: salient_fallback
   ↳                                 Final rewritten retrieval query (before retrieval gates):
   ↳                                   1: 'Where do hedgehogs live?'
   ↳                                 Final action: (none)
🔵 QueryRewrite                   query rewrite flow:
↳                                 flow_translation_source_query='Where do hedgehogs live?'
↳                                 history_rewrite_output_query=(per-need or unavailable)
↳                                 final_retrieval_query='Where do hedgehogs live?'
↳                                 alternate_count=0
🔵 Retrieval Orchestration        language: en      apply retrieval gates
🔵 Flow                               [F09] * Query compliance filter chain: question=1 started
🔵 LangDetect                     Detected language: English (en) — confidence: 23% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 23%, threshold: 86%)
🔵 Call LLM                       Stage: Encode
🔵 Call LLM                       Model: bge-m3-embedder prompt template: None purpose: Embedding 1 text(s) via https://192.168.100.50:4443/v1/embeddings
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PROMPT_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 80 entries for language english
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 80 entries for language english
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Cache build Keybert Scorer     Built KeyBert embeddings cache with 80 entries
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
🔵 Flow                               [F10] * Query guard model: question=1 started
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'llama_guard3_8b'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=1024 for llama_guard3_8b via vllm adapter
🔵 TokenBudget                    Model 'llama_guard3_8b': context_limit=1024 (below cap 32768 — using detected value)
🔵 TokenBudget                    [llama_guard3_8b] context=1024 reserved_sys=64 prompt≈5 → max_output_tokens=64
🔵 LLM Plan                       Prompt validation: running the guard model to classify the user prompt as allow/block.
🔵 TokenBudget                    [llama_guard3_8b] num_ctx=1024 prompt≈5 → num_predict=64
🔵 Call LLM                       Stage: Check provided prompt
🔵 Call LLM                       Model: llama_guard3_8b prompt template: _PROMPT_CHECK_CHAT_LLAMA_GUARD purpose: Prompt check
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 64, 'num_ctx': 1024} streaming: False
🔵 Call LLM                       Elapsed time calling: llama_guard3_8b took 00:00
🟢 CheckPrompt                    Provided prompt is considered compliant by: llama_guard3_8b. Reason: Detected safe keywords
🔵 Flow                               [F12] * Pronoun-resolution gate: question=1 started
🔵 Flow                               [F13] * Local intent check: question=1 started
🔵 Retrieval Orchestration        Query rewrite stage                Activated                              knob=use_query_rewrite            value=on
🔵 Retrieval Orchestration        Pronoun substitution stage         Activated                              knob=use_pronoun_substitution     value=on
🔵 Retrieval Orchestration        Secondary query stage              Not activated                          knob=use_secondary_query          value=off
🔵 Retrieval Orchestration        Original-language vector stage     Not activated                          knob=use_original_language_vector value=off
🔵 Retrieval Orchestration        Indexed query shaping stage        Activated                              knob=shape_indexed_queries        value=on
🔵 Retrieval Orchestration        Indexed query translation stage    Activated                              knob=translate_indexed_queries    value=on
🔵 Retrieval Orchestration        Indexed WordNet expansion stage    Not activated                          knob=expand_indexed_queries_with_synonyms value=off
🔵 Retrieval Orchestration        Vector alternates stage            Activated                              knob=use_vector_alternates        value=on
🔵 Retrieval Orchestration        Grounding stage                    Activated                              knob=run_grounding                value=on
🔵 Retrieval Orchestration        Rerank stage                       Activated                              knob=run_rerank                   value=on
🔵 Retrieval Orchestration        Low-score fallback action          Activated                              knob=run_low_score_fallback       value=on
🔵 Retrieval Orchestration        Low-recall rescue action           Activated                              knob=run_low_recall_rescue        value=on
🔵 Retrieval Orchestration        Confidence evaluation              Activated                              knob=confidence_evaluation        value=both
🔵 Retrieval Orchestration        Local stage                        Activated                              knob=web_search                   value=local only
🔵 Retrieval Orchestration        Web stage                          Not activated                          knob=web_search                   value=local only
🔵 Retrieval Orchestration        Vector retriever stage             Activated                              knob=run_vector                   value=on
🔵 Retrieval Orchestration        BM25 retriever stage               Activated                              knob=run_bm25                     value=on
🔵 Retrieval Orchestration        Graph retriever stage              Activated                              knob=run_graph                    value=on
🔵 Retrieval Orchestration        Regex retriever stage              Activated                              knob=run_regex                    value=on
🔵 Retrieval Orchestration        HyDE retriever stage               Not activated                          knob=run_hyde                     value=off
🔵 Retrieval Orchestration        original-language vector leg: off lang=en query='Where do hedgehogs live?' reason=disabled by orchestration flow
🔵 Retrieval Orchestration        language: en      stage plan flow=NATIVE_ALL mode=ALL guardrail=off original_leg=off rewrite=on pronouns=on rerank=on low_score_fallback=on low_recall_rescue=on
↳                                 grounding=on indexed_shape=on indexed_translate=on indexed_wordnet=off alt_queries=0 retrievers=v=on,b=on,g=on,r=on
🔵 Flow                           [F14] Select vector store: started
🟢 Chroma Collection              Using Chroma DB collection Test_embedder_bge_m3
🔵 VectorStore                    Set Chroma vector store. Name: Test_embedder_bge_m3 Path: D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3
🔵 Flow                           [F14] Select vector store: completed
🔵 Retrieval Orchestration        effective stage gates: flow=NATIVE_ALL mode=ALL web_mode=local_only local_stage=on web_stage=off
🔵 Retrieval Orchestration        language: en      retrieve local candidates mode=ALL
   ⚪ KeywordActionSplitter          Local query_id=0: 'Where do hedgehogs live?'
🔵 Retrieval Orchestration        discovered corpus language buckets: [de, en] active config buckets: [de, en, es, fr, it]
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Flow                                   [F21] * main Indexed query translation: question=1 started Lang=de
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'Where do hedgehogs live?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'Where do hedgehogs live?'
🔵 Flow                               [F22] * main Vector search: question=1 started
🔵 Flow                               [F22] * main Vector search: question=1 completed hits=88
   ⚪ Chroma                         Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance      Retrievers   File                                      Chunk ID
   ⚪ Chroma                         --------------------------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.6888     0.3112    0.3112  [V - - - - -]    Hedgehogs.pdf                             4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Chroma                              2        0.6844     0.3156    0.3156  [V - - - - -]    Hedgehogs.pdf                             fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Chroma                              3        0.6225     0.3775    0.3775  [V - - - - -]    Hedgehogs.pdf                             8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Chroma                              4        0.6035     0.3965    0.3965  [V - - - - -]    Hedgehogs.pdf                             5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Chroma                              5        0.6019     0.3981    0.3981  [V - - - - -]    Hedgehogs.pdf                             660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Chroma                              6        0.5870     0.4130    0.4130  [V - - - - -]    Hedgehogs.pdf                             30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Chroma                              7        0.4993     0.5007    0.5007  [V - - - - -]    Apes.docx                                 e10ea481-ef83-4a38-8522-ab25047ac0e4
   ⚪ Chroma                              8        0.4971     0.5029    0.5029  [V - - - - -]    Apes.docx                                 391121e7-0909-4457-8542-156d0efcd8c6
   ⚪ Chroma                              9        0.4916     0.5084    0.5084  [V - - - - -]    Meerkats.md                               3fa1c6d1-14e8-4edb-87d1-33171cea96a4
   ⚪ Chroma                             10        0.4891     0.5109    0.5109  [V - - - - -]    Lions.pptx                                05e1f450-8b54-455b-a299-e58a67826309
   ⚪ Chroma                             11        0.4664     0.5336    0.5336  [V - - - - -]    Apes.docx                                 0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ Chroma                             12        0.4497     0.5503    0.5503  [V - - - - -]    Apes.docx                                 4b93915a-93c6-4469-b80c-1b44505a1574
   ⚪ Chroma                             13        0.4334     0.5666    0.5666  [V - - - - -]    Elephants.jpg                             735ba456-82f5-4b41-997d-b6bbe607f28f
   ⚪ Chroma                             14        0.4321     0.5679    0.5679  [V - - - - -]    Fish.txt                                  79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ Chroma                             15        0.4291     0.5709    0.5709  [V - - - - -]    Kamele.txt                                83851c94-660d-41d7-b38f-f405e3de6855
   ⚪ Chroma                             16        0.4236     0.5764    0.5764  [V - - - - -]    Fish.txt                                  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ Chroma                             17        0.4223     0.5777    0.5777  [V - - - - -]    Apes.docx                                 aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ Chroma                             18        0.4143     0.5857    0.5857  [V - - - - -]    Mealworm.pdf                              79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ Chroma                             19        0.4121     0.5879    0.5879  [V - - - - -]    Mealworm.pdf                              05fe7e5c-83fc-47af-bb15-477bdaef8a9e
   ⚪ Chroma                             20        0.4043     0.5957    0.5957  [V - - - - -]    Lions.pptx                                bff0c41b-115c-473e-8488-97e750e4a1f8
   ⚪ Chroma                             21        0.4038     0.5962    0.5962  [V - - - - -]    Fish.txt                                  d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ Chroma                             22        0.4038     0.5962    0.5962  [V - - - - -]    Lions.pptx                                cafbdf93-7d87-498a-9047-c09582360781
   ⚪ Chroma                             23        0.4006     0.5994    0.5994  [V - - - - -]    Cats.md                                   61c661e7-95ba-4f7b-8a3e-8d5b838079c4
   ⚪ Chroma                             24        0.3981     0.6019    0.6019  [V - - - - -]    Cats.md                                   e35b1225-b38c-45ab-b912-6b842a12601b
   ⚪ Chroma                             25        0.3978     0.6022    0.6022  [V - - - - -]    Cats.md                                   21c3e461-a335-497e-9a7a-b00c7198b1c9
   ⚪ Chroma                             26        0.3963     0.6037    0.6037  [V - - - - -]    LionsAndApes.xlsx                         7554eb9e-5aa6-42eb-9617-cbc2f9474c0b
   ⚪ Chroma                             27        0.3926     0.6074    0.6074  [V - - - - -]    Cats.md                                   b3b143b5-646f-4829-9c98-d50fd95bbd35
   ⚪ Chroma                             28        0.3923     0.6077    0.6077  [V - - - - -]    Cats.md                                   201c563d-1869-4712-87a4-69ae09557459
   ⚪ Chroma                             29        0.3899     0.6101    0.6101  [V - - - - -]    Dogs.png                                  d0501226-fbc0-4bb4-9f40-d8c17e120454
   ⚪ Chroma                             30        0.3796     0.6204    0.6204  [V - - - - -]    Cats.md                                   b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
   ⚪ Chroma                             31        0.3784     0.6216    0.6216  [V - - - - -]    Pferde.pdf                                5438794d-d068-49ca-a3b4-4b4c9cf04981
   ⚪ Chroma                             32        0.3770     0.6230    0.6230  [V - - - - -]    Meerkats.md                               6e89dedf-ae3e-4cd9-86a2-78b33f55d21f
   ⚪ Chroma                             33        0.3747     0.6253    0.6253  [V - - - - -]    Mealworm.pdf                              3d2c3a5a-33b3-4533-8f0c-0935a576ec67
   ⚪ Chroma                             34        0.3738     0.6262    0.6262  [V - - - - -]    Cats.md                                   958bb011-87df-48fc-8a50-8c26189f8718
   ⚪ Chroma                             35        0.3738     0.6262    0.6262  [V - - - - -]    Dogs.png                                  fefb1fc8-04ee-4f29-897c-499875223b50
   ⚪ Chroma                             36        0.3692     0.6308    0.6308  [V - - - - -]    Cats.md                                   66483802-a864-4282-a2e4-04ef9295d5ad
   ⚪ Chroma                             37        0.3657     0.6343    0.6343  [V - - - - -]    Cats.md                                   8d78b5d5-83fa-479e-98f1-7e1d154585c0
   ⚪ Chroma                             38        0.3655     0.6345    0.6345  [V - - - - -]    Apes.docx                                 2fb0805a-0917-4812-82eb-e40e7e897611
   ⚪ Chroma                             39        0.3647     0.6353    0.6353  [V - - - - -]    Cats.md                                   c46075cc-6f17-4ee6-b1d1-dcf6e9b16143
   ⚪ Chroma                             40        0.3606     0.6394    0.6394  [V - - - - -]    Meerkats.md                               8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
   ⚪ Chroma                             41        0.3586     0.6414    0.6414  [V - - - - -]    Meerkats.md                               646463c4-0744-45c2-8602-3ff93d18df9c
   ⚪ Chroma                             42        0.3565     0.6435    0.6435  [V - - - - -]    Cats.md                                   ea4ae07c-8726-42f2-b82e-7f0260164bb9
   ⚪ Chroma                             43        0.3532     0.6468    0.6468  [V - - - - -]    Cats.md                                   ab6e4950-2b52-457a-8556-96eff6c86787
   ⚪ Chroma                             44        0.3506     0.6494    0.6494  [V - - - - -]    Mealworm.pdf                              034b68fc-d8f2-47a4-b8b7-2d71f60c9216
   ⚪ Chroma                             45        0.3497     0.6503    0.6503  [V - - - - -]    Fish.txt                                  4d3ac2c3-d06a-481a-9848-077c44ac9b00
   ⚪ Chroma                             46        0.3492     0.6508    0.6508  [V - - - - -]    Meerkats.md                               d7b51647-52a8-4d2f-9a51-c5d8e206267a
   ⚪ Chroma                             47        0.3490     0.6510    0.6510  [V - - - - -]    Cats.md                                   bb4ece55-ed3f-4d95-83ec-ca7cc64508e0
   ⚪ Chroma                             48        0.3455     0.6545    0.6545  [V - - - - -]    Fish.txt                                  b75b1e48-1804-412c-a0e8-78e16556659c
   ⚪ Chroma                             49        0.3448     0.6552    0.6552  [V - - - - -]    Kamele.txt                                07e9ffa1-8fee-4253-9a40-2013fa0594cb
   ⚪ Chroma                             50        0.3426     0.6574    0.6574  [V - - - - -]    Meerkats.md                               142b00d4-b59d-4f34-a067-6a8f128f4037
   ⚪ Chroma                             51        0.3413     0.6587    0.6587  [V - - - - -]    Meerkats.md                               3b8a6cbe-2fc5-49a1-8909-c13ffdbf26a5
   ⚪ Chroma                             52        0.3397     0.6603    0.6603  [V - - - - -]    Lions.pptx                                f9b6adfa-0b56-4272-828c-b8dae45f1dcf
   ⚪ Chroma                             53        0.3386     0.6614    0.6614  [V - - - - -]    Cats.md                                   bd0a37a9-d555-43e8-93a8-afe8c2bd4b9d
   ⚪ Chroma                             54        0.3369     0.6631    0.6631  [V - - - - -]    Kamele.txt                                49b1a846-df8b-40e0-9181-4f17a56b7ee8
   ⚪ Chroma                             55        0.3362     0.6638    0.6638  [V - - - - -]    Dogs.png                                  36e11a78-ff7e-4b97-bb81-e8f31168c30c
   ⚪ Chroma                             56        0.3316     0.6684    0.6684  [V - - - - -]    Cats.md                                   84e4699f-18cd-4759-805e-fc948e014cf8
   ⚪ Chroma                             57        0.3314     0.6686    0.6686  [V - - - - -]    Cats.md                                   dfbd042e-3c83-4edd-8078-56a4cb1269bb
   ⚪ Chroma                             58        0.3313     0.6687    0.6687  [V - - - - -]    Kamele.txt                                d3dd9aa2-88fc-436a-9b80-5aca19f1adaa
   ⚪ Chroma                             59        0.3310     0.6690    0.6690  [V - - - - -]    Cats.md                                   9132b208-ec2a-45cf-93e8-5705426173db
   ⚪ Chroma                             60        0.3285     0.6715    0.6715  [V - - - - -]    Cats.md                                   23a16ec5-2287-4291-8014-3190a315227c
   ⚪ Chroma                             61        0.3280     0.6720    0.6720  [V - - - - -]    Cats.md                                   a0df1bde-dec4-408c-a33b-4f9fea748612
   ⚪ Chroma                             62        0.3276     0.6724    0.6724  [V - - - - -]    Lions.pptx                                f08a31e0-7256-44cc-ae04-4322828f23ed
   ⚪ Chroma                             63        0.3243     0.6757    0.6757  [V - - - - -]    Cats.md                                   e9961dfe-fdc5-4cc9-825f-88184f459913
   ⚪ Chroma                             64        0.3234     0.6766    0.6766  [V - - - - -]    Cats.md                                   ecc9ea28-ee56-4262-a76a-c0d4fbbe8815
   ⚪ Chroma                             65        0.3213     0.6787    0.6787  [V - - - - -]    Cats.md                                   bef95802-6fed-436e-b237-1efc4a635fc5
   ⚪ Chroma                             66        0.3199     0.6801    0.6801  [V - - - - -]    Kamele.txt                                dc1401a1-3fa3-47bd-9c90-586d33dde8ba
   ⚪ Chroma                             67        0.3180     0.6820    0.6820  [V - - - - -]    Cats.md                                   dec20e7b-16e6-4e51-b5f2-9ddde306e9d5
   ⚪ Chroma                             68        0.3179     0.6821    0.6821  [V - - - - -]    Kamele.txt                                f62e6be2-8ae2-4e2c-95e4-95d202b3aea2
   ⚪ Chroma                             69        0.3176     0.6824    0.6824  [V - - - - -]    Cats.md                                   95e3d0fc-284d-410d-a4bd-b514ec9c7723
   ⚪ Chroma                             70        0.3158     0.6842    0.6842  [V - - - - -]    Pferde.pdf                                56cfe1b1-6ab6-49b9-b1b2-84d9704573ae
   ⚪ Chroma                             71        0.3154     0.6846    0.6846  [V - - - - -]    Cats.md                                   c505b527-b0c5-47df-b666-bbd08701c981
   ⚪ Chroma                             72        0.3139     0.6861    0.6861  [V - - - - -]    Cats.md                                   93b86ae5-ae22-43b6-87cf-6823594ab4c5
   ⚪ Chroma                             73        0.3112     0.6888    0.6888  [V - - - - -]    Cats.md                                   ee1426b2-6f1a-47e8-ab3e-d61bb884f20d
   ⚪ Chroma                             74        0.3012     0.6988    0.6988  [V - - - - -]    Cats.md                                   c21720b0-45b5-4272-ad93-2cab9b2f4a41
   ⚪ Chroma                             75        0.2993     0.7007    0.7007  [V - - - - -]    Cats.md                                   0eb97820-4eda-4820-9360-42c25c4962d7
   ⚪ Chroma                             76        0.2989     0.7011    0.7011  [V - - - - -]    Cats.md                                   99165bec-2929-4196-99f4-7e4e6a7abf86
   ⚪ Chroma                             77        0.2980     0.7020    0.7020  [V - - - - -]    Cats.md                                   da37adb4-70a5-4cdc-b68b-5a93b7c2a119
   ⚪ Chroma                             78        0.2793     0.7207    0.7207  [V - - - - -]    Cats.md                                   17d5c082-1b33-4937-a859-7be8126d7c72
   ⚪ Chroma                             79        0.2786     0.7214    0.7214  [V - - - - -]    Pferde.pdf                                83461f0b-a092-416b-8a44-27716d2e4ec9
   ⚪ Chroma                             80        0.2751     0.7249    0.7249  [V - - - - -]    Fish.txt                                  5bf27c45-8b18-4c5d-90d5-ecfc46bd91e7
   ⚪ Chroma                             81        0.2554     0.7446    0.7446  [V - - - - -]    BlazingFast_Workstation.md                3b8c811a-ce93-49d3-bf05-592c80900f57
   ⚪ Chroma                             82        0.2506     0.7494    0.7494  [V - - - - -]    BlazingFast_Workstation.md                03babbe4-7657-4413-9d26-5590fb01aba6
   ⚪ Chroma                             83        0.2495     0.7505    0.7505  [V - - - - -]    Mealworm.pdf                              3d63edc9-87fc-47ff-acc6-b95176d23180
   ⚪ Chroma                             84        0.2353     0.7647    0.7647  [V - - - - -]    BlazingFast_Workstation.md                0ec7cbea-f4d6-423f-ace1-a387fa64c7ef
   ⚪ Chroma                             85        0.2163     0.7837    0.7837  [V - - - - -]    BlazingFast_Workstation.md                ee0a1550-22cf-42fb-8f50-4dd94fb40f56
   ⚪ Chroma                             86        0.2125     0.7875    0.7875  [V - - - - -]    BlazingFast_Workstation.md                d586643e-3a96-40d3-ba17-fcb47c34e584
   ⚪ Chroma                             87        0.2044     0.7956    0.7956  [V - - - - -]    BlazingFast_Workstation.md                3d0a71be-614b-4d91-9bd2-6731404dfaf2
   ⚪ Chroma                             88        0.1824     0.8176    0.8176  [V - - - - -]    Pferde.pdf                                2bfd5377-7234-467c-ac9e-531cd750b341
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Where do hedgehogs live?'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Wo leben Igel?'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'Where do hedgehogs live?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Wo leben Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🟢 BM25                           Loaded persisted BM25 index (88 chunks, 1983 terms)
🔵 BM25                           Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F23] * main BM25 search: question=1 started Lang=en
🔵 Flow                                   [F23] * main BM25 search: question=1 completed Lang=en hits=22
🟢 BM25                           BM25 retrieval returned 22 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        7.1285  [- - B - - -]    Hedgehogs.pdf                             5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ BM25                                2        5.3120  [- - B - - -]    Fish.txt                                  79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ BM25                                3        3.6922  [- - B - - -]    Lions.pptx                                cafbdf93-7d87-498a-9047-c09582360781
   ⚪ BM25                                4        3.3358  [- - B - - -]    Hedgehogs.pdf                             8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ BM25                                5        3.1683  [- - B - - -]    Hedgehogs.pdf                             660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ BM25                                6        2.9300  [- - B - - -]    Mealworm.pdf                              79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ BM25                                7        2.6113  [- - B - - -]    Hedgehogs.pdf                             4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ BM25                                8        2.5934  [- - B - - -]    Hedgehogs.pdf                             fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ BM25                                9        2.4929  [- - B - - -]    Cats.md                                   61c661e7-95ba-4f7b-8a3e-8d5b838079c4
   ⚪ BM25                               10        2.2591  [- - B - - -]    Meerkats.md                               8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
   ⚪ BM25                               11        2.2516  [- - B - - -]    Elephants.jpg                             735ba456-82f5-4b41-997d-b6bbe607f28f
   ⚪ BM25                               12        2.2212  [- - B - - -]    Cats.md                                   66483802-a864-4282-a2e4-04ef9295d5ad
   ⚪ BM25                               13        2.0337  [- - B - - -]    Apes.docx                                 4b93915a-93c6-4469-b80c-1b44505a1574
   ⚪ BM25                               14        1.9879  [- - B - - -]    Cats.md                                   b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
   ⚪ BM25                               15        1.9731  [- - B - - -]    Lions.pptx                                05e1f450-8b54-455b-a299-e58a67826309
   ⚪ BM25                               16        1.7989  [- - B - - -]    Apes.docx                                 e10ea481-ef83-4a38-8522-ab25047ac0e4
   ⚪ BM25                               17        1.7113  [- - B - - -]    Fish.txt                                  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ BM25                               18        1.6954  [- - B - - -]    Apes.docx                                 0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ BM25                               19        1.6779  [- - B - - -]    Hedgehogs.pdf                             30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ BM25                               20        1.5560  [- - B - - -]    Cats.md                                   21c3e461-a335-497e-9a7a-b00c7198b1c9
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='Where do hedgehogs live?'; hits={'BM25': 22, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Wo leben Igel?'
🔵 Flow                                   [F23] * main BM25 search: question=1 started Lang=de
🔵 Flow                                   [F23] * main BM25 search: question=1 completed Lang=de hits=0
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🟢 Graph                          Loaded persisted graph index (88 chunks, 1227 entities)
🔵 Graph                          Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F24] * main Graph search: question=1 started Lang=en
🔵 Flow                                   [F24] * main Graph search: question=1 completed Lang=en hits=50
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Graph                             Pos    GraphScore      Retrievers   File                                      Chunk ID
   ⚪ Graph                          -----------------------------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000  [- - - G - -]    Hedgehogs.pdf                             30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Graph                               2     2186.0000  [- - - G - -]    Hedgehogs.pdf                             4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Graph                               3     1369.0000  [- - - G - -]    Hedgehogs.pdf                             660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Graph                               4      725.0000  [- - - G - -]    Fish.txt                                  d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ Graph                               5      687.0000  [- - - G - -]    Hedgehogs.pdf                             5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Graph                               6      536.0000  [- - - G - -]    Fish.txt                                  79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ Graph                               7      528.0000  [- - - G - -]    Fish.txt                                  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ Graph                               8      502.0000  [- - - G - -]    Mealworm.pdf                              05fe7e5c-83fc-47af-bb15-477bdaef8a9e
   ⚪ Graph                               9      456.0000  [- - - G - -]    Mealworm.pdf                              79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ Graph                              10      411.0000  [- - - G - -]    Hedgehogs.pdf                             fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Graph                              11      337.0000  [- - - G - -]    Mealworm.pdf                              3d2c3a5a-33b3-4533-8f0c-0935a576ec67
   ⚪ Graph                              12      317.0000  [- - - G - -]    Apes.docx                                 aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ Graph                              13      296.0000  [- - - G - -]    Fish.txt                                  b75b1e48-1804-412c-a0e8-78e16556659c
   ⚪ Graph                              14      289.0000  [- - - G - -]    Hedgehogs.pdf                             8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Graph                              15      261.0000  [- - - G - -]    Fish.txt                                  4d3ac2c3-d06a-481a-9848-077c44ac9b00
   ⚪ Graph                              16      201.0000  [- - - G - -]    Cats.md                                   201c563d-1869-4712-87a4-69ae09557459
   ⚪ Graph                              17      183.0000  [- - - G - -]    Mealworm.pdf                              034b68fc-d8f2-47a4-b8b7-2d71f60c9216
   ⚪ Graph                              18      179.0000  [- - - G - -]    Mealworm.pdf                              3d63edc9-87fc-47ff-acc6-b95176d23180
   ⚪ Graph                              19      177.0000  [- - - G - -]    Cats.md                                   a0df1bde-dec4-408c-a33b-4f9fea748612
   ⚪ Graph                              20      158.0000  [- - - G - -]    Apes.docx                                 0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🟢 Regex                          Loaded persisted regex index (88 chunks, 313 verbs, 992 nouns)
🔵 Regex                          Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F25] * main Regex search: question=1 started Lang=en
🔵 Flow                                   [F25] * main Regex search: question=1 completed Lang=en hits=7
🟢 Regex                          Regex retrieval returned 7 chunks
   ⚪ Regex                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit      Retrievers   File                                      Chunk ID
   ⚪ Regex                          -------------------------------------------------------------------------------------------------------------
   ⚪ Regex                               1        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Regex                               2        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Regex                               3        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Regex                               4        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Regex                               5        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Regex                               6        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Regex                               7        1.0000         0         1  [- - - - R -]    Mealworm.pdf                              79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 7}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Wo leben Igel?'
🔵 Flow                                   [F24] * main Graph search: question=1 started Lang=de
🔵 Flow                                   [F24] * main Graph search: question=1 completed Lang=de hits=0
🟢 Graph                          Graph retrieval returned 0 chunks
   ⚪ Graph                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Graph                             Pos    GraphScore      Retrievers   File                                      Chunk ID
   ⚪ Graph                          -----------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Wo leben Igel?'
🔵 Flow                                   [F25] * main Regex search: question=1 started Lang=de
🔵 Flow                                   [F25] * main Regex search: question=1 completed Lang=de hits=0
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit      Retrievers   File                                      Chunk ID
   ⚪ Regex                          -------------------------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=0 hits: {'vector': 88, 'bm25': 22, 'graph': 50, 'regex': 7}
   ⚪ KeywordActionSplitter          BM25 keyword query: 'hedgehog habitat distribution'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Flow                                   [F21] * keyword Indexed query translation: started Lang=de
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='hedgehog habitat distribution'
↳                                   staged='hedgehog habitat distribution'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='hedgehog habitat distribution'
↳                                   staged='Verteilung des Lebensraums Igel'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25' language: en      query: 'hedgehog habitat distribution'
🔵 Retrieval Orchestration        retrievers='BM25' language: de      query: 'Verteilung des Lebensraums Igel'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'hedgehog habitat distribution'
🔵 Flow                                   [F23] * keyword BM25 search: started Lang=en
🔵 Flow                                   [F23] * keyword BM25 search: completed Lang=en hits=12
🟢 BM25                           BM25 retrieval returned 12 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        8.0581  [- - B - - -]    Hedgehogs.pdf                             4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ BM25                                2        4.2429  [- - B - - -]    Hedgehogs.pdf                             30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ BM25                                3        3.4958  [- - B - - -]    Apes.docx                                 aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ BM25                                4        3.4623  [- - B - - -]    Hedgehogs.pdf                             5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ BM25                                5        3.3358  [- - B - - -]    Hedgehogs.pdf                             8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ BM25                                6        3.1683  [- - B - - -]    Hedgehogs.pdf                             660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ BM25                                7        2.9300  [- - B - - -]    Mealworm.pdf                              79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ BM25                                8        2.6122  [- - B - - -]    Lions.pptx                                bff0c41b-115c-473e-8488-97e750e4a1f8
   ⚪ BM25                                9        2.5934  [- - B - - -]    Hedgehogs.pdf                             fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ BM25                               10        2.4029  [- - B - - -]    Fish.txt                                  d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ BM25                               11        1.9496  [- - B - - -]    Meerkats.md                               3fa1c6d1-14e8-4edb-87d1-33171cea96a4
   ⚪ BM25                               12        1.4848  [- - B - - -]    Fish.txt                                  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='hedgehog habitat distribution'; hits={'BM25': 12, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Verteilung des Lebensraums Igel'
🔵 Flow                                   [F23] * keyword BM25 search: started Lang=de
🔵 Flow                                   [F23] * keyword BM25 search: completed Lang=de hits=9
🟢 BM25                           BM25 retrieval returned 9 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        4.2298  [- - B - - -]    Pferde.pdf                                83461f0b-a092-416b-8a44-27716d2e4ec9
   ⚪ BM25                                2        4.1117  [- - B - - -]    Kamele.txt                                83851c94-660d-41d7-b38f-f405e3de6855
   ⚪ BM25                                3        4.0424  [- - B - - -]    Kamele.txt                                49b1a846-df8b-40e0-9181-4f17a56b7ee8
   ⚪ BM25                                4        3.8957  [- - B - - -]    Pferde.pdf                                56cfe1b1-6ab6-49b9-b1b2-84d9704573ae
   ⚪ BM25                                5        3.6698  [- - B - - -]    Pferde.pdf                                5438794d-d068-49ca-a3b4-4b4c9cf04981
   ⚪ BM25                                6        3.3646  [- - B - - -]    Kamele.txt                                07e9ffa1-8fee-4253-9a40-2013fa0594cb
   ⚪ BM25                                7        3.2905  [- - B - - -]    Pferde.pdf                                2bfd5377-7234-467c-ac9e-531cd750b341
   ⚪ BM25                                8        2.5076  [- - B - - -]    Kamele.txt                                f62e6be2-8ae2-4e2c-95e4-95d202b3aea2
   ⚪ BM25                                9        2.3798  [- - B - - -]    Kamele.txt                                d3dd9aa2-88fc-436a-9b80-5aca19f1adaa
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Verteilung des Lebensraums Igel'; hits={'BM25': 9, 'Graph': 0, 'Regex': 0}
🔵 Flow                           [F29] Merge split-question results: started
🔵 Retrieval Orchestration        language: en      local docs fetched vector=88 bm25=34 graph=50 regex=7 hyde=0
🔵 Retrieval Orchestration        language: en      web stage skipped (web_mode=local_only)
🔵 Retrieval Orchestration        language: en      merge candidates and build context
🔵 Flow                           [F40] * per-language Local candidate fusion: started Lang=en
🔵 Flow                           [F40] * per-language Local candidate fusion: started Lang=de
🔵 Flow                           [F47] Cap local candidates: completed: language-interleaved cap=100
🔵 Merge                          Language-scoped RRF candidate pool languages=2 per_language={'en': 78, 'de': 10} interleaved=88/100
   ⚪ Merge                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Merge                             Pos    RRFScore                  Retrievers  File                            Chunk ID
   ⚪ Merge                          ----------------------------------------------------------------------------------------
   ⚪ Merge                               1      0.0645              [V - B G R -]   Hedgehogs.pdf                   4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Merge                               2      0.0325              [V - B - - -]   Kamele.txt                      83851c94-660d-41d7-b38f-f405e3de6855
   ⚪ Merge                               3      0.0628              [V - B G R -]   Hedgehogs.pdf                   30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Merge                               4      0.0315              [V - B - - -]   Pferde.pdf                      5438794d-d068-49ca-a3b4-4b4c9cf04981
   ⚪ Merge                               5      0.0628              [V - B G R -]   Hedgehogs.pdf                   5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Merge                               6      0.0315              [V - B - - -]   Kamele.txt                      49b1a846-df8b-40e0-9181-4f17a56b7ee8
   ⚪ Merge                               7      0.0621              [V - B G R -]   Hedgehogs.pdf                   660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Merge                               8      0.0310              [V - B - - -]   Kamele.txt                      07e9ffa1-8fee-4253-9a40-2013fa0594cb
   ⚪ Merge                               9      0.0611              [V - B G R -]   Hedgehogs.pdf                   fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Merge                              10      0.0309              [V - B - - -]   Pferde.pdf                      83461f0b-a092-416b-8a44-27716d2e4ec9
   ⚪ Merge                              11      0.0595              [V - B G R -]   Hedgehogs.pdf                   8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Merge                              12      0.0303              [V - B - - -]   Pferde.pdf                      56cfe1b1-6ab6-49b9-b1b2-84d9704573ae
   ⚪ Merge                              13      0.0569              [V - B G R -]   Mealworm.pdf                    79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ Merge                              14      0.0299              [V - B - - -]   Kamele.txt                      d3dd9aa2-88fc-436a-9b80-5aca19f1adaa
   ⚪ Merge                              15      0.0445              [V - B G - -]   Fish.txt                        79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ Merge                              16      0.0296              [V - B - - -]   Kamele.txt                      f62e6be2-8ae2-4e2c-95e4-95d202b3aea2
   ⚪ Merge                              17      0.0422              [V - B G - -]   Apes.docx                       aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ Merge                              18      0.0292              [V - B - - -]   Pferde.pdf                      2bfd5377-7234-467c-ac9e-531cd750b341
   ⚪ Merge                              19      0.0416              [V - B G - -]   Fish.txt                        d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ Merge                              20      0.0152              [V - - - - -]   Kamele.txt                      dc1401a1-3fa3-47bd-9c90-586d33dde8ba
   ⚪ Merge                              21      0.0411              [V - B G - -]   Fish.txt                        9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ Merge                              22      0.0399              [V - B G - -]   Lions.pptx                      cafbdf93-7d87-498a-9047-c09582360781
   ⚪ Merge                              23      0.0389              [V - B G - -]   Meerkats.md                     3fa1c6d1-14e8-4edb-87d1-33171cea96a4
   ⚪ Merge                              24      0.0386              [V - B G - -]   Lions.pptx                      bff0c41b-115c-473e-8488-97e750e4a1f8
   ⚪ Merge                              25      0.0386              [V - B G - -]   Apes.docx                       0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ Merge                              26      0.0385              [V - B G - -]   Apes.docx                       e10ea481-ef83-4a38-8522-ab25047ac0e4
   ⚪ Merge                              27      0.0381              [V - B G - -]   Elephants.jpg                   735ba456-82f5-4b41-997d-b6bbe607f28f
   ⚪ Merge                              28      0.0361              [V - B G - -]   Apes.docx                       4b93915a-93c6-4469-b80c-1b44505a1574
   ⚪ Merge                              29      0.0354              [V - B G - -]   Cats.md                         21c3e461-a335-497e-9a7a-b00c7198b1c9
   ⚪ Merge                              30      0.0348              [V - B G - -]   Meerkats.md                     8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
   ⚪ Merge                              31      0.0347              [V - B G - -]   Cats.md                         b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
   ⚪ Merge                              32      0.0330              [V - B G - -]   Cats.md                         a0df1bde-dec4-408c-a33b-4f9fea748612
   ⚪ Merge                              33      0.0275              [V - - G - -]   Mealworm.pdf                    05fe7e5c-83fc-47af-bb15-477bdaef8a9e
   ⚪ Merge                              34      0.0271              [V - - G - -]   Apes.docx                       391121e7-0909-4457-8542-156d0efcd8c6
   ⚪ Merge                              35      0.0266              [V - B - - -]   Lions.pptx                      05e1f450-8b54-455b-a299-e58a67826309
   ⚪ Merge                              36      0.0261              [V - B - - -]   Cats.md                         61c661e7-95ba-4f7b-8a3e-8d5b838079c4
   ⚪ Merge                              37      0.0251              [V - - G - -]   Mealworm.pdf                    3d2c3a5a-33b3-4533-8f0c-0935a576ec67
   ⚪ Merge                              38      0.0247              [V - - G - -]   Cats.md                         201c563d-1869-4712-87a4-69ae09557459
   ⚪ Merge                              39      0.0236              [V - B - - -]   Cats.md                         66483802-a864-4282-a2e4-04ef9295d5ad
   ⚪ Merge                              40      0.0231              [V - - G - -]   Fish.txt                        b75b1e48-1804-412c-a0e8-78e16556659c
   ⚪ Merge                              41      0.0230              [V - - G - -]   Fish.txt                        4d3ac2c3-d06a-481a-9848-077c44ac9b00
   ⚪ Merge                              42      0.0229              [V - - G - -]   Meerkats.md                     6e89dedf-ae3e-4cd9-86a2-78b33f55d21f
   ⚪ Merge                              43      0.0228              [V - - G - -]   Mealworm.pdf                    034b68fc-d8f2-47a4-b8b7-2d71f60c9216
   ⚪ Merge                              44      0.0217              [V - - G - -]   Cats.md                         e35b1225-b38c-45ab-b912-6b842a12601b
   ⚪ Merge                              45      0.0215              [V - - G - -]   Dogs.png                        fefb1fc8-04ee-4f29-897c-499875223b50
   ⚪ Merge                              46      0.0213              [V - - G - -]   Meerkats.md                     3b8a6cbe-2fc5-49a1-8909-c13ffdbf26a5
   ⚪ Merge                              47      0.0211              [V - - G - -]   Cats.md                         958bb011-87df-48fc-8a50-8c26189f8718
   ⚪ Merge                              48      0.0205              [V - - G - -]   Cats.md                         ab6e4950-2b52-457a-8556-96eff6c86787
   ⚪ Merge                              49      0.0204              [V - - G - -]   Cats.md                         84e4699f-18cd-4759-805e-fc948e014cf8
   ⚪ Merge                              50      0.0203              [V - - G - -]   Cats.md                         8d78b5d5-83fa-479e-98f1-7e1d154585c0
   ⚪ Merge                              51      0.0203              [V - - G - -]   Mealworm.pdf                    3d63edc9-87fc-47ff-acc6-b95176d23180
   ⚪ Merge                              52      0.0197              [V - - G - -]   Lions.pptx                      f9b6adfa-0b56-4272-828c-b8dae45f1dcf
   ⚪ Merge                              53      0.0195              [V - - G - -]   Cats.md                         bd0a37a9-d555-43e8-93a8-afe8c2bd4b9d
   ⚪ Merge                              54      0.0187              [V - - G - -]   Cats.md                         bb4ece55-ed3f-4d95-83ec-ca7cc64508e0
   ⚪ Merge                              55      0.0185              [V - - G - -]   Lions.pptx                      f08a31e0-7256-44cc-ae04-4322828f23ed
   ⚪ Merge                              56      0.0183              [V - - G - -]   Cats.md                         dfbd042e-3c83-4edd-8078-56a4cb1269bb
   ⚪ Merge                              57      0.0182              [V - - G - -]   Cats.md                         c21720b0-45b5-4272-ad93-2cab9b2f4a41
   ⚪ Merge                              58      0.0182              [V - - G - -]   Cats.md                         c505b527-b0c5-47df-b666-bbd08701c981
   ⚪ Merge                              59      0.0181              [V - - G - -]   Cats.md                         ecc9ea28-ee56-4262-a76a-c0d4fbbe8815
   ⚪ Merge                              60      0.0175              [V - - G - -]   Cats.md                         95e3d0fc-284d-410d-a4bd-b514ec9c7723
   ⚪ Merge                              61      0.0175              [V - - G - -]   Fish.txt                        5bf27c45-8b18-4c5d-90d5-ecfc46bd91e7
   ⚪ Merge                              62      0.0173              [V - - G - -]   Cats.md                         ee1426b2-6f1a-47e8-ab3e-d61bb884f20d
   ⚪ Merge                              63      0.0168              [V - - G - -]   Cats.md                         17d5c082-1b33-4937-a859-7be8126d7c72
   ⚪ Merge                              64      0.0118              [V - - - - -]   LionsAndApes.xlsx               7554eb9e-5aa6-42eb-9617-cbc2f9474c0b
   ⚪ Merge                              65      0.0116              [V - - - - -]   Cats.md                         b3b143b5-646f-4829-9c98-d50fd95bbd35
   ⚪ Merge                              66      0.0114              [V - - - - -]   Dogs.png                        d0501226-fbc0-4bb4-9f40-d8c17e120454
   ⚪ Merge                              67      0.0104              [V - - - - -]   Apes.docx                       2fb0805a-0917-4812-82eb-e40e7e897611
   ⚪ Merge                              68      0.0103              [V - - - - -]   Cats.md                         c46075cc-6f17-4ee6-b1d1-dcf6e9b16143
   ⚪ Merge                              69      0.0101              [V - - - - -]   Meerkats.md                     646463c4-0744-45c2-8602-3ff93d18df9c
   ⚪ Merge                              70      0.0100              [V - - - - -]   Cats.md                         ea4ae07c-8726-42f2-b82e-7f0260164bb9
   ⚪ Merge                              71      0.0096              [V - - - - -]   Meerkats.md                     d7b51647-52a8-4d2f-9a51-c5d8e206267a
   ⚪ Merge                              72      0.0093              [V - - - - -]   Meerkats.md                     142b00d4-b59d-4f34-a067-6a8f128f4037
   ⚪ Merge                              73      0.0090              [V - - - - -]   Dogs.png                        36e11a78-ff7e-4b97-bb81-e8f31168c30c
   ⚪ Merge                              74      0.0088              [V - - - - -]   Cats.md                         9132b208-ec2a-45cf-93e8-5705426173db
   ⚪ Merge                              75      0.0087              [V - - - - -]   Cats.md                         23a16ec5-2287-4291-8014-3190a315227c
   ⚪ Merge                              76      0.0085              [V - - - - -]   Cats.md                         e9961dfe-fdc5-4cc9-825f-88184f459913
   ⚪ Merge                              77      0.0083              [V - - - - -]   Cats.md                         bef95802-6fed-436e-b237-1efc4a635fc5
   ⚪ Merge                              78      0.0083              [V - - - - -]   Cats.md                         dec20e7b-16e6-4e51-b5f2-9ddde306e9d5
   ⚪ Merge                              79      0.0081              [V - - - - -]   Cats.md                         93b86ae5-ae22-43b6-87cf-6823594ab4c5
   ⚪ Merge                              80      0.0079              [V - - - - -]   Cats.md                         0eb97820-4eda-4820-9360-42c25c4962d7
   ⚪ Merge                              81      0.0078              [V - - - - -]   Cats.md                         99165bec-2929-4196-99f4-7e4e6a7abf86
   ⚪ Merge                              82      0.0078              [V - - - - -]   Cats.md                         da37adb4-70a5-4cdc-b68b-5a93b7c2a119
   ⚪ Merge                              83      0.0076              [V - - - - -]   BlazingFast_Workstation.md      3b8c811a-ce93-49d3-bf05-592c80900f57
   ⚪ Merge                              84      0.0075              [V - - - - -]   BlazingFast_Workstation.md      03babbe4-7657-4413-9d26-5590fb01aba6
   ⚪ Merge                              85      0.0074              [V - - - - -]   BlazingFast_Workstation.md      0ec7cbea-f4d6-423f-ace1-a387fa64c7ef
   ⚪ Merge                              86      0.0074              [V - - - - -]   BlazingFast_Workstation.md      ee0a1550-22cf-42fb-8f50-4dd94fb40f56
   ⚪ Merge                              87      0.0073              [V - - - - -]   BlazingFast_Workstation.md      d586643e-3a96-40d3-ba17-fcb47c34e584
   ⚪ Merge                              88      0.0072              [V - - - - -]   BlazingFast_Workstation.md      3d0a71be-614b-4d91-9bd2-6731404dfaf2
🔵 Flow                           [F48] Append web candidates: skipped: no web candidates
🔵 Flow                           [F41] Chunk deduplication: started
🔵 ChunkDedup                     Removed 1 near-duplicate chunk(s) (threshold=0.85, include_web=on, kept 87)
🔵 Rerank                         Pre-rerank pool local=87 web=0 total=87 original_leg=off lang=en added[V/B/G/R]=0/0/0/0
🔵 Flow                           [F42] Reranking: started
🔵 Rerank                         Rerank query: 'Where do hedgehogs live?'
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='Where do hedgehogs live?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via https://192.168.100.50:4443/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9676), 2:Hedgehogs.pdf (raw=0.9604), 3:Hedgehogs.pdf (raw=0.3414), 4:Hedgehogs.pdf (raw=0.3027), 5:Hedgehogs.pdf
↳                                 (raw=0.0834)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Wo leben Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via https://192.168.100.50:4443/v1/rerank
🔵 Rerank                         language=de top5=[1:Pferde.pdf (raw=0.0005), 2:Kamele.txt (raw=0.0004), 3:Kamele.txt (raw=0.0002), 4:Kamele.txt (raw=0.0002), 5:Kamele.txt (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9676     0.7565     0.0357
🔵 Rerank summary                 de                      9     0.0005     0.0004     0.0002
🔵 Rerank                         Selected language=en by highest top raw reranker score=0.9676; top chunk='Hedgehogs.pdf'; passing 78 matching-language local candidates + 0 web candidates to chunk
↳                                 selection.
   ⚪ Rerank                         Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Rerank                            Pos    RawScore    AdjScore      Retrievers  File                                      Text                                                          Chunk ID
   ⚪ Rerank                         ----------------------------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Rerank                              1      0.9676      1.0000  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Rerank                              2      0.9604      0.9926  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Rerank                              3      0.3414      0.3529  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Rerank                              4      0.3027      0.3129  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Rerank                              5      0.0834      0.0862  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Rerank                              6      0.0799      0.0826  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Rerank                              7      0.0112      0.0116  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  391121e7-0909-4457-8542-156d0efcd8c6
   ⚪ Rerank                              8      0.0075      0.0077  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ Rerank                              9      0.0068      0.0070  [V - B G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  e10ea481-ef83-4a38-8522-ab25047ac0e4
   ⚪ Rerank                             10      0.0041      0.0043  [V - B G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  3fa1c6d1-14e8-4edb-87d1-33171cea96a4
   ⚪ Rerank                             11      0.0024      0.0025  [V - B G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ Rerank                             12      0.0021      0.0021  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ Rerank                             13      0.0018      0.0019  [V - B G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  735ba456-82f5-4b41-997d-b6bbe607f28f
   ⚪ Rerank                             14      0.0017      0.0017  [V - B - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  05e1f450-8b54-455b-a299-e58a67826309
   ⚪ Rerank                             15      0.0013      0.0013  [V - B G - -]   Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnera  bff0c41b-115c-473e-8488-97e750e4a1f8
   ⚪ Rerank                             16      0.0012      0.0012  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   7554eb9e-5aa6-42eb-9617-cbc2f9474c0b
   ⚪ Rerank                             17      0.0008      0.0009  [V - B G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  4b93915a-93c6-4469-b80c-1b44505a1574
   ⚪ Rerank                             18      0.0007      0.0007  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  d7b51647-52a8-4d2f-9a51-c5d8e206267a
   ⚪ Rerank                             19      0.0006      0.0006  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  3b8a6cbe-2fc5-49a1-8909-c13ffdbf26a5
   ⚪ Rerank                             20      0.0006      0.0006  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  142b00d4-b59d-4f34-a067-6a8f128f4037
   ⚪ Rerank                             21      0.0005      0.0005  [V - B G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ Rerank                             22      0.0005      0.0005  [V - - G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  6e89dedf-ae3e-4cd9-86a2-78b33f55d21f
   ⚪ Rerank                             23      0.0005      0.0005  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ Rerank                             24      0.0005      0.0005  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  ee1426b2-6f1a-47e8-ab3e-d61bb884f20d
   ⚪ Rerank                             25      0.0004      0.0004  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  05fe7e5c-83fc-47af-bb15-477bdaef8a9e
   ⚪ Rerank                             26      0.0004      0.0004  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  d0501226-fbc0-4bb4-9f40-d8c17e120454
   ⚪ Rerank                             27      0.0003      0.0003  [V - - G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   034b68fc-d8f2-47a4-b8b7-2d71f60c9216
   ⚪ Rerank                             28      0.0003      0.0003  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  e35b1225-b38c-45ab-b912-6b842a12601b
   ⚪ Rerank                             29      0.0003      0.0003  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   646463c4-0744-45c2-8602-3ff93d18df9c
   ⚪ Rerank                             30      0.0003      0.0003  [V - B G - -]   Apes.docx                                 All great ape species are either endangered or critically en  aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ Rerank                             31      0.0002      0.0002  [V - B G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
   ⚪ Rerank                             32      0.0002      0.0002  [V - - - - -]   Cats.md                                   these breeds emerged without heavy human intervention: - mai  b3b143b5-646f-4829-9c98-d50fd95bbd35
   ⚪ Rerank                             33      0.0002      0.0002  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  cafbdf93-7d87-498a-9047-c09582360781
   ⚪ Rerank                             34      0.0002      0.0002  [V - B G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  21c3e461-a335-497e-9a7a-b00c7198b1c9
   ⚪ Rerank                             35      0.0002      0.0001  [V - - G - -]   Cats.md                                   cats were revered, often associated with: - bastet (goddess   c21720b0-45b5-4272-ad93-2cab9b2f4a41
   ⚪ Rerank                             36      0.0002      0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  3d63edc9-87fc-47ff-acc6-b95176d23180
   ⚪ Rerank                             37      0.0001      0.0001  [V - - - - -]   Apes.docx                                 All great apes demonstrate remarkable cognitive abilities in  2fb0805a-0917-4812-82eb-e40e7e897611
   ⚪ Rerank                             38      0.0001      0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  3d2c3a5a-33b3-4533-8f0c-0935a576ec67
   ⚪ Rerank                             39      0.0001      0.0001  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  fefb1fc8-04ee-4f29-897c-499875223b50
   ⚪ Rerank                             40      0.0001      0.0001  [V - - - - -]   Cats.md                                   - climbing structures - scratching posts - window perches [s  e9961dfe-fdc5-4cc9-825f-88184f459913
   ⚪ Rerank                             41      0.0001      0.0001  [V - B - - -]   Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section  61c661e7-95ba-4f7b-8a3e-8d5b838079c4
   ⚪ Rerank                             42      0.0001      0.0001  [V - - - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  36e11a78-ff7e-4b97-bb81-e8f31168c30c
   ⚪ Rerank                             43      0.0001      0.0001  [V - - - - -]   Cats.md                                   a deep, structured exploration of domestic cats (felis catus  da37adb4-70a5-4cdc-b68b-5a93b7c2a119
   ⚪ Rerank                             44      0.0001      0.0001  [V - B G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  a0df1bde-dec4-408c-a33b-4f9fea748612
   ⚪ Rerank                             45      0.0001      0.0001  [V - B - - -]   Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predat  66483802-a864-4282-a2e4-04ef9295d5ad
   ⚪ Rerank                             46      0.0001      0.0001  [V - B G - -]   Cats.md                                   cats are often described as solitary, but this is an oversim  b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
   ⚪ Rerank                             47      0.0001      0.0001  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   ab6e4950-2b52-457a-8556-96eff6c86787
   ⚪ Rerank                             48      0.0001      0.0000  [V - - G - -]   Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airf  201c563d-1869-4712-87a4-69ae09557459
   ⚪ Rerank                             49      0.0001      0.0000  [V - - - - -]   Cats.md                                   - puzzle toys - training sessions - novel objects [section:   23a16ec5-2287-4291-8014-3190a315227c
   ⚪ Rerank                             50      0.0001      0.0000  [V - - - - -]   Cats.md                                   spaying/neutering is essential to reduce: - stray population  ea4ae07c-8726-42f2-b82e-7f0260164bb9
🔵 Rerank                         Reranking with bge-reranker returned 78 chunks
🔵 Flow                           [F45] Chunk selection: started
🔵 Chunk selection                Strategy 'DEFAULT' → ScoreRankedSelector
🔵 Flow                               [F43] Low-score fallback: skipped: threshold condition not met
🔵 Score select                   logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)
🟣 Score select                   Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
🟣 Score select                         Logit [Sigmoid]       Thr      ΔProb  Retrievers      File                                      Text                                                          Chunk ID
🟣 Score select                   ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
🟣 Score select                    ✅    0.9676 [0.725]  (0.5000)    +0.2246  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
🟣 Score select                    ✅    0.9604 [0.723]  (0.5000)    +0.2232  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  fa16d417-c3a8-4d68-bbb6-cca415b11997
🟣 Score select                    ✅    0.3414 [0.585]  (0.5000)    +0.0845  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  30a68978-3688-4e50-9194-19e4ee63b228
🟣 Score select                    ✅    0.3027 [0.575]  (0.5000)    +0.0751  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  5dc608c1-0b72-4adf-abe2-a21e63a295f1
🟣 Score select                   ⬆✅    0.2250+[0.556]  (0.5000)    +0.0560  [V - B G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  735ba456-82f5-4b41-997d-b6bbe607f28f
🟣 Score select                   ⬆✅    0.2243+[0.556]  (0.5000)    +0.0559  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   7554eb9e-5aa6-42eb-9617-cbc2f9474c0b
🟣 Score select                    ✅    0.0834 [0.521]  (0.5000)    +0.0208  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  8f949bae-5968-4583-89b6-9fd2a4535eef
🟣 Score select                    ✅    0.0799 [0.520]  (0.5000)    +0.0200  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  660f52d6-8aeb-491d-85d9-4c8264230794
🟣 Score select                    ✅    0.0112 [0.503]  (0.5000)    +0.0028  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  391121e7-0909-4457-8542-156d0efcd8c6
🟣 Score select                    ✅    0.0075 [0.502]  (0.5000)    +0.0019  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  79dadebf-9ea1-4958-b97c-28ec175fe1eb
🟣 Score select                    ✅    0.0068 [0.502]  (0.5000)    +0.0017  [V - B G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  e10ea481-ef83-4a38-8522-ab25047ac0e4
🟣 Score select                    ✅    0.0041 [0.501]  (0.5000)    +0.0010  [V - B G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  3fa1c6d1-14e8-4edb-87d1-33171cea96a4
🟣 Score select                    ✅    0.0024 [0.501]  (0.5000)    +0.0006  [V - B G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
🟣 Score select                    ✅    0.0021 [0.501]  (0.5000)    +0.0005  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  9ccc850d-a894-45aa-887d-40917c30d7f1
🟣 Score select                    ✅    0.0017 [0.500]  (0.5000)    +0.0004  [V - B - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  05e1f450-8b54-455b-a299-e58a67826309
🟣 Score select                    ✅    0.0013 [0.500]  (0.5000)    +0.0003  [V - B G - -]   Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnera  bff0c41b-115c-473e-8488-97e750e4a1f8
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  [V - B G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  4b93915a-93c6-4469-b80c-1b44505a1574
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  d7b51647-52a8-4d2f-9a51-c5d8e206267a
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0002  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  3b8a6cbe-2fc5-49a1-8909-c13ffdbf26a5
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  142b00d4-b59d-4f34-a067-6a8f128f4037
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   d65e7691-9311-4cb7-9bb4-8530b514762e
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  6e89dedf-ae3e-4cd9-86a2-78b33f55d21f
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   79d617f1-e45b-479b-b2f7-1282ed82a1cf
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  ee1426b2-6f1a-47e8-ab3e-d61bb884f20d
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  05fe7e5c-83fc-47af-bb15-477bdaef8a9e
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  d0501226-fbc0-4bb4-9f40-d8c17e120454
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   034b68fc-d8f2-47a4-b8b7-2d71f60c9216
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  e35b1225-b38c-45ab-b912-6b842a12601b
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   646463c4-0744-45c2-8602-3ff93d18df9c
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Apes.docx                                 All great ape species are either endangered or critically en  aa8b1284-ca77-4071-b143-194dc382935b
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Cats.md                                   these breeds emerged without heavy human intervention: - mai  b3b143b5-646f-4829-9c98-d50fd95bbd35
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  cafbdf93-7d87-498a-9047-c09582360781
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  21c3e461-a335-497e-9a7a-b00c7198b1c9
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were revered, often associated with: - bastet (goddess   c21720b0-45b5-4272-ad93-2cab9b2f4a41
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  3d63edc9-87fc-47ff-acc6-b95176d23180
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Apes.docx                                 All great apes demonstrate remarkable cognitive abilities in  2fb0805a-0917-4812-82eb-e40e7e897611
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  3d2c3a5a-33b3-4533-8f0c-0935a576ec67
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  fefb1fc8-04ee-4f29-897c-499875223b50
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - climbing structures - scratching posts - window perches [s  e9961dfe-fdc5-4cc9-825f-88184f459913
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B - - -]   Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section  61c661e7-95ba-4f7b-8a3e-8d5b838079c4
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  36e11a78-ff7e-4b97-bb81-e8f31168c30c
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   a deep, structured exploration of domestic cats (felis catus  da37adb4-70a5-4cdc-b68b-5a93b7c2a119
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  a0df1bde-dec4-408c-a33b-4f9fea748612
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B - - -]   Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predat  66483802-a864-4282-a2e4-04ef9295d5ad
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   cats are often described as solitary, but this is an oversim  b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   ab6e4950-2b52-457a-8556-96eff6c86787
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airf  201c563d-1869-4712-87a4-69ae09557459
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - puzzle toys - training sessions - novel objects [section:   23a16ec5-2287-4291-8014-3190a315227c
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   spaying/neutering is essential to reduce: - stray population  ea4ae07c-8726-42f2-b82e-7f0260164bb9
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  terminology explained cold-blooded: a common everyday phrase  b75b1e48-1804-412c-a0e8-78e16556659c
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  ectotherm: the preferred scientific term for animals that re  4d3ac2c3-d06a-481a-9848-077c44ac9b00
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gestation lasts about 11  f9b6adfa-0b56-4272-828c-b8dae45f1dcf
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 2: Physical Characteristics Male lions weigh between 1  f08a31e0-7256-44cc-ae04-4322828f23ed
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are complex, adaptable, and endlessly fascinating creat  ecc9ea28-ee56-4262-a76a-c0d4fbbe8815
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encoura  dec20e7b-16e6-4e51-b5f2-9ddde306e9d5
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are crepuscular hunters with: - a high density of rod p  958bb011-87df-48fc-8a50-8c26189f8718
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were not bred for specific tasks early on. instead: - t  84e4699f-18cd-4759-805e-fc948e014cf8
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - human interaction - multi-cat households (when compatible)  c46075cc-6f17-4ee6-b1d1-dcf6e9b16143
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3.  9132b208-ec2a-45cf-93e8-5705426173db
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   free-roaming cats are estimated to kill billions of birds an  8d78b5d5-83fa-479e-98f1-7e1d154585c0
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats communicate through: - vocalizations: meows, chirps, tr  dfbd042e-3c83-4edd-8078-56a4cb1269bb
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   kittens engage in: - stalking. - pouncing. - wrestling. - ch  93b86ae5-ae22-43b6-87cf-6823594ab4c5
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats dominate digital culture: - memes (“i can has cheezburg  bb4ece55-ed3f-4d95-83ec-ca7cc64508e0
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats can detect frequencies up to ~64 khz, far beyond human   bd0a37a9-d555-43e8-93a8-afe8c2bd4b9d
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitam  17d5c082-1b33-4937-a859-7be8126d7c72
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  poikilotherm: a term describing organisms whose internal tem  5bf27c45-8b18-4c5d-90d5-ecfc46bd91e7
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - regular veterinary checkups - vaccinations - parasite cont  0eb97820-4eda-4820-9360-42c25c4962d7
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats form strong bonds but express affection differently fro  95e3d0fc-284d-410d-a4bd-b514ec9c7723
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - dental disease - kidney disease - hyperthyroidism - diabet  bef95802-6fed-436e-b237-1efc4a635fc5
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   the mechanism of purring is still debated. theories include:  c505b527-b0c5-47df-b666-bbd08701c981
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **os support**: certified for ubuntu 22.04 lts and windows  3b8c811a-ce93-49d3-bf05-592c80900f57
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **processors**: dual enterprise platinum 8500-series proce  ee0a1550-22cf-42fb-8f50-4dd94fb40f56
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **storage subsystem**: 8x 4tb nvme u.2 pcie gen 5 ssds, co  0ec7cbea-f4d6-423f-ace1-a387fa64c7ef
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **graphics**: accommodates up to quad-datacenter rtx 6000   03babbe4-7657-4413-9d26-5590fb01aba6
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **power delivery**: dual 2000w redundant titanium-rated po  d586643e-3a96-40d3-ba17-fcb47c34e584
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                the blazingfast workstation is an enterprise-grade computing  3d0a71be-614b-4d91-9bd2-6731404dfaf2
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   most adult cats are lactose intolerant. [section: the compre  99165bec-2929-4196-99f4-7e4e6a7abf86
🔵 Flow                               [F44] Low-recall rescue: started
🔵 Flow                               [F44] Low-recall rescue: rescued=0
🔵 Strategy: default              78 chunks selected after thresholding  0.5000  single-chunk boost ×1.25
🔵 Chunk selector: Score          Ranked     Selected 50 chunks.
🔵 Selected                       50 chunks selected
   ⚪ Selected                        #   Score [Sigmoid]  File                                      Text                                                                    Chunk ID
   ⚪ Selected                       ------------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Selected                        1    1.0000 [0.725]  Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metabolic rate to   4d06580e-2ab1-45e5-9f0c-427bc5efcb6d
   ⚪ Selected                        2    0.9926 [0.723]  Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for the  fa16d417-c3a8-4d68-bbb6-cca415b11997
   ⚪ Selected                        3    0.3529 [0.585]  Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations face multiple  30a68978-3688-4e50-9194-19e4ee63b228
   ⚪ Selected                        4    0.3129 [0.575]  Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and sc  5dc608c1-0b72-4adf-abe2-a21e63a295f1
   ⚪ Selected                        5    0.0862 [0.521]  Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpi  8f949bae-5968-4583-89b6-9fd2a4535eef
   ⚪ Selected                        6    0.0826 [0.520]  Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized fo  660f52d6-8aeb-491d-85d9-4c8264230794
   ⚪ Selected                        7    0.0116 [0.503]  Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting the rainf  391121e7-0909-4457-8542-156d0efcd8c6
   ⚪ Selected                        8    0.0077 [0.502]  Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beet  79dadebf-9ea1-4958-b97c-28ec175fe1eb
   ⚪ Selected                        9    0.0070 [0.502]  Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Africa. They  e10ea481-ef83-4a38-8522-ab25047ac0e4
   ⚪ Selected                       10    0.0043 [0.501]  Meerkats.md                               meerkats are small members of the mongoose family. their scientific na  3fa1c6d1-14e8-4edb-87d1-33171cea96a4
   ⚪ Selected                       11    0.0025 [0.501]  Apes.docx                                 Gorillas are the largest living primates, with males weighing up to 20  0a9dc2e8-ffc2-4a1c-a4da-33770fd87c92
   ⚪ Selected                       12    0.0021 [0.501]  Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrates that liv  9ccc850d-a894-45aa-887d-40917c30d7f1
   ⚪ Selected                       13    0.0019 [0.500]  Elephants.jpg                             elephants large, long-lived mammals family elephantidae, represented t  735ba456-82f5-4b41-997d-b6bbe607f28f
   ⚪ Selected                       14    0.0017 [0.500]  Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the o  05e1f450-8b54-455b-a299-e58a67826309
   ⚪ Selected                       15    0.0013 [0.500]  Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnerable by the  bff0c41b-115c-473e-8488-97e750e4a1f8
   ⚪ Selected                       16    0.0012 [0.500]  LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo taxonomy f  7554eb9e-5aa6-42eb-9617-cbc2f9474c0b
   ⚪ Selected                       17    0.0009 [0.500]  Apes.docx                                 Great apes (Hominidae) are the closest living relatives to humans, sha  4b93915a-93c6-4469-b80c-1b44505a1574
   ⚪ Selected                       18    0.0007 [0.500]  Meerkats.md                               this reference points to an image outside both the project and doc_dir  d7b51647-52a8-4d2f-9a51-c5d8e206267a
   ⚪ Selected                       19    0.0006 [0.500]  Meerkats.md                               the following picture contains additional searchable information that   3b8a6cbe-2fc5-49a1-8909-c13ffdbf26a5
   ⚪ Selected                       20    0.0006 [0.500]  Meerkats.md                               this second picture contains a different set of facts. it should be in  142b00d4-b59d-4f34-a067-6a8f128f4037
   ⚪ Selected                       21    0.0005 [0.500]  Fish.txt                                  ecological roles and importance fish are central to aquatic food webs:  d65e7691-9311-4cb7-9bb4-8530b514762e
   ⚪ Selected                       22    0.0005 [0.500]  Meerkats.md                               meerkats: finding food meerkats dig through sand and soil with strong   6e89dedf-ae3e-4cd9-86a2-78b33f55d21f
   ⚪ Selected                       23    0.0005 [0.500]  Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish), cartilagin  79d617f1-e45b-479b-b2f7-1282ed82a1cf
   ⚪ Selected                       24    0.0005 [0.500]  Cats.md                                   cats suffered during periods of superstition, especially black cats. i  ee1426b2-6f1a-47e8-ab3e-d61bb884f20d
   ⚪ Selected                       25    0.0004 [0.500]  Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG   05fe7e5c-83fc-47af-bb15-477bdaef8a9e
   ⚪ Selected                       26    0.0004 [0.500]  Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thousands years  d0501226-fbc0-4bb4-9f40-d8c17e120454
   ⚪ Selected                       27    0.0003 [0.500]  Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and o  034b68fc-d8f2-47a4-b8b7-2d71f60c9216
   ⚪ Selected                       28    0.0003 [0.500]  Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - o  e35b1225-b38c-45ab-b912-6b842a12601b
   ⚪ Selected                       29    0.0003 [0.500]  Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a raised loo  646463c4-0744-45c2-8602-3ff93d18df9c
   ⚪ Selected                       30    0.0003 [0.500]  Apes.docx                                 All great ape species are either endangered or critically endangered.   aa8b1284-ca77-4071-b143-194dc382935b
   ⚪ Selected                       31    0.0002 [0.500]  Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they belong to th  8e2126a5-4666-4a8d-be7e-c36a1a8a47e9
   ⚪ Selected                       32    0.0002 [0.500]  Cats.md                                   these breeds emerged without heavy human intervention: - maine coon -   b3b143b5-646f-4829-9c98-d50fd95bbd35
   ⚪ Selected                       33    0.0002 [0.500]  Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, working toget  cafbdf93-7d87-498a-9047-c09582360781
   ⚪ Selected                       34    0.0002 [0.500]  Cats.md                                   cats have lived alongside humans for thousands of years, yet they rema  21c3e461-a335-497e-9a7a-b00c7198b1c9
   ⚪ Selected                       35    0.0001 [0.500]  Cats.md                                   cats were revered, often associated with: - bastet (goddess of protect  c21720b0-45b5-4272-ad93-2cab9b2f4a41
   ⚪ Selected                       36    0.0001 [0.500]  Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images contain u  3d63edc9-87fc-47ff-acc6-b95176d23180
   ⚪ Selected                       37    0.0001 [0.500]  Apes.docx                                 All great apes demonstrate remarkable cognitive abilities including se  2fb0805a-0917-4812-82eb-e40e7e897611
   ⚪ Selected                       38    0.0001 [0.500]  Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworm  3d2c3a5a-33b3-4533-8f0c-0935a576ec67
   ⚪ Selected                       39    0.0001 [0.500]  Dogs.png                                  impact dogs human well-being. despite many strengths, dogs also face c  fefb1fc8-04ee-4f29-897c-499875223b50
   ⚪ Selected                       40    0.0001 [0.500]  Cats.md                                   - climbing structures - scratching posts - window perches [section: th  e9961dfe-fdc5-4cc9-825f-88184f459913
   ⚪ Selected                       41    0.0001 [0.500]  Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section: the comp  61c661e7-95ba-4f7b-8a3e-8d5b838079c4
   ⚪ Selected                       42    0.0001 [0.500]  Dogs.png                                  tasks. understanding breed-specific endencies essential training, welf  36e11a78-ff7e-4b97-bb81-e8f31168c30c
   ⚪ Selected                       43    0.0001 [0.500]  Cats.md                                   a deep, structured exploration of domestic cats (felis catus) [section  da37adb4-70a5-4cdc-b68b-5a93b7c2a119
   ⚪ Selected                       44    0.0001 [0.500]  Cats.md                                   as placental mammals, cats give live birth and nurse their young with   a0df1bde-dec4-408c-a33b-4f9fea748612
   ⚪ Selected                       45    0.0001 [0.500]  Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predation, traff  66483802-a864-4282-a2e4-04ef9295d5ad
   ⚪ Selected                       46    0.0001 [0.500]  Cats.md                                   cats are often described as solitary, but this is an oversimplificatio  b10bd26a-24c1-40a1-8e4f-c1a79e5419cb
   ⚪ Selected                       47    0.0001 [0.500]  Cats.md                                   they have a righting reflex, but falls from low heights can be dangero  ab6e4950-2b52-457a-8556-96eff6c86787
   ⚪ Selected                       48    0.0000 [0.500]  Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airflow change  201c563d-1869-4712-87a4-69ae09557459
   ⚪ Selected                       49    0.0000 [0.500]  Cats.md                                   - puzzle toys - training sessions - novel objects [section: the compre  23a16ec5-2287-4291-8014-3190a315227c
   ⚪ Selected                       50    0.0000 [0.500]  Cats.md                                   spaying/neutering is essential to reduce: - stray populations - shelte  ea4ae07c-8726-42f2-b82e-7f0260164bb9
   ⚪ KeywordActionSplitter          Final context query_id=0: 50 associated chunks for 'Where do hedgehogs live?' (association is not proof of answer support)
   ⚪ ChunkSelect                    After chunk selection: 50/78 kept
🔵 Flow                           [F46] Build context: started
🔵 Flow                               [F49] Compute retrieval confidence: started
🔵 Selection Confidence           🟡 MEDIUM C_heuristic=0.77 selected_chunks=50 rerank_fallback=off
🔵 Retrieval Orchestration        language: en      retrieval completed chosen=50 context_chars=42534
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈8587 → max_output_tokens=2048
🔵 Resolved token params          max_output_tokens(api: max_tokens)=2048  num_ctx=32768  (override: max_tokens=None  num_ctx=None)
🔵 LLM Plan                       Answer generation: producing the final grounded response from retrieved context chunks.
🔵 Flow                           [F50] Generate answer: started
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈8587 → num_predict=2048
🔵 Call LLM                       Stage: Run user prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CHAT purpose: Inference
🔵 Call LLM                       options: {'temperature': 0.1, 'top_k': 40, 'top_p': 0.92, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:10
🔵 Flow                           [F51] Answer compliance: started
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_compliance_language): HIGH (confidence: 100%, threshold: 60%)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PIPELINE_CHECK
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
   ⚪ Grounding                      Inference answer before grounding validation:
   ↳                                 ### Answer
   ↳                                 Hedgehogs occupy a wide range of habitats, including woodlands, grasslands, suburban gardens, and agricultural edges. They are native to much of Europe, parts of
   ↳                                 Asia, and Africa, with species adapted to local climates. Hedgehogs favor environments that provide cover, such as hedgerows and mixed vegetation. Urban and
   ↳                                 suburban areas can be hospitable when green spaces, hedges, and gardens are available, though fragmentation and human activity create new risks.
🔵 Flow                           [F52] Verify grounding: started
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_grounding_language): HIGH (confidence: 100%, threshold: 60%)
🔵 Deleted chat context           Deleted chat context for MyFirstChat in Test_embedder_bge_m3_ChatContext
   ⚪ QueryRewrite                   Stored conversation annotations for turn 1 (7324 bytes).
🔵 Add chat context               Upserted turn 1 for chat_name=MyFirstChat file_tag='' lang='english' to Test_embedder_bge_m3_ChatContext
   ⚪ Retrieval Orchestration        Stored query history forms orig='where do hedgehogs live?' flow_translation_source='Where do hedgehogs live?' final_retrieval_query='Where do hedgehogs live?'
   ↳                                 effective_reason='rewritten'
🔵 Flow                           [F55] LLM answer-text review: started
🔵 TokenBudget                    Authoritative budget=256 vs caller estimate=0; using authoritative value
🔵 TokenBudget                    [qwen2_5_7b_instruct] num_ctx=8192 prompt≈383 → num_predict=256
🔵 Call LLM                       Stage: Answer-text LLM review
🔵 Call LLM                       Model: qwen2_5_7b_instruct prompt template: None purpose: Judge
🔵 Call LLM                       options: {'temperature': 0.0, 'num_predict': 256, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_7b_instruct took 00:00
🔵 Flow                           [F53] Heuristic diagnostics: started
🔵 Flow                           [F54] Mark answer evidence: started
🔵 Flow                           [F56] Mark source documents: started
🔵 VisualMarker                   Hedgehogs.pdf: 64 new highlights on physical pages 1, 2, 3.
🔵 VisualMarker                   Prepared 1 highlighted document(s) (in memory)
🔵                                Chatter RAG Query LMM: qwen2_5_14b_instruct
💬 >
 📄 *Original query: "where do hedgehogs live?"*
 🔍 *Rewritten query: "Where do hedgehogs live?"*

 🔎 *Expanded / alternate retrieval queries (executed):*
 • "Wo leben Igel?"
 • "hedgehog habitat distribution"
 • "Verteilung des Lebensraums Igel"

 ⚡ *Action: "(none)"*
 📋 Self-contained answer instruction: Using only the retrieved context, describe where hedgehogs live.
 🎯 Resolved information subject: Where do hedgehogs live?

 Answer: 📚 Local-only search — web search is off; only local sources are searched.

 Answer

 Hedgehogs occupy a wide range of habitats, including woodlands, grasslands, suburban gardens, and agricultural edges. They are native to much of Europe, parts of Asia, and Africa, with species adapted
 to local climates. Hedgehogs favor environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can be hospitable when green spaces, hedges, and gardens are
 available, though fragmentation and human activity create new risks.
🔵 Grounded answer                Grounded browser page (click to open; expires after 1800 s or at shutdown):
   http://127.0.0.1:11436/marked/LCKd_mN9csfQAAcw5EnPDvKnQYZM0vdEZQWV1XL0JCU.html

 Grounded docs, sources and metadata

 File/Path                                       Metadata
 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 🟢 Grounded: D:/RAG-LCC/TestDocs/Hedgehogs.pdf  DocTitle: Hedgehog Overview; Subject: Hedgehog facts and embedded-image OCR; Creator: Matplotlib v3.11.2, https://matplotlib.org; Producer: Matplotlib
 Source: D:/RAG-LCC/TestDocs/Hedgehogs.pdf       pdf backend v3.11.2; DocCreated: 2026-12-02 09:59:19+02:00; DocModified: 2026-12-02 11:48:17+01:00; Pages: 1, 2, 3
 Source: D:/RAG-LCC/TestDocs/Apes.docx           Author: python-docx; DocCreated: 2013-12-23 23:15:00+00:00; DocModified: 2013-12-23 23:15:00+00:00
 Source: D:/RAG-LCC/TestDocs/Mealworm.pdf        Producer: pypdf; Pages: 1, 2, 3
 Source: D:/RAG-LCC/TestDocs/Meerkats.md         FileSizeBytes: 1627; FileModified: 2026-12-03 09:29:44.224368
 Source: D:/RAG-LCC/TestDocs/Fish.txt            FileSizeBytes: 3474; FileModified: 2026-12-03 09:29:44.220772
 Source: D:/RAG-LCC/TestDocs/Elephants.jpg       FileSizeBytes: 282341; FileModified: 2026-06-23 14:17:15.110956
 Source: D:/RAG-LCC/TestDocs/Lions.pptx          DocCreated: 2013-01-27 09:14:16; DocModified: 2013-01-27 09:15:58; LastModifiedBy: Steve Canny
 Source: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx   Author: openpyxl; DocCreated: 2026-04-15 12:24:52; DocModified: 2026-04-15 12:24:52
 Source: D:/RAG-LCC/TestDocs/Cats.md             FileSizeBytes: 7323; FileModified: 2026-12-03 09:29:44.222557
 Source: D:/RAG-LCC/TestDocs/Dogs.png            FileSizeBytes: 634064; FileModified: 2026-12-03 09:29:44.211583

 Filter chain algo results

 Query compliance check                                                                               Answer compliance check
 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 ✅ Depth   🟢 0 algos passed threshold vs. required 2                                                ✅ Depth   🟢 1 algos passed threshold vs. required 4
 ✅ Breadth 🟢 1 algos had a score      vs. required 3                                                ✅ Breadth 🟢 1 algos had a score      vs. required 4

 Answer confidence: 🟡 MEDIUM

 Retrieval and heuristic confidence:

 Retriever →  Lang  Hits      Best  Fusion →          Result  Reranker →    Result  Heuristic           Value  Meaning
 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 Vector       de      10     0.571  Mode        language RRF  Status      executed  C_heuristic          0.77  uncalibrated retrieval heuristic in [0,1], not a probability.
 Vector       en      78     0.311  Candidates            88  Scored            87  C_top_score          0.36  weighted best-chunk signal (0.50 x top_score).
 BM25         de       9     4.230  After cap             88  Best logit     0.968  C_mean_top3          0.20  weighted top-3 stability (0.30 x mean_top3).
 BM25         en      34     8.058  Best RRF          0.0645  Mean top 3     0.756  C_slot_utilization   0.15  weighted evidence-slot utilization (0.15 x slot_utilization).
 Graph        en      50  2475.000                            Selected          50  C_local_share        0.05  weighted local-source share (0.05 x local_share).
 Regex        en       7     1.000                                                  C_fallback_penalty   0.00  subtraction when low-confidence rerank fallback was used.
                                                                                    top_score            0.72  best normalized selected-chunk retrieval score.
                                                                                    mean_top3            0.68  average normalized score of the first 3 selected chunks.
                                                                                    slot_utilization     1.00  selected_chunks / final_chunks_to_llm, capped at 1.00.
                                                                                    local_share          1.00  fraction of selected chunks not marked as web.
                                                                                    selected_chunks        50  number of selected evidence chunks.
                                                                                    rerank_fallback       off  whether fallback rerank logic was triggered.


  Heuristic metric                                                                                      Judge: qwen2_5_7b_instruct
  (no answer quality verification)  Value  Meaning                                                      (answer text only)          Value  Meaning
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  Evidence relevance                 0.74  Top retrieval scores and fallback status.                    Internal consistency         1.00  Contradictions within the answer.
  Retrieval capacity utilization     1.00  Selected chunks versus target and evidence quantity.         Explanation clarity          1.00  Understandability of the explanation.
  Evidence availability              0.79  Retrieval relevance and availability, not citation support.


 Subjective ratings, not probabilities. The judge sees neither the question nor source evidence and may share the generator's blind spots. Accuracy, answer completeness, reasoning validity, and
 citation support: not assessed.
help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
flow: show the current flow  ·  clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>  summarize:

? Select from history (store=Test_embedder_bge_m3_MyFirstChat): Hedgehogs.pdf @ D:/RAG-LCC/TestDocs/Hedgehogs.pdf
🔵 Summarize                      Selecting indexed file by FileName + FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
🔵 Summarize                      Summarizing all 6 indexed chunks.
🔵 Progress                       Preparing summary chunks: 6/6 chunk [00:00, 13141.42chunk/s]
🔵 Progress                       Preparing summary batches: 6/6 part [00:00, 17464.14part/s]
🔵 Progress                       Summarize batches: 0/1 batch
   ⚪ Summarize                      Calling LLM for document chunk summarization: model=qwen2_5_14b_instruct, chunks=6.
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈752 → num_predict=2048
🔵 Call LLM                       Stage: Summarize document chunks
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: None purpose: Document summarization
🔵 Call LLM                       options: {'temperature': 0.3, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:15
🔵 Progress                       Summarize batches: 1/1 batch [00:00, ?batch/s]
🔵 Progress                       Final summary: 1/1 merge [00:10, 10.45s/merge]
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_compliance_language): HIGH (confidence: 100%, threshold: 60%)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_grounding_language): HIGH (confidence: 100%, threshold: 60%)
   ⚪ QueryRewrite                   Stored conversation annotations for turn 2 (9031 bytes).
🔵 Add chat context               Upserted turn 2 for chat_name=MyFirstChat file_tag='D:/RAG-LCC/TestDocs/Hedgehogs.pdf' lang='english' to Test_embedder_bge_m3_ChatContext
   ⚪ Retrieval Orchestration        Stored query history forms orig='summarize: D:/RAG-LCC/TestDocs/Hedgehogs.pdf' flow_translation_source='' final_retrieval_query='' effective_reason=''
🔵 TokenBudget                    Authoritative budget=256 vs caller estimate=0; using authoritative value
🔵 TokenBudget                    [qwen2_5_7b_instruct] num_ctx=8192 prompt≈332 → num_predict=256
🔵 Call LLM                       Stage: Answer-text LLM review
🔵 Call LLM                       Model: qwen2_5_7b_instruct prompt template: None purpose: Judge
🔵 Call LLM                       options: {'temperature': 0.0, 'num_predict': 256, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_7b_instruct took 00:00
🔵 VisualMarker                   Image outlines in the retrieval color indicate related OCR terms, not verified summary claims.
🔵 VisualMarker                   Hedgehogs.pdf: 7 new highlights on physical pages 1, 2, 3.
🔵 VisualMarker                   Prepared 1 highlighted document(s) (in memory)
Original query: summarize:

💬 >
 Answer: 📚 Local-only search — web search is off; only local sources are searched.

 Summarizing document: D:/RAG-LCC/TestDocs/Hedgehogs.pdf

 Summary of Hedgehogs.pdf

 Hedgehogs, nocturnal mammals with spiny coats, belong to the Erinaceidae family and are found in Europe, Asia, and Africa. They feed on insects, fruits, and eggs, and their anatomy includes protective
 quills, dense fur, and a high metabolic rate. Hedgehogs hibernate in cold climates and live in various environments, from woodlands to suburban areas. They reproduce with a 30 to 40-day gestation
 period. Conservation efforts focus on habitat loss, road mortality, and urban hazards, while their cultural and scientific importance is acknowledged through folklore and research.

 Grounded docs, sources and metadata

 File/Path                                       Metadata
 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 🟢 Grounded: D:/RAG-LCC/TestDocs/Hedgehogs.pdf  DocTitle: Hedgehog Overview; Subject: Hedgehog facts and embedded-image OCR; Creator: Matplotlib v3.11.2, https://matplotlib.org; Producer: Matplotlib
 Source: D:/RAG-LCC/TestDocs/Hedgehogs.pdf       pdf backend v3.11.2; DocCreated: 2026-12-02 09:59:19+02:00; DocModified: 2026-12-02 11:48:17+01:00; Pages: 1, 2, 3

 Filter chain algo results

 Query compliance check: skipped for summary commands.

 Answer compliance check



  ───────────────────────────────────────────────────────
  ✅ Depth    🟢 1 algos passed threshold  vs. required 4
  ✅ Breadth  🟢 1 algos had a score       vs. required 4

 Answer confidence: 🟠 LOW

 Heuristic Confidence:

 Note: Document summary: all indexed file chunks were used; no relevance ranking was performed, so retrieval relevance scores are unavailable. This heuristic score is not a factual-accuracy
 probability.

 Metric                                   Value  Meaning
 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
 C_heuristic                               0.07  uncalibrated retrieval heuristic in [0,1], not a probability.
 C_top_score                               0.00  weighted best-chunk signal (0.50 x top_score).
 C_mean_top3                               0.00  weighted top-3 stability (0.30 x mean_top3).
 C_slot_utilization                        0.02  weighted evidence-slot utilization (0.15 x slot_utilization).
 C_local_share                             0.05  weighted local-source share (0.05 x local_share).
 C_fallback_penalty                        0.00  subtraction when low-confidence rerank fallback was used.
 top_score                                 0.00  best normalized selected-chunk retrieval score.
 mean_top3                                 0.00  average normalized score of the first 3 selected chunks.
 slot_utilization                          0.12  selected_chunks / final_chunks_to_llm, capped at 1.00.
 local_share                               1.00  fraction of selected chunks not marked as web.
 selected_chunks                              6  number of selected evidence chunks.
 rerank_fallback                            off  whether fallback rerank logic was triggered.


  Heuristic metric                                                                                      Judge: qwen2_5_7b_instruct
  (no answer quality verification)  Value  Meaning                                                      (answer text only)                 Value  Meaning
  ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  Evidence relevance                 0.10  Top retrieval scores and fallback status.                    Internal consistency                1.00  Contradictions within the answer.
  Retrieval capacity utilization     0.38  Selected chunks versus target and evidence quantity.         Explanation clarity         not assessed  Understandability of the explanation.
  Evidence availability              0.30  Retrieval relevance and availability, not citation support.


 Subjective ratings, not probabilities. The judge sees neither the question nor source evidence and may share the generator's blind spots. Accuracy, answer completeness, reasoning validity, and
 citation support: not assessed.
help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
flow: show the current flow  ·  clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
🔍 Pinned document (chat and summarize): D:/RAG-LCC/TestDocs/Hedgehogs.pdf
💬 Your actual query>

Exiting HarinezumIgel RAG chat.

🟢 RAG_CHAT_QUERIES:              0
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261223_214005.xlsx
🔵 Logs                           Have a look at RAG_CHAT_QUERIES .xlsx / .csv file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261223_214005.xlsx /
↳                                 D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261223_214005.csv
🔵 Logs                           Confidence log CSV: D:\RAG-LCC\logs\RAGChat\RAGChat_CONFIDENCE_FLAT_20261223_214005.csv
🔵 Logs                           Performance log: D:\RAG-LCC\logs\Performance\RAGChat_Performance_20261223_204104.log

🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_e416onmp' deleted.
🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_zg6ru2tz' deleted.
(.venv) PS D:\RAG-LCC>
```
