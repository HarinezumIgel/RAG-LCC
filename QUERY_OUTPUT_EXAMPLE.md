# Query Output Example

Please note that the **actual output includes more colors**; copying and pasting from the VS Code terminal may reduce it.

First query at debug level **Grounding**, showing the retrieved chunks and the grounding.
Second query at debug level **Standard**.
You can choose between 18 debug levels to gain insights in the pipeline.

```text
(.venv) PS D:\RAG-LCC> python .\src\Apps\RAGChat.py
🔵 Config path                    Checking configured filesystem path slots (root guard + presence check).
🔵 Config path                    For file-like slots, present means the containing directory exists.
🔵 Config path                    DOC_DIR                                                -> D:\RAG-LCC\TestDocs                       present                 : YES
🔵 Config path                    LOG_FILE                                               -> D:\RAG-LCC\compliance.log                 present (containing dir): YES
🔵 Config path                    _ABSOLUTE_PATH                                         -> D:\RAG-LCC                                present                 : YES
🔵 Config path                    _EXCLUSIONS_DIR                                        -> D:\RAG-LCC\Exclusions                     present                 : YES
🔵 Config path                    _HF_HOME                                               -> C:\Users\YOUR_USER\.cache                 present                 : YES
🔵 Config path                    _HF_HUB_CACHE                                          -> C:\Users\YOUR_USER\.cache\.hf-cache       present                 : YES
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
🦔              Version v1.0/1780 2026-12-29                            🦔
🦔                                                                      🦔
🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔


🔵 Environment variable           HF_HUB_OFFLINE=1
🔵 Environment variable           HF_DATASETS_OFFLINE=1
🔵 Environment variable           TRANSFORMERS_OFFLINE=1
🔵 Environment variable           LICENSE_DOWNLOAD=0
🔵 Environment variable           RAG_LCC_NW_TRACE=0
🔵 Environment variable           RAG_LCC_STACK_TRACE=1
🔵 Environment variable           ARGOS_MODEL_PROVIDER=OPENNMT
🔵 Environment variable           HF_HUB_DISABLE_PROGRESS_BARS=0
🔵 Environment variable           WEB_SEARCH_MODE=1
🔵 Environment variable           SERVE_RAGCHAT_GROUNDED_DOCS=1
🟡 Web search                     Web search is ENABLED (WEB_SEARCH_MODE="1"). User queries may be sent to the internet. Review LEGAL.md § Web Search
↳                                 and SECURITY.md before deploying.


🔵 VLLM                           Access to vLLM OpenAI-compatible Provider is enabled. https://192.168.100.50:4443/v1/chat/completions streaming: False
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 HF cache                       HF home: C:\Users\YOUR_USER\.cache HF hub cache: C:\Users\YOUR_USER\.cache\.hf-cache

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

Settings commands  (they change how your questions are answered)
  chat  or c:   collection, pinned file, metadata filter, web search, history, summary, display, debug
  flow  or f:   retrieval, reranking and answer settings
  name          open one setting, e.g. strategy
  name=value    set it directly, e.g. strategy=narrow
  help  or h:   explain all settings
  ↵             back to entering questions
 🛠️  Settings>chat
 🛠️  Settings>chat

  ▶ Chat settings
    ▶ Talk with             : collection='Test_embedder_bge_m3'  chat_name='MyFirstChat'
    ▶ Pinned file/metadata  : file=None  path=None  metadata=None
    ▶ Web search            : web_search='local_only'
    ▶ Chat Context          : history_keep=10  history_prune=5
    ▶ Display               : terminal_line_size=200  flow_visualizer=True
    ▶ Debug                 : debug_level=3300  debug_mode='le'

  ▶ Summarize settings
    ▶ Summary               : summary_length='medium'  summary_temperature=0.3  chunk_overlap=5

  ▶ Change settings         : enter chat, or the name of a setting
  ▶ Flow settings           : enter flow for retrieval, reranking and answer settings

 🛠️  Settings>flow
Flow NATIVE_ALL: ✓ scheduled if reached; ? conditional; – off
Settings: = row reuses its settings; + adds settings; config and env values are fixed.
Step                                                | Status                                        | Settings
[F01] Prepare turn                                  | ✓ scheduled                                   | –
[F02] Detect input language                         | ✓ scheduled                                   | –
[F03] Resolve references                            | ? conditional: if rewrite mode is eligible    | query_rewrite=salient_fallback      pronoun_subst=true  use_chat_context=true  rewrite_context=3
                                                    |                                               | referent_confidence_threshold=0.75  referent_ambiguity_margin=0.05
[F04] Split request                                 | ✓ scheduled                                   | keyword_action_splitter=true  pronoun_subst=true  use_chat_context=true
For each question (if split; otherwise once):
    [F05] * Translate input query                   | ? conditional: if needed                      | retrieval_language=native
    [F06] * Contextual query rewrite                | ? conditional: if eligible                    | query_rewrite=salient_fallback  pronoun_subst=true  use_chat_context=true  rewrite_context=3
    [F07] * Retry native-language rewrite           | ? conditional: if needed                      | query_rewrite=salient_fallback  use_chat_context=true
    [F15] * Translate rewritten query               | ? conditional: if needed                      | = F05
[F08] Generate alternate queries                    | – off: alternates disabled for split requests | config: _MULTI_QUERY.enabled=true  keyword_action_splitter=true
For each final query:
    [F09] * Query compliance filter chain           | ✓ scheduled                                   | –
    [F10] * Query guard model                       | ✓ scheduled                                   | –
    [F11] * Service intent check                    | ? conditional: service only                   | –
    [F12] * Pronoun-resolution gate                 | ✓ scheduled                                   | –
    [F13] * Local intent check                      | ✓ scheduled                                   | –
[F14] Select vector store                           | ✓ scheduled                                   | –
For each question (if split; otherwise once):
    For each indexed language (xy), before local searches:
        [F20] * main Indexed WordNet expansion      | – off: disabled by flow or session            | indexed_wordnet=false  per_language_indexed_query=true
        [F20] * secondary Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           secondary_query=false
        [F20] * alternate Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true  indexed_queries_alternatives=true
        [F20] * keyword Indexed WordNet expansion   | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true
        [F21] * main Indexed query translation      | ? conditional: if needed                      | indexed_translate=true  per_language_indexed_query=true
        [F21] * secondary Indexed query translation | – off: secondary query disabled               | = F21/main +            secondary_query=false
        [F21] * alternate Indexed query translation | – off: alternates disabled for split requests | = F21/main +            keyword_action_splitter=true  indexed_queries_alternatives=true
        [F21] * keyword Indexed query translation   | ? conditional: if needed                      | = F21/main +            keyword_action_splitter=true
    [F22] * main Vector search                      | ✓ scheduled                                   | vector=true  vector_weight=1.0       fetch_k=100  main_retrieval_query_source=REWRITTEN_QUERY
    [F22] * secondary Vector search                 | – off: secondary query disabled               | = F22/main + secondary_query=false   secondary_guardrail_query_source=TRANSLATED_QUERY
    [F22] * alternate Vector search                 | – off: alternates disabled for split requests | = F22/main + vector_alternates=true  keyword_action_splitter=true
    [F22] * original Vector search                  | – off: original query disabled                | = F22/main + orig_lang_vector=false
    For each BM25 language and query variant (xy):
        [F23] * main BM25 search                    | ? conditional: per language / query           | bm25=true    bm25_weight=1.0                  fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F23] * secondary BM25 search               | – off: secondary query disabled               | = F23/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F23] * alternate BM25 search               | – off: alternates disabled for split requests | = F23/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F23] * original BM25 search                | – off: original query disabled                | = F23/main + orig_lang_vector=false
        [F23] * keyword BM25 search                 | ? conditional: per language / query           | = F23/main + keyword_action_splitter=true
    For each Graph/Regex language and query variant (xy):
        [F24] * main Graph search                   | ? conditional: per language / query           | graph=true   graph_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F24] * secondary Graph search              | – off: secondary query disabled               | = F24/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F24] * alternate Graph search              | – off: alternates disabled for split requests | = F24/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F24] * original Graph search               | – off: original query disabled                | = F24/main + orig_lang_vector=false
        [F25] * main Regex search                   | ? conditional: per language / query           | regex=true   regex_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F25] * secondary Regex search              | – off: secondary query disabled               | = F25/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F25] * alternate Regex search              | – off: alternates disabled for split requests | = F25/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F25] * original Regex search               | – off: original query disabled                | = F25/main + orig_lang_vector=false
    [F26] * Vector Fuse main and secondary results  | – off: disabled by flow or session            | secondary_query=false  vector=true  vector_weight=1.0
    [F26] * BM25 Fuse main and secondary results    | – off: disabled by flow or session            | secondary_query=false  bm25=true    bm25_weight=1.0
    [F26] * Graph Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  graph=true   graph_weight=1.0
    [F26] * Regex Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  regex=true   regex_weight=1.0
    [F27] * Vector Merge original-query results     | – off: disabled by flow or session            | orig_lang_vector=false  vector=true  vector_weight=1.0
    [F27] * indexed Merge original-query results    | – off: disabled by flow or session            | orig_lang_vector=false  bm25=true    graph=true  regex=true
    [F28] * Merge indexed alternate variants        | – off: indexed alternates disabled            | per_language_indexed_query=true  keyword_action_splitter=true  indexed_queries_alternatives=true
[F29] Merge split-question results                  | ? conditional: if split                       | keyword_action_splitter=true
[F30] Generate hypothetical passage                 | – off: disabled by flow or session            | hyde=false  hyde_weight=1.0
    [F31] primary HyDE vector search                | – off: disabled by flow or session            | = F30 + fetch_k=100
    For each additional HyDE language (xy):
        [F32] * Translate hypothetical passage      | – off: disabled by flow or session            | = F30 + indexed_translate=true  per_language_indexed_query=true
        [F31] * translated HyDE vector search       | – off: disabled by flow or session            | = F30 + fetch_k=100  indexed_translate=true  per_language_indexed_query=true
    [F33] Merge HyDE variants                       | – off: disabled by flow or session            | = F30
[F34] Web search                                    | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1  web_fetch_k=10  fetch_page_content=snippets only
    [F35] Web BM25 prefilter                        | – off: web search disabled                    | config: _WEB_SEARCH.bm25_pre_filter=0.1
    [F36] Web cosine prefilter                      | – off: web search disabled                    | config: _WEB_SEARCH.cosine_pre_filter=0.3
[F40] overall Local candidate fusion                | ? conditional                                 | –
[F40] * per-language Local candidate fusion         | ? conditional                                 | rerank=true
[F47] Cap local candidates                          | ? conditional                                 | fetch_k=100
[F48] Append web candidates                         | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1
[F41] Chunk deduplication                           | ? conditional: if enabled and candidates      | config: _CHUNK_DEDUP.enabled=true
[F42] overall Reranking                             | ✓ scheduled                                   | rerank=true     reranking_query_source=REWRITTEN_QUERY  web_weight=0.5
[F42] * per-question Reranking                      | ? conditional: if split and local candidates  | = F42/overall + keyword_action_splitter=true
[F45] Chunk selection                               | ✓ scheduled                                   | strategy=DEFAULT  context_chunks=50  threshold=0.5  file_cap=15  web_rerank_threshold=0.5
    [F43] Low-score fallback                        | ? conditional: if threshold conditions hold   | low_score_fallback=true  rerank=true  rerank_low_score_fallback=true
    [F44] Low-recall rescue                         | ? conditional: if eligible                    | low_recall_rescue=true  rerank=true  fetch_k=100  context_chunks=50
[F46] Build context                                 | ✓ scheduled                                   | –
    [F49] Compute retrieval confidence              | ✓ scheduled                                   | –
[F50] Generate answer                               | ? conditional                                 | temperature=0.1  top_p=0.92  top_k=40  max_output_tokens=auto  context_size=auto
                                                    |                                               | preferred_response_language=auto
[F51] Answer compliance                             | ? conditional                                 | –
[F52] Verify grounding                              | ? conditional: if mark_text and eligible      | grounding=true  mark_text=true
[F55] LLM answer-text review                        | ? conditional: if enabled                     | confidence_evaluation=both
[F53] Heuristic diagnostics                         | ? conditional: if enabled                     | = F55
[F54] Mark answer evidence                          | ? conditional: if eligible                    | = F52
[F56] Mark source documents                         | ? conditional: if eligible                    | = F52
 🛠️  Settings>
Enter your question, or one of these commands:
  new: your question                 start a new topic
  summarize: or s: [file or path]    summarize a file; without one, the pinned file or one used in this session
  chat: or c:   flow: or f:          change settings, then return here
  back: or b:                        back to the settings commands
  clear: or cl:                      clear the terminal
  help: or h:                        explain all commands and settings
  ↵ without a question               quit RAGChat
💬 Your question>  what do hedgehogs eat? create a table.

🔵 Retrieval Orchestration        Chosen orchestration flow: NATIVE_ALL
🔵 Orchestration Flow             ----------------------------------------------------
↳                                 NATIVE_ALL baseline: Keep query normalization in the user's language; enable splitting and reference resolution and rewriting according to the active rewrite mode.
↳                                 Search with vector, BM25, graph and regex; vector alternates are enabled when eligible. Shape and translate indexed queries per language bucket without WordNet. No
↳                                 secondary or original-language leg. Enable reranking against the rewritten query, fallback, rescue and grounding.
↳                                 Session overrides and runtime gates may change what runs.
↳                                 ----------------------------------------------------
🔵 Retrieval Orchestration        start retrieval turn
🔵 Retrieval Orchestration        prepare session context
Flow NATIVE_ALL: ✓ scheduled if reached; ? conditional; – off
Settings: = row reuses its settings; + adds settings; config and env values are fixed.
Step                                                | Status                                        | Settings
[F01] Prepare turn                                  | ✓ scheduled                                   | –
[F02] Detect input language                         | ✓ scheduled                                   | –
[F03] Resolve references                            | ? conditional: if rewrite mode is eligible    | query_rewrite=salient_fallback      pronoun_subst=true  use_chat_context=true  rewrite_context=3
                                                    |                                               | referent_confidence_threshold=0.75  referent_ambiguity_margin=0.05
[F04] Split request                                 | ✓ scheduled                                   | keyword_action_splitter=true  pronoun_subst=true  use_chat_context=true
For each question (if split; otherwise once):
    [F05] * Translate input query                   | ? conditional: if needed                      | retrieval_language=native
    [F06] * Contextual query rewrite                | ? conditional: if eligible                    | query_rewrite=salient_fallback  pronoun_subst=true  use_chat_context=true  rewrite_context=3
    [F07] * Retry native-language rewrite           | ? conditional: if needed                      | query_rewrite=salient_fallback  use_chat_context=true
    [F15] * Translate rewritten query               | ? conditional: if needed                      | = F05
[F08] Generate alternate queries                    | – off: alternates disabled for split requests | config: _MULTI_QUERY.enabled=true  keyword_action_splitter=true
For each final query:
    [F09] * Query compliance filter chain           | ✓ scheduled                                   | –
    [F10] * Query guard model                       | ✓ scheduled                                   | –
    [F11] * Service intent check                    | ? conditional: service only                   | –
    [F12] * Pronoun-resolution gate                 | ✓ scheduled                                   | –
    [F13] * Local intent check                      | ✓ scheduled                                   | –
[F14] Select vector store                           | ✓ scheduled                                   | –
For each question (if split; otherwise once):
    For each indexed language (xy), before local searches:
        [F20] * main Indexed WordNet expansion      | – off: disabled by flow or session            | indexed_wordnet=false  per_language_indexed_query=true
        [F20] * secondary Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           secondary_query=false
        [F20] * alternate Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true  indexed_queries_alternatives=true
        [F20] * keyword Indexed WordNet expansion   | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true
        [F21] * main Indexed query translation      | ? conditional: if needed                      | indexed_translate=true  per_language_indexed_query=true
        [F21] * secondary Indexed query translation | – off: secondary query disabled               | = F21/main +            secondary_query=false
        [F21] * alternate Indexed query translation | – off: alternates disabled for split requests | = F21/main +            keyword_action_splitter=true  indexed_queries_alternatives=true
        [F21] * keyword Indexed query translation   | ? conditional: if needed                      | = F21/main +            keyword_action_splitter=true
    [F22] * main Vector search                      | ✓ scheduled                                   | vector=true  vector_weight=1.0       fetch_k=100  main_retrieval_query_source=REWRITTEN_QUERY
    [F22] * secondary Vector search                 | – off: secondary query disabled               | = F22/main + secondary_query=false   secondary_guardrail_query_source=TRANSLATED_QUERY
    [F22] * alternate Vector search                 | – off: alternates disabled for split requests | = F22/main + vector_alternates=true  keyword_action_splitter=true
    [F22] * original Vector search                  | – off: original query disabled                | = F22/main + orig_lang_vector=false
    For each BM25 language and query variant (xy):
        [F23] * main BM25 search                    | ? conditional: per language / query           | bm25=true    bm25_weight=1.0                  fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F23] * secondary BM25 search               | – off: secondary query disabled               | = F23/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F23] * alternate BM25 search               | – off: alternates disabled for split requests | = F23/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F23] * original BM25 search                | – off: original query disabled                | = F23/main + orig_lang_vector=false
        [F23] * keyword BM25 search                 | ? conditional: per language / query           | = F23/main + keyword_action_splitter=true
    For each Graph/Regex language and query variant (xy):
        [F24] * main Graph search                   | ? conditional: per language / query           | graph=true   graph_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F24] * secondary Graph search              | – off: secondary query disabled               | = F24/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F24] * alternate Graph search              | – off: alternates disabled for split requests | = F24/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F24] * original Graph search               | – off: original query disabled                | = F24/main + orig_lang_vector=false
        [F25] * main Regex search                   | ? conditional: per language / query           | regex=true   regex_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F25] * secondary Regex search              | – off: secondary query disabled               | = F25/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F25] * alternate Regex search              | – off: alternates disabled for split requests | = F25/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F25] * original Regex search               | – off: original query disabled                | = F25/main + orig_lang_vector=false
    [F26] * Vector Fuse main and secondary results  | – off: disabled by flow or session            | secondary_query=false  vector=true  vector_weight=1.0
    [F26] * BM25 Fuse main and secondary results    | – off: disabled by flow or session            | secondary_query=false  bm25=true    bm25_weight=1.0
    [F26] * Graph Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  graph=true   graph_weight=1.0
    [F26] * Regex Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  regex=true   regex_weight=1.0
    [F27] * Vector Merge original-query results     | – off: disabled by flow or session            | orig_lang_vector=false  vector=true  vector_weight=1.0
    [F27] * indexed Merge original-query results    | – off: disabled by flow or session            | orig_lang_vector=false  bm25=true    graph=true  regex=true
    [F28] * Merge indexed alternate variants        | – off: indexed alternates disabled            | per_language_indexed_query=true  keyword_action_splitter=true  indexed_queries_alternatives=true
[F29] Merge split-question results                  | ? conditional: if split                       | keyword_action_splitter=true
[F30] Generate hypothetical passage                 | – off: disabled by flow or session            | hyde=false  hyde_weight=1.0
    [F31] primary HyDE vector search                | – off: disabled by flow or session            | = F30 + fetch_k=100
    For each additional HyDE language (xy):
        [F32] * Translate hypothetical passage      | – off: disabled by flow or session            | = F30 + indexed_translate=true  per_language_indexed_query=true
        [F31] * translated HyDE vector search       | – off: disabled by flow or session            | = F30 + fetch_k=100  indexed_translate=true  per_language_indexed_query=true
    [F33] Merge HyDE variants                       | – off: disabled by flow or session            | = F30
[F34] Web search                                    | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1  web_fetch_k=10  fetch_page_content=snippets only
    [F35] Web BM25 prefilter                        | – off: web search disabled                    | config: _WEB_SEARCH.bm25_pre_filter=0.1
    [F36] Web cosine prefilter                      | – off: web search disabled                    | config: _WEB_SEARCH.cosine_pre_filter=0.3
[F40] overall Local candidate fusion                | ? conditional                                 | –
[F40] * per-language Local candidate fusion         | ? conditional                                 | rerank=true
[F47] Cap local candidates                          | ? conditional                                 | fetch_k=100
[F48] Append web candidates                         | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1
[F41] Chunk deduplication                           | ? conditional: if enabled and candidates      | config: _CHUNK_DEDUP.enabled=true
[F42] overall Reranking                             | ✓ scheduled                                   | rerank=true     reranking_query_source=REWRITTEN_QUERY  web_weight=0.5
[F42] * per-question Reranking                      | ? conditional: if split and local candidates  | = F42/overall + keyword_action_splitter=true
[F45] Chunk selection                               | ✓ scheduled                                   | strategy=DEFAULT  context_chunks=50  threshold=0.5  file_cap=15  web_rerank_threshold=0.5
    [F43] Low-score fallback                        | ? conditional: if threshold conditions hold   | low_score_fallback=true  rerank=true  rerank_low_score_fallback=true
    [F44] Low-recall rescue                         | ? conditional: if eligible                    | low_recall_rescue=true  rerank=true  fetch_k=100  context_chunks=50
[F46] Build context                                 | ✓ scheduled                                   | –
    [F49] Compute retrieval confidence              | ✓ scheduled                                   | –
[F50] Generate answer                               | ? conditional                                 | temperature=0.1  top_p=0.92  top_k=40  max_output_tokens=auto  context_size=auto
                                                    |                                               | preferred_response_language=auto
[F51] Answer compliance                             | ? conditional                                 | –
[F52] Verify grounding                              | ? conditional: if mark_text and eligible      | grounding=true  mark_text=true
[F55] LLM answer-text review                        | ? conditional: if enabled                     | confidence_evaluation=both
[F53] Heuristic diagnostics                         | ? conditional: if enabled                     | = F55
[F54] Mark answer evidence                          | ? conditional: if eligible                    | = F52
[F56] Mark source documents                         | ? conditional: if eligible                    | = F52
🔵 Retrieval Orchestration        normalize user query
🔵 Flow                           [F01] Prepare turn: started
🔵 UserQuery                      Original user query: 'what do hedgehogs eat? create a table.'
   ⚪ QueryRewrite                   Rewrite mode=salient_fallback: run deterministic referent resolution before splitting.
🔵 Flow                           [F02] Detect input language: started
🔵 LangDetect                     Detected language: English (en) — confidence: 41% below threshold 73% — falling back to English
🔵 LangDetect                     Confidence level (raw_user_query): LOW (confidence: 41%, threshold: 73%)
   ⚪ QueryRewrite                   Original query: 'what do hedgehogs eat? create a table.'
   ↳                                 spaCy analysis (english):
   ↳                                 'what':      POS=PRON  TAG=WP  DEP=dobj  MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux   MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'hedgehogs': POS=NOUN  TAG=NNS DEP=nsubj MORPH=Number=Plur
   ↳                                 'eat':       POS=VERB  TAG=VB  DEP=ROOT  MORPH=VerbForm=Inf
   ↳                                 '?':         POS=PUNCT TAG=.   DEP=punct MORPH=PunctType=Peri
   ↳                                 'create':    POS=VERB  TAG=VB  DEP=ROOT  MORPH=VerbForm=Inf
   ↳                                 'a':         POS=DET   TAG=DT  DEP=det   MORPH=Definite=Ind|PronType=Art
   ↳                                 'table':     POS=NOUN  TAG=NN  DEP=dobj  MORPH=Number=Sing
   ↳                                 '.':         POS=PUNCT TAG=.   DEP=punct MORPH=PunctType=Peri
   ⚪ QueryRewrite                   Technical identifier detection: identified=False; matches=[]; query='what do hedgehogs eat? create a table.'
🔵 Flow                           [F03] Resolve references: started
   ⚪ ChatHistoryMetadata            Chat history is empty in the current scope and rewrite window.
   ⚪ QueryRewrite                   Referent resolution: not_needed  mode=salient_fallback  fallback=not_needed  sources=0  history_allowed=True  skipped_turns=0  threshold=0.75  margin=0.05
   ↳                                 input='what do hedgehogs eat? create a table.'  output='what do hedgehogs eat? create a table.'  use_chat_context=True  force_skip_rewrite=False
   ↳                                 enable_query_rewrite=True  enable_pronoun_substitution=True
   ↳                                 History annotations: cached_turns=[], reparsed_turns=[], skipped_turns=[], cached_mentions=0
   ↳                                 References: none
🔵 Flow                           [F02] Detect input language: started
🔵 Flow                           [F04] Split request: started
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'qwen2_5_7b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=8192 for qwen2_5_7b_instruct via vllm adapter
🔵 TokenBudget                    Model 'qwen2_5_7b_instruct': context_limit=8192 (below cap 32768 — using detected value)
🔵 TokenBudget                    Authoritative budget=2048 vs caller estimate=1024; using authoritative value
🔵 TokenBudget                    [qwen2_5_7b_instruct] num_ctx=8192 prompt≈2475 → num_predict=2048
🔵 Call LLM                       Stage: Keyword/action splitting
🔵 Call LLM                       Model: qwen2_5_7b_instruct prompt template: _PROMPT_KEYWORD_ACTION_SPLITTER purpose: Local retrieval decomposition
🔵 Call LLM                       options: {'temperature': 0.05, 'top_k': 10, 'top_p': 0.9, 'num_predict': 2048, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_7b_instruct took 00:01
🔵 KeywordActionSplitter          Query: What do hedgehogs eat?
↳                                 Action: Create a table.
   ⚪ QueryRewrite                   Self-contained request; skipping conversation history for all decomposed retrieval questions.
🔵 Flow                           [F02] Detect input language: question=1 started
   ⚪ QueryPlan                      Step 1: detected query language=english; query='What do hedgehogs eat?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='What do hedgehogs eat?'
🔵 LangDrift                      raw_query_language=english  history_rewrite_input_query='What do hedgehogs eat?'
🔵 LangDrift                      rewrite_language=english  history_rewrite_output_query='What do hedgehogs eat?'
🔵 LangDrift                      final_retrieval_query='What do hedgehogs eat?'
🔵 FinalQuery                     Final query for retrieval: 'What do hedgehogs eat?' (was: 'what do hedgehogs eat? create a table.')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryRewrite                   Rewrite mode: salient_fallback
   ↳                                 Final rewritten retrieval query (before retrieval gates):
   ↳                                   1: 'What do hedgehogs eat?'
   ↳                                 Final action: 'Create a table.'
🔵 QueryRewrite                   query rewrite flow:
↳                                 flow_translation_source_query='What do hedgehogs eat?'
↳                                 history_rewrite_output_query=(per-need or unavailable)
↳                                 final_retrieval_query='What do hedgehogs eat?'
↳                                 alternate_count=0
🔵 Retrieval Orchestration        language: en      apply retrieval gates
🔵 Flow                               [F09] * Query compliance filter chain: question=1 started
🔵 LangDetect                     Detected language: English (en) — confidence: 25% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 25%, threshold: 86%)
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
🔵 Retrieval Orchestration        original-language vector leg: off lang=en query='What do hedgehogs eat?' reason=disabled by orchestration flow
🔵 Retrieval Orchestration        language: en      stage plan flow=NATIVE_ALL mode=ALL guardrail=off original_leg=off rewrite=on pronouns=on rerank=on low_score_fallback=on low_recall_rescue=on
↳                                 grounding=on indexed_shape=on indexed_translate=on indexed_wordnet=off alt_queries=0 retrievers=v=on,b=on,g=on,r=on
🔵 Flow                           [F14] Select vector store: started
🟢 Chroma Collection              Using Chroma DB collection Test_embedder_bge_m3
🔵 VectorStore                    Set Chroma vector store. Name: Test_embedder_bge_m3 Path: D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3
🔵 Flow                           [F14] Select vector store: completed
🔵 Retrieval Orchestration        effective stage gates: flow=NATIVE_ALL mode=ALL web_mode=local_only local_stage=on web_stage=off
🔵 Retrieval Orchestration        language: en      retrieve local candidates mode=ALL
   ⚪ KeywordActionSplitter          Local query_id=0: 'What do hedgehogs eat?'
🔵 Retrieval Orchestration        discovered corpus language buckets: [de, en] active config buckets: [de, en, es, fr, it]
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Flow                                   [F21] * main Indexed query translation: question=1 started Lang=de
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'What do hedgehogs eat?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'What do hedgehogs eat?'
🔵 Flow                               [F22] * main Vector search: question=1 started
🔵 Flow                               [F22] * main Vector search: question=1 completed hits=88
   ⚪ Chroma                         Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance      Retrievers   File                                      Chunk ID
   ⚪ Chroma                         --------------------------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.7663     0.2337    0.2337  [V - - - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Chroma                              2        0.5999     0.4001    0.4001  [V - - - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Chroma                              3        0.5993     0.4007    0.4007  [V - - - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Chroma                              4        0.5848     0.4152    0.4152  [V - - - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Chroma                              5        0.5267     0.4733    0.4733  [V - - - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Chroma                              6        0.5217     0.4783    0.4783  [V - - - - -]    Mealworm.pdf                              23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Chroma                              7        0.5196     0.4804    0.4804  [V - - - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Chroma                              8        0.5125     0.4875    0.4875  [V - - - - -]    Lions.pptx                                5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Chroma                              9        0.5073     0.4927    0.4927  [V - - - - -]    Meerkats.md                               bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Chroma                             10        0.4956     0.5044    0.5044  [V - - - - -]    Kamele.txt                                c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ Chroma                             11        0.4896     0.5104    0.5104  [V - - - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Chroma                             12        0.4717     0.5283    0.5283  [V - - - - -]    Apes.docx                                 98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Chroma                             13        0.4701     0.5299    0.5299  [V - - - - -]    Mealworm.pdf                              7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Chroma                             14        0.4574     0.5426    0.5426  [V - - - - -]    Cats.md                                   e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Chroma                             15        0.4549     0.5451    0.5451  [V - - - - -]    Mealworm.pdf                              d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Chroma                             16        0.4530     0.5470    0.5470  [V - - - - -]    Elephants.jpg                             aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Chroma                             17        0.4409     0.5591    0.5591  [V - - - - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Chroma                             18        0.4369     0.5631    0.5631  [V - - - - -]    Cats.md                                   e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Chroma                             19        0.4338     0.5662    0.5662  [V - - - - -]    Cats.md                                   75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Chroma                             20        0.4254     0.5746    0.5746  [V - - - - -]    Fish.txt                                  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Chroma                             21        0.4235     0.5765    0.5765  [V - - - - -]    Cats.md                                   250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Chroma                             22        0.4214     0.5786    0.5786  [V - - - - -]    Kamele.txt                                e1b32c40-8793-47ef-ae01-ba7fce8f6a49
   ⚪ Chroma                             23        0.4162     0.5838    0.5838  [V - - - - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Chroma                             24        0.4156     0.5844    0.5844  [V - - - - -]    Kamele.txt                                6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ Chroma                             25        0.4119     0.5881    0.5881  [V - - - - -]    Cats.md                                   a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Chroma                             26        0.4098     0.5902    0.5902  [V - - - - -]    Dogs.png                                  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Chroma                             27        0.4089     0.5911    0.5911  [V - - - - -]    Cats.md                                   eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Chroma                             28        0.4067     0.5933    0.5933  [V - - - - -]    Lions.pptx                                ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Chroma                             29        0.4050     0.5950    0.5950  [V - - - - -]    Meerkats.md                               b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Chroma                             30        0.4034     0.5966    0.5966  [V - - - - -]    Apes.docx                                 8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Chroma                             31        0.4026     0.5974    0.5974  [V - - - - -]    Cats.md                                   7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Chroma                             32        0.4019     0.5981    0.5981  [V - - - - -]    Kamele.txt                                058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ Chroma                             33        0.4004     0.5996    0.5996  [V - - - - -]    Meerkats.md                               ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Chroma                             34        0.3986     0.6014    0.6014  [V - - - - -]    Meerkats.md                               993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Chroma                             35        0.3964     0.6036    0.6036  [V - - - - -]    Cats.md                                   9059489f-150b-4e90-a08e-d7246ce3f826
   ⚪ Chroma                             36        0.3938     0.6062    0.6062  [V - - - - -]    Apes.docx                                 28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Chroma                             37        0.3935     0.6065    0.6065  [V - - - - -]    Apes.docx                                 69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Chroma                             38        0.3929     0.6071    0.6071  [V - - - - -]    LionsAndApes.xlsx                         3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Chroma                             39        0.3909     0.6091    0.6091  [V - - - - -]    Kamele.txt                                2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ Chroma                             40        0.3891     0.6109    0.6109  [V - - - - -]    Apes.docx                                 ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Chroma                             41        0.3849     0.6151    0.6151  [V - - - - -]    Cats.md                                   ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Chroma                             42        0.3700     0.6300    0.6300  [V - - - - -]    Cats.md                                   61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Chroma                             43        0.3678     0.6322    0.6322  [V - - - - -]    Dogs.png                                  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Chroma                             44        0.3676     0.6324    0.6324  [V - - - - -]    Cats.md                                   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Chroma                             45        0.3619     0.6381    0.6381  [V - - - - -]    Cats.md                                   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Chroma                             46        0.3619     0.6381    0.6381  [V - - - - -]    Lions.pptx                                2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Chroma                             47        0.3557     0.6443    0.6443  [V - - - - -]    Cats.md                                   d152ace7-92f6-44dd-a40c-ef36f9a0a975
   ⚪ Chroma                             48        0.3538     0.6462    0.6462  [V - - - - -]    Cats.md                                   4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Chroma                             49        0.3530     0.6470    0.6470  [V - - - - -]    Fish.txt                                  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Chroma                             50        0.3528     0.6472    0.6472  [V - - - - -]    Dogs.png                                  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Chroma                             51        0.3505     0.6495    0.6495  [V - - - - -]    Fish.txt                                  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Chroma                             52        0.3501     0.6499    0.6499  [V - - - - -]    Cats.md                                   9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Chroma                             53        0.3498     0.6502    0.6502  [V - - - - -]    Cats.md                                   46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Chroma                             54        0.3484     0.6516    0.6516  [V - - - - -]    Apes.docx                                 d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Chroma                             55        0.3476     0.6524    0.6524  [V - - - - -]    Cats.md                                   6ab94026-84d0-4d51-8c99-c187971f5151
   ⚪ Chroma                             56        0.3428     0.6572    0.6572  [V - - - - -]    Cats.md                                   76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Chroma                             57        0.3424     0.6576    0.6576  [V - - - - -]    Cats.md                                   6be9c83b-3915-44c6-b841-871ee5105347
   ⚪ Chroma                             58        0.3424     0.6576    0.6576  [V - - - - -]    Meerkats.md                               ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Chroma                             59        0.3422     0.6578    0.6578  [V - - - - -]    Cats.md                                   b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Chroma                             60        0.3397     0.6603    0.6603  [V - - - - -]    Cats.md                                   30c1df8e-d8b5-4731-bd6f-0842fa555b64
   ⚪ Chroma                             61        0.3397     0.6603    0.6603  [V - - - - -]    Cats.md                                   e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Chroma                             62        0.3397     0.6603    0.6603  [V - - - - -]    Cats.md                                   8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Chroma                             63        0.3356     0.6644    0.6644  [V - - - - -]    Cats.md                                   df241936-e5b3-441b-a703-4b502089c517
   ⚪ Chroma                             64        0.3349     0.6651    0.6651  [V - - - - -]    Lions.pptx                                04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Chroma                             65        0.3346     0.6654    0.6654  [V - - - - -]    Meerkats.md                               6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Chroma                             66        0.3338     0.6662    0.6662  [V - - - - -]    Mealworm.pdf                              a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Chroma                             67        0.3326     0.6674    0.6674  [V - - - - -]    Lions.pptx                                9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Chroma                             68        0.3307     0.6693    0.6693  [V - - - - -]    Cats.md                                   3736a8de-deb4-43ad-84a5-2acf019bb512
   ⚪ Chroma                             69        0.3278     0.6722    0.6722  [V - - - - -]    Cats.md                                   3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Chroma                             70        0.3273     0.6727    0.6727  [V - - - - -]    Cats.md                                   ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Chroma                             71        0.3272     0.6728    0.6728  [V - - - - -]    Pferde.pdf                                adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ Chroma                             72        0.3217     0.6783    0.6783  [V - - - - -]    Meerkats.md                               e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Chroma                             73        0.3214     0.6786    0.6786  [V - - - - -]    Cats.md                                   48f02b54-bd38-4ac3-852f-918be24f7437
   ⚪ Chroma                             74        0.3206     0.6794    0.6794  [V - - - - -]    Cats.md                                   bef835de-3927-4b86-bdcd-7a4c45016738
   ⚪ Chroma                             75        0.3183     0.6817    0.6817  [V - - - - -]    Cats.md                                   2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Chroma                             76        0.3114     0.6886    0.6886  [V - - - - -]    Pferde.pdf                                66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ Chroma                             77        0.2993     0.7007    0.7007  [V - - - - -]    Pferde.pdf                                4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ Chroma                             78        0.2978     0.7022    0.7022  [V - - - - -]    Kamele.txt                                cda5b206-88cd-4f27-90d7-c7b7d7e4aa3a
   ⚪ Chroma                             79        0.2930     0.7070    0.7070  [V - - - - -]    Cats.md                                   161f25da-384f-47a4-a82c-36c0b935015f
   ⚪ Chroma                             80        0.2904     0.7096    0.7096  [V - - - - -]    Cats.md                                   7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Chroma                             81        0.2865     0.7135    0.7135  [V - - - - -]    BlazingFast_Workstation.md                32f70d98-f177-487c-804d-88942928b476
   ⚪ Chroma                             82        0.2759     0.7241    0.7241  [V - - - - -]    Fish.txt                                  dbdecede-b93b-4571-bda5-96bb0f7a5434
   ⚪ Chroma                             83        0.2668     0.7332    0.7332  [V - - - - -]    BlazingFast_Workstation.md                6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
   ⚪ Chroma                             84        0.2663     0.7337    0.7337  [V - - - - -]    BlazingFast_Workstation.md                f5a00596-2b44-428b-a5a8-5c1f693f02a3
   ⚪ Chroma                             85        0.2658     0.7342    0.7342  [V - - - - -]    BlazingFast_Workstation.md                b5412465-213f-4668-9bf5-642386171df0
   ⚪ Chroma                             86        0.2609     0.7391    0.7391  [V - - - - -]    BlazingFast_Workstation.md                851d2228-325d-4864-8620-6fd340592635
   ⚪ Chroma                             87        0.2355     0.7645    0.7645  [V - - - - -]    BlazingFast_Workstation.md                96d216c6-47be-490d-b4bb-fae09ed6deff
   ⚪ Chroma                             88        0.2183     0.7817    0.7817  [V - - - - -]    Pferde.pdf                                d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='What do hedgehogs eat?'
↳                                   staged='What do hedgehogs eat?'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='What do hedgehogs eat?'
↳                                   staged='Was essen Igel?'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'What do hedgehogs eat?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Was essen Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🟢 BM25                           Loaded persisted BM25 index (88 chunks, 1983 terms)
🔵 BM25                           Query: 'What do hedgehogs eat?'
🔵 Flow                                   [F23] * main BM25 search: question=1 started Lang=en
🔵 Flow                                   [F23] * main BM25 search: question=1 completed Lang=en hits=11
🟢 BM25                           BM25 retrieval returned 11 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        7.6994  [- - B - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ BM25                                2        6.7626  [- - B - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ BM25                                3        4.7332  [- - B - - -]    Meerkats.md                               bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ BM25                                4        3.6922  [- - B - - -]    Lions.pptx                                5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ BM25                                5        3.4623  [- - B - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ BM25                                6        3.1683  [- - B - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ BM25                                7        2.6113  [- - B - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ BM25                                8        2.5934  [- - B - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ BM25                                9        2.4508  [- - B - - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ BM25                               10        2.1181  [- - B - - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ BM25                               11        1.6779  [- - B - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='What do hedgehogs eat?'; hits={'BM25': 11, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Was essen Igel?'
🔵 Flow                                   [F23] * main BM25 search: question=1 started Lang=de
🔵 Flow                                   [F23] * main BM25 search: question=1 completed Lang=de hits=0
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🟢 Graph                          Loaded persisted graph index (88 chunks, 1227 entities)
🔵 Graph                          Query: 'What do hedgehogs eat?'
🔵 Flow                                   [F24] * main Graph search: question=1 started Lang=en
🔵 Flow                                   [F24] * main Graph search: question=1 completed Lang=en hits=50
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Graph                             Pos    GraphScore      Retrievers   File                                      Chunk ID
   ⚪ Graph                          -----------------------------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000  [- - - G - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Graph                               2     2186.0000  [- - - G - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Graph                               3     1369.0000  [- - - G - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Graph                               4      725.0000  [- - - G - -]    Fish.txt                                  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Graph                               5      687.0000  [- - - G - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Graph                               6      536.0000  [- - - G - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Graph                               7      528.0000  [- - - G - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Graph                               8      502.0000  [- - - G - -]    Mealworm.pdf                              23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Graph                               9      456.0000  [- - - G - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Graph                              10      411.0000  [- - - G - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Graph                              11      337.0000  [- - - G - -]    Mealworm.pdf                              d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Graph                              12      317.0000  [- - - G - -]    Apes.docx                                 ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Graph                              13      296.0000  [- - - G - -]    Fish.txt                                  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Graph                              14      289.0000  [- - - G - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Graph                              15      261.0000  [- - - G - -]    Fish.txt                                  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Graph                              16      201.0000  [- - - G - -]    Cats.md                                   ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Graph                              17      183.0000  [- - - G - -]    Mealworm.pdf                              7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Graph                              18      179.0000  [- - - G - -]    Mealworm.pdf                              a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Graph                              19      177.0000  [- - - G - -]    Cats.md                                   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Graph                              20      158.0000  [- - - G - -]    Apes.docx                                 98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🟢 Regex                          Loaded persisted regex index (88 chunks, 313 verbs, 992 nouns)
🔵 Regex                          Query: 'What do hedgehogs eat?'
🔵 Flow                                   [F25] * main Regex search: question=1 started Lang=en
🔵 Flow                                   [F25] * main Regex search: question=1 completed Lang=en hits=2
🟢 Regex                          Regex retrieval returned 2 chunks
   ⚪ Regex                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit      Retrievers   File                                      Chunk ID
   ⚪ Regex                          -------------------------------------------------------------------------------------------------------------
   ⚪ Regex                               1        3.2500         1         1  [- - - - R -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Regex                               2        3.2500         1         1  [- - - - R -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 2}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Was essen Igel?'
🔵 Flow                                   [F24] * main Graph search: question=1 started Lang=de
🔵 Flow                                   [F24] * main Graph search: question=1 completed Lang=de hits=10
🟢 Graph                          Graph retrieval returned 10 chunks
   ⚪ Graph                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Graph                             Pos    GraphScore      Retrievers   File                                      Chunk ID
   ⚪ Graph                          -----------------------------------------------------------------------------------------
   ⚪ Graph                               1     1792.0000  [- - - G - -]    Pferde.pdf                                66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ Graph                               2     1771.0000  [- - - G - -]    Kamele.txt                                2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ Graph                               3      326.0000  [- - - G - -]    Kamele.txt                                c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ Graph                               4      311.0000  [- - - G - -]    Pferde.pdf                                adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ Graph                               5      261.0000  [- - - G - -]    Pferde.pdf                                4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ Graph                               6      207.0000  [- - - G - -]    Kamele.txt                                e1b32c40-8793-47ef-ae01-ba7fce8f6a49
   ⚪ Graph                               7      202.0000  [- - - G - -]    Kamele.txt                                058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ Graph                               8      140.0000  [- - - G - -]    Pferde.pdf                                d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
   ⚪ Graph                               9       89.0000  [- - - G - -]    Kamele.txt                                6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ Graph                              10       76.0000  [- - - G - -]    Kamele.txt                                cda5b206-88cd-4f27-90d7-c7b7d7e4aa3a
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 10, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Was essen Igel?'
🔵 Flow                                   [F25] * main Regex search: question=1 started Lang=de
🔵 Flow                                   [F25] * main Regex search: question=1 completed Lang=de hits=0
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit      Retrievers   File                                      Chunk ID
   ⚪ Regex                          -------------------------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=0 hits: {'vector': 88, 'bm25': 11, 'graph': 60, 'regex': 2}
   ⚪ KeywordActionSplitter          BM25 keyword query: 'hedgehog diet table'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Flow                                   [F21] * keyword Indexed query translation: started Lang=de
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='hedgehog diet table'
↳                                   staged='hedgehog diet table'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 main_retrieval_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='hedgehog diet table'
↳                                   staged='Igel-Diät-Tisch'
↳                                 secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25' language: en      query: 'hedgehog diet table'
🔵 Retrieval Orchestration        retrievers='BM25' language: de      query: 'Igel-Diät-Tisch'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'hedgehog diet table'
🔵 Flow                                   [F23] * keyword BM25 search: started Lang=en
🔵 Flow                                   [F23] * keyword BM25 search: completed Lang=en hits=10
🟢 BM25                           BM25 retrieval returned 10 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        7.3605  [- - B - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ BM25                                2        3.5639  [- - B - - -]    Mealworm.pdf                              7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ BM25                                3        3.4623  [- - B - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ BM25                                4        3.1683  [- - B - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ BM25                                5        3.0847  [- - B - - -]    Lions.pptx                                5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ BM25                                6        2.9300  [- - B - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ BM25                                7        2.6113  [- - B - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ BM25                                8        2.5934  [- - B - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ BM25                                9        1.9432  [- - B - - -]    Dogs.png                                  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ BM25                               10        1.6779  [- - B - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='hedgehog diet table'; hits={'BM25': 10, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Igel-Diät-Tisch'
🔵 Flow                                   [F23] * keyword BM25 search: started Lang=de
🔵 Flow                                   [F23] * keyword BM25 search: completed Lang=de hits=0
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Igel-Diät-Tisch'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Flow                           [F29] Merge split-question results: started
🔵 Retrieval Orchestration        language: en      local docs fetched vector=88 bm25=13 graph=60 regex=2 hyde=0
🔵 Retrieval Orchestration        language: en      web stage skipped (web_mode=local_only)
🔵 Retrieval Orchestration        language: en      merge candidates and build context
🔵 Flow                           [F40] * per-language Local candidate fusion: started Lang=en
🔵 Flow                           [F40] * per-language Local candidate fusion: started Lang=de
🔵 Flow                           [F47] Cap local candidates: completed: language-interleaved cap=100
🔵 Merge                          Language-scoped RRF candidate pool languages=2 per_language={'en': 78, 'de': 10} interleaved=88/100
   ⚪ Merge                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Merge                             Pos    RRFScore                  Retrievers  File                            Chunk ID
   ⚪ Merge                          ----------------------------------------------------------------------------------------
   ⚪ Merge                               1      0.0627              [V - B G R -]   Hedgehogs.pdf                   1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Merge                               2      0.0323              [V - - G - -]   Kamele.txt                      c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ Merge                               3      0.0610              [V - B G R -]   Mealworm.pdf                    d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Merge                               4      0.0315              [V - - G - -]   Kamele.txt                      2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ Merge                               5      0.0467              [V - B G - -]   Hedgehogs.pdf                   bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Merge                               6      0.0313              [V - - G - -]   Pferde.pdf                      66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ Merge                               7      0.0465              [V - B G - -]   Hedgehogs.pdf                   2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Merge                               8      0.0313              [V - - G - -]   Kamele.txt                      e1b32c40-8793-47ef-ae01-ba7fce8f6a49
   ⚪ Merge                               9      0.0462              [V - B G - -]   Hedgehogs.pdf                   4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Merge                              10      0.0308              [V - - G - -]   Pferde.pdf                      adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ Merge                              11      0.0450              [V - B G - -]   Hedgehogs.pdf                   7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Merge                              12      0.0306              [V - - G - -]   Kamele.txt                      058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ Merge                              13      0.0449              [V - B G - -]   Hedgehogs.pdf                   bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Merge                              14      0.0304              [V - - G - -]   Kamele.txt                      6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ Merge                              15      0.0427              [V - B G - -]   Mealworm.pdf                    7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Merge                              16      0.0301              [V - - G - -]   Pferde.pdf                      4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ Merge                              17      0.0422              [V - B G - -]   Fish.txt                        ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Merge                              18      0.0290              [V - - G - -]   Pferde.pdf                      d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
   ⚪ Merge                              19      0.0421              [V - B G - -]   Lions.pptx                      5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Merge                              20      0.0288              [V - - G - -]   Kamele.txt                      cda5b206-88cd-4f27-90d7-c7b7d7e4aa3a
   ⚪ Merge                              21      0.0419              [V - B G - -]   Meerkats.md                     bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Merge                              22      0.0416              [V - B G - -]   Fish.txt                        c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Merge                              23      0.0299              [V - - G - -]   Mealworm.pdf                    23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Merge                              24      0.0283              [V - - G - -]   Fish.txt                        7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Merge                              25      0.0276              [V - - G - -]   Mealworm.pdf                    d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Merge                              26      0.0266              [V - - G - -]   Apes.docx                       98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Merge                              27      0.0261              [V - B - - -]   Dogs.png                        bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Merge                              28      0.0244              [V - - G - -]   Elephants.jpg                   aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Merge                              29      0.0244              [V - - G - -]   Apes.docx                       ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Merge                              30      0.0236              [V - - G - -]   Cats.md                         ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Merge                              31      0.0231              [V - - G - -]   Fish.txt                        0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Merge                              32      0.0231              [V - - G - -]   Apes.docx                       69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Merge                              33      0.0229              [V - - G - -]   Fish.txt                        5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Merge                              34      0.0229              [V - - G - -]   Meerkats.md                     b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Merge                              35      0.0228              [V - - G - -]   Cats.md                         5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Merge                              36      0.0224              [V - - G - -]   Cats.md                         a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Merge                              37      0.0222              [V - - G - -]   Apes.docx                       28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Merge                              38      0.0221              [V - - G - -]   Cats.md                         250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Merge                              39      0.0221              [V - - G - -]   Meerkats.md                     ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Merge                              40      0.0219              [V - - G - -]   Cats.md                         75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Merge                              41      0.0211              [V - - G - -]   Mealworm.pdf                    a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Merge                              42      0.0211              [V - - G - -]   Cats.md                         eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Merge                              43      0.0210              [V - - G - -]   Apes.docx                       8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Merge                              44      0.0210              [V - - G - -]   Cats.md                         9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Merge                              45      0.0206              [V - - G - -]   Cats.md                         6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Merge                              46      0.0204              [V - - G - -]   Lions.pptx                      2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Merge                              47      0.0204              [V - - G - -]   Meerkats.md                     6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Merge                              48      0.0203              [V - - G - -]   Lions.pptx                      04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Merge                              49      0.0203              [V - - G - -]   Dogs.png                        4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Merge                              50      0.0192              [V - - G - -]   Cats.md                         6ab94026-84d0-4d51-8c99-c187971f5151
   ⚪ Merge                              51      0.0192              [V - - G - -]   Cats.md                         161f25da-384f-47a4-a82c-36c0b935015f
   ⚪ Merge                              52      0.0190              [V - - G - -]   Cats.md                         e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Merge                              53      0.0190              [V - - G - -]   Cats.md                         ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Merge                              54      0.0186              [V - - G - -]   Cats.md                         b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Merge                              55      0.0184              [V - - G - -]   Cats.md                         3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Merge                              56      0.0184              [V - - G - -]   Cats.md                         6be9c83b-3915-44c6-b841-871ee5105347
   ⚪ Merge                              57      0.0182              [V - - G - -]   Lions.pptx                      9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Merge                              58      0.0182              [V - - G - -]   Cats.md                         df241936-e5b3-441b-a703-4b502089c517
   ⚪ Merge                              59      0.0174              [V - - G - -]   Fish.txt                        dbdecede-b93b-4571-bda5-96bb0f7a5434
   ⚪ Merge                              60      0.0172              [V - - G - -]   Cats.md                         bef835de-3927-4b86-bdcd-7a4c45016738
   ⚪ Merge                              61      0.0170              [V - - G - -]   Cats.md                         2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Merge                              62      0.0137              [V - - - - -]   Cats.md                         e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Merge                              63      0.0130              [V - - - - -]   Cats.md                         e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Merge                              64      0.0118              [V - - - - -]   Lions.pptx                      ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Merge                              65      0.0114              [V - - - - -]   Cats.md                         7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Merge                              66      0.0111              [V - - - - -]   Meerkats.md                     993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Merge                              67      0.0110              [V - - - - -]   Cats.md                         9059489f-150b-4e90-a08e-d7246ce3f826
   ⚪ Merge                              68      0.0106              [V - - - - -]   LionsAndApes.xlsx               3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Merge                              69      0.0103              [V - - - - -]   Cats.md                         61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Merge                              70      0.0102              [V - - - - -]   Dogs.png                        40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Merge                              71      0.0098              [V - - - - -]   Cats.md                         d152ace7-92f6-44dd-a40c-ef36f9a0a975
   ⚪ Merge                              72      0.0097              [V - - - - -]   Cats.md                         4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Merge                              73      0.0093              [V - - - - -]   Cats.md                         46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Merge                              74      0.0092              [V - - - - -]   Apes.docx                       d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Merge                              75      0.0090              [V - - - - -]   Cats.md                         76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Merge                              76      0.0088              [V - - - - -]   Meerkats.md                     ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Merge                              77      0.0087              [V - - - - -]   Cats.md                         30c1df8e-d8b5-4731-bd6f-0842fa555b64
   ⚪ Merge                              78      0.0085              [V - - - - -]   Cats.md                         8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Merge                              79      0.0081              [V - - - - -]   Cats.md                         3736a8de-deb4-43ad-84a5-2acf019bb512
   ⚪ Merge                              80      0.0079              [V - - - - -]   Meerkats.md                     e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Merge                              81      0.0079              [V - - - - -]   Cats.md                         48f02b54-bd38-4ac3-852f-918be24f7437
   ⚪ Merge                              82      0.0076              [V - - - - -]   Cats.md                         7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Merge                              83      0.0076              [V - - - - -]   BlazingFast_Workstation.md      32f70d98-f177-487c-804d-88942928b476
   ⚪ Merge                              84      0.0075              [V - - - - -]   BlazingFast_Workstation.md      6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
   ⚪ Merge                              85      0.0074              [V - - - - -]   BlazingFast_Workstation.md      f5a00596-2b44-428b-a5a8-5c1f693f02a3
   ⚪ Merge                              86      0.0074              [V - - - - -]   BlazingFast_Workstation.md      b5412465-213f-4668-9bf5-642386171df0
   ⚪ Merge                              87      0.0073              [V - - - - -]   BlazingFast_Workstation.md      851d2228-325d-4864-8620-6fd340592635
   ⚪ Merge                              88      0.0072              [V - - - - -]   BlazingFast_Workstation.md      96d216c6-47be-490d-b4bb-fae09ed6deff
🔵 Flow                           [F48] Append web candidates: skipped: no web candidates
🔵 Flow                           [F41] Chunk deduplication: started
🔵 ChunkDedup                     Removed 1 near-duplicate chunk(s) (threshold=0.85, include_web=on, kept 87)
🔵 Rerank                         Pre-rerank pool local=87 web=0 total=87 original_leg=off lang=en added[V/B/G/R]=0/0/0/0
🔵 Flow                           [F42] overall Reranking: started
🔵 Rerank                         Rerank query: 'What do hedgehogs eat?'
🔵 Flow                           [F42] * per-question Reranking: question=1 started query='What do hedgehogs eat?' chunks=87
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='What do hedgehogs eat?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via https://192.168.100.50:4443/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9984), 2:Mealworm.pdf (raw=0.6259), 3:Hedgehogs.pdf (raw=0.0727), 4:Hedgehogs.pdf (raw=0.0659), 5:Hedgehogs.pdf (raw=0.0286)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Was essen Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via https://192.168.100.50:4443/v1/rerank
🔵 Rerank                         language=de top5=[1:Kamele.txt (raw=0.0043), 2:Kamele.txt (raw=0.0014), 3:Kamele.txt (raw=0.0005), 4:Kamele.txt (raw=0.0002), 5:Pferde.pdf (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9984     0.5657     0.0244
🔵 Rerank summary                 de                      9     0.0043     0.0021     0.0007
🔵 Rerank                         Selected language=en by highest top raw reranker score=0.9984; top chunk='Hedgehogs.pdf'; passing 78 matching-language local candidates + 0 web candidates to chunk
↳                                 selection.
   ⚪ Rerank                         Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Rerank                            Pos    RawScore    AdjScore      Retrievers  File                                      Text                                                          Chunk ID
   ⚪ Rerank                         ----------------------------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Rerank                              1      0.9984      1.0000  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Rerank                              2      0.6259      0.6270  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Rerank                              3      0.0727      0.0728  [V - B G - -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Rerank                              4      0.0659      0.0660  [V - B G - -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Rerank                              5      0.0286      0.0287  [V - B G - -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Rerank                              6      0.0257      0.0258  [V - B G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Rerank                              7      0.0210      0.0210  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Rerank                              8      0.0149      0.0149  [V - B G - -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Rerank                              9      0.0093      0.0093  [V - - G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Rerank                             10      0.0091      0.0091  [V - B G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Rerank                             11      0.0076      0.0075  [V - - G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Rerank                             12      0.0051      0.0051  [V - - G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Rerank                             13      0.0051      0.0051  [V - B G - -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Rerank                             14      0.0029      0.0029  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Rerank                             15      0.0022      0.0022  [V - - G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Rerank                             16      0.0014      0.0014  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Rerank                             17      0.0010      0.0010  [V - - - - -]   Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encoura  e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Rerank                             18      0.0010      0.0010  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Rerank                             19      0.0009      0.0008  [V - - G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Rerank                             20      0.0008      0.0008  [V - - G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Rerank                             21      0.0007      0.0007  [V - B - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Rerank                             22      0.0006      0.0006  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Rerank                             23      0.0005      0.0005  [V - - G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Rerank                             24      0.0004      0.0004  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Rerank                             25      0.0004      0.0004  [V - - G - -]   Fish.txt                                  terminology explained cold-blooded: a common everyday phrase  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Rerank                             26      0.0004      0.0004  [V - - G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Rerank                             27      0.0004      0.0003  [V - - G - -]   Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitam  75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Rerank                             28      0.0003      0.0003  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Rerank                             29      0.0003      0.0003  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Rerank                             30      0.0003      0.0003  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Rerank                             31      0.0002      0.0002  [V - - G - -]   Fish.txt                                  ectotherm: the preferred scientific term for animals that re  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Rerank                             32      0.0002      0.0002  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Rerank                             33      0.0002      0.0002  [V - - - - -]   Cats.md                                   most adult cats are lactose intolerant. [section: the compre  7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Rerank                             34      0.0002      0.0002  [V - - G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Rerank                             35      0.0002      0.0002  [V - - - - -]   Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3.  e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Rerank                             36      0.0002      0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Rerank                             37      0.0002      0.0001  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Rerank                             38      0.0002      0.0001  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Rerank                             39      0.0001      0.0001  [V - - - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Rerank                             40      0.0001      0.0001  [V - - G - -]   Apes.docx                                 All great ape species are either endangered or critically en  ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Rerank                             41      0.0001      0.0000  [V - - G - -]   Cats.md                                   free-roaming cats are estimated to kill billions of birds an  b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Rerank                             42      0.0001      0.0000  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Rerank                             43      0.0000      0.0000  [V - - G - -]   Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gestation lasts about 11  2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Rerank                             44      0.0000      0.0000  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Rerank                             45      0.0000      0.0000  [V - - G - -]   Cats.md                                   cats dominate digital culture: - memes (“i can has cheezburg  eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Rerank                             46      0.0000      0.0000  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Rerank                             47      0.0000      0.0000  [V - - G - -]   Cats.md                                   cats are crepuscular hunters with: - a high density of rod p  a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Rerank                             48      0.0000      0.0000  [V - - G - -]   Lions.pptx                                Slide 2: Physical Characteristics Male lions weigh between 1  9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Rerank                             49      0.0000      0.0000  [V - - G - -]   Cats.md                                   cats can detect frequencies up to ~64 khz, far beyond human   e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Rerank                             50      0.0000      0.0000  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  2eb9de72-fade-4e10-90e6-79930793ec9e
🔵 Rerank                         Reranking with bge-reranker returned 78 chunks
🔵 Flow                           [F45] Chunk selection: started
🔵 Chunk selection                Strategy 'DEFAULT' → ScoreRankedSelector
🔵 Flow                               [F43] Low-score fallback: skipped: threshold condition not met
🔵 Score select                   logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)
🟣 Score select                   Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
🟣 Score select                         Logit [Sigmoid]       Thr      ΔProb  Retrievers      File                                      Text                                                          Chunk ID
🟣 Score select                   ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
🟣 Score select                    ✅    0.9984 [0.731]  (0.5000)    +0.2307  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
🟣 Chunk content                  PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpillars, earthworms, slugs and snails. they may also eat eggs and fruit.
🟣 Score select                    ✅    0.6259 [0.652]  (0.5000)    +0.1516  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
🟣 Chunk content                  PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beetle * birds reptiles fish and hedgehogs eat mealworms * darkling beetles produce the next
↳                                 generation * mealworms can recycle agricultural byproducts * larval stage may last several months
🟣 Score select                   ⬆✅    0.2325+[0.558]  (0.5000)    +0.0579  [V - - G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  aa40813e-0ac7-479d-a2b1-500f37777607
🟣 Chunk content                  elephants large, long-lived mammals family elephantidae, represented today three living species: african bush elephant, african forest elephant, asian elephant.
↳                                 evolved order proboscidea distinguished prehensile trunk, tusks (modified incisors), large ear flaps, pillar-like legs, thick, sensitive skin. adult african bush
↳                                 elephants weigh 6,000 kg reach lengths 5-7 meters; asian elephants generally smaller. elephants herbivores feed grasses, leaves, bark, fruit; adult may spend 18 hours
↳                                 day feeding consume hundreds kilograms plant matter daily. elephant social systems complex typically matriarchal: female groups led older matriarch include related
↳                                 females calves, mature males often live solitarily loose bachelor groups. reproduction slow: gestation lasts 22 months, females usually give birth single calf every
↳                                 4-6 years; calves depend maternal allomaternal care several years. elephants communicate using touch, visual signals, chemical cues, vocalizations, low-frequency
↳                                 infrasound seismic signal
🟣 Score select                   ⬆✅    0.2237+[0.556]  (0.5000)    +0.0557  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   3e33d273-c975-4413-a5d5-cef0f52923d8
🟣 Chunk content                  category detail value taxonomy scientific name panthera leo taxonomy family felidae taxonomy order carnivora physical male weight (kg) 150-250 physical female weight
↳                                 (kg) 120-180 physical body length (cm) 170-250 physical top speed (km/h) 80 physical lifespan (years wild) 10-14 physical lifespan (years captive) 20-25 social group
↳                                 name pride social pride size 5-30 individuals social territory size (km2) 20-400 reproduction gestation (days) 110 reproduction litter size 1-4 cubs reproduction cub
↳                                 weight birth (kg) 1.5 reproduction weaning age (months) 6-7 conservation iucn status vulnerable conservation wild population < 25,000 conservation population trend
↳                                 decreasing conservation decline 21 years (%) 43
🟣 Score select                    ✅    0.0727 [0.518]  (0.5000)    +0.0182  [V - B G - -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
🟣 Chunk content                  PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized for protection. Their most notable feature is the spiny coat: modified hairs called quills that
↳                                 are stiff, hollow, and sharp at the tip. Quills are not barbed like porcupine quills but are effective deterrents because hedgehogs can roll into a tight ball,
↳                                 exposing only spines to a predator. Underneath the spines, hedgehogs possess a dense layer of fur and a well-muscled back that supports curling. Internally, hedgehogs
↳                                 have a compact skeleton and a relatively high metabolic rate for their size. Sensory adaptations include a keen sense of smell and hearing; vision is adapted for low-
↳                                 light conditions rather than acute daytime sight. Behaviour and social life Hedgehogs are primarily soli
🟣 Score select                    ✅    0.0659 [0.516]  (0.5000)    +0.0165  [V - B G - -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  2fca3224-3ea0-4ea1-a02a-24f555fc068e
🟣 Chunk content                  PDF page 2 hibernation in colder climates, reducing metabolic rate to conserve energy. Habitat and distribution Different hedgehog species occupy a wide range of
↳                                 habitats, from woodlands and grasslands to suburban gardens and agricultural edges. They are native to much of Europe, parts of Asia, and Africa, with species adapted
↳                                 to local climates. Hedgehogs favour environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can be hospitable when green
↳                                 spaces, hedges, and gardens are available, though fragmentation and human activity create new risks. Reproduction and life cycle Reproductive timing varies by species
↳                                 and climate. Males may roam widely to locate receptive females. After mating, females undergo a gestation period that typically ranges from about 30 to 40 days, de
🟣 Score select                    ✅    0.0286 [0.507]  (0.5000)    +0.0072  [V - B G - -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  bdfedccf-4028-4229-8ec8-d8e9e64375f0
🟣 Chunk content                  PDF page 1 Hedgehog Overview Hedgehogs are small animals known for their distinctive coat of spines and compact, rounded bodies. Members of the family Erinaceidae
↳                                 occur across parts of Europe, Asia and Africa. Many are active after dusk. Picture created by the author The photograph above includes additional facts printed inside
↳                                 the image.
🟣 Score select                    ✅    0.0257 [0.506]  (0.5000)    +0.0064  [V - B G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   7a69a960-3cfa-49d9-a807-4a5c55401f57
🟣 Chunk content                  PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and oats * moisture source: carrot or potato slices * best growth temperature: 24-27 c * overcrowding
↳                                 increases stress and mortality * larvae are rich in protein and fat
🟣 Score select                    ✅    0.0210 [0.505]  (0.5000)    +0.0052  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  23601de6-20e0-49e9-bb62-a70339b97bb6
🟣 Chunk content                  PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG and OCR test corpus. Mealworms are the larval form of a darkling beetle. They are used as feed
↳                                 for birds, chickens, reptiles, amphibians, fish and small mammals. Common foods include wheat bran, oats and cereal products. Moisture can be supplied using carrots,
↳                                 apples or potatoes. The life cycle contains egg, larva, pupa and adult beetle stages. Breeders often maintain temperatures around 24 to 27 degrees Celsius. Mealworms
↳                                 are investigated as a sustainable protein source and can consume certain agricultural byproducts. Researchers may measure growth rate, mortality, reproduction, feed
↳                                 conversion efficiency and development time.
🟣 Score select                    ✅    0.0149 [0.504]  (0.5000)    +0.0037  [V - B G - -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  7b69920c-878c-44ae-a966-9287227926bb
🟣 Chunk content                  PDF page 3 Conservation and threats Hedgehog populations face multiple pressures in many regions. Habitat loss and fragmentation reduce available shelter and nesting
↳                                 sites. Road mortality is a significant cause of death in suburban and rural areas, and garden hazards such as netting, open drains, and bonfires pose additional
↳                                 risks. In some areas, invasive species and disease also contribute to declines. Conservation efforts focus on habitat connectivity, safe garden practices, and public
↳                                 education. Monitoring programs and rescue centres support rehabilitation and data collection. Human interaction and care considerations Hedgehogs have become popular
↳                                 as exotic pets in some regions, which raises welfare and legal considerations. Responsible care requires appropriate housing that allows natural behaviours,
↳                                 temperature regulation to prevent inappropriate torpor, and veterinary oversight for parasites and common ailments. Wild hedgeh
🟣 Score select                    ✅    0.0091 [0.502]  (0.5000)    +0.0023  [V - B G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
🟣 Chunk content                  meerkats: finding food meerkats dig through sand and soil with strong claws. they eat beetles, termites, larvae, and other insects. they also eat spiders, scorpions,
↳                                 and small vertebrates. adults help young meerkats learn how to handle prey. [section: Meerkats: a small desert mammal > Field observation card B]
🟣 Score select                    ✅    0.0076 [0.502]  (0.5000)    +0.0019  [V - - G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  98d47823-f141-46ba-9502-45aa8c137f41
🟣 Chunk content                  Gorillas are the largest living primates, with males weighing up to 200 kg. They live in groups led by a dominant silverback male. Gorillas are predominantly
↳                                 herbivorous, feeding on leaves, stems, and fruit. Mountain gorillas (Gorilla beringei beringei) are critically endangered with fewer than 1,000 individuals remaining
↳                                 in the wild. Eastern lowland gorillas inhabit the tropical forests of the Democratic Republic of Congo. [section: Great Apes: Our Closest Relatives > Gorillas]
🟣 Score select                    ✅    0.0051 [0.501]  (0.5000)    +0.0013  [V - - G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   7c2cd605-bf61-4620-894b-cdbcfa511946
🟣 Chunk content                  ecological roles and importance fish are central to aquatic food webs: they act as primary consumers, predators, and prey for birds, mammals, and other fish. they
↳                                 influence nutrient cycling, help maintain habitat structure (for example, grazing herbivorous fish on reefs), and support complex ecological interactions. human
↳                                 societies rely on fish for food, livelihoods, cultural practices, and recreation, and fisheries and aquaculture are major global industries. overfishing, habitat
↳                                 loss, pollution, and climate change threaten many fish populations and the ecosystems they support. terminology explained cold-blooded: a common everyday phrase
↳                                 meaning an animal whose body temperature varies with the environment; widely used but scientifically imprecise. ectotherm: the preferred scientific term for animals
↳                                 that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles, and many invertebrates. poikilotherm: a term
↳                                 describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0051 [0.501]  (0.5000)    +0.0013  [V - B G - -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  4109ba83-552d-43c9-973e-03450e7f7c14
🟣 Chunk content                  PDF page 3 hedgehogs move between neighbouring spaces. Cultural and scientific significance Hedgehogs occupy a notable place in folklore and culture, often
↳                                 symbolizing resourcefulness and protection due to their spiny armour. Scientists study their behavioural ecology, hibernation physiology, and responses to
↳                                 urbanization. Observations by local communities can help document where hedgehogs occur and inform conservation strategies.
🟣 Score select                    ✅    0.0029 [0.501]  (0.5000)    +0.0007  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  5f944357-4a2a-45d0-b817-8ac54a4194a4
🟣 Chunk content                  Slide 3: Hunting and Diet Lions are cooperative hunters, working together to bring down large prey such as zebra, wildebeest, and buffalo. Females do most of the
↳                                 hunting, typically at night. A lion can consume up to 30 kg of meat in a single feeding. They spend 16-20 hours per day resting and sleeping.
🟣 Score select                    ✅    0.0022 [0.501]  (0.5000)    +0.0005  [V - - G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  28a1ca85-f806-4478-a0b2-16d950577de3
🟣 Chunk content                  Chimpanzees (Pan troglodytes) are found across equatorial Africa. They are our closest living relatives, sharing approximately 98.7% of our DNA. Chimps live in
↳                                 communities of 20-150 individuals with complex hierarchies. They are skilled tool users, employing sticks to extract termites and stones to crack nuts. Chimpanzees
↳                                 communicate through vocalizations, gestures, and facial expressions. [section: Great Apes: Our Closest Relatives > Chimpanzees]
🟣 Score select                    ✅    0.0014 [0.500]  (0.5000)    +0.0004  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   ed16bfa9-ee72-480c-9e17-22333b5eff16
🟣 Chunk content                  diversity: fish include jawless fishes (lampreys, hagfish), cartilaginous fishes (sharks, rays), and bony fishes (the largest group, including most familiar species).
↳                                 physiology and temperature regulation fish generally do not generate large amounts of internal heat to maintain a constant body temperature. instead, their body
↳                                 temperature tends to follow the surrounding water temperature, so they are described as ectothermic or cold-blooded. scientists prefer the term ectotherm because
↳                                 “cold-blooded” is imprecise and has been deprecated in formal usage. some fish (for example certain tunas and sharks) have evolved partial endothermy or regional
↳                                 warming that lets them keep parts of their bodies warmer than the surrounding water, but these are exceptions rather than the rule. reproduction and life cycles fish
↳                                 reproductive strategies are highly varied: many broadcast spawn, releasing eggs and sperm into the water where fertilization occurs externally. others show internal
↳                                 fertilization and give birth to live young or lay fertilized eggs in nests. parental care ranges from none to
🟣 Score select                    ✅    0.0010 [0.500]  (0.5000)    +0.0003  [V - - - - -]   Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encoura  e13019e2-0f68-463a-ac30-07e98bb4a4e6
🟣 Chunk content                  - free feeding can lead to obesity. - puzzle feeders encourage natural foraging behavior. - small, frequent meals mimic natural hunting patterns. [section: the
↳                                 comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies]
🟣 Score select                    ✅    0.0010 [0.500]  (0.5000)    +0.0003  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  69a44af5-79cf-4dd6-9343-f090a1a05eec
🟣 Chunk content                  Orangutans are the only great apes found in Asia, inhabiting the rainforests of Borneo and Sumatra. They are the most arboreal of the great apes, spending most of
↳                                 their time in trees. Orangutans are largely solitary and have the longest interbirth interval of any mammal at 6-9 years. Both Bornean and Sumatran species are
↳                                 critically endangered due to deforestation for palm oil plantations. [section: Great Apes: Our Closest Relatives > Orangutans]
🟣 Score select                    ✅    0.0009 [0.500]  (0.5000)    +0.0002  [V - - G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  9c8d0e86-c097-41dd-ac16-62c78a0328f9
🟣 Chunk content                  cats have lived alongside humans for thousands of years, yet they remain enigmatically independent. unlike dogs, whose domestication involved deliberate human
↳                                 selection, cats largely self-domesticated, drifting toward human settlements to hunt rodents. over time, a mutually beneficial relationship emerged: humans gained
↳                                 pest control, and cats gained reliable food sources and shelter. this document explores cats from biological, behavioral, cultural, and historical perspectives. it is
↳                                 intentionally long, varied, and information-dense to support retrieval-augmented generation experiments. [section: the comprehensive feline compendium > 1.
↳                                 introduction]
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  [V - - G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  ebf7ea43-1780-4e15-b30b-e08c21aa6458
🟣 Chunk content                  **are meerkats mammals?** yes. meerkats are mammals; they belong to the mammalia class, produce milk to feed their young, and give birth to live offspring. [section:
↳                                 meerkats: a small desert mammal]
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  [V - B - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
🟣 Chunk content                  tasks. understanding breed-specific endencies essential training, welfare, responsible ownership. communication among dogs multimodal. rely body posture, tail posi-
↳                                 ion, ear orientation, vocalizations, scent marking convey emotional states intentions. wagging tail universally signal friendliness; speed, height, direction wag
↳                                 carry meaning. play bows invite social inter- action, stiff posture direct staring may indicate tension challenge. dogs also use subtle calming signals—such lip
↳                                 licking, yawning, turning head away—to diffuse conflict express discomfort. nutrition plays significant role canine health. dogs often described carnivores,
↳                                 accurately classified facultative carnivores omnivorous scavengers. digest variety plant-based foods, though nutritional needs differ humans. essential amino acids,
↳                                 appropriate fat ratios, micronutrients like taurine vitamin must balanced carefully. poor nutrition lead developmental issues, skin disorders, metabolic diseases.
↳                                 conversely, high-quality diets tailored life stage activity level support longevity vitality. modern veterinary science dramatically improved can
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  5bcf3277-3825-45e5-8c6e-849bfd899246
🟣 Chunk content                  as placental mammals, cats give live birth and nurse their young with milk produced by their mammary glands. key reproductive characteristics include: - **gestation
↳                                 period**: pregnancy lasts approximately 63 to 67 days. - **litter size**: a typical litter contains 3 to 5 kittens. - **nursing and weaning**: kittens are born blind
↳                                 and deaf, relying entirely on their mother's milk for the first 3 to 4 weeks. they are typically fully weaned by 8 to 10 weeks of age. - **sexual maturity**: female
↳                                 cats (queens) can go into heat and begin breeding as early as 4 to 6 months of age. as induced ovulators, they are highly prolific and can produce multiple litters a
↳                                 year if not spayed. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and development]
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  d4a740b2-df86-4337-85b8-fe964b76a4af
🟣 Chunk content                  PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworms are insects, not mammals. They are the larval form of darkling beetles (order Coleoptera), and
↳                                 have an insect life cycle: egg, larva, pupa, and adult beetle.
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Fish.txt                                  terminology explained cold-blooded: a common everyday phrase  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
🟣 Chunk content                  terminology explained cold-blooded: a common everyday phrase meaning an animal whose body temperature varies with the environment; widely used but scientifically
↳                                 imprecise. ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish,
↳                                 amphibians, reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably
↳                                 with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  b68fc390-84f7-4062-8914-408544e96e6b
🟣 Chunk content                  meerkats are small members of the mongoose family. their scientific name is suricata suricatta. they live in dry, open regions of southern africa, including the
↳                                 kalahari. a group of meerkats is often called a mob. group members cooperate in raising young and maintaining underground burrows. the burrows provide shelter from
↳                                 extreme temperatures and a place to sleep at night. meerkats have slender bodies, dark patches around their eyes, and long tails. they are active during the day and
↳                                 frequently warm themselves in the morning sun before leaving the burrow. [section: meerkats: a small desert mammal > habitat and family life]
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitam  75928126-36ea-43e7-b703-c88d7d92c18c
🟣 Chunk content                  cats require: - taurine - arachidonic acid - preformed vitamin a - high protein intake [section: the comprehensive feline compendium > 7. nutrition and feeding
↳                                 behavior > 7.1 obligate carnivores]
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  c98c19a2-1d18-45d9-b64e-954482c07e7e
🟣 Chunk content                   what fish are fish are a diverse group of aquatic vertebrates that live in freshwater and marine environments worldwide. they range from tiny species a few
↳                                 centimeters long to giants like whale sharks that reach many meters. most fish have gills for extracting oxygen from water, fins for locomotion and balance, and
↳                                 bodies adapted to life in a fluid medium. fish occupy nearly every aquatic habitat, from shallow coastal reefs to the deepest ocean trenches. fish live in rivers,
↳                                 lakes and the sea. key biological features respiration: most fish breathe using gills that extract dissolved oxygen from water; some species supplement with
↳                                 air-breathing adaptations. locomotion: fins and streamlined bodies reduce drag and allow efficient swimming; different fin shapes reflect different lifestyles (burst
↳                                 swimmers, maneuverable reef dwellers, bottom-dwellers). senses: many fish have well-developed senses—vision, smell, lateral line systems that detect water movement,
↳                                 and in some species electroreception. diversity: fish include jawless fishes (lampreys, hagfish
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  40aa5c9c-dc31-42ac-a24f-4aea5077b313
🟣 Chunk content                  , comprehensive text dogs dogs accompanied humans tens thousands years, evolving ancient wolves one diverse behaviorally complex species planet. domestication
↳                                 believed begun early wolves started scavenging near human settlements, gradually forming mutually beneficial relationship. time, selective pressures—both natural
↳                                 human-driven—shaped dogs companions, workers, guardians, hunters. today, domestic dog (canis lupus familiaris) displays morphological variation mammal, ranging tiny
↳                                 chihuahua towering irish wolfhound. one fascinating aspects dogs social cognition. research shows dogs unusually attuned human communication cues: interpret pointing
↳                                 gestures, follow gaze direction, distinguish differ- ent tones voice. unlike wolves, dogs tend look back humans faced unsolvable task, suggesting deep-rooted
↳                                 expectation cooperation. ability read human behavior merely learned; even young puppies minimal human exposure show sensitivity social cues, indicating genetic
↳                                 foundation shaped domestication. dogs also possess extraordinary sense smell. olfactory system contains 300 million scent receptors
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   e93cbd72-79fe-4ebb-81ce-d8a29806fb67
🟣 Chunk content                  meerkats: lookout duty a meerkat sentry stands upright on a raised lookout. the sentry watches for predators while the mob forages. alarm calls warn the group about
↳                                 approaching danger. other meerkats can then retreat into nearby burrows. [section: Meerkats: a small desert mammal > Field observation card A]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Fish.txt                                  ectotherm: the preferred scientific term for animals that re  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
🟣 Chunk content                  ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles,
↳                                 and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in
↳                                 ecological contexts.
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  993aeab5-3970-4918-b73c-8f0ca6a3e12d
🟣 Chunk content                  this reference points to an image outside both the project and doc_dir. ingestion should issue an orange warning and must not extract its text. with debug level 3000
↳                                 enabled, the rejection should also be logged.![excluded external meerkat card](../../rag-lcc-meerkatfixture/meerkats-outside.png) [section: meerkats: a small desert
↳                                 mammal > outside-project image: deliberately excluded]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   most adult cats are lactose intolerant. [section: the compre  7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
🟣 Chunk content                  most adult cats are lactose intolerant. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.3 “milk is good for cats.”]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  8682acf4-b655-45d9-830d-9c9caf8dacbd
🟣 Chunk content                  Great apes (Hominidae) are the closest living relatives to humans, sharing up to 98.7% of our DNA. The family includes gorillas, chimpanzees, bonobos, and orangutans.
↳                                 All great apes are highly intelligent, use tools, and exhibit complex social behaviors. [section: Great Apes: Our Closest Relatives]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3.  e1516531-c598-4022-853e-b14d8dd9b3d5
🟣 Chunk content                  even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4. pounce 5. kill 6. consume (or present as a “gift”) [section: the comprehensive feline compendium
↳                                 > 7. nutrition and feeding behavior > 7.2 hunting instincts]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  a49ae36e-6065-42f5-ada2-c6c9070fda51
🟣 Chunk content                  PDF page 2 Additional Mealworm Reference Data The OCR images contain unique facts not fully repeated in the PDF text. Retrieval and grounding systems should be able
↳                                 to associate answers with either document text or image OCR output.
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
🟣 Chunk content                  impact dogs human well-being. despite many strengths, dogs also face challenges modern society. behavioral issues often arise insufficient socialization, lack mental
↳                                 stimulation, misunderstanding canine needs. many dogs require structured routines, clear communication, opportunities physical cognitive enrichment. ethical concerns
↳                                 also surround breeding practices, particularly aesthetic traits compromise health. responsible breeding prioritizes genetic diversity, temperament, long-term welfare
↳                                 appearance. culturally, dogs occupy wide range symbolic roles. societies, revered protectors spiritual guides; others, working animals essential agriculture hunting.
↳                                 literature mythology frequently portray dogs loyal companions, guardians underworld, embodiments cour- age. cultural diversity reflects adaptability dogs depth
↳                                 integration human life. research continues, understanding canine cognition, emotion, welfare grows nuanced. dogs simply domesticated wolves; species shaped millennia
↳                                 co-evolution humans. abilities, needs, behaviors reflect complex interplay biology, environment, social learning. whether serving working partners beloved companions,
↳                                 dogs remain one
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  250ac793-a216-4f6d-a923-e6a97c3a72c6
🟣 Chunk content                  - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - order: carnivora - family: felidae - genus: felis - species: felis catus [section: the
↳                                 comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific classification]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
🟣 Chunk content                  Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the only truly social cats, living in groups called prides. A typical pride consists of 5-15 related
↳                                 females, their cubs, and 1-3 resident males. Lions are apex predators found primarily in sub-Saharan Africa.
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Apes.docx                                 All great ape species are either endangered or critically en  ce0a9cfb-fc53-4998-bf09-949d42abefe7
🟣 Chunk content                  All great ape species are either endangered or critically endangered. The primary threats are habitat destruction, bushmeat hunting, and disease. Ebola outbreaks have
↳                                 killed thousands of gorillas and chimpanzees. Conservation efforts include habitat protection, anti-poaching patrols, and ecotourism programs that provide economic
↳                                 incentives for local communities. [section: Great Apes: Our Closest Relatives > Conservation]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   free-roaming cats are estimated to kill billions of birds an  b29a2e0e-9868-4dce-874e-1e6d08fa9771
🟣 Chunk content                  free-roaming cats are estimated to kill billions of birds and small mammals annually. this is a major ecological concern. [section: the comprehensive feline
↳                                 compendium > 10. ethical considerations > 10.3 wildlife impact]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
🟣 Chunk content                  they have a righting reflex, but falls from low heights can be dangerous. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.2 “cats
↳                                 always land on their feet.”]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gestation lasts about 11  2ce2d897-42f3-404c-88d2-b9b1ff741bac
🟣 Chunk content                  Slide 5: Lion Cubs and Reproduction Gestation lasts about 110 days, producing litters of 1-4 cubs. Cubs are born blind and weigh about 1.5 kg. They are weaned at 6-7
↳                                 months but may stay with the pride for up to 3 years. Cub mortality is high, with only about 50% surviving the first year due to predation and infanticide.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
🟣 Chunk content                  this second picture contains a different set of facts. it should be indexed as separate picture evidence.![meerkat field observation card
↳                                 b](../testdocsrefpics/meerkats-observation-b.png) [section: meerkats: a small desert mammal > field observation card b]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats dominate digital culture: - memes (“i can has cheezburg  eb5c0933-b780-4df2-927a-00e4ee7c95e8
🟣 Chunk content                  cats dominate digital culture: - memes (“i can has cheezburger?”) - viral videos - social media influencers (e.g., grumpy cat) [section: the comprehensive feline
↳                                 compendium > 6. cats in human culture > 6.3 modern internet culture]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
🟣 Chunk content                  the following picture contains additional searchable information that is not repeated in the surrounding markdown text.![meerkat field observation card
↳                                 a](../testdocsrefpics/meerkats-observation-a.png) [section: meerkats: a small desert mammal > field observation card a]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are crepuscular hunters with: - a high density of rod p  a9dae396-fa83-4c08-ae52-2470b2fa07b1
🟣 Chunk content                  cats are crepuscular hunters with: - a high density of rod photoreceptors. - a reflective layer behind the retina (tapetum lucidum). - excellent motion detection. -
↳                                 limited color perception compared to humans. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.1 vision]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 2: Physical Characteristics Male lions weigh between 1  9869d773-9122-4321-b2cd-c875e582bd1d
🟣 Chunk content                  Slide 2: Physical Characteristics Male lions weigh between 150-250 kg and are distinguished by their iconic mane. Females are smaller at 120-180 kg but are the
↳                                 primary hunters. Lions can reach speeds of up to 80 km/h in short bursts and have retractable claws. Their roar can be heard from 8 km away.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats can detect frequencies up to ~64 khz, far beyond human   e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
🟣 Chunk content                  cats can detect frequencies up to ~64 khz, far beyond human capability. this allows them to: - locate small prey. - detect ultrasonic vocalizations of rodents. -
↳                                 respond to subtle environmental cues. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.2 hearing]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  2eb9de72-fade-4e10-90e6-79930793ec9e
🟣 Chunk content                  cats suffered during periods of superstition, especially black cats. ironically, their persecution contributed to rodent population growth and may have worsened
↳                                 plague outbreaks. [section: the comprehensive feline compendium > 6. cats in human culture > 6.2 medieval europe]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Apes.docx                                 All great apes demonstrate remarkable cognitive abilities in  d8a79a81-4548-4646-9030-84466f28c859
🟣 Chunk content                  All great apes demonstrate remarkable cognitive abilities including self-recognition in mirrors, problem-solving, planning for the future, and cultural transmission
↳                                 of learned behaviors. Captive apes have been taught sign language and can communicate using hundreds of symbols. In the wild, different populations develop distinct
↳                                 tool-use traditions passed from generation to generation, constituting primate cultures. [section: Great Apes: Our Closest Relatives > Intelligence and Tool Use]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnera  04c0a4df-5a08-44c8-9823-90f9d19a94f3
🟣 Chunk content                  Slide 4: Conservation Status Lions are classified as Vulnerable by the IUCN. The wild population has declined by approximately 43% over the past 21 years. Fewer than
↳                                 25,000 lions remain in Africa. Major threats include habitat loss, human-wildlife conflict, and poaching. Conservation programs focus on protected areas and
↳                                 community-based management.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airf  ac803607-77eb-4982-a31b-ab326f38f8d5
🟣 Chunk content                  whiskers are deeply rooted sensory hairs that detect: - airflow changes. - object proximity. - spatial boundaries. [section: the comprehensive feline compendium > 3.
↳                                 anatomy and physiology > 3.3 whiskers (vibrissae)]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - puzzle toys - training sessions - novel objects [section:   61e8a395-cc51-4274-a973-6fbc5ea4b48c
🟣 Chunk content                  - puzzle toys - training sessions - novel objects [section: the comprehensive feline compendium > 9. environmental enrichment > 9.2 cognitive enrichment]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   a deep, structured exploration of domestic cats (felis catus  7ad2b69a-14bc-4288-8bc1-9f4563d80efb
🟣 Chunk content                  a deep, structured exploration of domestic cats (felis catus) [section: the comprehensive feline compendium]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are complex, adaptable, and endlessly fascinating creat  df241936-e5b3-441b-a703-4b502089c517
🟣 Chunk content                  cats are complex, adaptable, and endlessly fascinating creatures. their biology, behavior, and cultural significance make them ideal subjects for rag testing: rich
↳                                 terminology, overlapping concepts, and nuanced distinctions. [section: the comprehensive feline compendium > 12. conclusion]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - dental disease - kidney disease - hyperthyroidism - diabet  9059489f-150b-4e90-a08e-d7246ce3f826
🟣 Chunk content                  - dental disease - kidney disease - hyperthyroidism - diabetes - obesity [section: the comprehensive feline compendium > 8. health and lifespan > 8.1 common health
↳                                 issues]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are often described as solitary, but this is an oversim  ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
🟣 Chunk content                  cats are often described as solitary, but this is an oversimplification. they are socially flexible: - they can live alone. - they can form colonies around abundant
↳                                 resources. - they recognize individual humans and other cats. [section: the comprehensive feline compendium > 4. behavior and social structure > 4.1 solitary yet
↳                                 social]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats communicate through: - vocalizations: meows, chirps, tr  6be9c83b-3915-44c6-b841-871ee5105347
🟣 Chunk content                  cats communicate through: - vocalizations: meows, chirps, trills, growls, hisses. - body language: tail position, ear orientation, pupil dilation. - scent marking:
↳                                 glands on cheeks, paws, and tail base. [section: the comprehensive feline compendium > 4. behavior and social structure > 4.2 communication]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were not bred for specific tasks early on. instead: - t  161f25da-384f-47a4-a82c-36c0b935015f
🟣 Chunk content                  cats were not bred for specific tasks early on. instead: - they approached human settlements voluntarily. - humans tolerated them because they reduced rodent
↳                                 populations. - over generations, cats became more tolerant of human proximity. [section: the comprehensive feline compendium > 2. taxonomy and evolutionary background
↳                                 > 2.3 self-domestication]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   kittens engage in: - stalking. - pouncing. - wrestling. - ch  30c1df8e-d8b5-4731-bd6f-0842fa555b64
🟣 Chunk content                  kittens engage in: - stalking. - pouncing. - wrestling. - chasing. these behaviors refine hunting skills and social boundaries. [section: the comprehensive feline
↳                                 compendium > 4. behavior and social structure > 4.3 play behavior]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   the mechanism of purring is still debated. theories include:  6ab94026-84d0-4d51-8c99-c187971f5151
🟣 Chunk content                  the mechanism of purring is still debated. theories include: - neural oscillation of the laryngeal muscles. - a self-soothing mechanism. - a communication signal for
↳                                 safety and contentment. - a healing mechanism: purr frequencies (25–150 hz) may stimulate tissue repair. [section: the comprehensive feline compendium > 3. anatomy
↳                                 and physiology > 3.4 purring]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - regular veterinary checkups - vaccinations - parasite cont  d152ace7-92f6-44dd-a40c-ef36f9a0a975
🟣 Chunk content                  - regular veterinary checkups - vaccinations - parasite control - dental hygiene [section: the comprehensive feline compendium > 8. health and lifespan > 8.2
↳                                 preventive care]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were revered, often associated with: - bastet (goddess   3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
🟣 Chunk content                  cats were revered, often associated with: - bastet (goddess of protection) - fertility - household safety [section: the comprehensive feline compendium > 6. cats in
↳                                 human culture > 6.1 ancient egypt]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats form strong bonds but express affection differently fro  bef835de-3927-4b86-bdcd-7a4c45016738
🟣 Chunk content                  cats form strong bonds but express affection differently from dogs. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.1 “cats are
↳                                 aloof.”]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   these breeds emerged without heavy human intervention: - mai  4ee28eae-031c-4831-956c-149e81ff8e4d
🟣 Chunk content                  these breeds emerged without heavy human intervention: - maine coon - norwegian forest cat - siberian - turkish van [section: the comprehensive feline compendium > 5.
↳                                 breeds and genetic diversity > 5.1 natural breeds]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - climbing structures - scratching posts - window perches [s  46b6165b-08fb-484b-92dc-3b55fa668668
🟣 Chunk content                  - climbing structures - scratching posts - window perches [section: the comprehensive feline compendium > 9. environmental enrichment > 9.1 physical enrichment]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   spaying/neutering is essential to reduce: - stray population  3736a8de-deb4-43ad-84a5-2acf019bb512
🟣 Chunk content                  spaying/neutering is essential to reduce: - stray populations - shelter overcrowding - wildlife predation [section: the comprehensive feline compendium > 10. ethical
↳                                 considerations > 10.2 cat overpopulation]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section  8511785b-4074-49f9-befd-f6d6d1e3c41b
🟣 Chunk content                  indoor cats often live 12–18 years; some exceed 20. [section: the comprehensive feline compendium > 8. health and lifespan > 8.3 lifespan]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predat  76d3163e-c2a5-492f-9103-782e8aef3277
🟣 Chunk content                  outdoor access: - pros: exercise, stimulation - cons: predation, traffic, disease, shorter lifespan indoor-only cats require more enrichment but live longer.
↳                                 [section: the comprehensive feline compendium > 10. ethical considerations > 10.1 outdoor vs. indoor debate]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - human interaction - multi-cat households (when compatible)  48f02b54-bd38-4ac3-852f-918be24f7437
🟣 Chunk content                  - human interaction - multi-cat households (when compatible) [section: the comprehensive feline compendium > 9. environmental enrichment > 9.3 social enrichment]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **processors**: dual enterprise platinum 8500-series proce  b5412465-213f-4668-9bf5-642386171df0
🟣 Chunk content                  - **processors**: dual enterprise platinum 8500-series processors. providing up to 120 physical cores (240 threads) per system. base clock speed is 2.8 ghz, with
↳                                 single-core turbo frequencies up to 4.6 ghz. - **memory**: supports up to 2 tb of error-correcting code (ecc) ddr5 ram running at 4800 mhz across 16 dimm slots. the
↳                                 high-bandwidth memory architecture is optimized for loading large vector databases and llm context windows entirely into ram. [section: blazingfast workstation
↳                                 technical specifications > core compute architecture]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **graphics**: accommodates up to quad-datacenter rtx 6000   32f70d98-f177-487c-804d-88942928b476
🟣 Chunk content                  - **graphics**: accommodates up to quad-datacenter rtx 6000 ada generation gpus. with 48gb vram per gpu (192gb total), the system can easily support distributed
↳                                 inference, fine-tuning of 70b+ parameter language models, and hardware-accelerated document classification. - **tensor cores**: embedded fourth-generation tensor
↳                                 cores drastically reduce processing times for matrix multiplication, a core requirement for embedding generation. [section: blazingfast workstation technical
↳                                 specifications > hardware acceleration and ai]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **storage subsystem**: 8x 4tb nvme u.2 pcie gen 5 ssds, co  6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
🟣 Chunk content                  - **storage subsystem**: 8x 4tb nvme u.2 pcie gen 5 ssds, configured by default in raid 10 for a total of 16tb of redundant, ultra-fast local storage. delivers
↳                                 sequential read speeds up to 28,000 mb/s and extremely low latency for database lookups. - **networking**: integrated dual 100gbe sfp28 network interfaces for
↳                                 high-throughput cluster environments, alongside an independent out-of-band management interface (ipmi). - **expansion**: 6x pcie gen 5 x16 slots, providing sufficient
↳                                 lanes for multiple accelerator cards, dedicated hardware raid controllers, or additional network interface cards (nics). [section: blazingfast workstation technical
↳                                 specifications > storage and i/o]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **os support**: certified for ubuntu 22.04 lts and windows  851d2228-325d-4864-8620-6fd340592635
🟣 Chunk content                  - **os support**: certified for ubuntu 22.04 lts and windows 11 pro for workstations. - **pre-installed stack**: ships optionally with a fully configured ai stack,
↳                                 including cuda 12, pytorch, docker, and pre-configured python environments tuned for rag (retrieval-augmented generation) pipeline development. [section: blazingfast
↳                                 workstation technical specifications > software ecosystem]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  poikilotherm: a term describing organisms whose internal tem  dbdecede-b93b-4571-bda5-96bb0f7a5434
🟣 Chunk content                  poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **power delivery**: dual 2000w redundant titanium-rated po  f5a00596-2b44-428b-a5a8-5c1f693f02a3
🟣 Chunk content                  - **power delivery**: dual 2000w redundant titanium-rated power supplies (n+1 configuration). requires a 200v-240v circuit due to the massive power draw at full
↳                                 compute load. - **thermals**: a specialized closed-loop liquid cooling system ensures both gpus and cpus remain below 70°c even under sustained 24/7 workloads,
↳                                 preventing thermal throttling. [section: blazingfast workstation technical specifications > power and thermal management]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                the blazingfast workstation is an enterprise-grade computing  96d216c6-47be-490d-b4bb-fae09ed6deff
🟣 Chunk content                  the blazingfast workstation is an enterprise-grade computing system engineered specifically for data science, artificial intelligence (ai) model training, advanced
↳                                 scientific simulations, and hybrid vector retrieval workloads. [section: blazingfast workstation technical specifications]
🔵 Flow                               [F44] Low-recall rescue: started
🔵 Flow                               [F44] Low-recall rescue: rescued=0
🔵 Strategy: default              78 chunks selected after thresholding  0.5000  single-chunk boost ×1.25
🔵 Chunk selector: Score          Ranked     Selected 50 chunks.
🔵 Selected                       50 chunks selected
   ⚪ Selected                        #   Score [Sigmoid]  File                                      Text                                                                    Chunk ID
   ⚪ Selected                       ------------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Selected                        1    1.0000 [0.731]  Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpi  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Selected                        2    0.6270 [0.652]  Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beet  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Selected                        3    0.0728 [0.518]  Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized fo  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Selected                        4    0.0660 [0.516]  Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metabolic rate to   2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Selected                        5    0.0287 [0.507]  Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for the  bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Selected                        6    0.0258 [0.506]  Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and o  7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Selected                        7    0.0210 [0.505]  Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG   23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Selected                        8    0.0149 [0.504]  Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations face multiple  7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Selected                        9    0.0093 [0.502]  Elephants.jpg                             elephants large, long-lived mammals family elephantidae, represented t  aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Selected                       10    0.0091 [0.502]  Meerkats.md                               meerkats: finding food meerkats dig through sand and soil with strong   bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Selected                       11    0.0075 [0.502]  Apes.docx                                 Gorillas are the largest living primates, with males weighing up to 20  98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Selected                       12    0.0051 [0.501]  Fish.txt                                  ecological roles and importance fish are central to aquatic food webs:  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Selected                       13    0.0051 [0.501]  Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and sc  4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Selected                       14    0.0029 [0.501]  Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, working toget  5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Selected                       15    0.0022 [0.501]  Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Africa. They  28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Selected                       16    0.0014 [0.500]  Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish), cartilagin  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Selected                       17    0.0010 [0.500]  Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encourage natural  e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Selected                       18    0.0010 [0.500]  Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting the rainf  69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Selected                       19    0.0008 [0.500]  Cats.md                                   cats have lived alongside humans for thousands of years, yet they rema  9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Selected                       20    0.0008 [0.500]  Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they belong to th  ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Selected                       21    0.0007 [0.500]  Dogs.png                                  tasks. understanding breed-specific endencies essential training, welf  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Selected                       22    0.0006 [0.500]  LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo taxonomy f  3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Selected                       23    0.0005 [0.500]  Cats.md                                   as placental mammals, cats give live birth and nurse their young with   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Selected                       24    0.0004 [0.500]  Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworm  d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Selected                       25    0.0004 [0.500]  Fish.txt                                  terminology explained cold-blooded: a common everyday phrase meaning a  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Selected                       26    0.0004 [0.500]  Meerkats.md                               meerkats are small members of the mongoose family. their scientific na  b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Selected                       27    0.0003 [0.500]  Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitamin a - hig  75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Selected                       28    0.0003 [0.500]  Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrates that liv  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Selected                       29    0.0003 [0.500]  Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thousands years  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Selected                       30    0.0003 [0.500]  Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a raised loo  e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Selected                       31    0.0002 [0.500]  Fish.txt                                  ectotherm: the preferred scientific term for animals that rely mainly   5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Selected                       32    0.0002 [0.500]  Meerkats.md                               this reference points to an image outside both the project and doc_dir  993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Selected                       33    0.0002 [0.500]  Cats.md                                   most adult cats are lactose intolerant. [section: the comprehensive fe  7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Selected                       34    0.0002 [0.500]  Apes.docx                                 Great apes (Hominidae) are the closest living relatives to humans, sha  8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Selected                       35    0.0002 [0.500]  Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4.   e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Selected                       36    0.0001 [0.500]  Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images contain u  a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Selected                       37    0.0001 [0.500]  Dogs.png                                  impact dogs human well-being. despite many strengths, dogs also face c  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Selected                       38    0.0001 [0.500]  Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - o  250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Selected                       39    0.0001 [0.500]  Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the o  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Selected                       40    0.0001 [0.500]  Apes.docx                                 All great ape species are either endangered or critically endangered.   ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Selected                       41    0.0000 [0.500]  Cats.md                                   free-roaming cats are estimated to kill billions of birds and small ma  b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Selected                       42    0.0000 [0.500]  Cats.md                                   they have a righting reflex, but falls from low heights can be dangero  6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Selected                       43    0.0000 [0.500]  Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gestation lasts about 110 days, pr  2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Selected                       44    0.0000 [0.500]  Meerkats.md                               this second picture contains a different set of facts. it should be in  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Selected                       45    0.0000 [0.500]  Cats.md                                   cats dominate digital culture: - memes (“i can has cheezburger?”) - vi  eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Selected                       46    0.0000 [0.500]  Meerkats.md                               the following picture contains additional searchable information that   6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Selected                       47    0.0000 [0.500]  Cats.md                                   cats are crepuscular hunters with: - a high density of rod photorecept  a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Selected                       48    0.0000 [0.500]  Lions.pptx                                Slide 2: Physical Characteristics Male lions weigh between 150-250 kg   9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Selected                       49    0.0000 [0.500]  Cats.md                                   cats can detect frequencies up to ~64 khz, far beyond human capability  e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Selected                       50    0.0000 [0.500]  Cats.md                                   cats suffered during periods of superstition, especially black cats. i  2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Chunk content                  ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #1                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #1                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #1                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #1                             chunk_id=1eb0e2b0-ed79-47af-8f5d-4876ab09742d  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #1                             score=1.0000 chroma=0.0627 rerank=1.0000 rrf=0.0627  sources=Vector,BM25,Graph,Regex
   ⚪ #1                             ImageX0=41.76  DocCreated=2026-12-02 09:59:19+02:00  CreationDate=Thu Dec  3 09:29:44 2026  ImageX1=553.6800000000001  Subject=Hedgehog facts and embedded-image
   ↳                                 OCR  MyChunk=5  ImageOCR=True  WordCount=662  PageLabel=  Pages=3  DocModified=2026-12-02 11:48:17+01:00  ImageTop=226.07999999999993  PageNumber=1
   ↳                                 DocTitle=Hedgehog Overview  Creator=Matplotlib v3.11.2, https://matplotlib.org  Producer=Matplotlib pdf backend v3.11.2  ImageBottom=514.0799999999999
   ⚪ #1                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpillars, earthworms, slugs and snails. they may also eat eggs and fruit.
   ⚪ #2                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #2                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #2                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #2                             chunk_id=d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #2                             score=0.6270 chroma=0.0610 rerank=0.6270 rrf=0.0610  sources=Vector,BM25,Graph,Regex
   ⚪ #2                             ImageX0=87.6378  ImageOCR=True  Producer=pypdf  Pages=3  MyChunk=4  ImageTop=142.0000000000001  PageNumber=2  ImageBottom=390.00000000000006  CreationDate=Thu Dec
   ↳                                 3 09:29:44 2026  PageLabel=  WordCount=168  ImageX1=507.6378
   ⚪ #2                             PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beetle * birds reptiles fish and hedgehogs eat mealworms * darkling beetles produce the next
   ↳                                 generation * mealworms can recycle agricultural byproducts * larval stage may last several months
   ⚪ #3                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #3                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #3                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #3                             chunk_id=bd9dab98-b47e-4377-b3ff-b0cec83d83e1  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #3                             score=0.0728 chroma=0.0467 rerank=0.0728 rrf=0.0467  sources=Vector,BM25,Graph
   ⚪ #3                             Subject=Hedgehog facts and embedded-image OCR  Pages=3  DocCreated=2026-12-02 09:59:19+02:00  PageLabel=  DocModified=2026-12-02 11:48:17+01:00
   ↳                                 Producer=Matplotlib pdf backend v3.11.2  PageNumber=2  DocTitle=Hedgehog Overview  WordCount=662  CreationDate=Thu Dec  3 09:29:44 2026  Creator=Matplotlib
   ↳                                 v3.11.2, https://matplotlib.org  MyChunk=1
   ⚪ #3                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized for protection. Their most notable feature is the spiny coat: modified hairs called quills that
   ↳                                 are stiff, hollow, and sharp at the tip. Quills are not barbed like porcupine quills but are effective deterrents because hedgehogs can roll into a tight ball,
   ↳                                 exposing only spines to a predator. Underneath the spines, hedgehogs possess a dense layer of fur and a well-muscled back that supports curling. Internally,
   ↳                                 hedgehogs have a compact skeleton and a relatively high metabolic rate for their size. Sensory adaptations include a keen sense of smell and hearing; vision is
   ↳                                 adapted for low- light conditions rather than acute daytime sight. Behaviour and social life Hedgehogs are primarily soli
   ⚪ #4                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #4                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #4                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #4                             chunk_id=2fca3224-3ea0-4ea1-a02a-24f555fc068e  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #4                             score=0.0660 chroma=0.0465 rerank=0.0660 rrf=0.0465  sources=Vector,BM25,Graph
   ⚪ #4                             MyChunk=2  CreationDate=Thu Dec  3 09:29:44 2026  Subject=Hedgehog facts and embedded-image OCR  DocTitle=Hedgehog Overview  PageLabel=  Pages=3
   ↳                                 DocCreated=2026-12-02 09:59:19+02:00  WordCount=662  PageNumber=2  DocModified=2026-12-02 11:48:17+01:00  Creator=Matplotlib v3.11.2, https://matplotlib.org
   ↳                                 Producer=Matplotlib pdf backend v3.11.2
   ⚪ #4                             PDF page 2 hibernation in colder climates, reducing metabolic rate to conserve energy. Habitat and distribution Different hedgehog species occupy a wide range of
   ↳                                 habitats, from woodlands and grasslands to suburban gardens and agricultural edges. They are native to much of Europe, parts of Asia, and Africa, with species
   ↳                                 adapted to local climates. Hedgehogs favour environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can be hospitable
   ↳                                 when green spaces, hedges, and gardens are available, though fragmentation and human activity create new risks. Reproduction and life cycle Reproductive timing
   ↳                                 varies by species and climate. Males may roam widely to locate receptive females. After mating, females undergo a gestation period that typically ranges from about
   ↳                                 30 to 40 days, de
   ⚪ #5                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #5                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #5                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #5                             chunk_id=bdfedccf-4028-4229-8ec8-d8e9e64375f0  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #5                             score=0.0287 chroma=0.0449 rerank=0.0287 rrf=0.0449  sources=Vector,BM25,Graph
   ⚪ #5                             Pages=3  PageLabel=  Producer=Matplotlib pdf backend v3.11.2  CreationDate=Thu Dec  3 09:29:44 2026  Subject=Hedgehog facts and embedded-image OCR
   ↳                                 DocCreated=2026-12-02 09:59:19+02:00  DocTitle=Hedgehog Overview  PageNumber=1  Creator=Matplotlib v3.11.2, https://matplotlib.org  WordCount=662
   ↳                                 DocModified=2026-12-02 11:48:17+01:00  MyChunk=0
   ⚪ #5                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for their distinctive coat of spines and compact, rounded bodies. Members of the family Erinaceidae
   ↳                                 occur across parts of Europe, Asia and Africa. Many are active after dusk. Picture created by the author The photograph above includes additional facts printed
   ↳                                 inside the image.
   ⚪ #6                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #6                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #6                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #6                             chunk_id=7a69a960-3cfa-49d9-a807-4a5c55401f57  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #6                             score=0.0258 chroma=0.0427 rerank=0.0258 rrf=0.0427  sources=Vector,BM25,Graph
   ⚪ #6                             Producer=pypdf  ImageOCR=True  Pages=3  CreationDate=Thu Dec  3 09:29:44 2026  PageLabel=  ImageTop=220.0000000000001  ImageBottom=468.00000000000006  PageNumber=1
   ↳                                 ImageX0=87.6378  MyChunk=3  WordCount=168  ImageX1=507.6378
   ⚪ #6                             PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and oats * moisture source: carrot or potato slices * best growth temperature: 24-27 c *
   ↳                                 overcrowding increases stress and mortality * larvae are rich in protein and fat
   ⚪ #7                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #7                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #7                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #7                             chunk_id=23601de6-20e0-49e9-bb62-a70339b97bb6  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #7                             score=0.0210 chroma=0.0299 rerank=0.0210 rrf=0.0299  sources=Vector,Graph
   ⚪ #7                             PageLabel=  MyChunk=0  PageNumber=1  WordCount=168  Pages=3  Producer=pypdf  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #7                             PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG and OCR test corpus. Mealworms are the larval form of a darkling beetle. They are used as
   ↳                                 feed for birds, chickens, reptiles, amphibians, fish and small mammals. Common foods include wheat bran, oats and cereal products. Moisture can be supplied using
   ↳                                 carrots, apples or potatoes. The life cycle contains egg, larva, pupa and adult beetle stages. Breeders often maintain temperatures around 24 to 27 degrees
   ↳                                 Celsius. Mealworms are investigated as a sustainable protein source and can consume certain agricultural byproducts. Researchers may measure growth rate,
   ↳                                 mortality, reproduction, feed conversion efficiency and development time.
   ⚪ #8                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #8                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #8                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #8                             chunk_id=7b69920c-878c-44ae-a966-9287227926bb  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #8                             score=0.0149 chroma=0.0450 rerank=0.0149 rrf=0.0450  sources=Vector,BM25,Graph
   ⚪ #8                             PageNumber=3  CreationDate=Thu Dec  3 09:29:44 2026  DocCreated=2026-12-02 09:59:19+02:00  Pages=3  MyChunk=3  Producer=Matplotlib pdf backend v3.11.2  PageLabel=
   ↳                                 WordCount=662  DocModified=2026-12-02 11:48:17+01:00  DocTitle=Hedgehog Overview  Creator=Matplotlib v3.11.2, https://matplotlib.org  Subject=Hedgehog facts and
   ↳                                 embedded-image OCR
   ⚪ #8                             PDF page 3 Conservation and threats Hedgehog populations face multiple pressures in many regions. Habitat loss and fragmentation reduce available shelter and
   ↳                                 nesting sites. Road mortality is a significant cause of death in suburban and rural areas, and garden hazards such as netting, open drains, and bonfires pose
   ↳                                 additional risks. In some areas, invasive species and disease also contribute to declines. Conservation efforts focus on habitat connectivity, safe garden
   ↳                                 practices, and public education. Monitoring programs and rescue centres support rehabilitation and data collection. Human interaction and care considerations
   ↳                                 Hedgehogs have become popular as exotic pets in some regions, which raises welfare and legal considerations. Responsible care requires appropriate housing that
   ↳                                 allows natural behaviours, temperature regulation to prevent inappropriate torpor, and veterinary oversight for parasites and common ailments. Wild hedgeh
   ⚪ #9                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #9                             file=Elephants.jpg  type=jpg  lang=en
   ⚪ #9                             path=D:/RAG-LCC/TestDocs/Elephants.jpg
   ⚪ #9                             chunk_id=aa40813e-0ac7-479d-a2b1-500f37777607  file_hash=b8c445d0912e1c3c908d2552e76cc2efeed561e2e4a3a11b7a3c765eb9f4aeba
   ⚪ #9                             score=0.0093 chroma=0.0244 rerank=0.0093 rrf=0.0244  sources=Vector,Graph
   ⚪ #9                             FileSizeBytes=282341  MyChunk=0  FileModified=2026-06-23 14:17:15.110956  WordCount=276  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #9                             elephants large, long-lived mammals family elephantidae, represented today three living species: african bush elephant, african forest elephant, asian elephant.
   ↳                                 evolved order proboscidea distinguished prehensile trunk, tusks (modified incisors), large ear flaps, pillar-like legs, thick, sensitive skin. adult african bush
   ↳                                 elephants weigh 6,000 kg reach lengths 5-7 meters; asian elephants generally smaller. elephants herbivores feed grasses, leaves, bark, fruit; adult may spend 18
   ↳                                 hours day feeding consume hundreds kilograms plant matter daily. elephant social systems complex typically matriarchal: female groups led older matriarch include
   ↳                                 related females calves, mature males often live solitarily loose bachelor groups. reproduction slow: gestation lasts 22 months, females usually give birth single
   ↳                                 calf every 4-6 years; calves depend maternal allomaternal care several years. elephants communicate using touch, visual signals, chemical cues, vocalizations,
   ↳                                 low-frequency infrasound seismic signal
   ⚪ #10                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #10                            file=Meerkats.md  type=md  lang=en
   ⚪ #10                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #10                            chunk_id=bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #10                            score=0.0091 chroma=0.0419 rerank=0.0091 rrf=0.0419  sources=Vector,BM25,Graph
   ⚪ #10                            HeadingPath=Meerkats: a small desert mammal > Field observation card B  MyChunk=6  ImageSource=../TestDocsRefPics/Meerkats-observation-b.png  CreationDate=Thu Dec
   ↳                                 3 09:29:44 2026  FileSizeBytes=1627  ImageOCR=True  WordCount=222  ImageLine=32  ImageFilePath=D:\RAG-LCC\TestDocsRefPics\Meerkats-observation-b.png
   ↳                                 FileModified=2026-12-03 09:29:44.224368
   ⚪ #10                            meerkats: finding food meerkats dig through sand and soil with strong claws. they eat beetles, termites, larvae, and other insects. they also eat spiders,
   ↳                                 scorpions, and small vertebrates. adults help young meerkats learn how to handle prey. [section: Meerkats: a small desert mammal > Field observation card B]
   ⚪ #11                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #11                            file=Apes.docx  type=docx  lang=en
   ⚪ #11                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #11                            chunk_id=98d47823-f141-46ba-9502-45aa8c137f41  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #11                            score=0.0075 chroma=0.0266 rerank=0.0075 rrf=0.0266  sources=Vector,Graph
   ⚪ #11                            CreationDate=Thu Dec  3 09:29:44 2026  HeadingPath=Great Apes: Our Closest Relatives > Gorillas  MyChunk=1  DocCreated=2013-12-23 23:15:00+00:00
   ↳                                 Author=python-docx  DocModified=2013-12-23 23:15:00+00:00  WordCount=329
   ⚪ #11                            Gorillas are the largest living primates, with males weighing up to 200 kg. They live in groups led by a dominant silverback male. Gorillas are predominantly
   ↳                                 herbivorous, feeding on leaves, stems, and fruit. Mountain gorillas (Gorilla beringei beringei) are critically endangered with fewer than 1,000 individuals
   ↳                                 remaining in the wild. Eastern lowland gorillas inhabit the tropical forests of the Democratic Republic of Congo. [section: Great Apes: Our Closest Relatives >
   ↳                                 Gorillas]
   ⚪ #12                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #12                            file=Fish.txt  type=txt  lang=en
   ⚪ #12                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #12                            chunk_id=7c2cd605-bf61-4620-894b-cdbcfa511946  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #12                            score=0.0051 chroma=0.0283 rerank=0.0051 rrf=0.0283  sources=Vector,Graph
   ⚪ #12                            WordCount=477  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=2  FileModified=2026-12-03 09:29:44.220772  FileSizeBytes=3474
   ⚪ #12                            ecological roles and importance fish are central to aquatic food webs: they act as primary consumers, predators, and prey for birds, mammals, and other fish. they
   ↳                                 influence nutrient cycling, help maintain habitat structure (for example, grazing herbivorous fish on reefs), and support complex ecological interactions. human
   ↳                                 societies rely on fish for food, livelihoods, cultural practices, and recreation, and fisheries and aquaculture are major global industries. overfishing, habitat
   ↳                                 loss, pollution, and climate change threaten many fish populations and the ecosystems they support. terminology explained cold-blooded: a common everyday phrase
   ↳                                 meaning an animal whose body temperature varies with the environment; widely used but scientifically imprecise. ectotherm: the preferred scientific term for
   ↳                                 animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles, and many invertebrates. poikilotherm: a
   ↳                                 term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
   ⚪ #13                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #13                            file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #13                            path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #13                            chunk_id=4109ba83-552d-43c9-973e-03450e7f7c14  file_hash=64141fa83eba4ffa236560749e84283a13ac3deb283303ba5b6427b332fa07b6
   ⚪ #13                            score=0.0051 chroma=0.0462 rerank=0.0051 rrf=0.0462  sources=Vector,BM25,Graph
   ⚪ #13                            CreationDate=Thu Dec  3 09:29:44 2026  Subject=Hedgehog facts and embedded-image OCR  WordCount=662  DocModified=2026-12-02 11:48:17+01:00  MyChunk=4
   ↳                                 DocTitle=Hedgehog Overview  PageLabel=  PageNumber=3  Pages=3  Creator=Matplotlib v3.11.2, https://matplotlib.org  Producer=Matplotlib pdf backend v3.11.2
   ↳                                 DocCreated=2026-12-02 09:59:19+02:00
   ⚪ #13                            PDF page 3 hedgehogs move between neighbouring spaces. Cultural and scientific significance Hedgehogs occupy a notable place in folklore and culture, often
   ↳                                 symbolizing resourcefulness and protection due to their spiny armour. Scientists study their behavioural ecology, hibernation physiology, and responses to
   ↳                                 urbanization. Observations by local communities can help document where hedgehogs occur and inform conservation strategies.
   ⚪ #14                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #14                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #14                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #14                            chunk_id=5f944357-4a2a-45d0-b817-8ac54a4194a4  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #14                            score=0.0029 chroma=0.0421 rerank=0.0029 rrf=0.0421  sources=Vector,BM25,Graph
   ⚪ #14                            CreationDate=Thu Dec  3 09:29:44 2026  Pages=5  LastModifiedBy=Steve Canny  DocCreated=2013-01-27 09:14:16  WordCount=251  DocModified=2013-01-27 09:15:58
   ↳                                 MyChunk=2
   ⚪ #14                            Slide 3: Hunting and Diet Lions are cooperative hunters, working together to bring down large prey such as zebra, wildebeest, and buffalo. Females do most of the
   ↳                                 hunting, typically at night. A lion can consume up to 30 kg of meat in a single feeding. They spend 16-20 hours per day resting and sleeping.
   ⚪ #15                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #15                            file=Apes.docx  type=docx  lang=en
   ⚪ #15                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #15                            chunk_id=28a1ca85-f806-4478-a0b2-16d950577de3  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #15                            score=0.0022 chroma=0.0222 rerank=0.0022 rrf=0.0222  sources=Vector,Graph
   ⚪ #15                            DocCreated=2013-12-23 23:15:00+00:00  MyChunk=2  HeadingPath=Great Apes: Our Closest Relatives > Chimpanzees  DocModified=2013-12-23 23:15:00+00:00
   ↳                                 Author=python-docx  WordCount=329  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #15                            Chimpanzees (Pan troglodytes) are found across equatorial Africa. They are our closest living relatives, sharing approximately 98.7% of our DNA. Chimps live in
   ↳                                 communities of 20-150 individuals with complex hierarchies. They are skilled tool users, employing sticks to extract termites and stones to crack nuts. Chimpanzees
   ↳                                 communicate through vocalizations, gestures, and facial expressions. [section: Great Apes: Our Closest Relatives > Chimpanzees]
   ⚪ #16                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #16                            file=Fish.txt  type=txt  lang=en
   ⚪ #16                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #16                            chunk_id=ed16bfa9-ee72-480c-9e17-22333b5eff16  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #16                            score=0.0014 chroma=0.0422 rerank=0.0014 rrf=0.0422  sources=Vector,BM25,Graph
   ⚪ #16                            CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.220772  FileSizeBytes=3474  MyChunk=1  WordCount=477
   ⚪ #16                            diversity: fish include jawless fishes (lampreys, hagfish), cartilaginous fishes (sharks, rays), and bony fishes (the largest group, including most familiar
   ↳                                 species). physiology and temperature regulation fish generally do not generate large amounts of internal heat to maintain a constant body temperature. instead,
   ↳                                 their body temperature tends to follow the surrounding water temperature, so they are described as ectothermic or cold-blooded. scientists prefer the term
   ↳                                 ectotherm because “cold-blooded” is imprecise and has been deprecated in formal usage. some fish (for example certain tunas and sharks) have evolved partial
   ↳                                 endothermy or regional warming that lets them keep parts of their bodies warmer than the surrounding water, but these are exceptions rather than the rule.
   ↳                                 reproduction and life cycles fish reproductive strategies are highly varied: many broadcast spawn, releasing eggs and sperm into the water where fertilization
   ↳                                 occurs externally. others show internal fertilization and give birth to live young or lay fertilized eggs in nests. parental care ranges from none to
   ⚪ #17                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #17                            file=Cats.md  type=md  lang=en
   ⚪ #17                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #17                            chunk_id=e13019e2-0f68-463a-ac30-07e98bb4a4e6  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #17                            score=0.0010 chroma=0.0137 rerank=0.0010 rrf=0.0137  sources=Vector
   ⚪ #17                            HeadingPath=the comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies  WordCount=1048  FileModified=2026-12-03
   ↳                                 09:29:44.222557  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=21  FileSizeBytes=7323
   ⚪ #17                            - free feeding can lead to obesity. - puzzle feeders encourage natural foraging behavior. - small, frequent meals mimic natural hunting patterns. [section: the
   ↳                                 comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies]
   ⚪ #18                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #18                            file=Apes.docx  type=docx  lang=en
   ⚪ #18                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #18                            chunk_id=69a44af5-79cf-4dd6-9343-f090a1a05eec  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #18                            score=0.0010 chroma=0.0231 rerank=0.0010 rrf=0.0231  sources=Vector,Graph
   ⚪ #18                            MyChunk=3  HeadingPath=Great Apes: Our Closest Relatives > Orangutans  Author=python-docx  WordCount=329  DocCreated=2013-12-23 23:15:00+00:00
   ↳                                 DocModified=2013-12-23 23:15:00+00:00  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #18                            Orangutans are the only great apes found in Asia, inhabiting the rainforests of Borneo and Sumatra. They are the most arboreal of the great apes, spending most of
   ↳                                 their time in trees. Orangutans are largely solitary and have the longest interbirth interval of any mammal at 6-9 years. Both Bornean and Sumatran species are
   ↳                                 critically endangered due to deforestation for palm oil plantations. [section: Great Apes: Our Closest Relatives > Orangutans]
   ⚪ #19                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #19                            file=Cats.md  type=md  lang=en
   ⚪ #19                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #19                            chunk_id=9c8d0e86-c097-41dd-ac16-62c78a0328f9  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #19                            score=0.0008 chroma=0.0210 rerank=0.0008 rrf=0.0210  sources=Vector,Graph
   ⚪ #19                            HeadingPath=the comprehensive feline compendium > 1. introduction  WordCount=1048  CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.222557
   ↳                                 MyChunk=1  FileSizeBytes=7323
   ⚪ #19                            cats have lived alongside humans for thousands of years, yet they remain enigmatically independent. unlike dogs, whose domestication involved deliberate human
   ↳                                 selection, cats largely self-domesticated, drifting toward human settlements to hunt rodents. over time, a mutually beneficial relationship emerged: humans gained
   ↳                                 pest control, and cats gained reliable food sources and shelter. this document explores cats from biological, behavioral, cultural, and historical perspectives. it
   ↳                                 is intentionally long, varied, and information-dense to support retrieval-augmented generation experiments. [section: the comprehensive feline compendium > 1.
   ↳                                 introduction]
   ⚪ #20                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #20                            file=Meerkats.md  type=md  lang=en
   ⚪ #20                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #20                            chunk_id=ebf7ea43-1780-4e15-b30b-e08c21aa6458  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #20                            score=0.0008 chroma=0.0221 rerank=0.0008 rrf=0.0221  sources=Vector,Graph
   ⚪ #20                            FileModified=2026-12-03 09:29:44.224368  FileSizeBytes=1627  HeadingPath=meerkats: a small desert mammal  MyChunk=0  CreationDate=Thu Dec  3 09:29:44 2026
   ↳                                 WordCount=222
   ⚪ #20                            **are meerkats mammals?** yes. meerkats are mammals; they belong to the mammalia class, produce milk to feed their young, and give birth to live offspring.
   ↳                                 [section: meerkats: a small desert mammal]
   ⚪ #21                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #21                            file=Dogs.png  type=png  lang=en
   ⚪ #21                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #21                            chunk_id=bc99254a-21a7-4f93-bc3c-c0f956a88ceb  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #21                            score=0.0007 chroma=0.0261 rerank=0.0007 rrf=0.0261  sources=Vector,BM25
   ⚪ #21                            FileSizeBytes=634064  FileModified=2026-12-03 09:29:44.211583  WordCount=842  MyChunk=1  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #21                            tasks. understanding breed-specific endencies essential training, welfare, responsible ownership. communication among dogs multimodal. rely body posture, tail
   ↳                                 posi- ion, ear orientation, vocalizations, scent marking convey emotional states intentions. wagging tail universally signal friendliness; speed, height, direction
   ↳                                 wag carry meaning. play bows invite social inter- action, stiff posture direct staring may indicate tension challenge. dogs also use subtle calming signals—such
   ↳                                 lip licking, yawning, turning head away—to diffuse conflict express discomfort. nutrition plays significant role canine health. dogs often described carnivores,
   ↳                                 accurately classified facultative carnivores omnivorous scavengers. digest variety plant-based foods, though nutritional needs differ humans. essential amino
   ↳                                 acids, appropriate fat ratios, micronutrients like taurine vitamin must balanced carefully. poor nutrition lead developmental issues, skin disorders, metabolic
   ↳                                 diseases. conversely, high-quality diets tailored life stage activity level support longevity vitality. modern veterinary science dramatically improved can
   ⚪ #22                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #22                            file=LionsAndApes.xlsx  type=xlsx  lang=en
   ⚪ #22                            path=D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
   ⚪ #22                            chunk_id=3e33d273-c975-4413-a5d5-cef0f52923d8  file_hash=70eef0f514ef9441c33fa6e73f14074674994eb9a88f276f709198a51124157e
   ⚪ #22                            score=0.0006 chroma=0.0106 rerank=0.0006 rrf=0.0106  sources=Vector
   ⚪ #22                            MyChunk=0  CreationDate=Thu Dec  3 09:29:44 2026  DocModified=2026-04-15 12:24:52  Author=openpyxl  DocCreated=2026-04-15 12:24:52  WordCount=99
   ⚪ #22                            category detail value taxonomy scientific name panthera leo taxonomy family felidae taxonomy order carnivora physical male weight (kg) 150-250 physical female
   ↳                                 weight (kg) 120-180 physical body length (cm) 170-250 physical top speed (km/h) 80 physical lifespan (years wild) 10-14 physical lifespan (years captive) 20-25
   ↳                                 social group name pride social pride size 5-30 individuals social territory size (km2) 20-400 reproduction gestation (days) 110 reproduction litter size 1-4 cubs
   ↳                                 reproduction cub weight birth (kg) 1.5 reproduction weaning age (months) 6-7 conservation iucn status vulnerable conservation wild population < 25,000 conservation
   ↳                                 population trend decreasing conservation decline 21 years (%) 43
   ⚪ #23                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #23                            file=Cats.md  type=md  lang=en
   ⚪ #23                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #23                            chunk_id=5bcf3277-3825-45e5-8c6e-849bfd899246  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #23                            score=0.0005 chroma=0.0228 rerank=0.0005 rrf=0.0228  sources=Vector,Graph
   ⚪ #23                            HeadingPath=the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and development  CreationDate=Thu Dec  3 09:29:44 2026
   ↳                                 WordCount=1048  FileModified=2026-12-03 09:29:44.222557  MyChunk=9  FileSizeBytes=7323
   ⚪ #23                            as placental mammals, cats give live birth and nurse their young with milk produced by their mammary glands. key reproductive characteristics include: -
   ↳                                 **gestation period**: pregnancy lasts approximately 63 to 67 days. - **litter size**: a typical litter contains 3 to 5 kittens. - **nursing and weaning**: kittens
   ↳                                 are born blind and deaf, relying entirely on their mother's milk for the first 3 to 4 weeks. they are typically fully weaned by 8 to 10 weeks of age. - **sexual
   ↳                                 maturity**: female cats (queens) can go into heat and begin breeding as early as 4 to 6 months of age. as induced ovulators, they are highly prolific and can
   ↳                                 produce multiple litters a year if not spayed. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and
   ↳                                 development]
   ⚪ #24                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #24                            file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #24                            path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #24                            chunk_id=d4a740b2-df86-4337-85b8-fe964b76a4af  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #24                            score=0.0004 chroma=0.0276 rerank=0.0004 rrf=0.0276  sources=Vector,Graph
   ⚪ #24                            WordCount=168  Producer=pypdf  Pages=3  MyChunk=2  PageLabel=  PageNumber=3  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #24                            PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworms are insects, not mammals. They are the larval form of darkling beetles (order Coleoptera),
   ↳                                 and have an insect life cycle: egg, larva, pupa, and adult beetle.
   ⚪ #25                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #25                            file=Fish.txt  type=txt  lang=en
   ⚪ #25                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #25                            chunk_id=0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #25                            score=0.0004 chroma=0.0231 rerank=0.0004 rrf=0.0231  sources=Vector,Graph
   ⚪ #25                            FileModified=2026-12-03 09:29:44.220772  FileSizeBytes=3474  WordCount=477  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=3
   ⚪ #25                            terminology explained cold-blooded: a common everyday phrase meaning an animal whose body temperature varies with the environment; widely used but scientifically
   ↳                                 imprecise. ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish,
   ↳                                 amphibians, reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably
   ↳                                 with ectotherm in ecological contexts.
   ⚪ #26                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #26                            file=Meerkats.md  type=md  lang=en
   ⚪ #26                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #26                            chunk_id=b68fc390-84f7-4062-8914-408544e96e6b  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #26                            score=0.0004 chroma=0.0229 rerank=0.0004 rrf=0.0229  sources=Vector,Graph
   ⚪ #26                            FileSizeBytes=1627  FileModified=2026-12-03 09:29:44.224368  MyChunk=1  WordCount=222  CreationDate=Thu Dec  3 09:29:44 2026  HeadingPath=meerkats: a small desert
   ↳                                 mammal > habitat and family life
   ⚪ #26                            meerkats are small members of the mongoose family. their scientific name is suricata suricatta. they live in dry, open regions of southern africa, including the
   ↳                                 kalahari. a group of meerkats is often called a mob. group members cooperate in raising young and maintaining underground burrows. the burrows provide shelter from
   ↳                                 extreme temperatures and a place to sleep at night. meerkats have slender bodies, dark patches around their eyes, and long tails. they are active during the day
   ↳                                 and frequently warm themselves in the morning sun before leaving the burrow. [section: meerkats: a small desert mammal > habitat and family life]
   ⚪ #27                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #27                            file=Cats.md  type=md  lang=en
   ⚪ #27                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #27                            chunk_id=75928126-36ea-43e7-b703-c88d7d92c18c  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #27                            score=0.0003 chroma=0.0219 rerank=0.0003 rrf=0.0219  sources=Vector,Graph
   ⚪ #27                            WordCount=1048  FileSizeBytes=7323  MyChunk=19  HeadingPath=the comprehensive feline compendium > 7. nutrition and feeding behavior > 7.1 obligate carnivores
   ↳                                 CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.222557
   ⚪ #27                            cats require: - taurine - arachidonic acid - preformed vitamin a - high protein intake [section: the comprehensive feline compendium > 7. nutrition and feeding
   ↳                                 behavior > 7.1 obligate carnivores]
   ⚪ #28                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #28                            file=Fish.txt  type=txt  lang=en
   ⚪ #28                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #28                            chunk_id=c98c19a2-1d18-45d9-b64e-954482c07e7e  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #28                            score=0.0003 chroma=0.0416 rerank=0.0003 rrf=0.0416  sources=Vector,BM25,Graph
   ⚪ #28                            FileSizeBytes=3474  CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.220772  MyChunk=0  WordCount=477
   ⚪ #28                             what fish are fish are a diverse group of aquatic vertebrates that live in freshwater and marine environments worldwide. they range from tiny species a few
   ↳                                 centimeters long to giants like whale sharks that reach many meters. most fish have gills for extracting oxygen from water, fins for locomotion and balance, and
   ↳                                 bodies adapted to life in a fluid medium. fish occupy nearly every aquatic habitat, from shallow coastal reefs to the deepest ocean trenches. fish live in rivers,
   ↳                                 lakes and the sea. key biological features respiration: most fish breathe using gills that extract dissolved oxygen from water; some species supplement with
   ↳                                 air-breathing adaptations. locomotion: fins and streamlined bodies reduce drag and allow efficient swimming; different fin shapes reflect different lifestyles
   ↳                                 (burst swimmers, maneuverable reef dwellers, bottom-dwellers). senses: many fish have well-developed senses—vision, smell, lateral line systems that detect water
   ↳                                 movement, and in some species electroreception. diversity: fish include jawless fishes (lampreys, hagfish
   ⚪ #29                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #29                            file=Dogs.png  type=png  lang=en
   ⚪ #29                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #29                            chunk_id=40aa5c9c-dc31-42ac-a24f-4aea5077b313  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #29                            score=0.0003 chroma=0.0102 rerank=0.0003 rrf=0.0102  sources=Vector
   ⚪ #29                            FileModified=2026-12-03 09:29:44.211583  MyChunk=0  CreationDate=Thu Dec  3 09:29:44 2026  FileSizeBytes=634064  WordCount=842
   ⚪ #29                            , comprehensive text dogs dogs accompanied humans tens thousands years, evolving ancient wolves one diverse behaviorally complex species planet. domestication
   ↳                                 believed begun early wolves started scavenging near human settlements, gradually forming mutually beneficial relationship. time, selective pressures—both natural
   ↳                                 human-driven—shaped dogs companions, workers, guardians, hunters. today, domestic dog (canis lupus familiaris) displays morphological variation mammal, ranging
   ↳                                 tiny chihuahua towering irish wolfhound. one fascinating aspects dogs social cognition. research shows dogs unusually attuned human communication cues: interpret
   ↳                                 pointing gestures, follow gaze direction, distinguish differ- ent tones voice. unlike wolves, dogs tend look back humans faced unsolvable task, suggesting
   ↳                                 deep-rooted expectation cooperation. ability read human behavior merely learned; even young puppies minimal human exposure show sensitivity social cues, indicating
   ↳                                 genetic foundation shaped domestication. dogs also possess extraordinary sense smell. olfactory system contains 300 million scent receptors
   ⚪ #30                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #30                            file=Meerkats.md  type=md  lang=en
   ⚪ #30                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #30                            chunk_id=e93cbd72-79fe-4ebb-81ce-d8a29806fb67  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #30                            score=0.0003 chroma=0.0079 rerank=0.0003 rrf=0.0079  sources=Vector
   ⚪ #30                            HeadingPath=Meerkats: a small desert mammal > Field observation card A  FileModified=2026-12-03 09:29:44.224368  CreationDate=Thu Dec  3 09:29:44 2026
   ↳                                 ImageLine=25  ImageOCR=True  ImageSource=../TestDocsRefPics/Meerkats-observation-a.png  FileSizeBytes=1627  WordCount=222
   ↳                                 ImageFilePath=D:\RAG-LCC\TestDocsRefPics\Meerkats-observation-a.png  MyChunk=5
   ⚪ #30                            meerkats: lookout duty a meerkat sentry stands upright on a raised lookout. the sentry watches for predators while the mob forages. alarm calls warn the group
   ↳                                 about approaching danger. other meerkats can then retreat into nearby burrows. [section: Meerkats: a small desert mammal > Field observation card A]
   ⚪ #31                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #31                            file=Fish.txt  type=txt  lang=en
   ⚪ #31                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #31                            chunk_id=5ff7990e-9700-4d52-abb7-56c0e3fd3af3  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #31                            score=0.0002 chroma=0.0229 rerank=0.0002 rrf=0.0229  sources=Vector,Graph
   ⚪ #31                            CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.220772  MyChunk=4  WordCount=477  FileSizeBytes=3474
   ⚪ #31                            ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians,
   ↳                                 reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with
   ↳                                 ectotherm in ecological contexts.
   ⚪ #32                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #32                            file=Meerkats.md  type=md  lang=en
   ⚪ #32                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #32                            chunk_id=993aeab5-3970-4918-b73c-8f0ca6a3e12d  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #32                            score=0.0002 chroma=0.0111 rerank=0.0002 rrf=0.0111  sources=Vector
   ⚪ #32                            HeadingPath=meerkats: a small desert mammal > outside-project image: deliberately excluded  WordCount=222  FileSizeBytes=1627  FileModified=2026-12-03
   ↳                                 09:29:44.224368  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=4
   ⚪ #32                            this reference points to an image outside both the project and doc_dir. ingestion should issue an orange warning and must not extract its text. with debug level
   ↳                                 3000 enabled, the rejection should also be logged.![excluded external meerkat card](../../rag-lcc-meerkatfixture/meerkats-outside.png) [section: meerkats: a small
   ↳                                 desert mammal > outside-project image: deliberately excluded]
   ⚪ #33                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #33                            file=Cats.md  type=md  lang=en
   ⚪ #33                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #33                            chunk_id=7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #33                            score=0.0002 chroma=0.0114 rerank=0.0002 rrf=0.0114  sources=Vector
   ⚪ #33                            CreationDate=Thu Dec  3 09:29:44 2026  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium > 11. myths and misconceptions > 11.3 “milk is good for
   ↳                                 cats.”  WordCount=1048  FileModified=2026-12-03 09:29:44.222557  MyChunk=33
   ⚪ #33                            most adult cats are lactose intolerant. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.3 “milk is good for cats.”]
   ⚪ #34                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #34                            file=Apes.docx  type=docx  lang=en
   ⚪ #34                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #34                            chunk_id=8682acf4-b655-45d9-830d-9c9caf8dacbd  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #34                            score=0.0002 chroma=0.0210 rerank=0.0002 rrf=0.0210  sources=Vector,Graph
   ⚪ #34                            DocModified=2013-12-23 23:15:00+00:00  HeadingPath=Great Apes: Our Closest Relatives  CreationDate=Thu Dec  3 09:29:44 2026  DocCreated=2013-12-23 23:15:00+00:00
   ↳                                 MyChunk=0  WordCount=329  Author=python-docx
   ⚪ #34                            Great apes (Hominidae) are the closest living relatives to humans, sharing up to 98.7% of our DNA. The family includes gorillas, chimpanzees, bonobos, and
   ↳                                 orangutans. All great apes are highly intelligent, use tools, and exhibit complex social behaviors. [section: Great Apes: Our Closest Relatives]
   ⚪ #35                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #35                            file=Cats.md  type=md  lang=en
   ⚪ #35                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #35                            chunk_id=e1516531-c598-4022-853e-b14d8dd9b3d5  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #35                            score=0.0002 chroma=0.0130 rerank=0.0002 rrf=0.0130  sources=Vector
   ⚪ #35                            FileSizeBytes=7323  MyChunk=20  FileModified=2026-12-03 09:29:44.222557  HeadingPath=the comprehensive feline compendium > 7. nutrition and feeding behavior > 7.2
   ↳                                 hunting instincts  WordCount=1048  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #35                            even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4. pounce 5. kill 6. consume (or present as a “gift”) [section: the comprehensive feline
   ↳                                 compendium > 7. nutrition and feeding behavior > 7.2 hunting instincts]
   ⚪ #36                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #36                            file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #36                            path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #36                            chunk_id=a49ae36e-6065-42f5-ada2-c6c9070fda51  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #36                            score=0.0001 chroma=0.0211 rerank=0.0001 rrf=0.0211  sources=Vector,Graph
   ⚪ #36                            Pages=3  MyChunk=1  WordCount=168  Producer=pypdf  PageNumber=2  PageLabel=  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #36                            PDF page 2 Additional Mealworm Reference Data The OCR images contain unique facts not fully repeated in the PDF text. Retrieval and grounding systems should be
   ↳                                 able to associate answers with either document text or image OCR output.
   ⚪ #37                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #37                            file=Dogs.png  type=png  lang=en
   ⚪ #37                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #37                            chunk_id=4a6aa16e-ffe0-4e94-8b8f-b0d819425526  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #37                            score=0.0001 chroma=0.0203 rerank=0.0001 rrf=0.0203  sources=Vector,Graph
   ⚪ #37                            FileSizeBytes=634064  CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.211583  MyChunk=2  WordCount=842
   ⚪ #37                            impact dogs human well-being. despite many strengths, dogs also face challenges modern society. behavioral issues often arise insufficient socialization, lack
   ↳                                 mental stimulation, misunderstanding canine needs. many dogs require structured routines, clear communication, opportunities physical cognitive enrichment. ethical
   ↳                                 concerns also surround breeding practices, particularly aesthetic traits compromise health. responsible breeding prioritizes genetic diversity, temperament,
   ↳                                 long-term welfare appearance. culturally, dogs occupy wide range symbolic roles. societies, revered protectors spiritual guides; others, working animals essential
   ↳                                 agriculture hunting. literature mythology frequently portray dogs loyal companions, guardians underworld, embodiments cour- age. cultural diversity reflects
   ↳                                 adaptability dogs depth integration human life. research continues, understanding canine cognition, emotion, welfare grows nuanced. dogs simply domesticated
   ↳                                 wolves; species shaped millennia co-evolution humans. abilities, needs, behaviors reflect complex interplay biology, environment, social learning. whether serving
   ↳                                 working partners beloved companions, dogs remain one
   ⚪ #38                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #38                            file=Cats.md  type=md  lang=en
   ⚪ #38                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #38                            chunk_id=250ac793-a216-4f6d-a923-e6a97c3a72c6  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #38                            score=0.0001 chroma=0.0221 rerank=0.0001 rrf=0.0221  sources=Vector,Graph
   ⚪ #38                            CreationDate=Thu Dec  3 09:29:44 2026  HeadingPath=the comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific classification
   ↳                                 FileSizeBytes=7323  WordCount=1048  MyChunk=2  FileModified=2026-12-03 09:29:44.222557
   ⚪ #38                            - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - order: carnivora - family: felidae - genus: felis - species: felis catus [section: the
   ↳                                 comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific classification]
   ⚪ #39                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #39                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #39                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #39                            chunk_id=ace59f5b-3da6-4efb-beb5-00eb4b11e4fd  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #39                            score=0.0001 chroma=0.0118 rerank=0.0001 rrf=0.0118  sources=Vector
   ⚪ #39                            Pages=5  DocModified=2013-01-27 09:15:58  MyChunk=0  DocCreated=2013-01-27 09:14:16  LastModifiedBy=Steve Canny  WordCount=251  CreationDate=Thu Dec  3 09:29:44
   ↳                                 2026
   ⚪ #39                            Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the only truly social cats, living in groups called prides. A typical pride consists of 5-15
   ↳                                 related females, their cubs, and 1-3 resident males. Lions are apex predators found primarily in sub-Saharan Africa.
   ⚪ #40                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #40                            file=Apes.docx  type=docx  lang=en
   ⚪ #40                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #40                            chunk_id=ce0a9cfb-fc53-4998-bf09-949d42abefe7  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #40                            score=0.0001 chroma=0.0244 rerank=0.0001 rrf=0.0244  sources=Vector,Graph
   ⚪ #40                            HeadingPath=Great Apes: Our Closest Relatives > Conservation  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=5  DocCreated=2013-12-23 23:15:00+00:00
   ↳                                 Author=python-docx  DocModified=2013-12-23 23:15:00+00:00  WordCount=329
   ⚪ #40                            All great ape species are either endangered or critically endangered. The primary threats are habitat destruction, bushmeat hunting, and disease. Ebola outbreaks
   ↳                                 have killed thousands of gorillas and chimpanzees. Conservation efforts include habitat protection, anti-poaching patrols, and ecotourism programs that provide
   ↳                                 economic incentives for local communities. [section: Great Apes: Our Closest Relatives > Conservation]
   ⚪ #41                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #41                            file=Cats.md  type=md  lang=en
   ⚪ #41                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #41                            chunk_id=b29a2e0e-9868-4dce-874e-1e6d08fa9771  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #41                            score=0.0000 chroma=0.0186 rerank=0.0000 rrf=0.0186  sources=Vector,Graph
   ⚪ #41                            MyChunk=30  FileModified=2026-12-03 09:29:44.222557  HeadingPath=the comprehensive feline compendium > 10. ethical considerations > 10.3 wildlife impact
   ↳                                 WordCount=1048  FileSizeBytes=7323  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #41                            free-roaming cats are estimated to kill billions of birds and small mammals annually. this is a major ecological concern. [section: the comprehensive feline
   ↳                                 compendium > 10. ethical considerations > 10.3 wildlife impact]
   ⚪ #42                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #42                            file=Cats.md  type=md  lang=en
   ⚪ #42                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #42                            chunk_id=6ba8ed4a-8b47-4103-affd-a0108e1dd3d0  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #42                            score=0.0000 chroma=0.0206 rerank=0.0000 rrf=0.0206  sources=Vector,Graph
   ⚪ #42                            MyChunk=32  WordCount=1048  FileModified=2026-12-03 09:29:44.222557  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium > 11. myths and
   ↳                                 misconceptions > 11.2 “cats always land on their feet.”  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #42                            they have a righting reflex, but falls from low heights can be dangerous. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.2 “cats
   ↳                                 always land on their feet.”]
   ⚪ #43                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #43                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #43                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #43                            chunk_id=2ce2d897-42f3-404c-88d2-b9b1ff741bac  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #43                            score=0.0000 chroma=0.0204 rerank=0.0000 rrf=0.0204  sources=Vector,Graph
   ⚪ #43                            MyChunk=4  Pages=5  LastModifiedBy=Steve Canny  CreationDate=Thu Dec  3 09:29:44 2026  DocCreated=2013-01-27 09:14:16  WordCount=251  DocModified=2013-01-27
   ↳                                 09:15:58
   ⚪ #43                            Slide 5: Lion Cubs and Reproduction Gestation lasts about 110 days, producing litters of 1-4 cubs. Cubs are born blind and weigh about 1.5 kg. They are weaned at
   ↳                                 6-7 months but may stay with the pride for up to 3 years. Cub mortality is high, with only about 50% surviving the first year due to predation and infanticide.
   ⚪ #44                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #44                            file=Meerkats.md  type=md  lang=en
   ⚪ #44                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #44                            chunk_id=ae5906a4-fb57-4bb6-8f80-57c236e4a2a0  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #44                            score=0.0000 chroma=0.0088 rerank=0.0000 rrf=0.0088  sources=Vector
   ⚪ #44                            HeadingPath=meerkats: a small desert mammal > field observation card b  WordCount=222  FileModified=2026-12-03 09:29:44.224368  MyChunk=3  CreationDate=Thu Dec  3
   ↳                                 09:29:44 2026  FileSizeBytes=1627
   ⚪ #44                            this second picture contains a different set of facts. it should be indexed as separate picture evidence.![meerkat field observation card
   ↳                                 b](../testdocsrefpics/meerkats-observation-b.png) [section: meerkats: a small desert mammal > field observation card b]
   ⚪ #45                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #45                            file=Cats.md  type=md  lang=en
   ⚪ #45                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #45                            chunk_id=eb5c0933-b780-4df2-927a-00e4ee7c95e8  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #45                            score=0.0000 chroma=0.0211 rerank=0.0000 rrf=0.0211  sources=Vector,Graph
   ⚪ #45                            FileSizeBytes=7323  FileModified=2026-12-03 09:29:44.222557  HeadingPath=the comprehensive feline compendium > 6. cats in human culture > 6.3 modern internet
   ↳                                 culture  WordCount=1048  MyChunk=18  CreationDate=Thu Dec  3 09:29:44 2026
   ⚪ #45                            cats dominate digital culture: - memes (“i can has cheezburger?”) - viral videos - social media influencers (e.g., grumpy cat) [section: the comprehensive feline
   ↳                                 compendium > 6. cats in human culture > 6.3 modern internet culture]
   ⚪ #46                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #46                            file=Meerkats.md  type=md  lang=en
   ⚪ #46                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #46                            chunk_id=6f7782ff-acdb-4a32-b53b-e8353f3e5ca7  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #46                            score=0.0000 chroma=0.0204 rerank=0.0000 rrf=0.0204  sources=Vector,Graph
   ⚪ #46                            FileSizeBytes=1627  CreationDate=Thu Dec  3 09:29:44 2026  FileModified=2026-12-03 09:29:44.224368  WordCount=222  MyChunk=2  HeadingPath=meerkats: a small desert
   ↳                                 mammal > field observation card a
   ⚪ #46                            the following picture contains additional searchable information that is not repeated in the surrounding markdown text.![meerkat field observation card
   ↳                                 a](../testdocsrefpics/meerkats-observation-a.png) [section: meerkats: a small desert mammal > field observation card a]
   ⚪ #47                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #47                            file=Cats.md  type=md  lang=en
   ⚪ #47                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #47                            chunk_id=a9dae396-fa83-4c08-ae52-2470b2fa07b1  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #47                            score=0.0000 chroma=0.0224 rerank=0.0000 rrf=0.0224  sources=Vector,Graph
   ⚪ #47                            FileModified=2026-12-03 09:29:44.222557  CreationDate=Thu Dec  3 09:29:44 2026  HeadingPath=the comprehensive feline compendium > 3. anatomy and physiology > 3.1
   ↳                                 vision  FileSizeBytes=7323  MyChunk=5  WordCount=1048
   ⚪ #47                            cats are crepuscular hunters with: - a high density of rod photoreceptors. - a reflective layer behind the retina (tapetum lucidum). - excellent motion detection.
   ↳                                 - limited color perception compared to humans. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.1 vision]
   ⚪ #48                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #48                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #48                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #48                            chunk_id=9869d773-9122-4321-b2cd-c875e582bd1d  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #48                            score=0.0000 chroma=0.0182 rerank=0.0000 rrf=0.0182  sources=Vector,Graph
   ⚪ #48                            WordCount=251  MyChunk=1  CreationDate=Thu Dec  3 09:29:44 2026  DocCreated=2013-01-27 09:14:16  DocModified=2013-01-27 09:15:58  Pages=5  LastModifiedBy=Steve
   ↳                                 Canny
   ⚪ #48                            Slide 2: Physical Characteristics Male lions weigh between 150-250 kg and are distinguished by their iconic mane. Females are smaller at 120-180 kg but are the
   ↳                                 primary hunters. Lions can reach speeds of up to 80 km/h in short bursts and have retractable claws. Their roar can be heard from 8 km away.
   ⚪ #49                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #49                            file=Cats.md  type=md  lang=en
   ⚪ #49                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #49                            chunk_id=e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #49                            score=0.0000 chroma=0.0190 rerank=0.0000 rrf=0.0190  sources=Vector,Graph
   ⚪ #49                            HeadingPath=the comprehensive feline compendium > 3. anatomy and physiology > 3.2 hearing  FileModified=2026-12-03 09:29:44.222557  WordCount=1048
   ↳                                 FileSizeBytes=7323  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=6
   ⚪ #49                            cats can detect frequencies up to ~64 khz, far beyond human capability. this allows them to: - locate small prey. - detect ultrasonic vocalizations of rodents. -
   ↳                                 respond to subtle environmental cues. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.2 hearing]
   ⚪ #50                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #50                            file=Cats.md  type=md  lang=en
   ⚪ #50                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #50                            chunk_id=2eb9de72-fade-4e10-90e6-79930793ec9e  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #50                            score=0.0000 chroma=0.0170 rerank=0.0000 rrf=0.0170  sources=Vector,Graph
   ⚪ #50                            FileSizeBytes=7323  FileModified=2026-12-03 09:29:44.222557  CreationDate=Thu Dec  3 09:29:44 2026  MyChunk=17  WordCount=1048  HeadingPath=the comprehensive
   ↳                                 feline compendium > 6. cats in human culture > 6.2 medieval europe
   ⚪ #50                            cats suffered during periods of superstition, especially black cats. ironically, their persecution contributed to rodent population growth and may have worsened
   ↳                                 plague outbreaks. [section: the comprehensive feline compendium > 6. cats in human culture > 6.2 medieval europe]
   ⚪ Chunk content                  ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ KeywordActionSplitter          Final context query_id=0: 50 associated chunks for 'What do hedgehogs eat?' (association is not proof of answer support)
   ⚪ ChunkSelect                    After chunk selection: 50/78 kept
🔵 Flow                           [F46] Build context: started
🔵 Flow                               [F49] Compute retrieval confidence: started
🔵 Selection Confidence           🟡 MEDIUM C_heuristic=0.76 selected_chunks=50 rerank_fallback=off
🔵 Retrieval Orchestration        language: en      retrieval completed chosen=50 context_chars=42825
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈8762 → max_output_tokens=2048
🔵 Resolved token params          max_output_tokens(api: max_tokens)=2048  num_ctx=32768  (override: max_tokens=None  num_ctx=None)
🔵 LLM Plan                       Answer generation: producing the final grounded response from retrieved context chunks.
🔵 Flow                           [F50] Generate answer: started
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈8762 → num_predict=2048
🔵 Call LLM                       Stage: Run user prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CHAT purpose: Inference
🔵 Call LLM                       options: {'temperature': 0.1, 'top_k': 40, 'top_p': 0.92, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:19
🔵 Flow                           [F51] Answer compliance: started
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_compliance_language): HIGH (confidence: 100%, threshold: 60%)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PIPELINE_CHECK
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
   ⚪ Grounding                      Inference answer before grounding validation:
   ↳                                 ### Answer
   ↳                                 Hedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails. They may also eat eggs and fruit.
   ↳
   ↳                                 | Food Type       | Examples                  |
   ↳                                 |-----------------|---------------------------|
   ↳                                 | Insects         | Beetles, Caterpillars     |
   ↳                                 | Worms           | Earthworms                |
   ↳                                 | Mollusks        | Slugs, Snails             |
   ↳                                 | Eggs            | Eggs                      |
   ↳                                 | Fruits          | Fruit                     |
   ↳
   ↳                                 This table summarizes the foods mentioned in the context that hedgehogs consume.
🔵 Flow                           [F52] Verify grounding: started
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_grounding_language): HIGH (confidence: 100%, threshold: 60%)
   ⚪ Grounding                      Answer already in document language (en); no translation required for grounding against this language.
   ⚪ Grounding                      Timing evidence validation: 27.8 ms
🟡 Grounding                      Grounding requirements were not satisfied by retrieved context; generated answer shown unverified.
🔵 Deleted chat context           Deleted chat context for MyFirstChat in Test_embedder_bge_m3_ChatContext
   ⚪ QueryRewrite                   Stored conversation annotations for turn 1 (9251 bytes).
   ⚪ ChatHistoryMetadata            Stored ChatHistoryMetadata for turn 1:
   ↳                                 {
   ↳                                   "version": 3,
   ↳                                   "source_digest": "b8e21d81ffa188fe6ef1b0eaf18bcc1f4f6ea9ab03af66fce7b0b0eb3b9f62e9",
   ↳                                   "parser_id": "[\"en\",\"core_web_sm\",\"3.8.0\"]",
   ↳                                   "mentions": [
   ↳                                     {
   ↳                                       "text": "hedgehogs",
   ↳                                       "head": "hedgehog",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "user",
   ↳                                       "turn": 1,
   ↳                                       "start": 8,
   ↳                                       "end": 17,
   ↳                                       "sentence": "what do hedgehogs eat?",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "table",
   ↳                                       "head": "table",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "user",
   ↳                                       "turn": 1,
   ↳                                       "start": 32,
   ↳                                       "end": 37,
   ↳                                       "sentence": "create a table.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "### Answer\nHedgehogs",
   ↳                                       "head": "hedgehogs",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 0,
   ↳                                       "end": 20,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "variety",
   ↳                                       "head": "variety",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 27,
   ↳                                       "end": 34,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "foods",
   ↳                                       "head": "food",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 38,
   ↳                                       "end": 43,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "beetles",
   ↳                                       "head": "beetle",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 54,
   ↳                                       "end": 61,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "caterpillars",
   ↳                                       "head": "caterpillar",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 63,
   ↳                                       "end": 75,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "earthworms",
   ↳                                       "head": "earthworm",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 77,
   ↳                                       "end": 87,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "slugs",
   ↳                                       "head": "slug",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 89,
   ↳                                       "end": 94,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "snails",
   ↳                                       "head": "snail",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 100,
   ↳                                       "end": 106,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "eggs",
   ↳                                       "head": "egg",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 126,
   ↳                                       "end": 130,
   ↳                                       "sentence": "They may also eat eggs and fruit.\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "fruit",
   ↳                                       "head": "fruit",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 135,
   ↳                                       "end": 140,
   ↳                                       "sentence": "They may also eat eggs and fruit.\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "| Food Type       | Examples",
   ↳                                       "head": "examples",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 143,
   ↳                                       "end": 171,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "|\n|-----------------|---------------------------|\n| Insects         | Beetles",
   ↳                                       "head": "beetles",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 189,
   ↳                                       "end": 266,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Caterpillars",
   ↳                                       "head": "caterpillars",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 268,
   ↳                                       "end": 280,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Worms",
   ↳                                       "head": "worm",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 289,
   ↳                                       "end": 294,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "| Mollusks        | Slugs",
   ↳                                       "head": "slugs",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 335,
   ↳                                       "end": 360,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Snails",
   ↳                                       "head": "snail",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 362,
   ↳                                       "end": 368,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Eggs",
   ↳                                       "head": "eggs",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 385,
   ↳                                       "end": 389,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Eggs",
   ↳                                       "head": "eggs",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 403,
   ↳                                       "end": 407,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Fruits",
   ↳                                       "head": "fruit",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 433,
   ↳                                       "end": 439,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "| Fruit",
   ↳                                       "head": "fruit",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 449,
   ↳                                       "end": 456,
   ↳                                       "sentence": "| Food Type       | Examples                  |\n|-----------------|---------------------------|\n| Insects         | Beetles, Caterpillars
   ↳                                 |\n| Worms           | Earthworms                |\n| Mollusks        | Slugs, Snails             |\n| Eggs            | Eggs                      |\n| Fruits
   ↳                                 | Fruit                     |\n\n",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "table",
   ↳                                       "head": "table",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 485,
   ↳                                       "end": 490,
   ↳                                       "sentence": "This table summarizes the foods mentioned in the context that hedgehogs consume.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "foods",
   ↳                                       "head": "food",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 506,
   ↳                                       "end": 511,
   ↳                                       "sentence": "This table summarizes the foods mentioned in the context that hedgehogs consume.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "context",
   ↳                                       "head": "context",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 529,
   ↳                                       "end": 536,
   ↳                                       "sentence": "This table summarizes the foods mentioned in the context that hedgehogs consume.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "hedgehogs",
   ↳                                       "head": "hedgehog",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 542,
   ↳                                       "end": 551,
   ↳                                       "sentence": "This table summarizes the foods mentioned in the context that hedgehogs consume.",
   ↳                                       "prominence": 1.0
   ↳                                     }
   ↳                                   ],
   ↳                                   "action": "Create a table.",
   ↳                                   "resumed_query": "",
   ↳                                   "resolutions": [],
   ↳                                   "subject_query": "What do hedgehogs eat?",
   ↳                                   "subject_source": "resolved",
   ↳                                   "subjects": [
   ↳                                     {
   ↳                                       "text": "hedgehogs",
   ↳                                       "head": "hedgehog",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "user_subject",
   ↳                                       "turn": 1,
   ↳                                       "start": 8,
   ↳                                       "end": 17,
   ↳                                       "sentence": "What do hedgehogs eat?",
   ↳                                       "prominence": 1.0
   ↳                                     }
   ↳                                   ],
   ↳                                   "references": [],
   ↳                                   "ellipsis": []
   ↳                                 }
🔵 Add chat context               Upserted turn 1 for chat_name=MyFirstChat file_tag='' lang='english' to Test_embedder_bge_m3_ChatContext
   ⚪ Retrieval Orchestration        Stored query history forms orig='what do hedgehogs eat? create a table.' flow_translation_source='What do hedgehogs eat?' final_retrieval_query='What do hedgehogs
   ↳                                 eat?' effective_reason='rewritten'
🔵 Flow                           [F55] LLM answer-text review: started
🔵 TokenBudget                    Authoritative budget=256 vs caller estimate=0; using authoritative value
🔵 TokenBudget                    [qwen2_5_7b_instruct] num_ctx=8192 prompt≈440 → num_predict=256
🔵 Call LLM                       Stage: Answer-text LLM review
🔵 Call LLM                       Model: qwen2_5_7b_instruct prompt template: None purpose: Judge
🔵 Call LLM                       options: {'temperature': 0.0, 'num_predict': 256, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_7b_instruct took 00:00
🔵 Flow                           [F53] Heuristic diagnostics: started
🔵 Flow                           [F54] Mark answer evidence: started
   ⚪ Grounding                      Timing CLI answer marks: 1.5 ms
🔵 Flow                           [F56] Mark source documents: started
   ⚪ VisualMarker                   _mark_sources called: 50 chunk(s)
   ⚪ Grounding                      chunk_texts_for_grounding=50  last_answer_content=True  answer_mark_color='orange'
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=2  ['Hedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.', 'They may also eat eggs and
   ↳                                 fruit.']
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  pdf_snippets=2  (chunk sentences matched)
   ⚪ Grounding                        answer[0]: 'Hedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails.'
   ⚪ Grounding                          → pdf:   'their diet includes beetles, caterpillars, earthworms, slugs and snails.'
   ⚪ Grounding                          → match: >>>beetles caterpillars earthworms slugs and<<<
   ⚪ Grounding                        answer[1]: 'They may also eat eggs and fruit.'
   ⚪ Grounding                          → pdf:   'they may also eat eggs and fruit.'
   ⚪ Grounding                          → match: >>>they may also eat eggs<<<
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Elephants.jpg'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'LionsAndApes.xlsx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      Timing grounded source snippets: 12.8 ms
   ⚪ Grounding                      source_paths=1  source_marks=1  only_grounded=True  grouped_files=['D:/RAG-LCC/TestDocs/Hedgehogs.pdf', 'D:/RAG-LCC/TestDocs/Mealworm.pdf',
   ↳                                 'D:/RAG-LCC/TestDocs/Elephants.jpg', 'D:/RAG-LCC/TestDocs/Meerkats.md', 'D:/RAG-LCC/TestDocs/Apes.docx', 'D:/RAG-LCC/TestDocs/Fish.txt',
   ↳                                 'D:/RAG-LCC/TestDocs/Lions.pptx', 'D:/RAG-LCC/TestDocs/Cats.md', 'D:/RAG-LCC/TestDocs/Dogs.png', 'D:/RAG-LCC/TestDocs/LionsAndApes.xlsx']
   ⚪ Grounding                      marking 'Hedgehogs.pdf': retrieved=6  source_marks=1  marker=PdfVisualMarker
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Mealworm.pdf'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Elephants.jpg'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Meerkats.md'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Apes.docx'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Fish.txt'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Lions.pptx'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Cats.md'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Dogs.png'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/LionsAndApes.xlsx'
🔵 VisualMarker                   Hedgehogs.pdf: 55 new highlights on physical pages 1, 2, 3.
   ⚪ Grounding                      Timing document marking: 290.2 ms
🔵 VisualMarker                   Prepared 1 highlighted document(s) (in memory)
🔵                                Chatter RAG Query LMM: qwen2_5_14b_instruct
💬 >
 📄 *Original query: "what do hedgehogs eat? create a table."*
 🔍 *Rewritten query: "What do hedgehogs eat?"*

 🔎 *Expanded / alternate retrieval queries (executed):*
 • "Was essen Igel?"
 • "hedgehog diet table"
 • "Igel-Diät-Tisch"

 ⚡ *Action: "Create a table."*
 📋 Self-contained answer instruction: Using only the retrieved context, describe what hedgehogs eat and create a table.
 🛠 Requested operation to execute on the retrieved evidence: Create a table.
 🎯 Resolved information subject: What do hedgehogs eat?

 Answer: 📚 Local-only search — web search is off; only local sources are searched.

 ⚠ **Answer not completely verified.**

 Some claims were verified against the retrieved context, but others could not be verified. Unmarked claims and source references are not verified citations.

 Answer

 Hedgehogs eat a variety of foods including beetles, caterpillars, earthworms, slugs, and snails. They may also eat eggs and fruit.


  Food Type  Examples
  ────────────────────────────────
  Insects    Beetles, Caterpillars
  Worms      Earthworms
  Mollusks   Slugs, Snails
  Eggs       Eggs
  Fruits     Fruit


 This table summarizes the foods mentioned in the context that hedgehogs consume.
   ⚪ Grounding                      Timing HTML answer marks: 0.9 ms
🔵 Answer preview                 Formatted browser page (click to open; expires after 1800 s or at shutdown):
   http://127.0.0.1:11436/marked/44oIjcTRjXbb2Opa0POXGMSbRJJMYDf7fWgA6x1DZO0.html

 Grounded docs, sources and metadata

 File/Path                                       Metadata
 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 🟢 Grounded: D:/RAG-LCC/TestDocs/Hedgehogs.pdf  DocTitle: Hedgehog Overview; Subject: Hedgehog facts and embedded-image OCR; Creator: Matplotlib v3.11.2, https://matplotlib.org; Producer: Matplotlib
 Source: D:/RAG-LCC/TestDocs/Hedgehogs.pdf       pdf backend v3.11.2; DocCreated: 2026-12-02 09:59:19+02:00; DocModified: 2026-12-02 11:48:17+01:00; Pages: 1, 2, 3
 Source: D:/RAG-LCC/TestDocs/Mealworm.pdf        Producer: pypdf; Pages: 1, 2, 3
 Source: D:/RAG-LCC/TestDocs/Elephants.jpg       FileSizeBytes: 282341; FileModified: 2026-06-23 14:17:15.110956
 Source: D:/RAG-LCC/TestDocs/Meerkats.md         FileSizeBytes: 1627; FileModified: 2026-12-03 09:29:44.224368
 Source: D:/RAG-LCC/TestDocs/Apes.docx           Author: python-docx; DocCreated: 2013-12-23 23:15:00+00:00; DocModified: 2013-12-23 23:15:00+00:00
 Source: D:/RAG-LCC/TestDocs/Fish.txt            FileSizeBytes: 3474; FileModified: 2026-12-03 09:29:44.220772
 Source: D:/RAG-LCC/TestDocs/Lions.pptx          DocCreated: 2013-01-27 09:14:16; DocModified: 2013-01-27 09:15:58; LastModifiedBy: Steve Canny
 Source: D:/RAG-LCC/TestDocs/Cats.md             FileSizeBytes: 7323; FileModified: 2026-12-03 09:29:44.222557
 Source: D:/RAG-LCC/TestDocs/Dogs.png            FileSizeBytes: 634064; FileModified: 2026-12-03 09:29:44.211583
 Source: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx   Author: openpyxl; DocCreated: 2026-04-15 12:24:52; DocModified: 2026-04-15 12:24:52

 Filter chain algo results

 Query compliance check                                                                               Answer compliance check
 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 ✅ Depth   🟢 0 algos passed threshold vs. required 2                                                ✅ Depth   🟢 0 algos passed threshold vs. required 4
 ✅ Breadth 🟢 1 algos had a score      vs. required 3                                                ✅ Breadth 🟢 1 algos had a score      vs. required 4

 Answer confidence: 🟡 MEDIUM

 Retrieval and heuristic confidence:

 Retriever →  Lang  Hits      Best  Fusion →          Result  Reranker →    Result  Heuristic           Value  Meaning
 ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 Vector       de      10     0.504  Mode        language RRF  Status      executed  C_heuristic          0.76  uncalibrated retrieval heuristic in [0,1], not a probability.
 Vector       en      78     0.234  Candidates            88  Scored            87  C_top_score          0.37  weighted best-chunk signal (0.50 x top_score).
 BM25         en      21     7.699  After cap             88  Best logit     0.998  C_mean_top3          0.19  weighted top-3 stability (0.30 x mean_top3).
 Graph        de      10  1792.000  Best RRF          0.0627  Mean top 3     0.566  C_slot_utilization   0.15  weighted evidence-slot utilization (0.15 x slot_utilization).
 Graph        en      50  2475.000                            Selected          50  C_local_share        0.05  weighted local-source share (0.05 x local_share).
 Regex        en       2     3.250                                                  C_fallback_penalty   0.00  subtraction when low-confidence rerank fallback was used.
                                                                                    top_score            0.73  best normalized selected-chunk retrieval score.
                                                                                    mean_top3            0.63  average normalized score of the first 3 selected chunks.
                                                                                    slot_utilization     1.00  selected_chunks / final_chunks_to_llm, capped at 1.00.
                                                                                    local_share          1.00  fraction of selected chunks not marked as web.
                                                                                    selected_chunks        50  number of selected evidence chunks.
                                                                                    rerank_fallback       off  whether fallback rerank logic was triggered.


  Heuristic metric                                                                                      Judge: qwen2_5_7b_instruct
  (no answer quality verification)  Value  Meaning                                                      (answer text only)          Value  Meaning
  ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  Evidence relevance                 0.72  Top retrieval scores and fallback status.                    Internal consistency         1.00  Contradictions within the answer.
  Retrieval capacity utilization     1.00  Selected chunks versus target and evidence quantity.         Explanation clarity          1.00  Understandability of the explanation.
  Evidence availability              0.78  Retrieval relevance and availability, not citation support.


 Subjective ratings, not probabilities. The judge sees neither the question nor source evidence and may share the generator's blind spots. Accuracy, answer completeness, reasoning validity, and
 citation support: not assessed.
Settings commands  (they change how your questions are answered)
  chat  or c:   collection, pinned file, metadata filter, web search, history, summary, display, debug
  flow  or f:   retrieval, reranking and answer settings
  name          open one setting, e.g. strategy
  name=value    set it directly, e.g. strategy=narrow
  help  or h:   explain all settings
  ↵             back to entering questions
 🛠️  Settings>chat

  ▶ Chat settings
    ▶ Talk with             : collection='Test_embedder_bge_m3'  chat_name='MyFirstChat'
    ▶ Pinned file/metadata  : file=None  path=None  metadata=None
    ▶ Web search            : web_search='local_only'
    ▶ Chat Context          : history_keep=10  history_prune=5
    ▶ Display               : terminal_line_size=200  flow_visualizer=True
    ▶ Debug                 : debug_level=3000  debug_mode='le'

  ▶ Summarize settings
    ▶ Summary               : summary_length='medium'  summary_temperature=0.3  chunk_overlap=5

  ▶ Change settings         : enter chat, or the name of a setting
  ▶ Flow settings           : enter flow for retrieval, reranking and answer settings

 🛠️  Settings>
Enter your question, or one of these commands:
  new: your question                 start a new topic
  summarize: or s: [file or path]    summarize a file; without one, the pinned file or one used in this session
  chat: or c:   flow: or f:          change settings, then return here
  back: or b:                        back to the settings commands
  clear: or cl:                      clear the terminal
  help: or h:                        explain all commands and settings
  ↵ without a question               quit RAGChat
💬 Your question>  where do hedgehogs live?

🔵 Retrieval Orchestration        Chosen orchestration flow: NATIVE_ALL
🔵 Orchestration Flow             ----------------------------------------------------
↳                                 NATIVE_ALL baseline: Keep query normalization in the user's language; enable splitting and reference resolution and rewriting according to the active rewrite mode.
↳                                 Search with vector, BM25, graph and regex; vector alternates are enabled when eligible. Shape and translate indexed queries per language bucket without WordNet. No
↳                                 secondary or original-language leg. Enable reranking against the rewritten query, fallback, rescue and grounding.
↳                                 Session overrides and runtime gates may change what runs.
↳                                 ----------------------------------------------------
🔵 Retrieval Orchestration        language: en      start retrieval turn
🔵 Retrieval Orchestration        language: en      prepare session context
Flow NATIVE_ALL: ✓ scheduled if reached; ? conditional; – off
Settings: = row reuses its settings; + adds settings; config and env values are fixed.
Step                                                | Status                                        | Settings
[F01] Prepare turn                                  | ✓ scheduled                                   | –
[F02] Detect input language                         | ✓ scheduled                                   | –
[F03] Resolve references                            | ? conditional: if rewrite mode is eligible    | query_rewrite=salient_fallback      pronoun_subst=true  use_chat_context=true  rewrite_context=3
                                                    |                                               | referent_confidence_threshold=0.75  referent_ambiguity_margin=0.05
[F04] Split request                                 | ✓ scheduled                                   | keyword_action_splitter=true  pronoun_subst=true  use_chat_context=true
For each question (if split; otherwise once):
    [F05] * Translate input query                   | ? conditional: if needed                      | retrieval_language=native
    [F06] * Contextual query rewrite                | ? conditional: if eligible                    | query_rewrite=salient_fallback  pronoun_subst=true  use_chat_context=true  rewrite_context=3
    [F07] * Retry native-language rewrite           | ? conditional: if needed                      | query_rewrite=salient_fallback  use_chat_context=true
    [F15] * Translate rewritten query               | ? conditional: if needed                      | = F05
[F08] Generate alternate queries                    | – off: alternates disabled for split requests | config: _MULTI_QUERY.enabled=true  keyword_action_splitter=true
For each final query:
    [F09] * Query compliance filter chain           | ✓ scheduled                                   | –
    [F10] * Query guard model                       | ✓ scheduled                                   | –
    [F11] * Service intent check                    | ? conditional: service only                   | –
    [F12] * Pronoun-resolution gate                 | ✓ scheduled                                   | –
    [F13] * Local intent check                      | ✓ scheduled                                   | –
[F14] Select vector store                           | ✓ scheduled                                   | –
For each question (if split; otherwise once):
    For each indexed language (xy), before local searches:
        [F20] * main Indexed WordNet expansion      | – off: disabled by flow or session            | indexed_wordnet=false  per_language_indexed_query=true
        [F20] * secondary Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           secondary_query=false
        [F20] * alternate Indexed WordNet expansion | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true  indexed_queries_alternatives=true
        [F20] * keyword Indexed WordNet expansion   | – off: disabled by flow or session            | = F20/main +           keyword_action_splitter=true
        [F21] * main Indexed query translation      | ? conditional: if needed                      | indexed_translate=true  per_language_indexed_query=true
        [F21] * secondary Indexed query translation | – off: secondary query disabled               | = F21/main +            secondary_query=false
        [F21] * alternate Indexed query translation | – off: alternates disabled for split requests | = F21/main +            keyword_action_splitter=true  indexed_queries_alternatives=true
        [F21] * keyword Indexed query translation   | ? conditional: if needed                      | = F21/main +            keyword_action_splitter=true
    [F22] * main Vector search                      | ✓ scheduled                                   | vector=true  vector_weight=1.0       fetch_k=100  main_retrieval_query_source=REWRITTEN_QUERY
    [F22] * secondary Vector search                 | – off: secondary query disabled               | = F22/main + secondary_query=false   secondary_guardrail_query_source=TRANSLATED_QUERY
    [F22] * alternate Vector search                 | – off: alternates disabled for split requests | = F22/main + vector_alternates=true  keyword_action_splitter=true
    [F22] * original Vector search                  | – off: original query disabled                | = F22/main + orig_lang_vector=false
    For each BM25 language and query variant (xy):
        [F23] * main BM25 search                    | ? conditional: per language / query           | bm25=true    bm25_weight=1.0                  fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F23] * secondary BM25 search               | – off: secondary query disabled               | = F23/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F23] * alternate BM25 search               | – off: alternates disabled for split requests | = F23/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F23] * original BM25 search                | – off: original query disabled                | = F23/main + orig_lang_vector=false
        [F23] * keyword BM25 search                 | ? conditional: per language / query           | = F23/main + keyword_action_splitter=true
    For each Graph/Regex language and query variant (xy):
        [F24] * main Graph search                   | ? conditional: per language / query           | graph=true   graph_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F24] * secondary Graph search              | – off: secondary query disabled               | = F24/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F24] * alternate Graph search              | – off: alternates disabled for split requests | = F24/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F24] * original Graph search               | – off: original query disabled                | = F24/main + orig_lang_vector=false
        [F25] * main Regex search                   | ? conditional: per language / query           | regex=true   regex_weight=1.0                 fetch_k=100
                                                    |                                               | main_retrieval_query_source=REWRITTEN_QUERY
        [F25] * secondary Regex search              | – off: secondary query disabled               | = F25/main + secondary_query=false            secondary_guardrail_query_source=TRANSLATED_QUERY
        [F25] * alternate Regex search              | – off: alternates disabled for split requests | = F25/main + per_language_indexed_query=true  keyword_action_splitter=true
                                                    |                                               |              indexed_queries_alternatives=true
        [F25] * original Regex search               | – off: original query disabled                | = F25/main + orig_lang_vector=false
    [F26] * Vector Fuse main and secondary results  | – off: disabled by flow or session            | secondary_query=false  vector=true  vector_weight=1.0
    [F26] * BM25 Fuse main and secondary results    | – off: disabled by flow or session            | secondary_query=false  bm25=true    bm25_weight=1.0
    [F26] * Graph Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  graph=true   graph_weight=1.0
    [F26] * Regex Fuse main and secondary results   | – off: disabled by flow or session            | secondary_query=false  regex=true   regex_weight=1.0
    [F27] * Vector Merge original-query results     | – off: disabled by flow or session            | orig_lang_vector=false  vector=true  vector_weight=1.0
    [F27] * indexed Merge original-query results    | – off: disabled by flow or session            | orig_lang_vector=false  bm25=true    graph=true  regex=true
    [F28] * Merge indexed alternate variants        | – off: indexed alternates disabled            | per_language_indexed_query=true  keyword_action_splitter=true  indexed_queries_alternatives=true
[F29] Merge split-question results                  | ? conditional: if split                       | keyword_action_splitter=true
[F30] Generate hypothetical passage                 | – off: disabled by flow or session            | hyde=false  hyde_weight=1.0
    [F31] primary HyDE vector search                | – off: disabled by flow or session            | = F30 + fetch_k=100
    For each additional HyDE language (xy):
        [F32] * Translate hypothetical passage      | – off: disabled by flow or session            | = F30 + indexed_translate=true  per_language_indexed_query=true
        [F31] * translated HyDE vector search       | – off: disabled by flow or session            | = F30 + fetch_k=100  indexed_translate=true  per_language_indexed_query=true
    [F33] Merge HyDE variants                       | – off: disabled by flow or session            | = F30
[F34] Web search                                    | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1  web_fetch_k=10  fetch_page_content=snippets only
    [F35] Web BM25 prefilter                        | – off: web search disabled                    | config: _WEB_SEARCH.bm25_pre_filter=0.1
    [F36] Web cosine prefilter                      | – off: web search disabled                    | config: _WEB_SEARCH.cosine_pre_filter=0.3
[F40] overall Local candidate fusion                | ? conditional                                 | –
[F40] * per-language Local candidate fusion         | ? conditional                                 | rerank=true
[F47] Cap local candidates                          | ? conditional                                 | fetch_k=100
[F48] Append web candidates                         | – off: web search disabled                    | web_search=local_only  env: WEB_SEARCH_MODE=1
[F41] Chunk deduplication                           | ? conditional: if enabled and candidates      | config: _CHUNK_DEDUP.enabled=true
[F42] overall Reranking                             | ✓ scheduled                                   | rerank=true     reranking_query_source=REWRITTEN_QUERY  web_weight=0.5
[F42] * per-question Reranking                      | ? conditional: if split and local candidates  | = F42/overall + keyword_action_splitter=true
[F45] Chunk selection                               | ✓ scheduled                                   | strategy=DEFAULT  context_chunks=50  threshold=0.5  file_cap=15  web_rerank_threshold=0.5
    [F43] Low-score fallback                        | ? conditional: if threshold conditions hold   | low_score_fallback=true  rerank=true  rerank_low_score_fallback=true
    [F44] Low-recall rescue                         | ? conditional: if eligible                    | low_recall_rescue=true  rerank=true  fetch_k=100  context_chunks=50
[F46] Build context                                 | ✓ scheduled                                   | –
    [F49] Compute retrieval confidence              | ✓ scheduled                                   | –
[F50] Generate answer                               | ? conditional                                 | temperature=0.1  top_p=0.92  top_k=40  max_output_tokens=auto  context_size=auto
                                                    |                                               | preferred_response_language=auto
[F51] Answer compliance                             | ? conditional                                 | –
[F52] Verify grounding                              | ? conditional: if mark_text and eligible      | grounding=true  mark_text=true
[F55] LLM answer-text review                        | ? conditional: if enabled                     | confidence_evaluation=both
[F53] Heuristic diagnostics                         | ? conditional: if enabled                     | = F55
[F54] Mark answer evidence                          | ? conditional: if eligible                    | = F52
[F56] Mark source documents                         | ? conditional: if eligible                    | = F52
🔵 Retrieval Orchestration        language: en      normalize user query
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
   ⚪ QueryRewrite                   Referent resolution: not_needed  mode=salient_fallback  fallback=not_needed  sources=3  history_allowed=True  skipped_turns=0  threshold=0.75  margin=0.05
   ↳                                 input='where do hedgehogs live?'  output='where do hedgehogs live?'  use_chat_context=True  force_skip_rewrite=False  enable_query_rewrite=True
   ↳                                 enable_pronoun_substitution=True
   ↳                                 History annotations: cached_turns=[1], reparsed_turns=[], skipped_turns=[], cached_mentions=27
   ↳                                 References: none
🔵 Flow                           [F02] Detect input language: started
🔵 Flow                           [F04] Split request: started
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
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
🔵 Flow                               [F10] * Query guard model: question=1 started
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
   ⚪ Chroma                              1        0.6889     0.3111    0.3111  [V - - - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Chroma                              2        0.6844     0.3156    0.3156  [V - - - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Chroma                              3        0.6224     0.3776    0.3776  [V - - - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Chroma                              4        0.6035     0.3965    0.3965  [V - - - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Chroma                              5        0.6020     0.3980    0.3980  [V - - - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Chroma                              6        0.5868     0.4132    0.4132  [V - - - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Chroma                              7        0.4993     0.5007    0.5007  [V - - - - -]    Apes.docx                                 28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Chroma                              8        0.4971     0.5029    0.5029  [V - - - - -]    Apes.docx                                 69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Chroma                              9        0.4917     0.5083    0.5083  [V - - - - -]    Meerkats.md                               b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Chroma                             10        0.4891     0.5109    0.5109  [V - - - - -]    Lions.pptx                                ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Chroma                             11        0.4663     0.5337    0.5337  [V - - - - -]    Apes.docx                                 98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Chroma                             12        0.4498     0.5502    0.5502  [V - - - - -]    Apes.docx                                 8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Chroma                             13        0.4335     0.5665    0.5665  [V - - - - -]    Elephants.jpg                             aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Chroma                             14        0.4322     0.5678    0.5678  [V - - - - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Chroma                             15        0.4290     0.5710    0.5710  [V - - - - -]    Kamele.txt                                6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ Chroma                             16        0.4236     0.5764    0.5764  [V - - - - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Chroma                             17        0.4223     0.5777    0.5777  [V - - - - -]    Apes.docx                                 ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Chroma                             18        0.4143     0.5857    0.5857  [V - - - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Chroma                             19        0.4121     0.5879    0.5879  [V - - - - -]    Mealworm.pdf                              23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Chroma                             20        0.4042     0.5958    0.5958  [V - - - - -]    Lions.pptx                                04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Chroma                             21        0.4038     0.5962    0.5962  [V - - - - -]    Fish.txt                                  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Chroma                             22        0.4037     0.5963    0.5963  [V - - - - -]    Lions.pptx                                5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Chroma                             23        0.4006     0.5994    0.5994  [V - - - - -]    Cats.md                                   8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Chroma                             24        0.3981     0.6019    0.6019  [V - - - - -]    Cats.md                                   250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Chroma                             25        0.3979     0.6021    0.6021  [V - - - - -]    Cats.md                                   9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Chroma                             26        0.3963     0.6037    0.6037  [V - - - - -]    LionsAndApes.xlsx                         3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Chroma                             27        0.3926     0.6074    0.6074  [V - - - - -]    Cats.md                                   4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Chroma                             28        0.3922     0.6078    0.6078  [V - - - - -]    Cats.md                                   ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Chroma                             29        0.3899     0.6101    0.6101  [V - - - - -]    Dogs.png                                  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Chroma                             30        0.3796     0.6204    0.6204  [V - - - - -]    Cats.md                                   ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Chroma                             31        0.3782     0.6218    0.6218  [V - - - - -]    Pferde.pdf                                adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ Chroma                             32        0.3771     0.6229    0.6229  [V - - - - -]    Meerkats.md                               bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Chroma                             33        0.3747     0.6253    0.6253  [V - - - - -]    Mealworm.pdf                              d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Chroma                             34        0.3738     0.6262    0.6262  [V - - - - -]    Cats.md                                   a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Chroma                             35        0.3738     0.6262    0.6262  [V - - - - -]    Dogs.png                                  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Chroma                             36        0.3691     0.6309    0.6309  [V - - - - -]    Cats.md                                   76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Chroma                             37        0.3658     0.6342    0.6342  [V - - - - -]    Cats.md                                   b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Chroma                             38        0.3655     0.6345    0.6345  [V - - - - -]    Apes.docx                                 d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Chroma                             39        0.3646     0.6354    0.6354  [V - - - - -]    Cats.md                                   48f02b54-bd38-4ac3-852f-918be24f7437
   ⚪ Chroma                             40        0.3607     0.6393    0.6393  [V - - - - -]    Meerkats.md                               ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Chroma                             41        0.3586     0.6414    0.6414  [V - - - - -]    Meerkats.md                               e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Chroma                             42        0.3565     0.6435    0.6435  [V - - - - -]    Cats.md                                   3736a8de-deb4-43ad-84a5-2acf019bb512
   ⚪ Chroma                             43        0.3532     0.6468    0.6468  [V - - - - -]    Cats.md                                   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Chroma                             44        0.3507     0.6493    0.6493  [V - - - - -]    Mealworm.pdf                              7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Chroma                             45        0.3497     0.6503    0.6503  [V - - - - -]    Fish.txt                                  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Chroma                             46        0.3493     0.6507    0.6507  [V - - - - -]    Meerkats.md                               993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Chroma                             47        0.3489     0.6511    0.6511  [V - - - - -]    Cats.md                                   eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Chroma                             48        0.3454     0.6546    0.6546  [V - - - - -]    Fish.txt                                  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Chroma                             49        0.3447     0.6553    0.6553  [V - - - - -]    Kamele.txt                                c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ Chroma                             50        0.3426     0.6574    0.6574  [V - - - - -]    Meerkats.md                               ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Chroma                             51        0.3413     0.6587    0.6587  [V - - - - -]    Meerkats.md                               6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Chroma                             52        0.3396     0.6604    0.6604  [V - - - - -]    Lions.pptx                                2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Chroma                             53        0.3387     0.6613    0.6613  [V - - - - -]    Cats.md                                   e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Chroma                             54        0.3368     0.6632    0.6632  [V - - - - -]    Kamele.txt                                2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ Chroma                             55        0.3363     0.6637    0.6637  [V - - - - -]    Dogs.png                                  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Chroma                             56        0.3318     0.6682    0.6682  [V - - - - -]    Cats.md                                   161f25da-384f-47a4-a82c-36c0b935015f
   ⚪ Chroma                             57        0.3313     0.6687    0.6687  [V - - - - -]    Cats.md                                   6be9c83b-3915-44c6-b841-871ee5105347
   ⚪ Chroma                             58        0.3313     0.6687    0.6687  [V - - - - -]    Kamele.txt                                e1b32c40-8793-47ef-ae01-ba7fce8f6a49
   ⚪ Chroma                             59        0.3311     0.6689    0.6689  [V - - - - -]    Cats.md                                   e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Chroma                             60        0.3285     0.6715    0.6715  [V - - - - -]    Cats.md                                   61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Chroma                             61        0.3280     0.6720    0.6720  [V - - - - -]    Cats.md                                   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Chroma                             62        0.3276     0.6724    0.6724  [V - - - - -]    Lions.pptx                                9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Chroma                             63        0.3243     0.6757    0.6757  [V - - - - -]    Cats.md                                   46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Chroma                             64        0.3234     0.6766    0.6766  [V - - - - -]    Cats.md                                   df241936-e5b3-441b-a703-4b502089c517
   ⚪ Chroma                             65        0.3214     0.6786    0.6786  [V - - - - -]    Cats.md                                   9059489f-150b-4e90-a08e-d7246ce3f826
   ⚪ Chroma                             66        0.3200     0.6800    0.6800  [V - - - - -]    Kamele.txt                                cda5b206-88cd-4f27-90d7-c7b7d7e4aa3a
   ⚪ Chroma                             67        0.3180     0.6820    0.6820  [V - - - - -]    Kamele.txt                                058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ Chroma                             68        0.3179     0.6821    0.6821  [V - - - - -]    Cats.md                                   e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Chroma                             69        0.3176     0.6824    0.6824  [V - - - - -]    Cats.md                                   bef835de-3927-4b86-bdcd-7a4c45016738
   ⚪ Chroma                             70        0.3159     0.6841    0.6841  [V - - - - -]    Pferde.pdf                                66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ Chroma                             71        0.3151     0.6849    0.6849  [V - - - - -]    Cats.md                                   6ab94026-84d0-4d51-8c99-c187971f5151
   ⚪ Chroma                             72        0.3138     0.6862    0.6862  [V - - - - -]    Cats.md                                   30c1df8e-d8b5-4731-bd6f-0842fa555b64
   ⚪ Chroma                             73        0.3112     0.6888    0.6888  [V - - - - -]    Cats.md                                   2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Chroma                             74        0.3013     0.6987    0.6987  [V - - - - -]    Cats.md                                   3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Chroma                             75        0.2993     0.7007    0.7007  [V - - - - -]    Cats.md                                   d152ace7-92f6-44dd-a40c-ef36f9a0a975
   ⚪ Chroma                             76        0.2989     0.7011    0.7011  [V - - - - -]    Cats.md                                   7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Chroma                             77        0.2979     0.7021    0.7021  [V - - - - -]    Cats.md                                   7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Chroma                             78        0.2792     0.7208    0.7208  [V - - - - -]    Cats.md                                   75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Chroma                             79        0.2788     0.7212    0.7212  [V - - - - -]    Pferde.pdf                                4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ Chroma                             80        0.2752     0.7248    0.7248  [V - - - - -]    Fish.txt                                  dbdecede-b93b-4571-bda5-96bb0f7a5434
   ⚪ Chroma                             81        0.2554     0.7446    0.7446  [V - - - - -]    BlazingFast_Workstation.md                851d2228-325d-4864-8620-6fd340592635
   ⚪ Chroma                             82        0.2507     0.7493    0.7493  [V - - - - -]    BlazingFast_Workstation.md                32f70d98-f177-487c-804d-88942928b476
   ⚪ Chroma                             83        0.2494     0.7506    0.7506  [V - - - - -]    Mealworm.pdf                              a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Chroma                             84        0.2353     0.7647    0.7647  [V - - - - -]    BlazingFast_Workstation.md                6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
   ⚪ Chroma                             85        0.2163     0.7837    0.7837  [V - - - - -]    BlazingFast_Workstation.md                b5412465-213f-4668-9bf5-642386171df0
   ⚪ Chroma                             86        0.2125     0.7875    0.7875  [V - - - - -]    BlazingFast_Workstation.md                f5a00596-2b44-428b-a5a8-5c1f693f02a3
   ⚪ Chroma                             87        0.2044     0.7956    0.7956  [V - - - - -]    BlazingFast_Workstation.md                96d216c6-47be-490d-b4bb-fae09ed6deff
   ⚪ Chroma                             88        0.1824     0.8176    0.8176  [V - - - - -]    Pferde.pdf                                d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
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
🔵 BM25                           Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F23] * main BM25 search: question=1 started Lang=en
🔵 Flow                                   [F23] * main BM25 search: question=1 completed Lang=en hits=22
🟢 BM25                           BM25 retrieval returned 22 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        7.1285  [- - B - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ BM25                                2        5.3120  [- - B - - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ BM25                                3        3.6922  [- - B - - -]    Lions.pptx                                5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ BM25                                4        3.3358  [- - B - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ BM25                                5        3.1683  [- - B - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ BM25                                6        2.9300  [- - B - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ BM25                                7        2.6113  [- - B - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ BM25                                8        2.5934  [- - B - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ BM25                                9        2.4929  [- - B - - -]    Cats.md                                   8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ BM25                               10        2.2591  [- - B - - -]    Meerkats.md                               ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ BM25                               11        2.2516  [- - B - - -]    Elephants.jpg                             aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ BM25                               12        2.2212  [- - B - - -]    Cats.md                                   76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ BM25                               13        2.0337  [- - B - - -]    Apes.docx                                 8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ BM25                               14        1.9879  [- - B - - -]    Cats.md                                   ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ BM25                               15        1.9731  [- - B - - -]    Lions.pptx                                ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ BM25                               16        1.7989  [- - B - - -]    Apes.docx                                 28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ BM25                               17        1.7113  [- - B - - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ BM25                               18        1.6954  [- - B - - -]    Apes.docx                                 98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ BM25                               19        1.6779  [- - B - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ BM25                               20        1.5560  [- - B - - -]    Cats.md                                   9c8d0e86-c097-41dd-ac16-62c78a0328f9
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
🔵 Graph                          Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F24] * main Graph search: question=1 started Lang=en
🔵 Flow                                   [F24] * main Graph search: question=1 completed Lang=en hits=50
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Graph                             Pos    GraphScore      Retrievers   File                                      Chunk ID
   ⚪ Graph                          -----------------------------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000  [- - - G - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Graph                               2     2186.0000  [- - - G - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Graph                               3     1369.0000  [- - - G - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Graph                               4      725.0000  [- - - G - -]    Fish.txt                                  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Graph                               5      687.0000  [- - - G - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Graph                               6      536.0000  [- - - G - -]    Fish.txt                                  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Graph                               7      528.0000  [- - - G - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Graph                               8      502.0000  [- - - G - -]    Mealworm.pdf                              23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Graph                               9      456.0000  [- - - G - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Graph                              10      411.0000  [- - - G - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Graph                              11      337.0000  [- - - G - -]    Mealworm.pdf                              d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Graph                              12      317.0000  [- - - G - -]    Apes.docx                                 ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Graph                              13      296.0000  [- - - G - -]    Fish.txt                                  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Graph                              14      289.0000  [- - - G - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Graph                              15      261.0000  [- - - G - -]    Fish.txt                                  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Graph                              16      201.0000  [- - - G - -]    Cats.md                                   ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Graph                              17      183.0000  [- - - G - -]    Mealworm.pdf                              7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Graph                              18      179.0000  [- - - G - -]    Mealworm.pdf                              a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Graph                              19      177.0000  [- - - G - -]    Cats.md                                   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Graph                              20      158.0000  [- - - G - -]    Apes.docx                                 98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🔵 Regex                          Query: 'Where do hedgehogs live?'
🔵 Flow                                   [F25] * main Regex search: question=1 started Lang=en
🔵 Flow                                   [F25] * main Regex search: question=1 completed Lang=en hits=7
🟢 Regex                          Regex retrieval returned 7 chunks
   ⚪ Regex                          Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit      Retrievers   File                                      Chunk ID
   ⚪ Regex                          -------------------------------------------------------------------------------------------------------------
   ⚪ Regex                               1        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Regex                               2        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Regex                               3        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Regex                               4        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Regex                               5        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Regex                               6        1.0000         0         1  [- - - - R -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Regex                               7        1.0000         0         1  [- - - - R -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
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
   ⚪ BM25                                1        8.0581  [- - B - - -]    Hedgehogs.pdf                             2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ BM25                                2        4.2429  [- - B - - -]    Hedgehogs.pdf                             7b69920c-878c-44ae-a966-9287227926bb
   ⚪ BM25                                3        3.4958  [- - B - - -]    Apes.docx                                 ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ BM25                                4        3.4623  [- - B - - -]    Hedgehogs.pdf                             4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ BM25                                5        3.3358  [- - B - - -]    Hedgehogs.pdf                             1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ BM25                                6        3.1683  [- - B - - -]    Hedgehogs.pdf                             bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ BM25                                7        2.9300  [- - B - - -]    Mealworm.pdf                              d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ BM25                                8        2.6122  [- - B - - -]    Lions.pptx                                04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ BM25                                9        2.5934  [- - B - - -]    Hedgehogs.pdf                             bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ BM25                               10        2.4029  [- - B - - -]    Fish.txt                                  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ BM25                               11        1.9496  [- - B - - -]    Meerkats.md                               b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ BM25                               12        1.4848  [- - B - - -]    Fish.txt                                  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='hedgehog habitat distribution'; hits={'BM25': 12, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Verteilung des Lebensraums Igel'
🔵 Flow                                   [F23] * keyword BM25 search: started Lang=de
🔵 Flow                                   [F23] * keyword BM25 search: completed Lang=de hits=9
🟢 BM25                           BM25 retrieval returned 9 chunks
   ⚪ BM25                           Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
   ⚪ BM25                              Pos     BM25Score      Retrievers   File                                      Chunk ID
   ⚪ BM25                           -----------------------------------------------------------------------------------------
   ⚪ BM25                                1        4.2298  [- - B - - -]    Pferde.pdf                                4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ BM25                                2        4.1117  [- - B - - -]    Kamele.txt                                6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ BM25                                3        4.0424  [- - B - - -]    Kamele.txt                                2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ BM25                                4        3.8957  [- - B - - -]    Pferde.pdf                                66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ BM25                                5        3.6698  [- - B - - -]    Pferde.pdf                                adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ BM25                                6        3.3646  [- - B - - -]    Kamele.txt                                c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ BM25                                7        3.2905  [- - B - - -]    Pferde.pdf                                d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
   ⚪ BM25                                8        2.5076  [- - B - - -]    Kamele.txt                                058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ BM25                                9        2.3798  [- - B - - -]    Kamele.txt                                e1b32c40-8793-47ef-ae01-ba7fce8f6a49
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
   ⚪ Merge                               1      0.0645              [V - B G R -]   Hedgehogs.pdf                   2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Merge                               2      0.0325              [V - B - - -]   Kamele.txt                      6c6f46f8-1cb5-49e2-b25d-95aff0e594fc
   ⚪ Merge                               3      0.0628              [V - B G R -]   Hedgehogs.pdf                   7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Merge                               4      0.0315              [V - B - - -]   Pferde.pdf                      adedcd1b-d06d-457a-804b-bc9ba5b26013
   ⚪ Merge                               5      0.0628              [V - B G R -]   Hedgehogs.pdf                   4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Merge                               6      0.0315              [V - B - - -]   Kamele.txt                      2fb05fed-c69c-45b4-836d-1fa3303ec71f
   ⚪ Merge                               7      0.0621              [V - B G R -]   Hedgehogs.pdf                   bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Merge                               8      0.0310              [V - B - - -]   Kamele.txt                      c2957d6e-b59f-40d3-93f7-67b46124e666
   ⚪ Merge                               9      0.0611              [V - B G R -]   Hedgehogs.pdf                   bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Merge                              10      0.0309              [V - B - - -]   Pferde.pdf                      4861f7a9-ec7c-4a4d-990a-b371db2438ce
   ⚪ Merge                              11      0.0595              [V - B G R -]   Hedgehogs.pdf                   1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Merge                              12      0.0303              [V - B - - -]   Pferde.pdf                      66a2f2f2-a109-4cfa-916d-ef3894814425
   ⚪ Merge                              13      0.0569              [V - B G R -]   Mealworm.pdf                    d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Merge                              14      0.0299              [V - B - - -]   Kamele.txt                      e1b32c40-8793-47ef-ae01-ba7fce8f6a49
   ⚪ Merge                              15      0.0445              [V - B G - -]   Fish.txt                        ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Merge                              16      0.0296              [V - B - - -]   Kamele.txt                      058bc652-147c-4e4b-88c4-f38b4f40e46d
   ⚪ Merge                              17      0.0422              [V - B G - -]   Apes.docx                       ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Merge                              18      0.0292              [V - B - - -]   Pferde.pdf                      d7e1f2b2-f29b-44a5-a0a3-3d24b29577cd
   ⚪ Merge                              19      0.0416              [V - B G - -]   Fish.txt                        7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Merge                              20      0.0152              [V - - - - -]   Kamele.txt                      cda5b206-88cd-4f27-90d7-c7b7d7e4aa3a
   ⚪ Merge                              21      0.0411              [V - B G - -]   Fish.txt                        c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Merge                              22      0.0399              [V - B G - -]   Lions.pptx                      5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Merge                              23      0.0389              [V - B G - -]   Meerkats.md                     b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Merge                              24      0.0386              [V - B G - -]   Lions.pptx                      04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Merge                              25      0.0386              [V - B G - -]   Apes.docx                       98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Merge                              26      0.0385              [V - B G - -]   Apes.docx                       28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Merge                              27      0.0381              [V - B G - -]   Elephants.jpg                   aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Merge                              28      0.0361              [V - B G - -]   Apes.docx                       8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Merge                              29      0.0354              [V - B G - -]   Cats.md                         9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Merge                              30      0.0348              [V - B G - -]   Meerkats.md                     ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Merge                              31      0.0347              [V - B G - -]   Cats.md                         ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Merge                              32      0.0330              [V - B G - -]   Cats.md                         5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Merge                              33      0.0275              [V - - G - -]   Mealworm.pdf                    23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Merge                              34      0.0271              [V - - G - -]   Apes.docx                       69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Merge                              35      0.0266              [V - B - - -]   Lions.pptx                      ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Merge                              36      0.0261              [V - B - - -]   Cats.md                         8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Merge                              37      0.0251              [V - - G - -]   Mealworm.pdf                    d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Merge                              38      0.0247              [V - - G - -]   Cats.md                         ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Merge                              39      0.0236              [V - B - - -]   Cats.md                         76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Merge                              40      0.0231              [V - - G - -]   Fish.txt                        0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
   ⚪ Merge                              41      0.0230              [V - - G - -]   Fish.txt                        5ff7990e-9700-4d52-abb7-56c0e3fd3af3
   ⚪ Merge                              42      0.0229              [V - - G - -]   Meerkats.md                     bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Merge                              43      0.0228              [V - - G - -]   Mealworm.pdf                    7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Merge                              44      0.0217              [V - - G - -]   Cats.md                         250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Merge                              45      0.0215              [V - - G - -]   Dogs.png                        4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Merge                              46      0.0213              [V - - G - -]   Meerkats.md                     6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Merge                              47      0.0211              [V - - G - -]   Cats.md                         a9dae396-fa83-4c08-ae52-2470b2fa07b1
   ⚪ Merge                              48      0.0205              [V - - G - -]   Cats.md                         6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Merge                              49      0.0204              [V - - G - -]   Cats.md                         161f25da-384f-47a4-a82c-36c0b935015f
   ⚪ Merge                              50      0.0203              [V - - G - -]   Cats.md                         b29a2e0e-9868-4dce-874e-1e6d08fa9771
   ⚪ Merge                              51      0.0203              [V - - G - -]   Mealworm.pdf                    a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Merge                              52      0.0197              [V - - G - -]   Lions.pptx                      2ce2d897-42f3-404c-88d2-b9b1ff741bac
   ⚪ Merge                              53      0.0195              [V - - G - -]   Cats.md                         e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
   ⚪ Merge                              54      0.0187              [V - - G - -]   Cats.md                         eb5c0933-b780-4df2-927a-00e4ee7c95e8
   ⚪ Merge                              55      0.0185              [V - - G - -]   Lions.pptx                      9869d773-9122-4321-b2cd-c875e582bd1d
   ⚪ Merge                              56      0.0183              [V - - G - -]   Cats.md                         6be9c83b-3915-44c6-b841-871ee5105347
   ⚪ Merge                              57      0.0182              [V - - G - -]   Cats.md                         3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Merge                              58      0.0182              [V - - G - -]   Cats.md                         6ab94026-84d0-4d51-8c99-c187971f5151
   ⚪ Merge                              59      0.0181              [V - - G - -]   Cats.md                         df241936-e5b3-441b-a703-4b502089c517
   ⚪ Merge                              60      0.0175              [V - - G - -]   Cats.md                         bef835de-3927-4b86-bdcd-7a4c45016738
   ⚪ Merge                              61      0.0175              [V - - G - -]   Fish.txt                        dbdecede-b93b-4571-bda5-96bb0f7a5434
   ⚪ Merge                              62      0.0173              [V - - G - -]   Cats.md                         2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Merge                              63      0.0168              [V - - G - -]   Cats.md                         75928126-36ea-43e7-b703-c88d7d92c18c
   ⚪ Merge                              64      0.0118              [V - - - - -]   LionsAndApes.xlsx               3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Merge                              65      0.0116              [V - - - - -]   Cats.md                         4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Merge                              66      0.0114              [V - - - - -]   Dogs.png                        40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Merge                              67      0.0104              [V - - - - -]   Apes.docx                       d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Merge                              68      0.0103              [V - - - - -]   Cats.md                         48f02b54-bd38-4ac3-852f-918be24f7437
   ⚪ Merge                              69      0.0101              [V - - - - -]   Meerkats.md                     e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Merge                              70      0.0100              [V - - - - -]   Cats.md                         3736a8de-deb4-43ad-84a5-2acf019bb512
   ⚪ Merge                              71      0.0096              [V - - - - -]   Meerkats.md                     993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Merge                              72      0.0093              [V - - - - -]   Meerkats.md                     ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Merge                              73      0.0090              [V - - - - -]   Dogs.png                        bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Merge                              74      0.0088              [V - - - - -]   Cats.md                         e1516531-c598-4022-853e-b14d8dd9b3d5
   ⚪ Merge                              75      0.0087              [V - - - - -]   Cats.md                         61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Merge                              76      0.0085              [V - - - - -]   Cats.md                         46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Merge                              77      0.0083              [V - - - - -]   Cats.md                         9059489f-150b-4e90-a08e-d7246ce3f826
   ⚪ Merge                              78      0.0083              [V - - - - -]   Cats.md                         e13019e2-0f68-463a-ac30-07e98bb4a4e6
   ⚪ Merge                              79      0.0081              [V - - - - -]   Cats.md                         30c1df8e-d8b5-4731-bd6f-0842fa555b64
   ⚪ Merge                              80      0.0079              [V - - - - -]   Cats.md                         d152ace7-92f6-44dd-a40c-ef36f9a0a975
   ⚪ Merge                              81      0.0078              [V - - - - -]   Cats.md                         7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
   ⚪ Merge                              82      0.0078              [V - - - - -]   Cats.md                         7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Merge                              83      0.0076              [V - - - - -]   BlazingFast_Workstation.md      851d2228-325d-4864-8620-6fd340592635
   ⚪ Merge                              84      0.0075              [V - - - - -]   BlazingFast_Workstation.md      32f70d98-f177-487c-804d-88942928b476
   ⚪ Merge                              85      0.0074              [V - - - - -]   BlazingFast_Workstation.md      6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
   ⚪ Merge                              86      0.0074              [V - - - - -]   BlazingFast_Workstation.md      b5412465-213f-4668-9bf5-642386171df0
   ⚪ Merge                              87      0.0073              [V - - - - -]   BlazingFast_Workstation.md      f5a00596-2b44-428b-a5a8-5c1f693f02a3
   ⚪ Merge                              88      0.0072              [V - - - - -]   BlazingFast_Workstation.md      96d216c6-47be-490d-b4bb-fae09ed6deff
🔵 Flow                           [F48] Append web candidates: skipped: no web candidates
🔵 Flow                           [F41] Chunk deduplication: started
🔵 ChunkDedup                     Removed 1 near-duplicate chunk(s) (threshold=0.85, include_web=on, kept 87)
🔵 Rerank                         Pre-rerank pool local=87 web=0 total=87 original_leg=off lang=en added[V/B/G/R]=0/0/0/0
🔵 Flow                           [F42] overall Reranking: started
🔵 Rerank                         Rerank query: 'Where do hedgehogs live?'
🔵 Flow                           [F42] * per-question Reranking: question=1 started query='Where do hedgehogs live?' chunks=87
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
   ⚪ Rerank                              1      0.9676      1.0000  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Rerank                              2      0.9604      0.9926  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Rerank                              3      0.3414      0.3529  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Rerank                              4      0.3027      0.3129  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Rerank                              5      0.0834      0.0862  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Rerank                              6      0.0799      0.0826  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Rerank                              7      0.0112      0.0116  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Rerank                              8      0.0075      0.0077  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Rerank                              9      0.0068      0.0070  [V - B G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Rerank                             10      0.0041      0.0043  [V - B G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Rerank                             11      0.0024      0.0025  [V - B G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Rerank                             12      0.0021      0.0021  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Rerank                             13      0.0018      0.0019  [V - B G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Rerank                             14      0.0017      0.0017  [V - B - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Rerank                             15      0.0013      0.0013  [V - B G - -]   Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnera  04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Rerank                             16      0.0012      0.0012  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Rerank                             17      0.0008      0.0009  [V - B G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Rerank                             18      0.0007      0.0007  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Rerank                             19      0.0006      0.0006  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Rerank                             20      0.0006      0.0006  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Rerank                             21      0.0005      0.0005  [V - B G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Rerank                             22      0.0005      0.0005  [V - - G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Rerank                             23      0.0005      0.0005  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Rerank                             24      0.0005      0.0005  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Rerank                             25      0.0004      0.0004  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Rerank                             26      0.0004      0.0004  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Rerank                             27      0.0003      0.0003  [V - - G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Rerank                             28      0.0003      0.0003  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Rerank                             29      0.0003      0.0003  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Rerank                             30      0.0003      0.0003  [V - B G - -]   Apes.docx                                 All great ape species are either endangered or critically en  ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Rerank                             31      0.0002      0.0002  [V - B G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Rerank                             32      0.0002      0.0002  [V - - - - -]   Cats.md                                   these breeds emerged without heavy human intervention: - mai  4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Rerank                             33      0.0002      0.0002  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Rerank                             34      0.0002      0.0002  [V - B G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Rerank                             35      0.0002      0.0001  [V - - G - -]   Cats.md                                   cats were revered, often associated with: - bastet (goddess   3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Rerank                             36      0.0002      0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Rerank                             37      0.0001      0.0001  [V - - - - -]   Apes.docx                                 All great apes demonstrate remarkable cognitive abilities in  d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Rerank                             38      0.0001      0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Rerank                             39      0.0001      0.0001  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Rerank                             40      0.0001      0.0001  [V - - - - -]   Cats.md                                   - climbing structures - scratching posts - window perches [s  46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Rerank                             41      0.0001      0.0001  [V - B - - -]   Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section  8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Rerank                             42      0.0001      0.0001  [V - - - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Rerank                             43      0.0001      0.0001  [V - - - - -]   Cats.md                                   a deep, structured exploration of domestic cats (felis catus  7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Rerank                             44      0.0001      0.0001  [V - B G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Rerank                             45      0.0001      0.0001  [V - B - - -]   Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predat  76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Rerank                             46      0.0001      0.0001  [V - B G - -]   Cats.md                                   cats are often described as solitary, but this is an oversim  ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Rerank                             47      0.0001      0.0001  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Rerank                             48      0.0001      0.0000  [V - - G - -]   Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airf  ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Rerank                             49      0.0001      0.0000  [V - - - - -]   Cats.md                                   - puzzle toys - training sessions - novel objects [section:   61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Rerank                             50      0.0001      0.0000  [V - - - - -]   Cats.md                                   spaying/neutering is essential to reduce: - stray population  3736a8de-deb4-43ad-84a5-2acf019bb512
🔵 Rerank                         Reranking with bge-reranker returned 78 chunks
🔵 Flow                           [F45] Chunk selection: started
🔵 Chunk selection                Strategy 'DEFAULT' → ScoreRankedSelector
🔵 Flow                               [F43] Low-score fallback: skipped: threshold condition not met
🔵 Score select                   logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)
🟣 Score select                   Retrievers: Vector  HyDE  BM25  Graph  Regex  Web  (- = absent; + = other)
🟣 Score select                         Logit [Sigmoid]       Thr      ΔProb  Retrievers      File                                      Text                                                          Chunk ID
🟣 Score select                   ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
🟣 Score select                    ✅    0.9676 [0.725]  (0.5000)    +0.2246  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metaboli  2fca3224-3ea0-4ea1-a02a-24f555fc068e
🟣 Score select                    ✅    0.9604 [0.723]  (0.5000)    +0.2232  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals kno  bdfedccf-4028-4229-8ec8-d8e9e64375f0
🟣 Score select                    ✅    0.3414 [0.585]  (0.5000)    +0.0845  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations fac  7b69920c-878c-44ae-a966-9287227926bb
🟣 Score select                    ✅    0.3027 [0.575]  (0.5000)    +0.0751  [V - B G R -]   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultu  4109ba83-552d-43c9-973e-03450e7f7c14
🟣 Score select                   ⬆✅    0.2250+[0.556]  (0.5000)    +0.0560  [V - B G - -]   Elephants.jpg                             elephants large, long-lived mammals family elephantidae, rep  aa40813e-0ac7-479d-a2b1-500f37777607
🟣 Score select                   ⬆✅    0.2243+[0.556]  (0.5000)    +0.0559  [V - - - - -]   LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo   3e33d273-c975-4413-a5d5-cef0f52923d8
🟣 Score select                    ✅    0.0834 [0.521]  (0.5000)    +0.0208  [V - B G R -]   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetle  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
🟣 Score select                    ✅    0.0799 [0.520]  (0.5000)    +0.0200  [V - B G R -]   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan op  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
🟣 Score select                    ✅    0.0112 [0.503]  (0.5000)    +0.0028  [V - - G - -]   Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting  69a44af5-79cf-4dd6-9343-f090a1a05eec
🟣 Score select                    ✅    0.0075 [0.502]  (0.5000)    +0.0019  [V - B G R -]   Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
🟣 Score select                    ✅    0.0068 [0.502]  (0.5000)    +0.0017  [V - B G - -]   Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Af  28a1ca85-f806-4478-a0b2-16d950577de3
🟣 Score select                    ✅    0.0041 [0.501]  (0.5000)    +0.0010  [V - B G - -]   Meerkats.md                               meerkats are small members of the mongoose family. their sci  b68fc390-84f7-4062-8914-408544e96e6b
🟣 Score select                    ✅    0.0024 [0.501]  (0.5000)    +0.0006  [V - B G - -]   Apes.docx                                 Gorillas are the largest living primates, with males weighin  98d47823-f141-46ba-9502-45aa8c137f41
🟣 Score select                    ✅    0.0021 [0.501]  (0.5000)    +0.0005  [V - B G - -]   Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrate  c98c19a2-1d18-45d9-b64e-954482c07e7e
🟣 Score select                    ✅    0.0017 [0.500]  (0.5000)    +0.0004  [V - B - - -]   Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo)  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
🟣 Score select                    ✅    0.0013 [0.500]  (0.5000)    +0.0003  [V - B G - -]   Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnera  04c0a4df-5a08-44c8-9823-90f9d19a94f3
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  [V - B G - -]   Apes.docx                                 Great apes (Hominidae) are the closest living relatives to h  8682acf4-b655-45d9-830d-9c9caf8dacbd
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  [V - - - - -]   Meerkats.md                               this reference points to an image outside both the project a  993aeab5-3970-4918-b73c-8f0ca6a3e12d
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0002  [V - - G - -]   Meerkats.md                               the following picture contains additional searchable informa  6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               this second picture contains a different set of facts. it sh  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Fish.txt                                  ecological roles and importance fish are central to aquatic   7c2cd605-bf61-4620-894b-cdbcfa511946
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Meerkats.md                               meerkats: finding food meerkats dig through sand and soil wi  bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish),   ed16bfa9-ee72-480c-9e17-22333b5eff16
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   cats suffered during periods of superstition, especially bla  2eb9de72-fade-4e10-90e6-79930793ec9e
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information  23601de6-20e0-49e9-bb62-a70339b97bb6
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thous  40aa5c9c-dc31-42ac-a24f-4aea5077b313
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat   7a69a960-3cfa-49d9-a807-4a5c55401f57
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - G - -]   Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (ma  250ac793-a216-4f6d-a923-e6a97c3a72c6
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a   e93cbd72-79fe-4ebb-81ce-d8a29806fb67
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Apes.docx                                 All great ape species are either endangered or critically en  ce0a9cfb-fc53-4998-bf09-949d42abefe7
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they be  ebf7ea43-1780-4e15-b30b-e08c21aa6458
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - - - - -]   Cats.md                                   these breeds emerged without heavy human intervention: - mai  4ee28eae-031c-4831-956c-149e81ff8e4d
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  [V - B G - -]   Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, wor  5f944357-4a2a-45d0-b817-8ac54a4194a4
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   cats have lived alongside humans for thousands of years, yet  9c8d0e86-c097-41dd-ac16-62c78a0328f9
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were revered, often associated with: - bastet (goddess   3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images  a49ae36e-6065-42f5-ada2-c6c9070fda51
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Apes.docx                                 All great apes demonstrate remarkable cognitive abilities in  d8a79a81-4548-4646-9030-84466f28c859
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No  d4a740b2-df86-4337-85b8-fe964b76a4af
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Dogs.png                                  impact dogs human well-being. despite many strengths, dogs a  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - climbing structures - scratching posts - window perches [s  46b6165b-08fb-484b-92dc-3b55fa668668
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B - - -]   Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section  8511785b-4074-49f9-befd-f6d6d1e3c41b
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Dogs.png                                  tasks. understanding breed-specific endencies essential trai  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   a deep, structured exploration of domestic cats (felis catus  7ad2b69a-14bc-4288-8bc1-9f4563d80efb
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   as placental mammals, cats give live birth and nurse their y  5bcf3277-3825-45e5-8c6e-849bfd899246
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B - - -]   Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predat  76d3163e-c2a5-492f-9103-782e8aef3277
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - B G - -]   Cats.md                                   cats are often described as solitary, but this is an oversim  ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   they have a righting reflex, but falls from low heights can   6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airf  ac803607-77eb-4982-a31b-ab326f38f8d5
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - puzzle toys - training sessions - novel objects [section:   61e8a395-cc51-4274-a973-6fbc5ea4b48c
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   spaying/neutering is essential to reduce: - stray population  3736a8de-deb4-43ad-84a5-2acf019bb512
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  terminology explained cold-blooded: a common everyday phrase  0546a8aa-5c7f-47ec-b6b7-f9f2bfd531e9
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  ectotherm: the preferred scientific term for animals that re  5ff7990e-9700-4d52-abb7-56c0e3fd3af3
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gestation lasts about 11  2ce2d897-42f3-404c-88d2-b9b1ff741bac
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Lions.pptx                                Slide 2: Physical Characteristics Male lions weigh between 1  9869d773-9122-4321-b2cd-c875e582bd1d
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are complex, adaptable, and endlessly fascinating creat  df241936-e5b3-441b-a703-4b502089c517
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encoura  e13019e2-0f68-463a-ac30-07e98bb4a4e6
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats are crepuscular hunters with: - a high density of rod p  a9dae396-fa83-4c08-ae52-2470b2fa07b1
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats were not bred for specific tasks early on. instead: - t  161f25da-384f-47a4-a82c-36c0b935015f
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - human interaction - multi-cat households (when compatible)  48f02b54-bd38-4ac3-852f-918be24f7437
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3.  e1516531-c598-4022-853e-b14d8dd9b3d5
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   free-roaming cats are estimated to kill billions of birds an  b29a2e0e-9868-4dce-874e-1e6d08fa9771
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats communicate through: - vocalizations: meows, chirps, tr  6be9c83b-3915-44c6-b841-871ee5105347
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   kittens engage in: - stalking. - pouncing. - wrestling. - ch  30c1df8e-d8b5-4731-bd6f-0842fa555b64
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats dominate digital culture: - memes (“i can has cheezburg  eb5c0933-b780-4df2-927a-00e4ee7c95e8
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats can detect frequencies up to ~64 khz, far beyond human   e1a2fad2-4e78-4ef7-9a62-f4df0a5ba20d
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitam  75928126-36ea-43e7-b703-c88d7d92c18c
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Fish.txt                                  poikilotherm: a term describing organisms whose internal tem  dbdecede-b93b-4571-bda5-96bb0f7a5434
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - regular veterinary checkups - vaccinations - parasite cont  d152ace7-92f6-44dd-a40c-ef36f9a0a975
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   cats form strong bonds but express affection differently fro  bef835de-3927-4b86-bdcd-7a4c45016738
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   - dental disease - kidney disease - hyperthyroidism - diabet  9059489f-150b-4e90-a08e-d7246ce3f826
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - G - -]   Cats.md                                   the mechanism of purring is still debated. theories include:  6ab94026-84d0-4d51-8c99-c187971f5151
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **os support**: certified for ubuntu 22.04 lts and windows  851d2228-325d-4864-8620-6fd340592635
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **processors**: dual enterprise platinum 8500-series proce  b5412465-213f-4668-9bf5-642386171df0
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **storage subsystem**: 8x 4tb nvme u.2 pcie gen 5 ssds, co  6ea6ddbe-14d4-430f-a8bf-9eecfb9a025e
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **graphics**: accommodates up to quad-datacenter rtx 6000   32f70d98-f177-487c-804d-88942928b476
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                - **power delivery**: dual 2000w redundant titanium-rated po  f5a00596-2b44-428b-a5a8-5c1f693f02a3
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   BlazingFast_Workstation.md                the blazingfast workstation is an enterprise-grade computing  96d216c6-47be-490d-b4bb-fae09ed6deff
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  [V - - - - -]   Cats.md                                   most adult cats are lactose intolerant. [section: the compre  7f6d2234-590e-4e5b-8cf2-3a4c7d0d293a
🔵 Flow                               [F44] Low-recall rescue: started
🔵 Flow                               [F44] Low-recall rescue: rescued=0
🔵 Strategy: default              78 chunks selected after thresholding  0.5000  single-chunk boost ×1.25
🔵 Chunk selector: Score          Ranked     Selected 50 chunks.
🔵 Selected                       50 chunks selected
   ⚪ Selected                        #   Score [Sigmoid]  File                                      Text                                                                    Chunk ID
   ⚪ Selected                       ------------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Selected                        1    1.0000 [0.725]  Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metabolic rate to   2fca3224-3ea0-4ea1-a02a-24f555fc068e
   ⚪ Selected                        2    0.9926 [0.723]  Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for the  bdfedccf-4028-4229-8ec8-d8e9e64375f0
   ⚪ Selected                        3    0.3529 [0.585]  Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations face multiple  7b69920c-878c-44ae-a966-9287227926bb
   ⚪ Selected                        4    0.3129 [0.575]  Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and sc  4109ba83-552d-43c9-973e-03450e7f7c14
   ⚪ Selected                        5    0.0862 [0.521]  Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpi  1eb0e2b0-ed79-47af-8f5d-4876ab09742d
   ⚪ Selected                        6    0.0826 [0.520]  Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized fo  bd9dab98-b47e-4377-b3ff-b0cec83d83e1
   ⚪ Selected                        7    0.0116 [0.503]  Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting the rainf  69a44af5-79cf-4dd6-9343-f090a1a05eec
   ⚪ Selected                        8    0.0077 [0.502]  Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beet  d4d1c6e0-ea7d-4af9-b0c2-ea8e58dd63e9
   ⚪ Selected                        9    0.0070 [0.502]  Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Africa. They  28a1ca85-f806-4478-a0b2-16d950577de3
   ⚪ Selected                       10    0.0043 [0.501]  Meerkats.md                               meerkats are small members of the mongoose family. their scientific na  b68fc390-84f7-4062-8914-408544e96e6b
   ⚪ Selected                       11    0.0025 [0.501]  Apes.docx                                 Gorillas are the largest living primates, with males weighing up to 20  98d47823-f141-46ba-9502-45aa8c137f41
   ⚪ Selected                       12    0.0021 [0.501]  Fish.txt                                  what fish are fish are a diverse group of aquatic vertebrates that liv  c98c19a2-1d18-45d9-b64e-954482c07e7e
   ⚪ Selected                       13    0.0019 [0.500]  Elephants.jpg                             elephants large, long-lived mammals family elephantidae, represented t  aa40813e-0ac7-479d-a2b1-500f37777607
   ⚪ Selected                       14    0.0017 [0.500]  Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the o  ace59f5b-3da6-4efb-beb5-00eb4b11e4fd
   ⚪ Selected                       15    0.0013 [0.500]  Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnerable by the  04c0a4df-5a08-44c8-9823-90f9d19a94f3
   ⚪ Selected                       16    0.0012 [0.500]  LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo taxonomy f  3e33d273-c975-4413-a5d5-cef0f52923d8
   ⚪ Selected                       17    0.0009 [0.500]  Apes.docx                                 Great apes (Hominidae) are the closest living relatives to humans, sha  8682acf4-b655-45d9-830d-9c9caf8dacbd
   ⚪ Selected                       18    0.0007 [0.500]  Meerkats.md                               this reference points to an image outside both the project and doc_dir  993aeab5-3970-4918-b73c-8f0ca6a3e12d
   ⚪ Selected                       19    0.0006 [0.500]  Meerkats.md                               the following picture contains additional searchable information that   6f7782ff-acdb-4a32-b53b-e8353f3e5ca7
   ⚪ Selected                       20    0.0006 [0.500]  Meerkats.md                               this second picture contains a different set of facts. it should be in  ae5906a4-fb57-4bb6-8f80-57c236e4a2a0
   ⚪ Selected                       21    0.0005 [0.500]  Fish.txt                                  ecological roles and importance fish are central to aquatic food webs:  7c2cd605-bf61-4620-894b-cdbcfa511946
   ⚪ Selected                       22    0.0005 [0.500]  Meerkats.md                               meerkats: finding food meerkats dig through sand and soil with strong   bf4cfba6-a953-4e1f-b75e-ae41df6fb2d1
   ⚪ Selected                       23    0.0005 [0.500]  Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish), cartilagin  ed16bfa9-ee72-480c-9e17-22333b5eff16
   ⚪ Selected                       24    0.0005 [0.500]  Cats.md                                   cats suffered during periods of superstition, especially black cats. i  2eb9de72-fade-4e10-90e6-79930793ec9e
   ⚪ Selected                       25    0.0004 [0.500]  Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG   23601de6-20e0-49e9-bb62-a70339b97bb6
   ⚪ Selected                       26    0.0004 [0.500]  Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thousands years  40aa5c9c-dc31-42ac-a24f-4aea5077b313
   ⚪ Selected                       27    0.0003 [0.500]  Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and o  7a69a960-3cfa-49d9-a807-4a5c55401f57
   ⚪ Selected                       28    0.0003 [0.500]  Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - o  250ac793-a216-4f6d-a923-e6a97c3a72c6
   ⚪ Selected                       29    0.0003 [0.500]  Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a raised loo  e93cbd72-79fe-4ebb-81ce-d8a29806fb67
   ⚪ Selected                       30    0.0003 [0.500]  Apes.docx                                 All great ape species are either endangered or critically endangered.   ce0a9cfb-fc53-4998-bf09-949d42abefe7
   ⚪ Selected                       31    0.0002 [0.500]  Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they belong to th  ebf7ea43-1780-4e15-b30b-e08c21aa6458
   ⚪ Selected                       32    0.0002 [0.500]  Cats.md                                   these breeds emerged without heavy human intervention: - maine coon -   4ee28eae-031c-4831-956c-149e81ff8e4d
   ⚪ Selected                       33    0.0002 [0.500]  Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, working toget  5f944357-4a2a-45d0-b817-8ac54a4194a4
   ⚪ Selected                       34    0.0002 [0.500]  Cats.md                                   cats have lived alongside humans for thousands of years, yet they rema  9c8d0e86-c097-41dd-ac16-62c78a0328f9
   ⚪ Selected                       35    0.0001 [0.500]  Cats.md                                   cats were revered, often associated with: - bastet (goddess of protect  3bed2391-2d79-4d29-aa96-ecf2f6bedf8c
   ⚪ Selected                       36    0.0001 [0.500]  Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images contain u  a49ae36e-6065-42f5-ada2-c6c9070fda51
   ⚪ Selected                       37    0.0001 [0.500]  Apes.docx                                 All great apes demonstrate remarkable cognitive abilities including se  d8a79a81-4548-4646-9030-84466f28c859
   ⚪ Selected                       38    0.0001 [0.500]  Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworm  d4a740b2-df86-4337-85b8-fe964b76a4af
   ⚪ Selected                       39    0.0001 [0.500]  Dogs.png                                  impact dogs human well-being. despite many strengths, dogs also face c  4a6aa16e-ffe0-4e94-8b8f-b0d819425526
   ⚪ Selected                       40    0.0001 [0.500]  Cats.md                                   - climbing structures - scratching posts - window perches [section: th  46b6165b-08fb-484b-92dc-3b55fa668668
   ⚪ Selected                       41    0.0001 [0.500]  Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section: the comp  8511785b-4074-49f9-befd-f6d6d1e3c41b
   ⚪ Selected                       42    0.0001 [0.500]  Dogs.png                                  tasks. understanding breed-specific endencies essential training, welf  bc99254a-21a7-4f93-bc3c-c0f956a88ceb
   ⚪ Selected                       43    0.0001 [0.500]  Cats.md                                   a deep, structured exploration of domestic cats (felis catus) [section  7ad2b69a-14bc-4288-8bc1-9f4563d80efb
   ⚪ Selected                       44    0.0001 [0.500]  Cats.md                                   as placental mammals, cats give live birth and nurse their young with   5bcf3277-3825-45e5-8c6e-849bfd899246
   ⚪ Selected                       45    0.0001 [0.500]  Cats.md                                   outdoor access: - pros: exercise, stimulation - cons: predation, traff  76d3163e-c2a5-492f-9103-782e8aef3277
   ⚪ Selected                       46    0.0001 [0.500]  Cats.md                                   cats are often described as solitary, but this is an oversimplificatio  ac9f68bf-c0d3-4c35-aa1d-fdbf7f98e2d5
   ⚪ Selected                       47    0.0001 [0.500]  Cats.md                                   they have a righting reflex, but falls from low heights can be dangero  6ba8ed4a-8b47-4103-affd-a0108e1dd3d0
   ⚪ Selected                       48    0.0000 [0.500]  Cats.md                                   whiskers are deeply rooted sensory hairs that detect: - airflow change  ac803607-77eb-4982-a31b-ab326f38f8d5
   ⚪ Selected                       49    0.0000 [0.500]  Cats.md                                   - puzzle toys - training sessions - novel objects [section: the compre  61e8a395-cc51-4274-a973-6fbc5ea4b48c
   ⚪ Selected                       50    0.0000 [0.500]  Cats.md                                   spaying/neutering is essential to reduce: - stray populations - shelte  3736a8de-deb4-43ad-84a5-2acf019bb512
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
   ⚪ QueryRewrite                   Stored conversation annotations for turn 2 (7324 bytes).
🔵 Add chat context               Upserted turn 2 for chat_name=MyFirstChat file_tag='' lang='english' to Test_embedder_bge_m3_ChatContext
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
   http://127.0.0.1:11436/marked/K-76sDDFACSgHig0esiso5yM5keA41p_gWXGTGrlQXA.html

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
Settings commands  (they change how your questions are answered)
  chat  or c:   collection, pinned file, metadata filter, web search, history, summary, display, debug
  flow  or f:   retrieval, reranking and answer settings
  name          open one setting, e.g. strategy
  name=value    set it directly, e.g. strategy=narrow
  help  or h:   explain all settings
  ↵             back to entering questions
 🛠️  Settings>
Enter your question, or one of these commands:
  new: your question                 start a new topic
  summarize: or s: [file or path]    summarize a file; without one, the pinned file or one used in this session
  chat: or c:   flow: or f:          change settings, then return here
  back: or b:                        back to the settings commands
  clear: or cl:                      clear the terminal
  help: or h:                        explain all commands and settings
  ↵ without a question               quit RAGChat
💬 Your question>

Exiting HarinezumIgel RAG chat.

🟢 RAG_CHAT_QUERIES:              0
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261229_153209.xlsx
🔵 Logs                           Have a look at RAG_CHAT_QUERIES .xlsx / .csv file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261229_153209.xlsx /
↳                                 D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261229_153209.csv
🔵 Logs                           Confidence log CSV: D:\RAG-LCC\logs\RAGChat\RAGChat_CONFIDENCE_FLAT_20261229_153209.csv
🔵 Logs                           Performance log: D:\RAG-LCC\logs\Performance\RAGChat_Performance_20261229_143343.log

🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_5fv1xvat' deleted.
🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_8qxzkfa7' deleted.
(.venv) PS D:\RAG-LCC>
```
