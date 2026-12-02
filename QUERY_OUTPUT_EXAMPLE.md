# Query Output Example

## Current confidence display

Please note that the **actual output includes more colors**; copying and pasting from the VS Code terminal may reduce it.

First query at debug level **Grounding**, showing the retrieved chunks and the grounding.

Second query at debug level **Standard**.

You can choose between 18 debug levels to gain insights in the pipeline.

```text
(.venv) PS D:\RAG-LCC> python .\src\Apps\RAGChat.py
🔵 Config path                    Checking configured filesystem path slots (root guard + presence check).
🔵 Config path                    For file-like slots, present means the containing directory exists.
🔵 Config path                    DOC_DIR                      -> D:\RAG-LCC\TestDocs                       present                 : YES
🔵 Config path                    LOG_FILE                     -> D:\RAG-LCC\compliance.log                 present (containing dir): YES
🔵 Config path                    _ABSOLUTE_PATH               -> D:\RAG-LCC                                present                 : YES
🔵 Config path                    _EXCLUSIONS_DIR              -> D:\RAG-LCC\Exclusions                     present                 : YES
🔵 Config path                    _HF_HOME                     -> C:\Users\pfm\.cache                       present                 : YES
🔵 Config path                    _HF_HUB_CACHE                -> C:\Users\pfm\.cache\.hf-cache             present                 : YES
🔵 Config path                    _LOG_DIRECTORY               -> D:\RAG-LCC\logs\RAGChat                   present (containing dir): YES
🔵 Config path                    _CHROMA_DB_DIR               -> D:\RAG-LCC\chromadb\docs                  present                 : YES
🔵 Config path                    _BM25_INDEX.BM25_INDEX_DIR   -> D:\RAG-LCC\chromadb\bm25                  present                 : YES
🔵 Config path                    _GRAPH_INDEX.GRAPH_INDEX_DIR -> D:\RAG-LCC\chromadb\graph                 present                 : YES
🔵 Config path                    _REGEX_INDEX.REGEX_INDEX_DIR -> D:\RAG-LCC\chromadb\regex                 present                 : YES
🔵 Config path                    _INTENT_FILTER_LOG           -> D:\RAG-LCC\logs\RAGChat\intent_filter.log present (containing dir): YES
🔵 Config path                    _QUERY_LOG                   -> D:\RAG-LCC\logs\RAGChat\queries.log       present (containing dir): YES
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3


🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔
🦔                                                                      🦔
🦔                 HarinezumIgel RAGChat                                🦔
🦔          An **experimental** lab environment                         🦔
🦔           to test settings and filter chains                         🦔
🦔           Version v0.5.2.2.2/1710 2026-12-02                         🦔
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


🔵 VLLM                           Access to vLLM OpenAI-compatible Provider is enabled. http://192.168.100.50:4000/v1/chat/completions streaming: False
🔵 VLLM                           Probing http://192.168.100.50:4000/v1/models → OK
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
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
🟢 BM25Scorer                     Initialized BM25 Scorer (algo=BM25) with 80 base phrase(s)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'openai/qwen2_5_14b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=32768 for openai/qwen2_5_14b_instruct via vllm adapter
🔵 TokenBudget                    Model 'openai/qwen2_5_14b_instruct': context_limit=32768 (below cap 32768 — using detected value)
🔵 vLLM                           Using vLLM cross-encoder 'bge-reranker' at http://192.168.100.50:4000/v1
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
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
    ▶ Retriever weights     : vector_weight=1.0  bm25_weight=1.0  graph_weight=1.0  regex_weight=1.0  web_weight=0.5
    ▶ Context/session       : file_cap=15  use_chat_context=True  history_keep=10  history_prune=5  rewrite_context=3
    ▶ Output                : max_output_tokens='14366'  context_size='32768'  terminal_line_size=200
    ▶ API passthrough       : extraOllamaOptions=None  ollamaTopLevelParams=None
    ▶ Web                   : web_search='local_only'  fetch_page_content='snippets only'  web_fetch_k=10  bm25_pre_filter=0.1  cosine_pre_filter=0.3  web_rerank_threshold=0.5

  ▶ Orchestration settings
    ▶ Orchestration strategy: orchestrator_flow='NATIVE_ALL'
    ▶ Orchestrator overrides:
    ▶ Confidence            : confidence_evaluation='both'
    ▶ Flow selectors        : force_retrieve_mode=None  main_query_source=None  secondary_query_source=None  rerank_query_source=None  retrieval_language=None  rerank=None
    ▶ Flow stages           : secondary_query=None  per_language_indexed_query=None  indexed_translate=None  indexed_wordnet=None  orig_lang_vector=None  vector_alternates=None
    ▶ Flow retrievers       : vector=None  bm25=None  graph=None  regex=None
    ▶ Flow runtime          : query_rewrite='salient_fallback'  keyword_action_splitter=None  pronoun_subst=None  rerank_stage=None  low_score_fallback=None  low_recall_rescue=None  grounding=None

🔵 Masker                         Loaded _MASKING_REGEXES from configuration
🟢 Banned Word Check              *** Banned word check status by stage and algorithm:
🟢 Banned Word Check              - PROMPT_CHECK  : Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Prompt Check: ✅
🟢 Banned Word Check              - PIPELINE_CHECK: Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Pipeline Check: ✅
🟢 Banned Word Check              - MASKING       : ✅ applied on final result

🟢 Banned Words                   ✅ Current banned words: 80
🟢 Masking regexes                ✅ Current masking regexes: 23
Sleeping for 1 seconds .
🔵 VLLM                           Probing http://192.168.100.50:4000/v1/models → OK
🟢 VLLM                           VLLM is reachable on: http://192.168.100.50:4000/v1/models streaming: False
🟢 GPU                            GPU is available
🔵 GPU                            Number of GPUs: 1
🔵 GPU                            GPU Name: Tesla T4
   -                              ----------------------
🔵 LLM for prompt compliance      llama_guard3_8b (Built with Meta Llama 3.)
🔵 LLM for prompt compliance      Llama Guard 3 is licensed under the Llama 3.1 Community License Agreement, Copyright © Meta Platforms, Inc. All Rights Reserved.
🔵 LLM for user chat              LLM: Qwen2.5-14B-Instruct is licensed under the Apache License, Version 2.0.
🔵 LLM for user chat              openai/qwen2_5_14b_instruct (LLM: Qwen2.5 14B Instruct)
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
    ▶ Retriever weights     : vector_weight=1.0  bm25_weight=1.0  graph_weight=1.0  regex_weight=1.0  web_weight=0.5
    ▶ Context/session       : file_cap=15  use_chat_context=True  history_keep=10  history_prune=5  rewrite_context=3
    ▶ Output                : max_output_tokens='14366'  context_size='32768'  terminal_line_size=200
    ▶ API passthrough       : extraOllamaOptions=None  ollamaTopLevelParams=None
    ▶ Web                   : web_search='local_only'  fetch_page_content='snippets only'  web_fetch_k=10  bm25_pre_filter=0.1  cosine_pre_filter=0.3  web_rerank_threshold=0.5

  ▶ Orchestration settings
    ▶ Orchestration strategy: orchestrator_flow='NATIVE_ALL'
    ▶ Orchestrator overrides:
    ▶ Confidence            : confidence_evaluation='both'
    ▶ Flow selectors        : force_retrieve_mode=None  main_query_source='REWRITTEN_QUERY'  secondary_query_source='TRANSLATED_QUERY'  rerank_query_source='REWRITTEN_QUERY'  retrieval_language='NATIVE'  rerank=True
    ▶ Flow stages           : secondary_query=False  per_language_indexed_query=True  indexed_translate=True  indexed_wordnet=False  orig_lang_vector=False  vector_alternates=True
    ▶ Flow retrievers       : vector=True  bm25=True  graph=True  regex=True
    ▶ Flow runtime          : query_rewrite='salient_fallback'  keyword_action_splitter=True  pronoun_subst=True  rerank_stage=True  low_score_fallback=True  low_recall_rescue=True  grounding=True

help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >debug_level!
? Choose debug level: Grounding
? Choose comparison mode (level 0 is silent): le — show messages at or below the selected level (<= 3300)
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>  what do hedgehogs eat and where do they live?

🔵                                Chatter RAG Query LMM: openai/qwen2_5_14b_instruct
🔵 Retrieval Orchestration        Chosen orchestration flow: NATIVE_ALL
🔵 Orchestration Flow             ----------------------------------------------------
↳                                 NATIVE_ALL baseline: Keep query normalization in the user's language; enable splitting and reference resolution and rewriting according to the active rewrite mode.
↳                                 Search with vector, BM25, graph and regex; vector alternates are enabled when eligible. Shape and translate indexed queries per language bucket without WordNet. No
↳                                 secondary or original-language leg. Enable reranking against the rewritten query, fallback, rescue and grounding.
↳                                 Session overrides and runtime gates may change what runs.
↳                                 ----------------------------------------------------
🔵 Retrieval Orchestration        start retrieval turn
🔵 Retrieval Orchestration        prepare session context
🔵 Retrieval Orchestration        normalize user query
🔵 UserQuery                      Original user query: 'what do hedgehogs eat and where do they live?'
   ⚪ QueryRewrite                   Rewrite mode=salient_fallback: run deterministic referent resolution before splitting.
🔵 LangDetect                     Detected language: English (en) — confidence: 42% below threshold 64% — falling back to English
🔵 LangDetect                     Confidence level (raw_user_query): LOW (confidence: 42%, threshold: 64%)
   ⚪ QueryRewrite                   Original query: 'what do hedgehogs eat and where do they live?'
   ↳                                 spaCy analysis (english):
   ↳                                 'what':      POS=PRON  TAG=WP  DEP=dobj   MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux    MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'hedgehogs': POS=NOUN  TAG=NNS DEP=nsubj  MORPH=Number=Plur
   ↳                                 'eat':       POS=VERB  TAG=VB  DEP=ROOT   MORPH=VerbForm=Inf
   ↳                                 'and':       POS=CCONJ TAG=CC  DEP=cc     MORPH=ConjType=Cmp
   ↳                                 'where':     POS=SCONJ TAG=WRB DEP=advmod MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux    MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'they':      POS=PRON  TAG=PRP DEP=nsubj  MORPH=Case=Nom|Number=Plur|Person=3|PronType=Prs
   ↳                                 'live':      POS=VERB  TAG=VB  DEP=conj   MORPH=VerbForm=Inf
   ↳                                 '?':         POS=PUNCT TAG=.   DEP=punct  MORPH=PunctType=Peri
   ⚪ QueryRewrite                   Technical identifier detection: identified=False; matches=[]; query='what do hedgehogs eat and where do they live?'
   ⚪ ChatHistoryMetadata            Chat history is empty in the current scope and rewrite window.
   ⚪ QueryRewrite                   Referent resolution: not_needed  mode=salient_fallback  fallback=not_needed  sources=0  history_allowed=True  skipped_turns=0  threshold=0.75  margin=0.05
   ↳                                 input='what do hedgehogs eat and where do they live?'  output='what do hedgehogs eat and where do they live?'  use_chat_context=True  force_skip_rewrite=False
   ↳                                 enable_query_rewrite=True  enable_pronoun_substitution=True
   ↳                                 History annotations: cached_turns=[], reparsed_turns=[], skipped_turns=[], cached_mentions=0
   ↳                                 References: none
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'openai/qwen2_5_7b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=8192 for openai/qwen2_5_7b_instruct via vllm adapter
🔵 TokenBudget                    Model 'openai/qwen2_5_7b_instruct': context_limit=8192 (below cap 32768 — using detected value)
🔵 TokenBudget                    Authoritative budget=2048 vs caller estimate=1024; using authoritative value
🔵 TokenBudget                    [openai/qwen2_5_7b_instruct] num_ctx=8192 prompt≈2477 → num_predict=2048
🔵 Call LLM                       Stage: Keyword/action splitting
🔵 Call LLM                       Model: openai/qwen2_5_7b_instruct prompt template: _PROMPT_KEYWORD_ACTION_SPLITTER purpose: Local retrieval decomposition
🔵 Call LLM                       options: {'temperature': 0.05, 'top_k': 10, 'top_p': 0.9, 'num_predict': 2048, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_7b_instruct took 00:02
🔵 KeywordActionSplitter          Query: What do hedgehogs eat?
↳                                 Query: Where do hedgehogs live?
↳                                 Action: (none)
   ⚪ QueryRewrite                   Self-contained request; skipping conversation history for all decomposed retrieval questions.
   ⚪ QueryPlan                      Step 1: detected query language=english; query='What do hedgehogs eat?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='What do hedgehogs eat?'
🔵 LangDrift                      raw_query_language=english  orig_translated_query_en='What do hedgehogs eat?'
🔵 LangDrift                      rewrite_language=english  rewritten_query='What do hedgehogs eat?'
🔵 LangDrift                      post_rewrite_query_en='What do hedgehogs eat?'
🔵 FinalQuery                     Final query for retrieval: 'What do hedgehogs eat?' (was: 'what do hedgehogs eat and where do they live?')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryPlan                      Step 1: detected query language=english; query='Where do hedgehogs live?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='Where do hedgehogs live?'
🔵 LangDrift                      raw_query_language=english  orig_translated_query_en='Where do hedgehogs live?'
🔵 LangDrift                      rewrite_language=english  rewritten_query='Where do hedgehogs live?'
🔵 LangDrift                      post_rewrite_query_en='Where do hedgehogs live?'
🔵 FinalQuery                     Final query for retrieval: 'Where do hedgehogs live?' (was: 'what do hedgehogs eat and where do they live?')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryRewrite                   Rewrite mode: salient_fallback
   ↳                                 Final rewritten retrieval query (before retrieval gates):
   ↳                                   1: 'What do hedgehogs eat?'
   ↳                                   2: 'Where do hedgehogs live?'
   ↳                                 Final action: (none)
🔵 QueryRewrite                   query rewrite flow:
↳                                 seed_en='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 rewritten='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 final_en='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 alternate_count=0
🔵 Retrieval Orchestration        language: en      apply retrieval gates
🔵 LangDetect                     Detected language: English (en) — confidence: 25% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 25%, threshold: 86%)
🔵 Call LLM                       Stage: Encode
🔵 Call LLM                       Model: bge-m3-embedder prompt template: None purpose: Embedding 1 text(s) via http://192.168.100.50:4000/v1/embeddings
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PROMPT_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 80 entries for language english
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 80 entries for language english
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
🟢 Cache build Keybert Scorer     Built KeyBert embeddings cache with 80 entries
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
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
🔵 LangDetect                     Detected language: English (en) — confidence: 23% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 23%, threshold: 86%)
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [llama_guard3_8b] context=1024 reserved_sys=64 prompt≈5 → max_output_tokens=64
🔵 LLM Plan                       Prompt validation: running the guard model to classify the user prompt as allow/block.
🔵 TokenBudget                    [llama_guard3_8b] num_ctx=1024 prompt≈5 → num_predict=64
🔵 Call LLM                       Stage: Check provided prompt
🔵 Call LLM                       Model: llama_guard3_8b prompt template: _PROMPT_CHECK_CHAT_LLAMA_GUARD purpose: Prompt check
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 64, 'num_ctx': 1024} streaming: False
🔵 Call LLM                       Elapsed time calling: llama_guard3_8b took 00:00
🟢 CheckPrompt                    Provided prompt is considered compliant by: llama_guard3_8b. Reason: Detected safe keywords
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
🔵 Retrieval Orchestration        original-language vector leg: off lang=en query='What do hedgehogs eat? Where do hedgehogs live?' reason=disabled by orchestration flow
🔵 Retrieval Orchestration        language: en      stage plan flow=NATIVE_ALL mode=ALL guardrail=off original_leg=off rewrite=on pronouns=on rerank=on low_score_fallback=on low_recall_rescue=on
↳                                 grounding=on indexed_shape=on indexed_translate=on indexed_wordnet=off alt_queries=0 retrievers=v=on,b=on,g=on,r=on
🟢 Chroma Collection              Using Chroma DB collection Test_embedder_bge_m3
🔵 VectorStore                    Set Chroma vector store. Name: Test_embedder_bge_m3 Path: D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3
🔵 Retrieval Orchestration        effective stage gates: flow=NATIVE_ALL mode=ALL web_mode=local_only local_stage=on web_stage=off
🔵 Retrieval Orchestration        language: en      retrieve local candidates mode=ALL
   ⚪ KeywordActionSplitter          Local query_id=0: 'What do hedgehogs eat?'
🔵 Retrieval Orchestration        discovered corpus language buckets: [de, en] active config buckets: [de, en, es, fr, it]
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'What do hedgehogs eat?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'What do hedgehogs eat?'
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance                Retrievers   File
   ⚪ Chroma                         ------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.7664     0.2336    0.2336  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              2        0.6000     0.4000    0.4000  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              3        0.5993     0.4007    0.4007  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              4        0.5849     0.4151    0.4151  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              5        0.5266     0.4734    0.4734  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              6        0.5218     0.4782    0.4782  Vector                     Mealworm.pdf
   ⚪ Chroma                              7        0.5198     0.4802    0.4802  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              8        0.5128     0.4872    0.4872  Vector                     Lions.pptx
   ⚪ Chroma                              9        0.5074     0.4926    0.4926  Vector                     Meerkats.md
   ⚪ Chroma                             10        0.4957     0.5043    0.5043  Vector                     Kamele.txt
   ⚪ Chroma                             11        0.4896     0.5104    0.5104  Vector                     Mealworm.pdf
   ⚪ Chroma                             12        0.4720     0.5280    0.5280  Vector                     Apes.docx
   ⚪ Chroma                             13        0.4703     0.5297    0.5297  Vector                     Mealworm.pdf
   ⚪ Chroma                             14        0.4575     0.5425    0.5425  Vector                     Cats.md
   ⚪ Chroma                             15        0.4550     0.5450    0.5450  Vector                     Mealworm.pdf
   ⚪ Chroma                             16        0.4531     0.5469    0.5469  Vector                     Elephants.jpg
   ⚪ Chroma                             17        0.4411     0.5589    0.5589  Vector                     Fish.txt
   ⚪ Chroma                             18        0.4370     0.5630    0.5630  Vector                     Cats.md
   ⚪ Chroma                             19        0.4339     0.5661    0.5661  Vector                     Cats.md
   ⚪ Chroma                             20        0.4256     0.5744    0.5744  Vector                     Fish.txt
   ⚪ Chroma                             21        0.4239     0.5761    0.5761  Vector                     Cats.md
   ⚪ Chroma                             22        0.4213     0.5787    0.5787  Vector                     Kamele.txt
   ⚪ Chroma                             23        0.4164     0.5836    0.5836  Vector                     Fish.txt
   ⚪ Chroma                             24        0.4158     0.5842    0.5842  Vector                     Kamele.txt
   ⚪ Chroma                             25        0.4121     0.5879    0.5879  Vector                     Cats.md
   ⚪ Chroma                             26        0.4090     0.5910    0.5910  Vector                     Cats.md
   ⚪ Chroma                             27        0.4089     0.5911    0.5911  Vector                     Dogs.png
   ⚪ Chroma                             28        0.4068     0.5932    0.5932  Vector                     Lions.pptx
   ⚪ Chroma                             29        0.4051     0.5949    0.5949  Vector                     Meerkats.md
   ⚪ Chroma                             30        0.4036     0.5964    0.5964  Vector                     Apes.docx
   ⚪ Chroma                             31        0.4026     0.5974    0.5974  Vector                     Cats.md
   ⚪ Chroma                             32        0.4019     0.5981    0.5981  Vector                     Kamele.txt
   ⚪ Chroma                             33        0.4006     0.5994    0.5994  Vector                     Meerkats.md
   ⚪ Chroma                             34        0.3987     0.6013    0.6013  Vector                     Meerkats.md
   ⚪ Chroma                             35        0.3964     0.6036    0.6036  Vector                     Cats.md
   ⚪ Chroma                             36        0.3940     0.6060    0.6060  Vector                     Apes.docx
   ⚪ Chroma                             37        0.3938     0.6062    0.6062  Vector                     Apes.docx
   ⚪ Chroma                             38        0.3930     0.6070    0.6070  Vector                     LionsAndApes.xlsx
   ⚪ Chroma                             39        0.3911     0.6089    0.6089  Vector                     Kamele.txt
   ⚪ Chroma                             40        0.3894     0.6106    0.6106  Vector                     Apes.docx
   ⚪ Chroma                             41        0.3851     0.6149    0.6149  Vector                     Cats.md
   ⚪ Chroma                             42        0.3702     0.6298    0.6298  Vector                     Cats.md
   ⚪ Chroma                             43        0.3679     0.6321    0.6321  Vector                     Dogs.png
   ⚪ Chroma                             44        0.3677     0.6323    0.6323  Vector                     Cats.md
   ⚪ Chroma                             45        0.3620     0.6380    0.6380  Vector                     Cats.md
   ⚪ Chroma                             46        0.3619     0.6381    0.6381  Vector                     Lions.pptx
   ⚪ Chroma                             47        0.3558     0.6442    0.6442  Vector                     Cats.md
   ⚪ Chroma                             48        0.3540     0.6460    0.6460  Vector                     Cats.md
   ⚪ Chroma                             49        0.3532     0.6468    0.6468  Vector                     Fish.txt
   ⚪ Chroma                             50        0.3528     0.6472    0.6472  Vector                     Dogs.png
   ⚪ Chroma                             51        0.3506     0.6494    0.6494  Vector                     Fish.txt
   ⚪ Chroma                             52        0.3503     0.6497    0.6497  Vector                     Cats.md
   ⚪ Chroma                             53        0.3500     0.6500    0.6500  Vector                     Cats.md
   ⚪ Chroma                             54        0.3485     0.6515    0.6515  Vector                     Apes.docx
   ⚪ Chroma                             55        0.3478     0.6522    0.6522  Vector                     Cats.md
   ⚪ Chroma                             56        0.3429     0.6571    0.6571  Vector                     Cats.md
   ⚪ Chroma                             57        0.3426     0.6574    0.6574  Vector                     Meerkats.md
   ⚪ Chroma                             58        0.3425     0.6575    0.6575  Vector                     Cats.md
   ⚪ Chroma                             59        0.3424     0.6576    0.6576  Vector                     Cats.md
   ⚪ Chroma                             60        0.3398     0.6602    0.6602  Vector                     Cats.md
   ⚪ Chroma                             61        0.3398     0.6602    0.6602  Vector                     Cats.md
   ⚪ Chroma                             62        0.3397     0.6603    0.6603  Vector                     Cats.md
   ⚪ Chroma                             63        0.3357     0.6643    0.6643  Vector                     Cats.md
   ⚪ Chroma                             64        0.3349     0.6651    0.6651  Vector                     Lions.pptx
   ⚪ Chroma                             65        0.3348     0.6652    0.6652  Vector                     Meerkats.md
   ⚪ Chroma                             66        0.3341     0.6659    0.6659  Vector                     Mealworm.pdf
   ⚪ Chroma                             67        0.3327     0.6673    0.6673  Vector                     Lions.pptx
   ⚪ Chroma                             68        0.3309     0.6691    0.6691  Vector                     Cats.md
   ⚪ Chroma                             69        0.3278     0.6722    0.6722  Vector                     Cats.md
   ⚪ Chroma                             70        0.3275     0.6725    0.6725  Vector                     Pferde.pdf
   ⚪ Chroma                             71        0.3275     0.6725    0.6725  Vector                     Cats.md
   ⚪ Chroma                             72        0.3218     0.6782    0.6782  Vector                     Meerkats.md
   ⚪ Chroma                             73        0.3215     0.6785    0.6785  Vector                     Cats.md
   ⚪ Chroma                             74        0.3207     0.6793    0.6793  Vector                     Cats.md
   ⚪ Chroma                             75        0.3183     0.6817    0.6817  Vector                     Cats.md
   ⚪ Chroma                             76        0.3115     0.6885    0.6885  Vector                     Pferde.pdf
   ⚪ Chroma                             77        0.2993     0.7007    0.7007  Vector                     Pferde.pdf
   ⚪ Chroma                             78        0.2977     0.7023    0.7023  Vector                     Kamele.txt
   ⚪ Chroma                             79        0.2931     0.7069    0.7069  Vector                     Cats.md
   ⚪ Chroma                             80        0.2905     0.7095    0.7095  Vector                     Cats.md
   ⚪ Chroma                             81        0.2865     0.7135    0.7135  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             82        0.2759     0.7241    0.7241  Vector                     Fish.txt
   ⚪ Chroma                             83        0.2668     0.7332    0.7332  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             84        0.2662     0.7338    0.7338  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             85        0.2659     0.7341    0.7341  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             86        0.2611     0.7389    0.7389  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             87        0.2354     0.7646    0.7646  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             88        0.2184     0.7816    0.7816  Vector                     Pferde.pdf
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='What do hedgehogs eat?'
↳                                   staged='What do hedgehogs eat?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='What do hedgehogs eat?'
↳                                   staged='Was essen Igel?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'What do hedgehogs eat?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Was essen Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🟢 BM25                           Loaded persisted BM25 index (88 chunks, 1986 terms)
🔵 BM25                           Query: 'What do hedgehogs eat?'
🟢 BM25                           BM25 retrieval returned 11 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        7.6994         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        6.7626         BM25                Mealworm.pdf
   ⚪ BM25                                3        4.7332         BM25                Meerkats.md
   ⚪ BM25                                4        3.6922         BM25                Lions.pptx
   ⚪ BM25                                5        3.4623         BM25                Hedgehogs.pdf
   ⚪ BM25                                6        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                7        2.6113         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                                9        2.4508         BM25                Fish.txt
   ⚪ BM25                               10        2.1181         BM25                Fish.txt
   ⚪ BM25                               11        1.6779         BM25                Hedgehogs.pdf
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='What do hedgehogs eat?'; hits={'BM25': 11, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Was essen Igel?'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🟢 Graph                          Loaded persisted graph index (88 chunks, 1227 entities)
🔵 Graph                          Query: 'What do hedgehogs eat?'
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               2     2186.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               3     1369.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               4      725.0000              Graph          Fish.txt
   ⚪ Graph                               5      687.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               6      536.0000              Graph          Fish.txt
   ⚪ Graph                               7      528.0000              Graph          Fish.txt
   ⚪ Graph                               8      502.0000              Graph          Mealworm.pdf
   ⚪ Graph                               9      456.0000              Graph          Mealworm.pdf
   ⚪ Graph                              10      411.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              11      337.0000              Graph          Mealworm.pdf
   ⚪ Graph                              12      317.0000              Graph          Apes.docx
   ⚪ Graph                              13      296.0000              Graph          Fish.txt
   ⚪ Graph                              14      289.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              15      261.0000              Graph          Fish.txt
   ⚪ Graph                              16      201.0000              Graph          Cats.md
   ⚪ Graph                              17      183.0000              Graph          Mealworm.pdf
   ⚪ Graph                              18      179.0000              Graph          Mealworm.pdf
   ⚪ Graph                              19      177.0000              Graph          Cats.md
   ⚪ Graph                              20      158.0000              Graph          Apes.docx
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🟢 Regex                          Loaded persisted regex index (88 chunks, 313 verbs, 993 nouns)
🔵 Regex                          Query: 'What do hedgehogs eat?'
🟢 Regex                          Regex retrieval returned 2 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ Regex                               1        3.2500         1         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               2        3.2500         1         1                    Regex    Mealworm.pdf
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 2}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Was essen Igel?'
🟢 Graph                          Graph retrieval returned 10 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     1792.0000              Graph          Pferde.pdf
   ⚪ Graph                               2     1771.0000              Graph          Kamele.txt
   ⚪ Graph                               3      326.0000              Graph          Kamele.txt
   ⚪ Graph                               4      311.0000              Graph          Pferde.pdf
   ⚪ Graph                               5      261.0000              Graph          Pferde.pdf
   ⚪ Graph                               6      207.0000              Graph          Kamele.txt
   ⚪ Graph                               7      202.0000              Graph          Kamele.txt
   ⚪ Graph                               8      140.0000              Graph          Pferde.pdf
   ⚪ Graph                               9       89.0000              Graph          Kamele.txt
   ⚪ Graph                              10       76.0000              Graph          Kamele.txt
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 10, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Was essen Igel?'
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=0 hits: {'vector': 88, 'bm25': 11, 'graph': 60, 'regex': 2}
   ⚪ KeywordActionSplitter          Local query_id=1: 'Where do hedgehogs live?'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'Where do hedgehogs live?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'Where do hedgehogs live?'
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance                Retrievers   File
   ⚪ Chroma                         ------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.6889     0.3111    0.3111  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              2        0.6844     0.3156    0.3156  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              3        0.6225     0.3775    0.3775  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              4        0.6034     0.3966    0.3966  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              5        0.6020     0.3980    0.3980  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              6        0.5869     0.4131    0.4131  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              7        0.4994     0.5006    0.5006  Vector                     Apes.docx
   ⚪ Chroma                              8        0.4972     0.5028    0.5028  Vector                     Apes.docx
   ⚪ Chroma                              9        0.4918     0.5082    0.5082  Vector                     Meerkats.md
   ⚪ Chroma                             10        0.4891     0.5109    0.5109  Vector                     Lions.pptx
   ⚪ Chroma                             11        0.4665     0.5335    0.5335  Vector                     Apes.docx
   ⚪ Chroma                             12        0.4499     0.5501    0.5501  Vector                     Apes.docx
   ⚪ Chroma                             13        0.4335     0.5665    0.5665  Vector                     Elephants.jpg
   ⚪ Chroma                             14        0.4323     0.5677    0.5677  Vector                     Fish.txt
   ⚪ Chroma                             15        0.4292     0.5708    0.5708  Vector                     Kamele.txt
   ⚪ Chroma                             16        0.4237     0.5763    0.5763  Vector                     Fish.txt
   ⚪ Chroma                             17        0.4223     0.5777    0.5777  Vector                     Apes.docx
   ⚪ Chroma                             18        0.4143     0.5857    0.5857  Vector                     Mealworm.pdf
   ⚪ Chroma                             19        0.4120     0.5880    0.5880  Vector                     Mealworm.pdf
   ⚪ Chroma                             20        0.4041     0.5959    0.5959  Vector                     Lions.pptx
   ⚪ Chroma                             21        0.4038     0.5962    0.5962  Vector                     Lions.pptx
   ⚪ Chroma                             22        0.4037     0.5963    0.5963  Vector                     Fish.txt
   ⚪ Chroma                             23        0.4007     0.5993    0.5993  Vector                     Cats.md
   ⚪ Chroma                             24        0.3982     0.6018    0.6018  Vector                     Cats.md
   ⚪ Chroma                             25        0.3980     0.6020    0.6020  Vector                     Cats.md
   ⚪ Chroma                             26        0.3963     0.6037    0.6037  Vector                     LionsAndApes.xlsx
   ⚪ Chroma                             27        0.3927     0.6073    0.6073  Vector                     Cats.md
   ⚪ Chroma                             28        0.3923     0.6077    0.6077  Vector                     Cats.md
   ⚪ Chroma                             29        0.3899     0.6101    0.6101  Vector                     Dogs.png
   ⚪ Chroma                             30        0.3797     0.6203    0.6203  Vector                     Cats.md
   ⚪ Chroma                             31        0.3785     0.6215    0.6215  Vector                     Pferde.pdf
   ⚪ Chroma                             32        0.3772     0.6228    0.6228  Vector                     Meerkats.md
   ⚪ Chroma                             33        0.3747     0.6253    0.6253  Vector                     Mealworm.pdf
   ⚪ Chroma                             34        0.3739     0.6261    0.6261  Vector                     Cats.md
   ⚪ Chroma                             35        0.3738     0.6262    0.6262  Vector                     Dogs.png
   ⚪ Chroma                             36        0.3692     0.6308    0.6308  Vector                     Cats.md
   ⚪ Chroma                             37        0.3659     0.6341    0.6341  Vector                     Cats.md
   ⚪ Chroma                             38        0.3656     0.6344    0.6344  Vector                     Apes.docx
   ⚪ Chroma                             39        0.3647     0.6353    0.6353  Vector                     Cats.md
   ⚪ Chroma                             40        0.3608     0.6392    0.6392  Vector                     Meerkats.md
   ⚪ Chroma                             41        0.3587     0.6413    0.6413  Vector                     Meerkats.md
   ⚪ Chroma                             42        0.3566     0.6434    0.6434  Vector                     Cats.md
   ⚪ Chroma                             43        0.3532     0.6468    0.6468  Vector                     Cats.md
   ⚪ Chroma                             44        0.3505     0.6495    0.6495  Vector                     Mealworm.pdf
   ⚪ Chroma                             45        0.3497     0.6503    0.6503  Vector                     Fish.txt
   ⚪ Chroma                             46        0.3492     0.6508    0.6508  Vector                     Meerkats.md
   ⚪ Chroma                             47        0.3489     0.6511    0.6511  Vector                     Cats.md
   ⚪ Chroma                             48        0.3455     0.6545    0.6545  Vector                     Fish.txt
   ⚪ Chroma                             49        0.3448     0.6552    0.6552  Vector                     Kamele.txt
   ⚪ Chroma                             50        0.3427     0.6573    0.6573  Vector                     Meerkats.md
   ⚪ Chroma                             51        0.3414     0.6586    0.6586  Vector                     Meerkats.md
   ⚪ Chroma                             52        0.3395     0.6605    0.6605  Vector                     Lions.pptx
   ⚪ Chroma                             53        0.3387     0.6613    0.6613  Vector                     Cats.md
   ⚪ Chroma                             54        0.3373     0.6627    0.6627  Vector                     Kamele.txt
   ⚪ Chroma                             55        0.3354     0.6646    0.6646  Vector                     Dogs.png
   ⚪ Chroma                             56        0.3319     0.6681    0.6681  Vector                     Cats.md
   ⚪ Chroma                             57        0.3314     0.6686    0.6686  Vector                     Cats.md
   ⚪ Chroma                             58        0.3313     0.6687    0.6687  Vector                     Kamele.txt
   ⚪ Chroma                             59        0.3310     0.6690    0.6690  Vector                     Cats.md
   ⚪ Chroma                             60        0.3286     0.6714    0.6714  Vector                     Cats.md
   ⚪ Chroma                             61        0.3279     0.6721    0.6721  Vector                     Cats.md
   ⚪ Chroma                             62        0.3277     0.6723    0.6723  Vector                     Lions.pptx
   ⚪ Chroma                             63        0.3245     0.6755    0.6755  Vector                     Cats.md
   ⚪ Chroma                             64        0.3234     0.6766    0.6766  Vector                     Cats.md
   ⚪ Chroma                             65        0.3212     0.6788    0.6788  Vector                     Cats.md
   ⚪ Chroma                             66        0.3199     0.6801    0.6801  Vector                     Kamele.txt
   ⚪ Chroma                             67        0.3180     0.6820    0.6820  Vector                     Cats.md
   ⚪ Chroma                             68        0.3180     0.6820    0.6820  Vector                     Kamele.txt
   ⚪ Chroma                             69        0.3176     0.6824    0.6824  Vector                     Cats.md
   ⚪ Chroma                             70        0.3158     0.6842    0.6842  Vector                     Pferde.pdf
   ⚪ Chroma                             71        0.3153     0.6847    0.6847  Vector                     Cats.md
   ⚪ Chroma                             72        0.3139     0.6861    0.6861  Vector                     Cats.md
   ⚪ Chroma                             73        0.3112     0.6888    0.6888  Vector                     Cats.md
   ⚪ Chroma                             74        0.3013     0.6987    0.6987  Vector                     Cats.md
   ⚪ Chroma                             75        0.2993     0.7007    0.7007  Vector                     Cats.md
   ⚪ Chroma                             76        0.2990     0.7010    0.7010  Vector                     Cats.md
   ⚪ Chroma                             77        0.2981     0.7019    0.7019  Vector                     Cats.md
   ⚪ Chroma                             78        0.2793     0.7207    0.7207  Vector                     Cats.md
   ⚪ Chroma                             79        0.2788     0.7212    0.7212  Vector                     Pferde.pdf
   ⚪ Chroma                             80        0.2753     0.7247    0.7247  Vector                     Fish.txt
   ⚪ Chroma                             81        0.2555     0.7445    0.7445  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             82        0.2507     0.7493    0.7493  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             83        0.2495     0.7505    0.7505  Vector                     Mealworm.pdf
   ⚪ Chroma                             84        0.2352     0.7648    0.7648  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             85        0.2164     0.7836    0.7836  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             86        0.2124     0.7876    0.7876  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             87        0.2044     0.7956    0.7956  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             88        0.1825     0.8175    0.8175  Vector                     Pferde.pdf
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Where do hedgehogs live?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Wo leben Igel?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'Where do hedgehogs live?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Wo leben Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'Where do hedgehogs live?'
🟢 BM25                           BM25 retrieval returned 22 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        7.1285         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        5.3120         BM25                Fish.txt
   ⚪ BM25                                3        3.6922         BM25                Lions.pptx
   ⚪ BM25                                4        3.3358         BM25                Hedgehogs.pdf
   ⚪ BM25                                5        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                6        2.9300         BM25                Mealworm.pdf
   ⚪ BM25                                7        2.6113         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                                9        2.4929         BM25                Cats.md
   ⚪ BM25                               10        2.2591         BM25                Meerkats.md
   ⚪ BM25                               11        2.2516         BM25                Elephants.jpg
   ⚪ BM25                               12        2.2212         BM25                Cats.md
   ⚪ BM25                               13        2.0337         BM25                Apes.docx
   ⚪ BM25                               14        1.9879         BM25                Cats.md
   ⚪ BM25                               15        1.9731         BM25                Lions.pptx
   ⚪ BM25                               16        1.7989         BM25                Apes.docx
   ⚪ BM25                               17        1.7113         BM25                Fish.txt
   ⚪ BM25                               18        1.6954         BM25                Apes.docx
   ⚪ BM25                               19        1.6779         BM25                Hedgehogs.pdf
   ⚪ BM25                               20        1.5560         BM25                Cats.md
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='Where do hedgehogs live?'; hits={'BM25': 22, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Wo leben Igel?'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🔵 Graph                          Query: 'Where do hedgehogs live?'
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               2     2186.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               3     1369.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               4      725.0000              Graph          Fish.txt
   ⚪ Graph                               5      687.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               6      536.0000              Graph          Fish.txt
   ⚪ Graph                               7      528.0000              Graph          Fish.txt
   ⚪ Graph                               8      502.0000              Graph          Mealworm.pdf
   ⚪ Graph                               9      456.0000              Graph          Mealworm.pdf
   ⚪ Graph                              10      411.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              11      337.0000              Graph          Mealworm.pdf
   ⚪ Graph                              12      317.0000              Graph          Apes.docx
   ⚪ Graph                              13      296.0000              Graph          Fish.txt
   ⚪ Graph                              14      289.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              15      261.0000              Graph          Fish.txt
   ⚪ Graph                              16      201.0000              Graph          Cats.md
   ⚪ Graph                              17      183.0000              Graph          Mealworm.pdf
   ⚪ Graph                              18      179.0000              Graph          Mealworm.pdf
   ⚪ Graph                              19      177.0000              Graph          Cats.md
   ⚪ Graph                              20      158.0000              Graph          Apes.docx
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🔵 Regex                          Query: 'Where do hedgehogs live?'
🟢 Regex                          Regex retrieval returned 7 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ Regex                               1        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               2        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               3        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               4        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               5        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               6        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               7        1.0000         0         1                    Regex    Mealworm.pdf
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 7}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Wo leben Igel?'
🟢 Graph                          Graph retrieval returned 0 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Wo leben Igel?'
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=1 hits: {'vector': 88, 'bm25': 22, 'graph': 50, 'regex': 7}
   ⚪ KeywordActionSplitter          BM25 keyword query: 'hedgehog diet habitat distribution'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='hedgehog diet habitat distribution'
↳                                   staged='hedgehog diet habitat distribution'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='hedgehog diet habitat distribution'
↳                                   staged='Hedgehog-Diät Habitatverteilung'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25' language: en      query: 'hedgehog diet habitat distribution'
🔵 Retrieval Orchestration        retrievers='BM25' language: de      query: 'Hedgehog-Diät Habitatverteilung'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'hedgehog diet habitat distribution'
🟢 BM25                           BM25 retrieval returned 15 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        8.0581         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        7.3605         BM25                Hedgehogs.pdf
   ⚪ BM25                                3        4.2429         BM25                Hedgehogs.pdf
   ⚪ BM25                                4        3.5639         BM25                Mealworm.pdf
   ⚪ BM25                                5        3.4958         BM25                Apes.docx
   ⚪ BM25                                6        3.4623         BM25                Hedgehogs.pdf
   ⚪ BM25                                7        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        3.0847         BM25                Lions.pptx
   ⚪ BM25                                9        2.9300         BM25                Mealworm.pdf
   ⚪ BM25                               10        2.6122         BM25                Lions.pptx
   ⚪ BM25                               11        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                               12        2.4029         BM25                Fish.txt
   ⚪ BM25                               13        1.9496         BM25                Meerkats.md
   ⚪ BM25                               14        1.9432         BM25                Dogs.png
   ⚪ BM25                               15        1.4848         BM25                Fish.txt
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='hedgehog diet habitat distribution'; hits={'BM25': 15, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Hedgehog-Diät Habitatverteilung'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Hedgehog-Diät Habitatverteilung'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Retrieval Orchestration        language: en      local docs fetched vector=88 bm25=28 graph=60 regex=7
🔵 Retrieval Orchestration        language: en      web stage skipped (web_mode=local_only)
🔵 Retrieval Orchestration        language: en      merge candidates and build context
🔵 Merge                          Language-scoped RRF candidate pool languages=2 per_language={'en': 78, 'de': 10} interleaved=88/100
   ⚪ Merge                             Pos    RRFScore                            Retrievers  File
   ⚪ Merge                          ----------------------------------------------------------------------------------
   ⚪ Merge                               1      0.0635              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               2      0.0323              Vector      Graph         Kamele.txt
   ⚪ Merge                               3      0.0627              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               4      0.0313              Vector      Graph         Kamele.txt
   ⚪ Merge                               5      0.0618              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               6      0.0312              Vector      Graph         Pferde.pdf
   ⚪ Merge                               7      0.0614              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               8      0.0311              Vector      Graph         Pferde.pdf
   ⚪ Merge                               9      0.0612              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                              10      0.0310              Vector      Graph         Kamele.txt
   ⚪ Merge                              11      0.0602              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                              12      0.0306              Vector      Graph         Kamele.txt
   ⚪ Merge                              13      0.0595              Vector BM25 Graph Regex   Mealworm.pdf
   ⚪ Merge                              14      0.0303              Vector      Graph         Kamele.txt
   ⚪ Merge                              15      0.0430              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              16      0.0299              Vector      Graph         Pferde.pdf
   ⚪ Merge                              17      0.0416              Vector BM25 Graph         Lions.pptx
   ⚪ Merge                              18      0.0292              Vector      Graph         Kamele.txt
   ⚪ Merge                              19      0.0410              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              20      0.0290              Vector      Graph         Pferde.pdf
   ⚪ Merge                              21      0.0408              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              22      0.0405              Vector BM25 Graph         Mealworm.pdf
   ⚪ Merge                              23      0.0400              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              24      0.0399              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              25      0.0378              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              26      0.0375              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              27      0.0375              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              28      0.0369              Vector BM25 Graph         Elephants.jpg
   ⚪ Merge                              29      0.0366              Vector BM25 Graph         Lions.pptx
   ⚪ Merge                              30      0.0352              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              31      0.0342              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              32      0.0341              Vector BM25 Graph         Cats.md
   ⚪ Merge                              33      0.0334              Vector BM25 Graph         Cats.md
   ⚪ Merge                              34      0.0330              Vector BM25 Graph         Cats.md
   ⚪ Merge                              35      0.0299              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              36      0.0266              Vector      Graph         Apes.docx
   ⚪ Merge                              37      0.0264              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              38      0.0256              Vector BM25               Lions.pptx
   ⚪ Merge                              39      0.0247              Vector BM25               Cats.md
   ⚪ Merge                              40      0.0236              Vector      Graph         Cats.md
   ⚪ Merge                              41      0.0227              Vector BM25               Dogs.png
   ⚪ Merge                              42      0.0224              Vector BM25               Cats.md
   ⚪ Merge                              43      0.0223              Vector      Graph         Fish.txt
   ⚪ Merge                              44      0.0222              Vector      Graph         Fish.txt
   ⚪ Merge                              45      0.0213              Vector      Graph         Cats.md
   ⚪ Merge                              46      0.0210              Vector      Graph         Cats.md
   ⚪ Merge                              47      0.0209              Vector      Graph         Cats.md
   ⚪ Merge                              48      0.0207              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              49      0.0205              Vector      Graph         Meerkats.md
   ⚪ Merge                              50      0.0205              Vector      Graph         Dogs.png
   ⚪ Merge                              51      0.0200              Vector      Graph         Cats.md
   ⚪ Merge                              52      0.0197              Vector      Graph         Cats.md
   ⚪ Merge                              53      0.0196              Vector      Graph         Cats.md
   ⚪ Merge                              54      0.0193              Vector      Graph         Cats.md
   ⚪ Merge                              55      0.0193              Vector      Graph         Lions.pptx
   ⚪ Merge                              56      0.0187              Vector      Graph         Cats.md
   ⚪ Merge                              57      0.0184              Vector      Graph         Cats.md
   ⚪ Merge                              58      0.0181              Vector      Graph         Cats.md
   ⚪ Merge                              59      0.0180              Vector      Graph         Lions.pptx
   ⚪ Merge                              60      0.0176              Vector      Graph         Cats.md
   ⚪ Merge                              61      0.0176              Vector      Graph         Cats.md
   ⚪ Merge                              62      0.0175              Vector      Graph         Fish.txt
   ⚪ Merge                              63      0.0171              Vector      Graph         Cats.md
   ⚪ Merge                              64      0.0170              Vector      Graph         Cats.md
   ⚪ Merge                              65      0.0127              Vector                    Cats.md
   ⚪ Merge                              66      0.0119              Vector                    Cats.md
   ⚪ Merge                              67      0.0108              Vector                    LionsAndApes.xlsx
   ⚪ Merge                              68      0.0105              Vector                    Cats.md
   ⚪ Merge                              69      0.0103              Vector                    Dogs.png
   ⚪ Merge                              70      0.0101              Vector                    Cats.md
   ⚪ Merge                              71      0.0099              Vector                    Meerkats.md
   ⚪ Merge                              72      0.0098              Vector                    Cats.md
   ⚪ Merge                              73      0.0094              Vector                    Apes.docx
   ⚪ Merge                              74      0.0093              Vector                    Cats.md
   ⚪ Merge                              75      0.0093              Vector                    Meerkats.md
   ⚪ Merge                              76      0.0092              Vector                    Cats.md
   ⚪ Merge                              77      0.0091              Vector                    Cats.md
   ⚪ Merge                              78      0.0087              Vector                    Cats.md
   ⚪ Merge                              79      0.0085              Vector                    Meerkats.md
   ⚪ Merge                              80      0.0084              Vector                    Cats.md
   ⚪ Merge                              81      0.0081              Vector                    Cats.md
   ⚪ Merge                              82      0.0076              Vector                    Cats.md
   ⚪ Merge                              83      0.0075              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              84      0.0075              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              85      0.0074              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              86      0.0074              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              87      0.0073              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              88      0.0072              Vector                    BlazingFast_Workstation.md
🔵 ChunkDedup                     Removed 1 near-duplicate chunk(s) (threshold=0.85, include_web=on, kept 87)
🔵 Rerank                         Pre-rerank pool local=87 web=0 total=87 original_leg=off lang=en added[V/B/G/R]=0/0/0/0
🔵 Rerank                         Rerank query: 'What do hedgehogs eat?\nWhere do hedgehogs live?'
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='What do hedgehogs eat?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9984), 2:Mealworm.pdf (raw=0.6254), 3:Hedgehogs.pdf (raw=0.0726), 4:Hedgehogs.pdf (raw=0.0658), 5:Hedgehogs.pdf (raw=0.0286)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Was essen Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=de top5=[1:Kamele.txt (raw=0.0043), 2:Kamele.txt (raw=0.0014), 3:Kamele.txt (raw=0.0005), 4:Kamele.txt (raw=0.0002), 5:Pferde.pdf (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9984     0.5655     0.0244
🔵 Rerank summary                 de                      9     0.0043     0.0021     0.0007
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='Where do hedgehogs live?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9675), 2:Hedgehogs.pdf (raw=0.9603), 3:Hedgehogs.pdf (raw=0.3416), 4:Hedgehogs.pdf (raw=0.3023), 5:Hedgehogs.pdf
↳                                 (raw=0.0836)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Wo leben Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=de top5=[1:Pferde.pdf (raw=0.0005), 2:Kamele.txt (raw=0.0004), 3:Kamele.txt (raw=0.0002), 4:Kamele.txt (raw=0.0002), 5:Kamele.txt (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9675     0.7565     0.0357
🔵 Rerank summary                 de                      9     0.0005     0.0004     0.0002
🔵 Rerank                         Selected language=en by highest top raw reranker score=0.9984; top chunk='Hedgehogs.pdf'; passing 78 matching-language local candidates + 0 web candidates to chunk
↳                                 selection.
   ⚪ Rerank                            Pos    RawScore    AdjScore                Retrievers  File                                      Text
   ⚪ Rerank                         --------------------------------------------------------------------------------------------------------------
   ⚪ Rerank                              1      0.9984      1.0000  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their
   ⚪ Rerank                              2      0.9675      0.9691  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 hibernation in colder climate
   ⚪ Rerank                              3      0.9603      0.9619  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs a
   ⚪ Rerank                              4      0.6254      0.6264  Vector BM25 Graph Regex   Mealworm.pdf                              PDF page 2 mealworm biology and uses * l
   ⚪ Rerank                              5      0.3416      0.3422  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedg
   ⚪ Rerank                              6      0.3023      0.3028  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighb
   ⚪ Rerank                              7      0.0799      0.0800  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs
   ⚪ Rerank                              8      0.0258      0.0258  Vector BM25 Graph         Mealworm.pdf                              PDF page 1 mealworm husbandry facts * pr
   ⚪ Rerank                              9      0.0209      0.0209  Vector      Graph         Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test
   ⚪ Rerank                             10      0.0112      0.0112  Vector      Graph         Apes.docx                                 Orangutans are the only great apes found
   ⚪ Rerank                             11      0.0093      0.0093  Vector BM25 Graph         Elephants.jpg                             elephants large, long-lived mammals fami
   ⚪ Rerank                             12      0.0091      0.0091  Vector BM25 Graph         Meerkats.md                               meerkats: finding food meerkats dig thro
   ⚪ Rerank                             13      0.0075      0.0075  Vector BM25 Graph         Apes.docx                                 Gorillas are the largest living primates
   ⚪ Rerank                             14      0.0067      0.0067  Vector BM25 Graph         Apes.docx                                 Chimpanzees (Pan troglodytes) are found
   ⚪ Rerank                             15      0.0051      0.0051  Vector BM25 Graph         Fish.txt                                  ecological roles and importance fish are
   ⚪ Rerank                             16      0.0041      0.0041  Vector BM25 Graph         Meerkats.md                               meerkats are small members of the mongoo
   ⚪ Rerank                             17      0.0029      0.0029  Vector BM25 Graph         Lions.pptx                                Slide 3: Hunting and Diet Lions are coop
   ⚪ Rerank                             18      0.0021      0.0021  Vector BM25 Graph         Fish.txt                                   what fish are fish are a diverse group
   ⚪ Rerank                             19      0.0017      0.0017  Vector BM25               Lions.pptx                                Slide 1: Lions: The King of the Savanna
   ⚪ Rerank                             20      0.0014      0.0014  Vector BM25 Graph         Fish.txt                                  diversity: fish include jawless fishes (
   ⚪ Rerank                             21      0.0013      0.0013  Vector BM25 Graph         Lions.pptx                                Slide 4: Conservation Status Lions are c
   ⚪ Rerank                             22      0.0012      0.0012  Vector                    LionsAndApes.xlsx                         category detail value taxonomy scientifi
   ⚪ Rerank                             23      0.0010      0.0010  Vector                    Cats.md                                   - free feeding can lead to obesity. - pu
   ⚪ Rerank                             24      0.0008      0.0008  Vector BM25 Graph         Cats.md                                   cats have lived alongside humans for tho
   ⚪ Rerank                             25      0.0008      0.0008  Vector BM25 Graph         Apes.docx                                 Great apes (Hominidae) are the closest l
   ⚪ Rerank                             26      0.0008      0.0008  Vector BM25 Graph         Meerkats.md                               **are meerkats mammals?** yes. meerkats
   ⚪ Rerank                             27      0.0007      0.0007  Vector BM25               Dogs.png                                  tasks. understanding breed-specific ende
   ⚪ Rerank                             28      0.0007      0.0007  Vector                    Meerkats.md                               this reference points to an image outsid
   ⚪ Rerank                             29      0.0006      0.0006  Vector      Graph         Meerkats.md                               the following picture contains additiona
   ⚪ Rerank                             30      0.0006      0.0006  Vector                    Meerkats.md                               this second picture contains a different
   ⚪ Rerank                             31      0.0005      0.0005  Vector BM25 Graph         Cats.md                                   as placental mammals, cats give live bir
   ⚪ Rerank                             32      0.0005      0.0004  Vector      Graph         Cats.md                                   cats suffered during periods of supersti
   ⚪ Rerank                             33      0.0004      0.0004  Vector      Graph         Mealworm.pdf                              PDF page 3 Mealworm Classification Are m
   ⚪ Rerank                             34      0.0004      0.0004  Vector      Graph         Fish.txt                                  terminology explained cold-blooded: a co
   ⚪ Rerank                             35      0.0004      0.0004  Vector                    Dogs.png                                  , comprehensive text dogs dogs accompani
   ⚪ Rerank                             36      0.0004      0.0003  Vector      Graph         Cats.md                                   cats require: - taurine - arachidonic ac
   ⚪ Rerank                             37      0.0003      0.0003  Vector      Graph         Cats.md                                   - kingdom: animalia - phylum: chordata -
   ⚪ Rerank                             38      0.0003      0.0003  Vector                    Meerkats.md                               meerkats: lookout duty a meerkat sentry
   ⚪ Rerank                             39      0.0003      0.0003  Vector BM25 Graph         Apes.docx                                 All great ape species are either endange
   ⚪ Rerank                             40      0.0002      0.0002  Vector      Graph         Fish.txt                                  ectotherm: the preferred scientific term
   ⚪ Rerank                             41      0.0002      0.0002  Vector                    Cats.md                                   these breeds emerged without heavy human
   ⚪ Rerank                             42      0.0002      0.0002  Vector                    Cats.md                                   most adult cats are lactose intolerant.
   ⚪ Rerank                             43      0.0002      0.0002  Vector                    Cats.md                                   even well-fed cats hunt. the sequence: 1
   ⚪ Rerank                             44      0.0002      0.0001  Vector      Graph         Mealworm.pdf                              PDF page 2 Additional Mealworm Reference
   ⚪ Rerank                             45      0.0002      0.0001  Vector      Graph         Cats.md                                   cats were revered, often associated with
   ⚪ Rerank                             46      0.0002      0.0001  Vector      Graph         Dogs.png                                  impact dogs human well-being. despite ma
   ⚪ Rerank                             47      0.0001      0.0001  Vector                    Apes.docx                                 All great apes demonstrate remarkable co
   ⚪ Rerank                             48      0.0001      0.0001  Vector                    Cats.md                                   - climbing structures - scratching posts
   ⚪ Rerank                             49      0.0001      0.0001  Vector BM25               Cats.md                                   indoor cats often live 12–18 years; some
   ⚪ Rerank                             50      0.0001      0.0001  Vector                    Cats.md                                   a deep, structured exploration of domest
🔵 Rerank                         Reranking with bge-reranker returned 78 chunks
🔵 Chunk selection                Strategy 'DEFAULT' → ScoreRankedSelector
🔵 Score select                   logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)
🟣 Score select                         Logit [Sigmoid]       Thr      ΔProb  Retrievers                File                                      Text
🟣 Score select                   --------------------------------------------------------------------------------------------------------------------
🟣 Score select                    ✅    0.9984 [0.731]  (0.5000)    +0.2307  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their
🟣 Chunk content                  PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpillars, earthworms, slugs and snails. they may also eat eggs and fruit.
🟣 Score select                    ✅    0.9675 [0.725]  (0.5000)    +0.2246  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 hibernation in colder climate
🟣 Chunk content                  PDF page 2 hibernation in colder climates, reducing metabolic rate to conserve energy. Habitat and distribution Different hedgehog species occupy a wide range of
↳                                 habitats, from woodlands and grasslands to suburban gardens and agricultural edges. They are native to much of Europe, parts of Asia, and Africa, with species adapted
↳                                 to local climates. Hedgehogs favour environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can be hospitable when green
↳                                 spaces, hedges, and gardens are available, though fragmentation and human activity create new risks. Reproduction and life cycle Reproductive timing varies by species
↳                                 and climate. Males may roam widely to locate receptive females. After mating, females undergo a gestation period that typically ranges from about 30 to 40 days, de
🟣 Score select                    ✅    0.9603 [0.723]  (0.5000)    +0.2232  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs a
🟣 Chunk content                  PDF page 1 Hedgehog Overview Hedgehogs are small animals known for their distinctive coat of spines and compact, rounded bodies. Members of the family Erinaceidae
↳                                 occur across parts of Europe, Asia and Africa. Many are active after dusk. Picture created by the author The photograph above includes additional facts printed inside
↳                                 the image.
🟣 Score select                    ✅    0.6254 [0.651]  (0.5000)    +0.1514  Vector BM25 Graph Regex   Mealworm.pdf                              PDF page 2 mealworm biology and uses * l
🟣 Chunk content                  PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beetle * birds reptiles fish and hedgehogs eat mealworms * darkling beetles produce the next
↳                                 generation * mealworms can recycle agricultural byproducts * larval stage may last several months
🟣 Score select                    ✅    0.3416 [0.585]  (0.5000)    +0.0846  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedg
🟣 Chunk content                  PDF page 3 Conservation and threats Hedgehog populations face multiple pressures in many regions. Habitat loss and fragmentation reduce available shelter and nesting
↳                                 sites. Road mortality is a significant cause of death in suburban and rural areas, and garden hazards such as netting, open drains, and bonfires pose additional
↳                                 risks. In some areas, invasive species and disease also contribute to declines. Conservation efforts focus on habitat connectivity, safe garden practices, and public
↳                                 education. Monitoring programs and rescue centres support rehabilitation and data collection. Human interaction and care considerations Hedgehogs have become popular
↳                                 as exotic pets in some regions, which raises welfare and legal considerations. Responsible care requires appropriate housing that allows natural behaviours,
↳                                 temperature regulation to prevent inappropriate torpor, and veterinary oversight for parasites and common ailments. Wild hedgeh
🟣 Score select                    ✅    0.3023 [0.575]  (0.5000)    +0.0750  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighb
🟣 Chunk content                  PDF page 3 hedgehogs move between neighbouring spaces. Cultural and scientific significance Hedgehogs occupy a notable place in folklore and culture, often
↳                                 symbolizing resourcefulness and protection due to their spiny armour. Scientists study their behavioural ecology, hibernation physiology, and responses to
↳                                 urbanization. Observations by local communities can help document where hedgehogs occur and inform conservation strategies.
🟣 Score select                   ⬆✅    0.2325+[0.558]  (0.5000)    +0.0579  Vector BM25 Graph         Elephants.jpg                             elephants large, long-lived mammals fami
🟣 Chunk content                  elephants large, long-lived mammals family elephantidae, represented today three living species: african bush elephant, african forest elephant, asian elephant.
↳                                 evolved order proboscidea distinguished prehensile trunk, tusks (modified incisors), large ear flaps, pillar-like legs, thick, sensitive skin. adult african bush
↳                                 elephants weigh 6,000 kg reach lengths 5-7 meters; asian elephants generally smaller. elephants herbivores feed grasses, leaves, bark, fruit; adult may spend 18 hours
↳                                 day feeding consume hundreds kilograms plant matter daily. elephant social systems complex typically matriarchal: female groups led older matriarch include related
↳                                 females calves, mature males often live solitarily loose bachelor groups. reproduction slow: gestation lasts 22 months, females usually give birth single calf every
↳                                 4-6 years; calves depend maternal allomaternal care several years. elephants communicate using touch, visual signals, chemical cues, vocalizations, low-frequency
↳                                 infrasound seismic signal
🟣 Score select                   ⬆✅    0.2243+[0.556]  (0.5000)    +0.0559  Vector                    LionsAndApes.xlsx                         category detail value taxonomy scientifi
🟣 Chunk content                  category detail value taxonomy scientific name panthera leo taxonomy family felidae taxonomy order carnivora physical male weight (kg) 150-250 physical female weight
↳                                 (kg) 120-180 physical body length (cm) 170-250 physical top speed (km/h) 80 physical lifespan (years wild) 10-14 physical lifespan (years captive) 20-25 social group
↳                                 name pride social pride size 5-30 individuals social territory size (km2) 20-400 reproduction gestation (days) 110 reproduction litter size 1-4 cubs reproduction cub
↳                                 weight birth (kg) 1.5 reproduction weaning age (months) 6-7 conservation iucn status vulnerable conservation wild population < 25,000 conservation population trend
↳                                 decreasing conservation decline 21 years (%) 43
🟣 Score select                    ✅    0.0799 [0.520]  (0.5000)    +0.0200  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs
🟣 Chunk content                  PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized for protection. Their most notable feature is the spiny coat: modified hairs called quills that
↳                                 are stiff, hollow, and sharp at the tip. Quills are not barbed like porcupine quills but are effective deterrents because hedgehogs can roll into a tight ball,
↳                                 exposing only spines to a predator. Underneath the spines, hedgehogs possess a dense layer of fur and a well-muscled back that supports curling. Internally, hedgehogs
↳                                 have a compact skeleton and a relatively high metabolic rate for their size. Sensory adaptations include a keen sense of smell and hearing; vision is adapted for low-
↳                                 light conditions rather than acute daytime sight. Behaviour and social life Hedgehogs are primarily soli
🟣 Score select                    ✅    0.0258 [0.506]  (0.5000)    +0.0064  Vector BM25 Graph         Mealworm.pdf                              PDF page 1 mealworm husbandry facts * pr
🟣 Chunk content                  PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and oats * moisture source: carrot or potato slices * best growth temperature: 24-27 c * overcrowding
↳                                 increases stress and mortality * larvae are rich in protein and fat
🟣 Score select                    ✅    0.0209 [0.505]  (0.5000)    +0.0052  Vector      Graph         Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test
🟣 Chunk content                  PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG and OCR test corpus. Mealworms are the larval form of a darkling beetle. They are used as feed
↳                                 for birds, chickens, reptiles, amphibians, fish and small mammals. Common foods include wheat bran, oats and cereal products. Moisture can be supplied using carrots,
↳                                 apples or potatoes. The life cycle contains egg, larva, pupa and adult beetle stages. Breeders often maintain temperatures around 24 to 27 degrees Celsius. Mealworms
↳                                 are investigated as a sustainable protein source and can consume certain agricultural byproducts. Researchers may measure growth rate, mortality, reproduction, feed
↳                                 conversion efficiency and development time.
🟣 Score select                    ✅    0.0112 [0.503]  (0.5000)    +0.0028  Vector      Graph         Apes.docx                                 Orangutans are the only great apes found
🟣 Chunk content                  Orangutans are the only great apes found in Asia, inhabiting the rainforests of Borneo and Sumatra. They are the most arboreal of the great apes, spending most of
↳                                 their time in trees. Orangutans are largely solitary and have the longest interbirth interval of any mammal at 6-9 years. Both Bornean and Sumatran species are
↳                                 critically endangered due to deforestation for palm oil plantations. [section: Great Apes: Our Closest Relatives > Orangutans]
🟣 Score select                    ✅    0.0091 [0.502]  (0.5000)    +0.0023  Vector BM25 Graph         Meerkats.md                               meerkats: finding food meerkats dig thro
🟣 Chunk content                  meerkats: finding food meerkats dig through sand and soil with strong claws. they eat beetles, termites, larvae, and other insects. they also eat spiders, scorpions,
↳                                 and small vertebrates. adults help young meerkats learn how to handle prey. [section: Meerkats: a small desert mammal > Field observation card B]
🟣 Score select                    ✅    0.0075 [0.502]  (0.5000)    +0.0019  Vector BM25 Graph         Apes.docx                                 Gorillas are the largest living primates
🟣 Chunk content                  Gorillas are the largest living primates, with males weighing up to 200 kg. They live in groups led by a dominant silverback male. Gorillas are predominantly
↳                                 herbivorous, feeding on leaves, stems, and fruit. Mountain gorillas (Gorilla beringei beringei) are critically endangered with fewer than 1,000 individuals remaining
↳                                 in the wild. Eastern lowland gorillas inhabit the tropical forests of the Democratic Republic of Congo. [section: Great Apes: Our Closest Relatives > Gorillas]
🟣 Score select                    ✅    0.0067 [0.502]  (0.5000)    +0.0017  Vector BM25 Graph         Apes.docx                                 Chimpanzees (Pan troglodytes) are found
🟣 Chunk content                  Chimpanzees (Pan troglodytes) are found across equatorial Africa. They are our closest living relatives, sharing approximately 98.7% of our DNA. Chimps live in
↳                                 communities of 20-150 individuals with complex hierarchies. They are skilled tool users, employing sticks to extract termites and stones to crack nuts. Chimpanzees
↳                                 communicate through vocalizations, gestures, and facial expressions. [section: Great Apes: Our Closest Relatives > Chimpanzees]
🟣 Score select                    ✅    0.0051 [0.501]  (0.5000)    +0.0013  Vector BM25 Graph         Fish.txt                                  ecological roles and importance fish are
🟣 Chunk content                  ecological roles and importance fish are central to aquatic food webs: they act as primary consumers, predators, and prey for birds, mammals, and other fish. they
↳                                 influence nutrient cycling, help maintain habitat structure (for example, grazing herbivorous fish on reefs), and support complex ecological interactions. human
↳                                 societies rely on fish for food, livelihoods, cultural practices, and recreation, and fisheries and aquaculture are major global industries. overfishing, habitat
↳                                 loss, pollution, and climate change threaten many fish populations and the ecosystems they support. terminology explained cold-blooded: a common everyday phrase
↳                                 meaning an animal whose body temperature varies with the environment; widely used but scientifically imprecise. ectotherm: the preferred scientific term for animals
↳                                 that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles, and many invertebrates. poikilotherm: a term
↳                                 describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0041 [0.501]  (0.5000)    +0.0010  Vector BM25 Graph         Meerkats.md                               meerkats are small members of the mongoo
🟣 Chunk content                  meerkats are small members of the mongoose family. their scientific name is suricata suricatta. they live in dry, open regions of southern africa, including the
↳                                 kalahari. a group of meerkats is often called a mob. group members cooperate in raising young and maintaining underground burrows. the burrows provide shelter from
↳                                 extreme temperatures and a place to sleep at night. meerkats have slender bodies, dark patches around their eyes, and long tails. they are active during the day and
↳                                 frequently warm themselves in the morning sun before leaving the burrow. [section: meerkats: a small desert mammal > habitat and family life]
🟣 Score select                    ✅    0.0029 [0.501]  (0.5000)    +0.0007  Vector BM25 Graph         Lions.pptx                                Slide 3: Hunting and Diet Lions are coop
🟣 Chunk content                  Slide 3: Hunting and Diet Lions are cooperative hunters, working together to bring down large prey such as zebra, wildebeest, and buffalo. Females do most of the
↳                                 hunting, typically at night. A lion can consume up to 30 kg of meat in a single feeding. They spend 16-20 hours per day resting and sleeping.
🟣 Score select                    ✅    0.0021 [0.501]  (0.5000)    +0.0005  Vector BM25 Graph         Fish.txt                                   what fish are fish are a diverse group
🟣 Chunk content                   what fish are fish are a diverse group of aquatic vertebrates that live in freshwater and marine environments worldwide. they range from tiny species a few
↳                                 centimeters long to giants like whale sharks that reach many meters. most fish have gills for extracting oxygen from water, fins for locomotion and balance, and
↳                                 bodies adapted to life in a fluid medium. fish occupy nearly every aquatic habitat, from shallow coastal reefs to the deepest ocean trenches. fish live in rivers,
↳                                 lakes and the sea. key biological features respiration: most fish breathe using gills that extract dissolved oxygen from water; some species supplement with
↳                                 air-breathing adaptations. locomotion: fins and streamlined bodies reduce drag and allow efficient swimming; different fin shapes reflect different lifestyles (burst
↳                                 swimmers, maneuverable reef dwellers, bottom-dwellers). senses: many fish have well-developed senses—vision, smell, lateral line systems that detect water movement,
↳                                 and in some species electroreception. diversity: fish include jawless fishes (lampreys, hagfish
🟣 Score select                    ✅    0.0017 [0.500]  (0.5000)    +0.0004  Vector BM25               Lions.pptx                                Slide 1: Lions: The King of the Savanna
🟣 Chunk content                  Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the only truly social cats, living in groups called prides. A typical pride consists of 5-15 related
↳                                 females, their cubs, and 1-3 resident males. Lions are apex predators found primarily in sub-Saharan Africa.
🟣 Score select                    ✅    0.0014 [0.500]  (0.5000)    +0.0003  Vector BM25 Graph         Fish.txt                                  diversity: fish include jawless fishes (
🟣 Chunk content                  diversity: fish include jawless fishes (lampreys, hagfish), cartilaginous fishes (sharks, rays), and bony fishes (the largest group, including most familiar species).
↳                                 physiology and temperature regulation fish generally do not generate large amounts of internal heat to maintain a constant body temperature. instead, their body
↳                                 temperature tends to follow the surrounding water temperature, so they are described as ectothermic or cold-blooded. scientists prefer the term ectotherm because
↳                                 “cold-blooded” is imprecise and has been deprecated in formal usage. some fish (for example certain tunas and sharks) have evolved partial endothermy or regional
↳                                 warming that lets them keep parts of their bodies warmer than the surrounding water, but these are exceptions rather than the rule. reproduction and life cycles fish
↳                                 reproductive strategies are highly varied: many broadcast spawn, releasing eggs and sperm into the water where fertilization occurs externally. others show internal
↳                                 fertilization and give birth to live young or lay fertilized eggs in nests. parental care ranges from none to
🟣 Score select                    ✅    0.0013 [0.500]  (0.5000)    +0.0003  Vector BM25 Graph         Lions.pptx                                Slide 4: Conservation Status Lions are c
🟣 Chunk content                  Slide 4: Conservation Status Lions are classified as Vulnerable by the IUCN. The wild population has declined by approximately 43% over the past 21 years. Fewer than
↳                                 25,000 lions remain in Africa. Major threats include habitat loss, human-wildlife conflict, and poaching. Conservation programs focus on protected areas and
↳                                 community-based management.
🟣 Score select                    ✅    0.0010 [0.500]  (0.5000)    +0.0003  Vector                    Cats.md                                   - free feeding can lead to obesity. - pu
🟣 Chunk content                  - free feeding can lead to obesity. - puzzle feeders encourage natural foraging behavior. - small, frequent meals mimic natural hunting patterns. [section: the
↳                                 comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies]
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Cats.md                                   cats have lived alongside humans for tho
🟣 Chunk content                  cats have lived alongside humans for thousands of years, yet they remain enigmatically independent. unlike dogs, whose domestication involved deliberate human
↳                                 selection, cats largely self-domesticated, drifting toward human settlements to hunt rodents. over time, a mutually beneficial relationship emerged: humans gained
↳                                 pest control, and cats gained reliable food sources and shelter. this document explores cats from biological, behavioral, cultural, and historical perspectives. it is
↳                                 intentionally long, varied, and information-dense to support retrieval-augmented generation experiments. [section: the comprehensive feline compendium > 1.
↳                                 introduction]
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Apes.docx                                 Great apes (Hominidae) are the closest l
🟣 Chunk content                  Great apes (Hominidae) are the closest living relatives to humans, sharing up to 98.7% of our DNA. The family includes gorillas, chimpanzees, bonobos, and orangutans.
↳                                 All great apes are highly intelligent, use tools, and exhibit complex social behaviors. [section: Great Apes: Our Closest Relatives]
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Meerkats.md                               **are meerkats mammals?** yes. meerkats
🟣 Chunk content                  **are meerkats mammals?** yes. meerkats are mammals; they belong to the mammalia class, produce milk to feed their young, and give birth to live offspring. [section:
↳                                 meerkats: a small desert mammal]
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  Vector BM25               Dogs.png                                  tasks. understanding breed-specific ende
🟣 Chunk content                  tasks. understanding breed-specific endencies essential training, welfare, responsible ownership. communication among dogs multimodal. rely body posture, tail posi-
↳                                 ion, ear orientation, vocalizations, scent marking convey emotional states intentions. wagging tail universally signal friendliness; speed, height, direction wag
↳                                 carry meaning. play bows invite social inter- action, stiff posture direct staring may indicate tension challenge. dogs also use subtle calming signals—such lip
↳                                 licking, yawning, turning head away—to diffuse conflict express discomfort. nutrition plays significant role canine health. dogs often described carnivores,
↳                                 accurately classified facultative carnivores omnivorous scavengers. digest variety plant-based foods, though nutritional needs differ humans. essential amino acids,
↳                                 appropriate fat ratios, micronutrients like taurine vitamin must balanced carefully. poor nutrition lead developmental issues, skin disorders, metabolic diseases.
↳                                 conversely, high-quality diets tailored life stage activity level support longevity vitality. modern veterinary science dramatically improved can
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  Vector                    Meerkats.md                               this reference points to an image outsid
🟣 Chunk content                  this reference points to an image outside both the project and doc_dir. ingestion should issue an orange warning and must not extract its text. with debug level 3000
↳                                 enabled, the rejection should also be logged.![excluded external meerkat card](../../rag-lcc-meerkatfixture/meerkats-outside.png) [section: meerkats: a small desert
↳                                 mammal > outside-project image: deliberately excluded]
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0002  Vector      Graph         Meerkats.md                               the following picture contains additiona
🟣 Chunk content                  the following picture contains additional searchable information that is not repeated in the surrounding markdown text.![meerkat field observation card
↳                                 a](../testdocsrefpics/meerkats-observation-a.png) [section: meerkats: a small desert mammal > field observation card a]
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0001  Vector                    Meerkats.md                               this second picture contains a different
🟣 Chunk content                  this second picture contains a different set of facts. it should be indexed as separate picture evidence.![meerkat field observation card
↳                                 b](../testdocsrefpics/meerkats-observation-b.png) [section: meerkats: a small desert mammal > field observation card b]
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  Vector BM25 Graph         Cats.md                                   as placental mammals, cats give live bir
🟣 Chunk content                  as placental mammals, cats give live birth and nurse their young with milk produced by their mammary glands. key reproductive characteristics include: - **gestation
↳                                 period**: pregnancy lasts approximately 63 to 67 days. - **litter size**: a typical litter contains 3 to 5 kittens. - **nursing and weaning**: kittens are born blind
↳                                 and deaf, relying entirely on their mother's milk for the first 3 to 4 weeks. they are typically fully weaned by 8 to 10 weeks of age. - **sexual maturity**: female
↳                                 cats (queens) can go into heat and begin breeding as early as 4 to 6 months of age. as induced ovulators, they are highly prolific and can produce multiple litters a
↳                                 year if not spayed. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and development]
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   cats suffered during periods of supersti
🟣 Chunk content                  cats suffered during periods of superstition, especially black cats. ironically, their persecution contributed to rodent population growth and may have worsened
↳                                 plague outbreaks. [section: the comprehensive feline compendium > 6. cats in human culture > 6.2 medieval europe]
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Mealworm.pdf                              PDF page 3 Mealworm Classification Are m
🟣 Chunk content                  PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworms are insects, not mammals. They are the larval form of darkling beetles (order Coleoptera), and
↳                                 have an insect life cycle: egg, larva, pupa, and adult beetle.
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Fish.txt                                  terminology explained cold-blooded: a co
🟣 Chunk content                  terminology explained cold-blooded: a common everyday phrase meaning an animal whose body temperature varies with the environment; widely used but scientifically
↳                                 imprecise. ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish,
↳                                 amphibians, reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably
↳                                 with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector                    Dogs.png                                  , comprehensive text dogs dogs accompani
🟣 Chunk content                  , comprehensive text dogs dogs accompanied humans tens thousands years, evolving ancient wolves one diverse behaviorally complex species planet. domestication
↳                                 believed begun early wolves started scavenging near human settlements, gradually forming mutually beneficial relationship. time, selective pressures—both natural
↳                                 human-driven—shaped dogs companions, workers, guardians, hunters. today, domestic dog (canis lupus familiaris) displays morphological variation mammal, ranging tiny
↳                                 chihuahua towering irish wolfhound. one fascinating aspects dogs social cognition. research shows dogs unusually attuned human communication cues: interpret pointing
↳                                 gestures, follow gaze direction, distinguish differ- ent tones voice. unlike wolves, dogs tend look back humans faced unsolvable task, suggesting deep-rooted
↳                                 expectation cooperation. ability read human behavior merely learned; even young puppies minimal human exposure show sensitivity social cues, indicating genetic
↳                                 foundation shaped domestication. dogs also possess extraordinary sense smell. olfactory system contains 300 million scent receptors
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   cats require: - taurine - arachidonic ac
🟣 Chunk content                  cats require: - taurine - arachidonic acid - preformed vitamin a - high protein intake [section: the comprehensive feline compendium > 7. nutrition and feeding
↳                                 behavior > 7.1 obligate carnivores]
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   - kingdom: animalia - phylum: chordata -
🟣 Chunk content                  - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - order: carnivora - family: felidae - genus: felis - species: felis catus [section: the
↳                                 comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific classification]
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector                    Meerkats.md                               meerkats: lookout duty a meerkat sentry
🟣 Chunk content                  meerkats: lookout duty a meerkat sentry stands upright on a raised lookout. the sentry watches for predators while the mob forages. alarm calls warn the group about
↳                                 approaching danger. other meerkats can then retreat into nearby burrows. [section: Meerkats: a small desert mammal > Field observation card A]
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector BM25 Graph         Apes.docx                                 All great ape species are either endange
🟣 Chunk content                  All great ape species are either endangered or critically endangered. The primary threats are habitat destruction, bushmeat hunting, and disease. Ebola outbreaks have
↳                                 killed thousands of gorillas and chimpanzees. Conservation efforts include habitat protection, anti-poaching patrols, and ecotourism programs that provide economic
↳                                 incentives for local communities. [section: Great Apes: Our Closest Relatives > Conservation]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  Vector      Graph         Fish.txt                                  ectotherm: the preferred scientific term
🟣 Chunk content                  ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles,
↳                                 and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in
↳                                 ecological contexts.
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  Vector                    Cats.md                                   these breeds emerged without heavy human
🟣 Chunk content                  these breeds emerged without heavy human intervention: - maine coon - norwegian forest cat - siberian - turkish van [section: the comprehensive feline compendium > 5.
↳                                 breeds and genetic diversity > 5.1 natural breeds]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   most adult cats are lactose intolerant.
🟣 Chunk content                  most adult cats are lactose intolerant. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.3 “milk is good for cats.”]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   even well-fed cats hunt. the sequence: 1
🟣 Chunk content                  even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4. pounce 5. kill 6. consume (or present as a “gift”) [section: the comprehensive feline compendium
↳                                 > 7. nutrition and feeding behavior > 7.2 hunting instincts]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Mealworm.pdf                              PDF page 2 Additional Mealworm Reference
🟣 Chunk content                  PDF page 2 Additional Mealworm Reference Data The OCR images contain unique facts not fully repeated in the PDF text. Retrieval and grounding systems should be able
↳                                 to associate answers with either document text or image OCR output.
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats were revered, often associated with
🟣 Chunk content                  cats were revered, often associated with: - bastet (goddess of protection) - fertility - household safety [section: the comprehensive feline compendium > 6. cats in
↳                                 human culture > 6.1 ancient egypt]
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Dogs.png                                  impact dogs human well-being. despite ma
🟣 Chunk content                  impact dogs human well-being. despite many strengths, dogs also face challenges modern society. behavioral issues often arise insufficient socialization, lack mental
↳                                 stimulation, misunderstanding canine needs. many dogs require structured routines, clear communication, opportunities physical cognitive enrichment. ethical concerns
↳                                 also surround breeding practices, particularly aesthetic traits compromise health. responsible breeding prioritizes genetic diversity, temperament, long-term welfare
↳                                 appearance. culturally, dogs occupy wide range symbolic roles. societies, revered protectors spiritual guides; others, working animals essential agriculture hunting.
↳                                 literature mythology frequently portray dogs loyal companions, guardians underworld, embodiments cour- age. cultural diversity reflects adaptability dogs depth
↳                                 integration human life. research continues, understanding canine cognition, emotion, welfare grows nuanced. dogs simply domesticated wolves; species shaped millennia
↳                                 co-evolution humans. abilities, needs, behaviors reflect complex interplay biology, environment, social learning. whether serving working partners beloved companions,
↳                                 dogs remain one
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Apes.docx                                 All great apes demonstrate remarkable co
🟣 Chunk content                  All great apes demonstrate remarkable cognitive abilities including self-recognition in mirrors, problem-solving, planning for the future, and cultural transmission
↳                                 of learned behaviors. Captive apes have been taught sign language and can communicate using hundreds of symbols. In the wild, different populations develop distinct
↳                                 tool-use traditions passed from generation to generation, constituting primate cultures. [section: Great Apes: Our Closest Relatives > Intelligence and Tool Use]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - climbing structures - scratching posts
🟣 Chunk content                  - climbing structures - scratching posts - window perches [section: the comprehensive feline compendium > 9. environmental enrichment > 9.1 physical enrichment]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25               Cats.md                                   indoor cats often live 12–18 years; some
🟣 Chunk content                  indoor cats often live 12–18 years; some exceed 20. [section: the comprehensive feline compendium > 8. health and lifespan > 8.3 lifespan]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   a deep, structured exploration of domest
🟣 Chunk content                  a deep, structured exploration of domestic cats (felis catus) [section: the comprehensive feline compendium]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25               Cats.md                                   outdoor access: - pros: exercise, stimul
🟣 Chunk content                  outdoor access: - pros: exercise, stimulation - cons: predation, traffic, disease, shorter lifespan indoor-only cats require more enrichment but live longer.
↳                                 [section: the comprehensive feline compendium > 10. ethical considerations > 10.1 outdoor vs. indoor debate]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25 Graph         Cats.md                                   cats are often described as solitary, bu
🟣 Chunk content                  cats are often described as solitary, but this is an oversimplification. they are socially flexible: - they can live alone. - they can form colonies around abundant
↳                                 resources. - they recognize individual humans and other cats. [section: the comprehensive feline compendium > 4. behavior and social structure > 4.1 solitary yet
↳                                 social]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   they have a righting reflex, but falls f
🟣 Chunk content                  they have a righting reflex, but falls from low heights can be dangerous. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.2 “cats
↳                                 always land on their feet.”]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   free-roaming cats are estimated to kill
🟣 Chunk content                  free-roaming cats are estimated to kill billions of birds and small mammals annually. this is a major ecological concern. [section: the comprehensive feline
↳                                 compendium > 10. ethical considerations > 10.3 wildlife impact]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   whiskers are deeply rooted sensory hairs
🟣 Chunk content                  whiskers are deeply rooted sensory hairs that detect: - airflow changes. - object proximity. - spatial boundaries. [section: the comprehensive feline compendium > 3.
↳                                 anatomy and physiology > 3.3 whiskers (vibrissae)]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - puzzle toys - training sessions - nove
🟣 Chunk content                  - puzzle toys - training sessions - novel objects [section: the comprehensive feline compendium > 9. environmental enrichment > 9.2 cognitive enrichment]
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   spaying/neutering is essential to reduce
🟣 Chunk content                  spaying/neutering is essential to reduce: - stray populations - shelter overcrowding - wildlife predation [section: the comprehensive feline compendium > 10. ethical
↳                                 considerations > 10.2 cat overpopulation]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gest
🟣 Chunk content                  Slide 5: Lion Cubs and Reproduction Gestation lasts about 110 days, producing litters of 1-4 cubs. Cubs are born blind and weigh about 1.5 kg. They are weaned at 6-7
↳                                 months but may stay with the pride for up to 3 years. Cub mortality is high, with only about 50% surviving the first year due to predation and infanticide.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Lions.pptx                                Slide 2: Physical Characteristics Male l
🟣 Chunk content                  Slide 2: Physical Characteristics Male lions weigh between 150-250 kg and are distinguished by their iconic mane. Females are smaller at 120-180 kg but are the
↳                                 primary hunters. Lions can reach speeds of up to 80 km/h in short bursts and have retractable claws. Their roar can be heard from 8 km away.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats dominate digital culture: - memes (
🟣 Chunk content                  cats dominate digital culture: - memes (“i can has cheezburger?”) - viral videos - social media influencers (e.g., grumpy cat) [section: the comprehensive feline
↳                                 compendium > 6. cats in human culture > 6.3 modern internet culture]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats are crepuscular hunters with: - a h
🟣 Chunk content                  cats are crepuscular hunters with: - a high density of rod photoreceptors. - a reflective layer behind the retina (tapetum lucidum). - excellent motion detection. -
↳                                 limited color perception compared to humans. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.1 vision]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats are complex, adaptable, and endless
🟣 Chunk content                  cats are complex, adaptable, and endlessly fascinating creatures. their biology, behavior, and cultural significance make them ideal subjects for rag testing: rich
↳                                 terminology, overlapping concepts, and nuanced distinctions. [section: the comprehensive feline compendium > 12. conclusion]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats can detect frequencies up to ~64 kh
🟣 Chunk content                  cats can detect frequencies up to ~64 khz, far beyond human capability. this allows them to: - locate small prey. - detect ultrasonic vocalizations of rodents. -
↳                                 respond to subtle environmental cues. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.2 hearing]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats were not bred for specific tasks ea
🟣 Chunk content                  cats were not bred for specific tasks early on. instead: - they approached human settlements voluntarily. - humans tolerated them because they reduced rodent
↳                                 populations. - over generations, cats became more tolerant of human proximity. [section: the comprehensive feline compendium > 2. taxonomy and evolutionary background
↳                                 > 2.3 self-domestication]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - human interaction - multi-cat househol
🟣 Chunk content                  - human interaction - multi-cat households (when compatible) [section: the comprehensive feline compendium > 9. environmental enrichment > 9.3 social enrichment]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats communicate through: - vocalization
🟣 Chunk content                  cats communicate through: - vocalizations: meows, chirps, trills, growls, hisses. - body language: tail position, ear orientation, pupil dilation. - scent marking:
↳                                 glands on cheeks, paws, and tail base. [section: the comprehensive feline compendium > 4. behavior and social structure > 4.2 communication]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   kittens engage in: - stalking. - pouncin
🟣 Chunk content                  kittens engage in: - stalking. - pouncing. - wrestling. - chasing. these behaviors refine hunting skills and social boundaries. [section: the comprehensive feline
↳                                 compendium > 4. behavior and social structure > 4.3 play behavior]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - dental disease - kidney disease - hype
🟣 Chunk content                  - dental disease - kidney disease - hyperthyroidism - diabetes - obesity [section: the comprehensive feline compendium > 8. health and lifespan > 8.1 common health
↳                                 issues]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   the mechanism of purring is still debate
🟣 Chunk content                  the mechanism of purring is still debated. theories include: - neural oscillation of the laryngeal muscles. - a self-soothing mechanism. - a communication signal for
↳                                 safety and contentment. - a healing mechanism: purr frequencies (25–150 hz) may stimulate tissue repair. [section: the comprehensive feline compendium > 3. anatomy
↳                                 and physiology > 3.4 purring]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - regular veterinary checkups - vaccinat
🟣 Chunk content                  - regular veterinary checkups - vaccinations - parasite control - dental hygiene [section: the comprehensive feline compendium > 8. health and lifespan > 8.2
↳                                 preventive care]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats form strong bonds but express affec
🟣 Chunk content                  cats form strong bonds but express affection differently from dogs. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.1 “cats are
↳                                 aloof.”]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Fish.txt                                  poikilotherm: a term describing organism
🟣 Chunk content                  poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **os support**: certified for ubuntu 2
🟣 Chunk content                  - **os support**: certified for ubuntu 22.04 lts and windows 11 pro for workstations. - **pre-installed stack**: ships optionally with a fully configured ai stack,
↳                                 including cuda 12, pytorch, docker, and pre-configured python environments tuned for rag (retrieval-augmented generation) pipeline development. [section: blazingfast
↳                                 workstation technical specifications > software ecosystem]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **processors**: dual enterprise platin
🟣 Chunk content                  - **processors**: dual enterprise platinum 8500-series processors. providing up to 120 physical cores (240 threads) per system. base clock speed is 2.8 ghz, with
↳                                 single-core turbo frequencies up to 4.6 ghz. - **memory**: supports up to 2 tb of error-correcting code (ecc) ddr5 ram running at 4800 mhz across 16 dimm slots. the
↳                                 high-bandwidth memory architecture is optimized for loading large vector databases and llm context windows entirely into ram. [section: blazingfast workstation
↳                                 technical specifications > core compute architecture]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **storage subsystem**: 8x 4tb nvme u.2
🟣 Chunk content                  - **storage subsystem**: 8x 4tb nvme u.2 pcie gen 5 ssds, configured by default in raid 10 for a total of 16tb of redundant, ultra-fast local storage. delivers
↳                                 sequential read speeds up to 28,000 mb/s and extremely low latency for database lookups. - **networking**: integrated dual 100gbe sfp28 network interfaces for
↳                                 high-throughput cluster environments, alongside an independent out-of-band management interface (ipmi). - **expansion**: 6x pcie gen 5 x16 slots, providing sufficient
↳                                 lanes for multiple accelerator cards, dedicated hardware raid controllers, or additional network interface cards (nics). [section: blazingfast workstation technical
↳                                 specifications > storage and i/o]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **graphics**: accommodates up to quad-
🟣 Chunk content                  - **graphics**: accommodates up to quad-datacenter rtx 6000 ada generation gpus. with 48gb vram per gpu (192gb total), the system can easily support distributed
↳                                 inference, fine-tuning of 70b+ parameter language models, and hardware-accelerated document classification. - **tensor cores**: embedded fourth-generation tensor
↳                                 cores drastically reduce processing times for matrix multiplication, a core requirement for embedding generation. [section: blazingfast workstation technical
↳                                 specifications > hardware acceleration and ai]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **power delivery**: dual 2000w redunda
🟣 Chunk content                  - **power delivery**: dual 2000w redundant titanium-rated power supplies (n+1 configuration). requires a 200v-240v circuit due to the massive power draw at full
↳                                 compute load. - **thermals**: a specialized closed-loop liquid cooling system ensures both gpus and cpus remain below 70°c even under sustained 24/7 workloads,
↳                                 preventing thermal throttling. [section: blazingfast workstation technical specifications > power and thermal management]
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                the blazingfast workstation is an enterp
🟣 Chunk content                  the blazingfast workstation is an enterprise-grade computing system engineered specifically for data science, artificial intelligence (ai) model training, advanced
↳                                 scientific simulations, and hybrid vector retrieval workloads. [section: blazingfast workstation technical specifications]
🔵 Strategy: default              78 chunks selected after thresholding  0.5000  single-chunk boost ×1.25
🔵 Chunk selector: Score          Ranked     Selected 50 chunks.
🔵 Selected                       50 chunks selected
   ⚪ Selected                        #   Score [Sigmoid]  File                                      Text
   ⚪ Selected                       --------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Selected                        1    1.0000 [0.731]  Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpi
   ⚪ Selected                        2    0.9691 [0.725]  Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metabolic rate to
   ⚪ Selected                        3    0.9619 [0.723]  Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for the
   ⚪ Selected                        4    0.6264 [0.651]  Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beet
   ⚪ Selected                        5    0.3422 [0.585]  Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations face multiple
   ⚪ Selected                        6    0.3028 [0.575]  Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and sc
   ⚪ Selected                        7    0.0800 [0.520]  Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized fo
   ⚪ Selected                        8    0.0258 [0.506]  Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and o
   ⚪ Selected                        9    0.0209 [0.505]  Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG
   ⚪ Selected                       10    0.0112 [0.503]  Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting the rainf
   ⚪ Selected                       11    0.0093 [0.502]  Elephants.jpg                             elephants large, long-lived mammals family elephantidae, represented t
   ⚪ Selected                       12    0.0091 [0.502]  Meerkats.md                               meerkats: finding food meerkats dig through sand and soil with strong
   ⚪ Selected                       13    0.0075 [0.502]  Apes.docx                                 Gorillas are the largest living primates, with males weighing up to 20
   ⚪ Selected                       14    0.0067 [0.502]  Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Africa. They
   ⚪ Selected                       15    0.0051 [0.501]  Fish.txt                                  ecological roles and importance fish are central to aquatic food webs:
   ⚪ Selected                       16    0.0041 [0.501]  Meerkats.md                               meerkats are small members of the mongoose family. their scientific na
   ⚪ Selected                       17    0.0029 [0.501]  Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, working toget
   ⚪ Selected                       18    0.0021 [0.501]  Fish.txt                                   what fish are fish are a diverse group of aquatic vertebrates that li
   ⚪ Selected                       19    0.0017 [0.500]  Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the o
   ⚪ Selected                       20    0.0014 [0.500]  Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish), cartilagin
   ⚪ Selected                       21    0.0013 [0.500]  Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnerable by the
   ⚪ Selected                       22    0.0012 [0.500]  LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo taxonomy f
   ⚪ Selected                       23    0.0010 [0.500]  Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encourage natural
   ⚪ Selected                       24    0.0008 [0.500]  Cats.md                                   cats have lived alongside humans for thousands of years, yet they rema
   ⚪ Selected                       25    0.0008 [0.500]  Apes.docx                                 Great apes (Hominidae) are the closest living relatives to humans, sha
   ⚪ Selected                       26    0.0008 [0.500]  Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they belong to th
   ⚪ Selected                       27    0.0007 [0.500]  Dogs.png                                  tasks. understanding breed-specific endencies essential training, welf
   ⚪ Selected                       28    0.0007 [0.500]  Meerkats.md                               this reference points to an image outside both the project and doc_dir
   ⚪ Selected                       29    0.0006 [0.500]  Meerkats.md                               the following picture contains additional searchable information that
   ⚪ Selected                       30    0.0006 [0.500]  Meerkats.md                               this second picture contains a different set of facts. it should be in
   ⚪ Selected                       31    0.0005 [0.500]  Cats.md                                   as placental mammals, cats give live birth and nurse their young with
   ⚪ Selected                       32    0.0004 [0.500]  Cats.md                                   cats suffered during periods of superstition, especially black cats. i
   ⚪ Selected                       33    0.0004 [0.500]  Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworm
   ⚪ Selected                       34    0.0004 [0.500]  Fish.txt                                  terminology explained cold-blooded: a common everyday phrase meaning a
   ⚪ Selected                       35    0.0004 [0.500]  Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thousands years
   ⚪ Selected                       36    0.0003 [0.500]  Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitamin a - hig
   ⚪ Selected                       37    0.0003 [0.500]  Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - o
   ⚪ Selected                       38    0.0003 [0.500]  Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a raised loo
   ⚪ Selected                       39    0.0003 [0.500]  Apes.docx                                 All great ape species are either endangered or critically endangered.
   ⚪ Selected                       40    0.0002 [0.500]  Fish.txt                                  ectotherm: the preferred scientific term for animals that rely mainly
   ⚪ Selected                       41    0.0002 [0.500]  Cats.md                                   these breeds emerged without heavy human intervention: - maine coon -
   ⚪ Selected                       42    0.0002 [0.500]  Cats.md                                   most adult cats are lactose intolerant. [section: the comprehensive fe
   ⚪ Selected                       43    0.0002 [0.500]  Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4.
   ⚪ Selected                       44    0.0001 [0.500]  Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images contain u
   ⚪ Selected                       45    0.0001 [0.500]  Cats.md                                   cats were revered, often associated with: - bastet (goddess of protect
   ⚪ Selected                       46    0.0001 [0.500]  Dogs.png                                  impact dogs human well-being. despite many strengths, dogs also face c
   ⚪ Selected                       47    0.0001 [0.500]  Apes.docx                                 All great apes demonstrate remarkable cognitive abilities including se
   ⚪ Selected                       48    0.0001 [0.500]  Cats.md                                   - climbing structures - scratching posts - window perches [section: th
   ⚪ Selected                       49    0.0001 [0.500]  Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section: the comp
   ⚪ Selected                       50    0.0001 [0.500]  Cats.md                                   a deep, structured exploration of domestic cats (felis catus) [section
   ⚪ Chunk content                  ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #1                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #1                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #1                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #1                             chunk_id=5af92486-b015-4bbb-b050-7910fd61eecf  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #1                             score=1.0000 chroma=0.0627 rerank=1.0000 rrf=0.0627  sources=Vector,BM25,Graph,Regex
   ⚪ #1                             ImageBottom=514.0799999999999  ImageOCR=True  PageLabel=  CreationDate=Tue Jun 23 14:17:15 2026  ImageX1=553.6800000000001  Producer=Matplotlib pdf backend v3.11.2
   ↳                                 ImageTop=226.07999999999993  PageNumber=1  ImageX0=41.76  DocCreated=2026-12-02 09:59:19+02:00  MyChunk=5  Subject=Hedgehog facts and embedded-image OCR
   ↳                                 DocTitle=Hedgehog Overview  Pages=3  Creator=Matplotlib v3.11.2, https://matplotlib.org  WordCount=662
   ⚪ #1                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpillars, earthworms, slugs and snails. they may also eat eggs and fruit.
   ⚪ #2                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #2                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #2                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #2                             chunk_id=a5969ea7-4db7-40bd-b193-c4eeba661880  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #2                             score=0.9691 chroma=0.0635 rerank=0.9691 rrf=0.0635  sources=Vector,BM25,Graph,Regex
   ⚪ #2                             Subject=Hedgehog facts and embedded-image OCR  MyChunk=2  DocCreated=2026-12-02 09:59:19+02:00  Pages=3  Creator=Matplotlib v3.11.2, https://matplotlib.org
   ↳                                 PageLabel=  DocTitle=Hedgehog Overview  PageNumber=2  WordCount=662  Producer=Matplotlib pdf backend v3.11.2  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #2                             PDF page 2 hibernation in colder climates, reducing metabolic rate to conserve energy. Habitat and distribution Different hedgehog species occupy a wide range of
   ↳                                 habitats, from woodlands and grasslands to suburban gardens and agricultural edges. They are native to much of Europe, parts of Asia, and Africa, with species
   ↳                                 adapted to local climates. Hedgehogs favour environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can be hospitable
   ↳                                 when green spaces, hedges, and gardens are available, though fragmentation and human activity create new risks. Reproduction and life cycle Reproductive timing
   ↳                                 varies by species and climate. Males may roam widely to locate receptive females. After mating, females undergo a gestation period that typically ranges from about
   ↳                                 30 to 40 days, de
   ⚪ #3                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #3                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #3                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #3                             chunk_id=49dc71b7-f697-47c0-bb1f-30444e10c9e1  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #3                             score=0.9619 chroma=0.0602 rerank=0.9619 rrf=0.0602  sources=Vector,BM25,Graph,Regex
   ⚪ #3                             PageNumber=1  MyChunk=0  PageLabel=  Creator=Matplotlib v3.11.2, https://matplotlib.org  DocCreated=2026-12-02 09:59:19+02:00  WordCount=662  DocTitle=Hedgehog
   ↳                                 Overview  Pages=3  CreationDate=Tue Jun 23 14:17:15 2026  Subject=Hedgehog facts and embedded-image OCR  Producer=Matplotlib pdf backend v3.11.2
   ⚪ #3                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for their distinctive coat of spines and compact, rounded bodies. Members of the family Erinaceidae
   ↳                                 occur across parts of Europe, Asia and Africa. Many are active after dusk. Picture created by the author The photograph above includes additional facts printed
   ↳                                 inside the image.
   ⚪ #4                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #4                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #4                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #4                             chunk_id=55a42e9d-d21b-4149-9f2a-70e3fcd37e22  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #4                             score=0.6264 chroma=0.0595 rerank=0.6264 rrf=0.0595  sources=Vector,BM25,Graph,Regex
   ⚪ #4                             WordCount=168  PageLabel=  ImageTop=142.0000000000001  PageNumber=2  ImageX0=87.6378  ImageBottom=390.00000000000006  CreationDate=Mon Nov 30 18:40:36 2026
   ↳                                 Pages=3  Producer=pypdf  ImageOCR=True  MyChunk=4  ImageX1=507.6378
   ⚪ #4                             PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beetle * birds reptiles fish and hedgehogs eat mealworms * darkling beetles produce the next
   ↳                                 generation * mealworms can recycle agricultural byproducts * larval stage may last several months
   ⚪ #5                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #5                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #5                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #5                             chunk_id=7b300b46-677b-4fff-8f39-1307b272faae  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #5                             score=0.3422 chroma=0.0612 rerank=0.3422 rrf=0.0612  sources=Vector,BM25,Graph,Regex
   ⚪ #5                             Pages=3  Creator=Matplotlib v3.11.2, https://matplotlib.org  MyChunk=3  CreationDate=Tue Jun 23 14:17:15 2026  WordCount=662  Producer=Matplotlib pdf backend
   ↳                                 v3.11.2  Subject=Hedgehog facts and embedded-image OCR  PageLabel=  DocTitle=Hedgehog Overview  DocCreated=2026-12-02 09:59:19+02:00  PageNumber=3
   ⚪ #5                             PDF page 3 Conservation and threats Hedgehog populations face multiple pressures in many regions. Habitat loss and fragmentation reduce available shelter and
   ↳                                 nesting sites. Road mortality is a significant cause of death in suburban and rural areas, and garden hazards such as netting, open drains, and bonfires pose
   ↳                                 additional risks. In some areas, invasive species and disease also contribute to declines. Conservation efforts focus on habitat connectivity, safe garden
   ↳                                 practices, and public education. Monitoring programs and rescue centres support rehabilitation and data collection. Human interaction and care considerations
   ↳                                 Hedgehogs have become popular as exotic pets in some regions, which raises welfare and legal considerations. Responsible care requires appropriate housing that
   ↳                                 allows natural behaviours, temperature regulation to prevent inappropriate torpor, and veterinary oversight for parasites and common ailments. Wild hedgeh
   ⚪ #6                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #6                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #6                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #6                             chunk_id=24a7fd5f-2cc0-497e-9ba2-977801b34997  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #6                             score=0.3028 chroma=0.0618 rerank=0.3028 rrf=0.0618  sources=Vector,BM25,Graph,Regex
   ⚪ #6                             DocTitle=Hedgehog Overview  PageNumber=3  CreationDate=Tue Jun 23 14:17:15 2026  WordCount=662  PageLabel=  DocCreated=2026-12-02 09:59:19+02:00  MyChunk=4
   ↳                                 Producer=Matplotlib pdf backend v3.11.2  Subject=Hedgehog facts and embedded-image OCR  Creator=Matplotlib v3.11.2, https://matplotlib.org  Pages=3
   ⚪ #6                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and scientific significance Hedgehogs occupy a notable place in folklore and culture, often
   ↳                                 symbolizing resourcefulness and protection due to their spiny armour. Scientists study their behavioural ecology, hibernation physiology, and responses to
   ↳                                 urbanization. Observations by local communities can help document where hedgehogs occur and inform conservation strategies.
   ⚪ #7                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #7                             file=Hedgehogs.pdf  type=pdf  lang=en
   ⚪ #7                             path=D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ #7                             chunk_id=131f610f-ca88-49d7-84cb-93d1d7f0eb43  file_hash=00704c32d2be5d139e38816f1755865421dc6571568887eab3b1ccd23c733712
   ⚪ #7                             score=0.0800 chroma=0.0614 rerank=0.0800 rrf=0.0614  sources=Vector,BM25,Graph,Regex
   ⚪ #7                             Creator=Matplotlib v3.11.2, https://matplotlib.org  MyChunk=1  WordCount=662  PageNumber=2  Subject=Hedgehog facts and embedded-image OCR  Pages=3
   ↳                                 DocTitle=Hedgehog Overview  CreationDate=Tue Jun 23 14:17:15 2026  DocCreated=2026-12-02 09:59:19+02:00  PageLabel=  Producer=Matplotlib pdf backend v3.11.2
   ⚪ #7                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized for protection. Their most notable feature is the spiny coat: modified hairs called quills that
   ↳                                 are stiff, hollow, and sharp at the tip. Quills are not barbed like porcupine quills but are effective deterrents because hedgehogs can roll into a tight ball,
   ↳                                 exposing only spines to a predator. Underneath the spines, hedgehogs possess a dense layer of fur and a well-muscled back that supports curling. Internally,
   ↳                                 hedgehogs have a compact skeleton and a relatively high metabolic rate for their size. Sensory adaptations include a keen sense of smell and hearing; vision is
   ↳                                 adapted for low- light conditions rather than acute daytime sight. Behaviour and social life Hedgehogs are primarily soli
   ⚪ #8                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #8                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #8                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #8                             chunk_id=8fefb270-4004-437e-bb58-62ea17433f56  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #8                             score=0.0258 chroma=0.0405 rerank=0.0258 rrf=0.0405  sources=Vector,BM25,Graph
   ⚪ #8                             Producer=pypdf  CreationDate=Mon Nov 30 18:40:36 2026  ImageOCR=True  Pages=3  PageLabel=  WordCount=168  MyChunk=3  ImageTop=220.0000000000001  ImageX0=87.6378
   ↳                                 ImageX1=507.6378  ImageBottom=468.00000000000006  PageNumber=1
   ⚪ #8                             PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and oats * moisture source: carrot or potato slices * best growth temperature: 24-27 c *
   ↳                                 overcrowding increases stress and mortality * larvae are rich in protein and fat
   ⚪ #9                             ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #9                             file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #9                             path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #9                             chunk_id=5e6b7ac8-9fdf-451d-b62d-0712262f2850  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #9                             score=0.0209 chroma=0.0299 rerank=0.0209 rrf=0.0299  sources=Vector,Graph
   ⚪ #9                             PageNumber=1  WordCount=168  MyChunk=0  Pages=3  CreationDate=Mon Nov 30 18:40:36 2026  Producer=pypdf  PageLabel=
   ⚪ #9                             PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG and OCR test corpus. Mealworms are the larval form of a darkling beetle. They are used as
   ↳                                 feed for birds, chickens, reptiles, amphibians, fish and small mammals. Common foods include wheat bran, oats and cereal products. Moisture can be supplied using
   ↳                                 carrots, apples or potatoes. The life cycle contains egg, larva, pupa and adult beetle stages. Breeders often maintain temperatures around 24 to 27 degrees
   ↳                                 Celsius. Mealworms are investigated as a sustainable protein source and can consume certain agricultural byproducts. Researchers may measure growth rate,
   ↳                                 mortality, reproduction, feed conversion efficiency and development time.
   ⚪ #10                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #10                            file=Apes.docx  type=docx  lang=en
   ⚪ #10                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #10                            chunk_id=40bd62a5-d8ad-452c-8cc5-160337d6e721  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #10                            score=0.0112 chroma=0.0266 rerank=0.0112 rrf=0.0266  sources=Vector,Graph
   ⚪ #10                            HeadingPath=Great Apes: Our Closest Relatives > Orangutans  Author=python-docx  CreationDate=Tue Jun 23 14:17:15 2026  DocCreated=2013-12-23 23:15:00+00:00
   ↳                                 DocModified=2013-12-23 23:15:00+00:00  WordCount=329  MyChunk=3
   ⚪ #10                            Orangutans are the only great apes found in Asia, inhabiting the rainforests of Borneo and Sumatra. They are the most arboreal of the great apes, spending most of
   ↳                                 their time in trees. Orangutans are largely solitary and have the longest interbirth interval of any mammal at 6-9 years. Both Bornean and Sumatran species are
   ↳                                 critically endangered due to deforestation for palm oil plantations. [section: Great Apes: Our Closest Relatives > Orangutans]
   ⚪ #11                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #11                            file=Elephants.jpg  type=jpg  lang=en
   ⚪ #11                            path=D:/RAG-LCC/TestDocs/Elephants.jpg
   ⚪ #11                            chunk_id=b429d9c9-1d24-4789-878f-f546f36f4fc6  file_hash=b8c445d0912e1c3c908d2552e76cc2efeed561e2e4a3a11b7a3c765eb9f4aeba
   ⚪ #11                            score=0.0093 chroma=0.0369 rerank=0.0093 rrf=0.0369  sources=Vector,BM25,Graph
   ⚪ #11                            WordCount=276  FileModified=2026-06-23 14:17:15.110956  MyChunk=0  CreationDate=Tue Jun 23 14:17:15 2026  FileSizeBytes=282341
   ⚪ #11                            elephants large, long-lived mammals family elephantidae, represented today three living species: african bush elephant, african forest elephant, asian elephant.
   ↳                                 evolved order proboscidea distinguished prehensile trunk, tusks (modified incisors), large ear flaps, pillar-like legs, thick, sensitive skin. adult african bush
   ↳                                 elephants weigh 6,000 kg reach lengths 5-7 meters; asian elephants generally smaller. elephants herbivores feed grasses, leaves, bark, fruit; adult may spend 18
   ↳                                 hours day feeding consume hundreds kilograms plant matter daily. elephant social systems complex typically matriarchal: female groups led older matriarch include
   ↳                                 related females calves, mature males often live solitarily loose bachelor groups. reproduction slow: gestation lasts 22 months, females usually give birth single
   ↳                                 calf every 4-6 years; calves depend maternal allomaternal care several years. elephants communicate using touch, visual signals, chemical cues, vocalizations,
   ↳                                 low-frequency infrasound seismic signal
   ⚪ #12                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #12                            file=Meerkats.md  type=md  lang=en
   ⚪ #12                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #12                            chunk_id=bc3cac92-8338-434c-8d95-acbd07f841fb  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #12                            score=0.0091 chroma=0.0410 rerank=0.0091 rrf=0.0410  sources=Vector,BM25,Graph
   ⚪ #12                            CreationDate=Mon Nov 30 10:49:22 2026  FileSizeBytes=1627  MyChunk=6  ImageSource=../TestDocsRefPics/Meerkats-observation-b.png
   ↳                                 ImageFilePath=D:\RAG-LCC\TestDocsRefPics\Meerkats-observation-b.png  FileModified=2026-11-30 18:36:41.382418  WordCount=222  HeadingPath=Meerkats: a small desert
   ↳                                 mammal > Field observation card B  ImageLine=32  ImageOCR=True
   ⚪ #12                            meerkats: finding food meerkats dig through sand and soil with strong claws. they eat beetles, termites, larvae, and other insects. they also eat spiders,
   ↳                                 scorpions, and small vertebrates. adults help young meerkats learn how to handle prey. [section: Meerkats: a small desert mammal > Field observation card B]
   ⚪ #13                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #13                            file=Apes.docx  type=docx  lang=en
   ⚪ #13                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #13                            chunk_id=9800d342-4ae6-456a-9e6b-a705b3376d81  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #13                            score=0.0075 chroma=0.0375 rerank=0.0075 rrf=0.0375  sources=Vector,BM25,Graph
   ⚪ #13                            HeadingPath=Great Apes: Our Closest Relatives > Gorillas  CreationDate=Tue Jun 23 14:17:15 2026  MyChunk=1  DocModified=2013-12-23 23:15:00+00:00  WordCount=329
   ↳                                 DocCreated=2013-12-23 23:15:00+00:00  Author=python-docx
   ⚪ #13                            Gorillas are the largest living primates, with males weighing up to 200 kg. They live in groups led by a dominant silverback male. Gorillas are predominantly
   ↳                                 herbivorous, feeding on leaves, stems, and fruit. Mountain gorillas (Gorilla beringei beringei) are critically endangered with fewer than 1,000 individuals
   ↳                                 remaining in the wild. Eastern lowland gorillas inhabit the tropical forests of the Democratic Republic of Congo. [section: Great Apes: Our Closest Relatives >
   ↳                                 Gorillas]
   ⚪ #14                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #14                            file=Apes.docx  type=docx  lang=en
   ⚪ #14                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #14                            chunk_id=30e3958c-a06b-4f80-90f8-6c2d1005c037  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #14                            score=0.0067 chroma=0.0378 rerank=0.0067 rrf=0.0378  sources=Vector,BM25,Graph
   ⚪ #14                            CreationDate=Tue Jun 23 14:17:15 2026  DocCreated=2013-12-23 23:15:00+00:00  HeadingPath=Great Apes: Our Closest Relatives > Chimpanzees  Author=python-docx
   ↳                                 DocModified=2013-12-23 23:15:00+00:00  MyChunk=2  WordCount=329
   ⚪ #14                            Chimpanzees (Pan troglodytes) are found across equatorial Africa. They are our closest living relatives, sharing approximately 98.7% of our DNA. Chimps live in
   ↳                                 communities of 20-150 individuals with complex hierarchies. They are skilled tool users, employing sticks to extract termites and stones to crack nuts. Chimpanzees
   ↳                                 communicate through vocalizations, gestures, and facial expressions. [section: Great Apes: Our Closest Relatives > Chimpanzees]
   ⚪ #15                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #15                            file=Fish.txt  type=txt  lang=en
   ⚪ #15                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #15                            chunk_id=ddc3cc1b-0848-45c0-82f4-ea403411289b  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #15                            score=0.0051 chroma=0.0399 rerank=0.0051 rrf=0.0399  sources=Vector,BM25,Graph
   ⚪ #15                            FileModified=2026-06-23 14:17:15.094329  MyChunk=2  FileSizeBytes=3474  WordCount=477  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #15                            ecological roles and importance fish are central to aquatic food webs: they act as primary consumers, predators, and prey for birds, mammals, and other fish. they
   ↳                                 influence nutrient cycling, help maintain habitat structure (for example, grazing herbivorous fish on reefs), and support complex ecological interactions. human
   ↳                                 societies rely on fish for food, livelihoods, cultural practices, and recreation, and fisheries and aquaculture are major global industries. overfishing, habitat
   ↳                                 loss, pollution, and climate change threaten many fish populations and the ecosystems they support. terminology explained cold-blooded: a common everyday phrase
   ↳                                 meaning an animal whose body temperature varies with the environment; widely used but scientifically imprecise. ectotherm: the preferred scientific term for
   ↳                                 animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians, reptiles, and many invertebrates. poikilotherm: a
   ↳                                 term describing organisms whose internal temperature varies considerably; often used interchangeably with ectotherm in ecological contexts.
   ⚪ #16                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #16                            file=Meerkats.md  type=md  lang=en
   ⚪ #16                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #16                            chunk_id=26cfcd34-8195-4cc1-ae4f-68f766e38569  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #16                            score=0.0041 chroma=0.0375 rerank=0.0041 rrf=0.0375  sources=Vector,BM25,Graph
   ⚪ #16                            FileSizeBytes=1627  FileModified=2026-11-30 18:36:41.382418  CreationDate=Mon Nov 30 10:49:22 2026  MyChunk=1  WordCount=222  HeadingPath=meerkats: a small desert
   ↳                                 mammal > habitat and family life
   ⚪ #16                            meerkats are small members of the mongoose family. their scientific name is suricata suricatta. they live in dry, open regions of southern africa, including the
   ↳                                 kalahari. a group of meerkats is often called a mob. group members cooperate in raising young and maintaining underground burrows. the burrows provide shelter from
   ↳                                 extreme temperatures and a place to sleep at night. meerkats have slender bodies, dark patches around their eyes, and long tails. they are active during the day
   ↳                                 and frequently warm themselves in the morning sun before leaving the burrow. [section: meerkats: a small desert mammal > habitat and family life]
   ⚪ #17                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #17                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #17                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #17                            chunk_id=12c43282-25f4-4b95-92e0-03356c6e2240  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #17                            score=0.0029 chroma=0.0416 rerank=0.0029 rrf=0.0416  sources=Vector,BM25,Graph
   ⚪ #17                            MyChunk=2  CreationDate=Tue Jun 23 14:17:15 2026  DocCreated=2013-01-27 09:14:16  Pages=5  WordCount=251  DocModified=2013-01-27 09:15:58  LastModifiedBy=Steve
   ↳                                 Canny
   ⚪ #17                            Slide 3: Hunting and Diet Lions are cooperative hunters, working together to bring down large prey such as zebra, wildebeest, and buffalo. Females do most of the
   ↳                                 hunting, typically at night. A lion can consume up to 30 kg of meat in a single feeding. They spend 16-20 hours per day resting and sleeping.
   ⚪ #18                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #18                            file=Fish.txt  type=txt  lang=en
   ⚪ #18                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #18                            chunk_id=e37cb805-d9b6-4b5e-b7f7-acedcd86c85c  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #18                            score=0.0021 chroma=0.0408 rerank=0.0021 rrf=0.0408  sources=Vector,BM25,Graph
   ⚪ #18                            CreationDate=Tue Jun 23 14:17:15 2026  WordCount=477  FileModified=2026-06-23 14:17:15.094329  MyChunk=0  FileSizeBytes=3474
   ⚪ #18                             what fish are fish are a diverse group of aquatic vertebrates that live in freshwater and marine environments worldwide. they range from tiny species a few
   ↳                                 centimeters long to giants like whale sharks that reach many meters. most fish have gills for extracting oxygen from water, fins for locomotion and balance, and
   ↳                                 bodies adapted to life in a fluid medium. fish occupy nearly every aquatic habitat, from shallow coastal reefs to the deepest ocean trenches. fish live in rivers,
   ↳                                 lakes and the sea. key biological features respiration: most fish breathe using gills that extract dissolved oxygen from water; some species supplement with
   ↳                                 air-breathing adaptations. locomotion: fins and streamlined bodies reduce drag and allow efficient swimming; different fin shapes reflect different lifestyles
   ↳                                 (burst swimmers, maneuverable reef dwellers, bottom-dwellers). senses: many fish have well-developed senses—vision, smell, lateral line systems that detect water
   ↳                                 movement, and in some species electroreception. diversity: fish include jawless fishes (lampreys, hagfish
   ⚪ #19                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #19                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #19                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #19                            chunk_id=0fd67a76-e517-49b0-a39e-f3f140510bac  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #19                            score=0.0017 chroma=0.0256 rerank=0.0017 rrf=0.0256  sources=Vector,BM25
   ⚪ #19                            CreationDate=Tue Jun 23 14:17:15 2026  LastModifiedBy=Steve Canny  MyChunk=0  DocCreated=2013-01-27 09:14:16  Pages=5  DocModified=2013-01-27 09:15:58
   ↳                                 WordCount=251
   ⚪ #19                            Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the only truly social cats, living in groups called prides. A typical pride consists of 5-15
   ↳                                 related females, their cubs, and 1-3 resident males. Lions are apex predators found primarily in sub-Saharan Africa.
   ⚪ #20                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #20                            file=Fish.txt  type=txt  lang=en
   ⚪ #20                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #20                            chunk_id=9163a204-167a-4827-a163-cbae682bf7f0  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #20                            score=0.0014 chroma=0.0430 rerank=0.0014 rrf=0.0430  sources=Vector,BM25,Graph
   ⚪ #20                            FileModified=2026-06-23 14:17:15.094329  WordCount=477  MyChunk=1  CreationDate=Tue Jun 23 14:17:15 2026  FileSizeBytes=3474
   ⚪ #20                            diversity: fish include jawless fishes (lampreys, hagfish), cartilaginous fishes (sharks, rays), and bony fishes (the largest group, including most familiar
   ↳                                 species). physiology and temperature regulation fish generally do not generate large amounts of internal heat to maintain a constant body temperature. instead,
   ↳                                 their body temperature tends to follow the surrounding water temperature, so they are described as ectothermic or cold-blooded. scientists prefer the term
   ↳                                 ectotherm because “cold-blooded” is imprecise and has been deprecated in formal usage. some fish (for example certain tunas and sharks) have evolved partial
   ↳                                 endothermy or regional warming that lets them keep parts of their bodies warmer than the surrounding water, but these are exceptions rather than the rule.
   ↳                                 reproduction and life cycles fish reproductive strategies are highly varied: many broadcast spawn, releasing eggs and sperm into the water where fertilization
   ↳                                 occurs externally. others show internal fertilization and give birth to live young or lay fertilized eggs in nests. parental care ranges from none to
   ⚪ #21                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #21                            file=Lions.pptx  type=pptx  lang=en
   ⚪ #21                            path=D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ #21                            chunk_id=d6f8a000-7954-4b73-a5a3-d7ea36fdd8cd  file_hash=2c5c76f262c8a7edd1a9b822f20a4d0abf3bec0de4eb5b91a3a657a279d8ffb0
   ⚪ #21                            score=0.0013 chroma=0.0366 rerank=0.0013 rrf=0.0366  sources=Vector,BM25,Graph
   ⚪ #21                            Pages=5  LastModifiedBy=Steve Canny  MyChunk=3  WordCount=251  DocModified=2013-01-27 09:15:58  CreationDate=Tue Jun 23 14:17:15 2026  DocCreated=2013-01-27
   ↳                                 09:14:16
   ⚪ #21                            Slide 4: Conservation Status Lions are classified as Vulnerable by the IUCN. The wild population has declined by approximately 43% over the past 21 years. Fewer
   ↳                                 than 25,000 lions remain in Africa. Major threats include habitat loss, human-wildlife conflict, and poaching. Conservation programs focus on protected areas and
   ↳                                 community-based management.
   ⚪ #22                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #22                            file=LionsAndApes.xlsx  type=xlsx  lang=en
   ⚪ #22                            path=D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
   ⚪ #22                            chunk_id=2ba24eec-3deb-44b7-bec9-b966ada14333  file_hash=70eef0f514ef9441c33fa6e73f14074674994eb9a88f276f709198a51124157e
   ⚪ #22                            score=0.0012 chroma=0.0108 rerank=0.0012 rrf=0.0108  sources=Vector
   ⚪ #22                            WordCount=99  DocModified=2026-04-15 12:24:52  MyChunk=0  Author=openpyxl  DocCreated=2026-04-15 12:24:52  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #22                            category detail value taxonomy scientific name panthera leo taxonomy family felidae taxonomy order carnivora physical male weight (kg) 150-250 physical female
   ↳                                 weight (kg) 120-180 physical body length (cm) 170-250 physical top speed (km/h) 80 physical lifespan (years wild) 10-14 physical lifespan (years captive) 20-25
   ↳                                 social group name pride social pride size 5-30 individuals social territory size (km2) 20-400 reproduction gestation (days) 110 reproduction litter size 1-4 cubs
   ↳                                 reproduction cub weight birth (kg) 1.5 reproduction weaning age (months) 6-7 conservation iucn status vulnerable conservation wild population < 25,000 conservation
   ↳                                 population trend decreasing conservation decline 21 years (%) 43
   ⚪ #23                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #23                            file=Cats.md  type=md  lang=en
   ⚪ #23                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #23                            chunk_id=9220affb-d601-4a06-af8b-53b7476625cb  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #23                            score=0.0010 chroma=0.0127 rerank=0.0010 rrf=0.0127  sources=Vector
   ⚪ #23                            CreationDate=Tue Jun 23 14:17:15 2026  HeadingPath=the comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies
   ↳                                 FileSizeBytes=7323  FileModified=2026-06-23 14:17:15.094329  MyChunk=21  WordCount=1048
   ⚪ #23                            - free feeding can lead to obesity. - puzzle feeders encourage natural foraging behavior. - small, frequent meals mimic natural hunting patterns. [section: the
   ↳                                 comprehensive feline compendium > 7. nutrition and feeding behavior > 7.3 feeding strategies]
   ⚪ #24                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #24                            file=Cats.md  type=md  lang=en
   ⚪ #24                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #24                            chunk_id=44a799e4-4407-4d26-aa6e-d13561d5b5c0  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #24                            score=0.0008 chroma=0.0341 rerank=0.0008 rrf=0.0341  sources=Vector,BM25,Graph
   ⚪ #24                            MyChunk=1  FileModified=2026-06-23 14:17:15.094329  FileSizeBytes=7323  CreationDate=Tue Jun 23 14:17:15 2026  WordCount=1048  HeadingPath=the comprehensive feline
   ↳                                 compendium > 1. introduction
   ⚪ #24                            cats have lived alongside humans for thousands of years, yet they remain enigmatically independent. unlike dogs, whose domestication involved deliberate human
   ↳                                 selection, cats largely self-domesticated, drifting toward human settlements to hunt rodents. over time, a mutually beneficial relationship emerged: humans gained
   ↳                                 pest control, and cats gained reliable food sources and shelter. this document explores cats from biological, behavioral, cultural, and historical perspectives. it
   ↳                                 is intentionally long, varied, and information-dense to support retrieval-augmented generation experiments. [section: the comprehensive feline compendium > 1.
   ↳                                 introduction]
   ⚪ #25                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #25                            file=Apes.docx  type=docx  lang=en
   ⚪ #25                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #25                            chunk_id=194da6c4-8f48-4183-9e73-537e22c5fbd1  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #25                            score=0.0008 chroma=0.0352 rerank=0.0008 rrf=0.0352  sources=Vector,BM25,Graph
   ⚪ #25                            WordCount=329  DocCreated=2013-12-23 23:15:00+00:00  CreationDate=Tue Jun 23 14:17:15 2026  Author=python-docx  MyChunk=0  HeadingPath=Great Apes: Our Closest
   ↳                                 Relatives  DocModified=2013-12-23 23:15:00+00:00
   ⚪ #25                            Great apes (Hominidae) are the closest living relatives to humans, sharing up to 98.7% of our DNA. The family includes gorillas, chimpanzees, bonobos, and
   ↳                                 orangutans. All great apes are highly intelligent, use tools, and exhibit complex social behaviors. [section: Great Apes: Our Closest Relatives]
   ⚪ #26                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #26                            file=Meerkats.md  type=md  lang=en
   ⚪ #26                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #26                            chunk_id=ec286123-a3bf-4ec3-8092-f7d257442e64  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #26                            score=0.0008 chroma=0.0342 rerank=0.0008 rrf=0.0342  sources=Vector,BM25,Graph
   ⚪ #26                            WordCount=222  FileSizeBytes=1627  FileModified=2026-11-30 18:36:41.382418  MyChunk=0  HeadingPath=meerkats: a small desert mammal  CreationDate=Mon Nov 30
   ↳                                 10:49:22 2026
   ⚪ #26                            **are meerkats mammals?** yes. meerkats are mammals; they belong to the mammalia class, produce milk to feed their young, and give birth to live offspring.
   ↳                                 [section: meerkats: a small desert mammal]
   ⚪ #27                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #27                            file=Dogs.png  type=png  lang=en
   ⚪ #27                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #27                            chunk_id=41a11dd9-6494-48b5-b3fc-54fb77b50cc7  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #27                            score=0.0007 chroma=0.0227 rerank=0.0007 rrf=0.0227  sources=Vector,BM25
   ⚪ #27                            MyChunk=1  WordCount=842  FileModified=2026-06-23 14:17:15.110956  CreationDate=Tue Jun 23 14:17:15 2026  FileSizeBytes=634064
   ⚪ #27                            tasks. understanding breed-specific endencies essential training, welfare, responsible ownership. communication among dogs multimodal. rely body posture, tail
   ↳                                 posi- ion, ear orientation, vocalizations, scent marking convey emotional states intentions. wagging tail universally signal friendliness; speed, height, direction
   ↳                                 wag carry meaning. play bows invite social inter- action, stiff posture direct staring may indicate tension challenge. dogs also use subtle calming signals—such
   ↳                                 lip licking, yawning, turning head away—to diffuse conflict express discomfort. nutrition plays significant role canine health. dogs often described carnivores,
   ↳                                 accurately classified facultative carnivores omnivorous scavengers. digest variety plant-based foods, though nutritional needs differ humans. essential amino
   ↳                                 acids, appropriate fat ratios, micronutrients like taurine vitamin must balanced carefully. poor nutrition lead developmental issues, skin disorders, metabolic
   ↳                                 diseases. conversely, high-quality diets tailored life stage activity level support longevity vitality. modern veterinary science dramatically improved can
   ⚪ #28                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #28                            file=Meerkats.md  type=md  lang=en
   ⚪ #28                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #28                            chunk_id=a8a2cc4e-0d2b-4076-8797-a34e67b4f833  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #28                            score=0.0007 chroma=0.0099 rerank=0.0007 rrf=0.0099  sources=Vector
   ⚪ #28                            MyChunk=4  WordCount=222  HeadingPath=meerkats: a small desert mammal > outside-project image: deliberately excluded  FileSizeBytes=1627  CreationDate=Mon Nov 30
   ↳                                 10:49:22 2026  FileModified=2026-11-30 18:36:41.382418
   ⚪ #28                            this reference points to an image outside both the project and doc_dir. ingestion should issue an orange warning and must not extract its text. with debug level
   ↳                                 3000 enabled, the rejection should also be logged.![excluded external meerkat card](../../rag-lcc-meerkatfixture/meerkats-outside.png) [section: meerkats: a small
   ↳                                 desert mammal > outside-project image: deliberately excluded]
   ⚪ #29                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #29                            file=Meerkats.md  type=md  lang=en
   ⚪ #29                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #29                            chunk_id=c7d7c49b-a36c-4a08-a43b-eb5d23eaf21d  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #29                            score=0.0006 chroma=0.0205 rerank=0.0006 rrf=0.0205  sources=Vector,Graph
   ⚪ #29                            CreationDate=Mon Nov 30 10:49:22 2026  MyChunk=2  FileSizeBytes=1627  WordCount=222  HeadingPath=meerkats: a small desert mammal > field observation card a
   ↳                                 FileModified=2026-11-30 18:36:41.382418
   ⚪ #29                            the following picture contains additional searchable information that is not repeated in the surrounding markdown text.![meerkat field observation card
   ↳                                 a](../testdocsrefpics/meerkats-observation-a.png) [section: meerkats: a small desert mammal > field observation card a]
   ⚪ #30                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #30                            file=Meerkats.md  type=md  lang=en
   ⚪ #30                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #30                            chunk_id=94257e3b-1b58-4bdb-8f04-3845d7bf608d  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #30                            score=0.0006 chroma=0.0085 rerank=0.0006 rrf=0.0085  sources=Vector
   ⚪ #30                            FileModified=2026-11-30 18:36:41.382418  HeadingPath=meerkats: a small desert mammal > field observation card b  CreationDate=Mon Nov 30 10:49:22 2026
   ↳                                 WordCount=222  FileSizeBytes=1627  MyChunk=3
   ⚪ #30                            this second picture contains a different set of facts. it should be indexed as separate picture evidence.![meerkat field observation card
   ↳                                 b](../testdocsrefpics/meerkats-observation-b.png) [section: meerkats: a small desert mammal > field observation card b]
   ⚪ #31                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #31                            file=Cats.md  type=md  lang=en
   ⚪ #31                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #31                            chunk_id=445a513c-a9a1-4177-b467-cb2f5a46e333  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #31                            score=0.0005 chroma=0.0330 rerank=0.0005 rrf=0.0330  sources=Vector,BM25,Graph
   ⚪ #31                            MyChunk=9  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and development
   ↳                                 CreationDate=Tue Jun 23 14:17:15 2026  WordCount=1048  FileModified=2026-06-23 14:17:15.094329
   ⚪ #31                            as placental mammals, cats give live birth and nurse their young with milk produced by their mammary glands. key reproductive characteristics include: -
   ↳                                 **gestation period**: pregnancy lasts approximately 63 to 67 days. - **litter size**: a typical litter contains 3 to 5 kittens. - **nursing and weaning**: kittens
   ↳                                 are born blind and deaf, relying entirely on their mother's milk for the first 3 to 4 weeks. they are typically fully weaned by 8 to 10 weeks of age. - **sexual
   ↳                                 maturity**: female cats (queens) can go into heat and begin breeding as early as 4 to 6 months of age. as induced ovulators, they are highly prolific and can
   ↳                                 produce multiple litters a year if not spayed. [section: the comprehensive feline compendium > 3. anatomy and physiology > 3.5 mammalian reproduction and
   ↳                                 development]
   ⚪ #32                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #32                            file=Cats.md  type=md  lang=en
   ⚪ #32                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #32                            chunk_id=289e658f-2df8-4a08-9694-001b46e4aaea  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #32                            score=0.0004 chroma=0.0170 rerank=0.0004 rrf=0.0170  sources=Vector,Graph
   ⚪ #32                            HeadingPath=the comprehensive feline compendium > 6. cats in human culture > 6.2 medieval europe  MyChunk=17  FileModified=2026-06-23 14:17:15.094329
   ↳                                 CreationDate=Tue Jun 23 14:17:15 2026  WordCount=1048  FileSizeBytes=7323
   ⚪ #32                            cats suffered during periods of superstition, especially black cats. ironically, their persecution contributed to rodent population growth and may have worsened
   ↳                                 plague outbreaks. [section: the comprehensive feline compendium > 6. cats in human culture > 6.2 medieval europe]
   ⚪ #33                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #33                            file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #33                            path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #33                            chunk_id=db26e350-bc37-4ab6-bde9-f257d2a3d255  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #33                            score=0.0004 chroma=0.0264 rerank=0.0004 rrf=0.0264  sources=Vector,Graph
   ⚪ #33                            WordCount=168  Producer=pypdf  MyChunk=2  CreationDate=Mon Nov 30 18:40:36 2026  Pages=3  PageNumber=3  PageLabel=
   ⚪ #33                            PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworms are insects, not mammals. They are the larval form of darkling beetles (order Coleoptera),
   ↳                                 and have an insect life cycle: egg, larva, pupa, and adult beetle.
   ⚪ #34                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #34                            file=Fish.txt  type=txt  lang=en
   ⚪ #34                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #34                            chunk_id=114d9fc0-87b9-4ff4-8de2-59c8a81b5a69  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #34                            score=0.0004 chroma=0.0223 rerank=0.0004 rrf=0.0223  sources=Vector,Graph
   ⚪ #34                            CreationDate=Tue Jun 23 14:17:15 2026  WordCount=477  FileModified=2026-06-23 14:17:15.094329  FileSizeBytes=3474  MyChunk=3
   ⚪ #34                            terminology explained cold-blooded: a common everyday phrase meaning an animal whose body temperature varies with the environment; widely used but scientifically
   ↳                                 imprecise. ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish,
   ↳                                 amphibians, reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably
   ↳                                 with ectotherm in ecological contexts.
   ⚪ #35                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #35                            file=Dogs.png  type=png  lang=en
   ⚪ #35                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #35                            chunk_id=fd513cd6-c60a-4c39-a4dd-43e0b4b182c2  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #35                            score=0.0004 chroma=0.0103 rerank=0.0004 rrf=0.0103  sources=Vector
   ⚪ #35                            MyChunk=0  CreationDate=Tue Jun 23 14:17:15 2026  WordCount=842  FileModified=2026-06-23 14:17:15.110956  FileSizeBytes=634064
   ⚪ #35                            , comprehensive text dogs dogs accompanied humans tens thousands years, evolving ancient wolves one diverse behaviorally complex species planet. domestication
   ↳                                 believed begun early wolves started scavenging near human settlements, gradually forming mutually beneficial relationship. time, selective pressures—both natural
   ↳                                 human-driven—shaped dogs companions, workers, guardians, hunters. today, domestic dog (canis lupus familiaris) displays morphological variation mammal, ranging
   ↳                                 tiny chihuahua towering irish wolfhound. one fascinating aspects dogs social cognition. research shows dogs unusually attuned human communication cues: interpret
   ↳                                 pointing gestures, follow gaze direction, distinguish differ- ent tones voice. unlike wolves, dogs tend look back humans faced unsolvable task, suggesting
   ↳                                 deep-rooted expectation cooperation. ability read human behavior merely learned; even young puppies minimal human exposure show sensitivity social cues, indicating
   ↳                                 genetic foundation shaped domestication. dogs also possess extraordinary sense smell. olfactory system contains 300 million scent receptors
   ⚪ #36                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #36                            file=Cats.md  type=md  lang=en
   ⚪ #36                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #36                            chunk_id=3b31a959-6f11-4104-a83f-13a3cec66bf1  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #36                            score=0.0003 chroma=0.0209 rerank=0.0003 rrf=0.0209  sources=Vector,Graph
   ⚪ #36                            WordCount=1048  MyChunk=19  CreationDate=Tue Jun 23 14:17:15 2026  FileModified=2026-06-23 14:17:15.094329  FileSizeBytes=7323  HeadingPath=the comprehensive
   ↳                                 feline compendium > 7. nutrition and feeding behavior > 7.1 obligate carnivores
   ⚪ #36                            cats require: - taurine - arachidonic acid - preformed vitamin a - high protein intake [section: the comprehensive feline compendium > 7. nutrition and feeding
   ↳                                 behavior > 7.1 obligate carnivores]
   ⚪ #37                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #37                            file=Cats.md  type=md  lang=en
   ⚪ #37                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #37                            chunk_id=b195d242-21ac-4695-93c9-e9e96e455404  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #37                            score=0.0003 chroma=0.0210 rerank=0.0003 rrf=0.0210  sources=Vector,Graph
   ⚪ #37                            WordCount=1048  MyChunk=2  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific
   ↳                                 classification  FileModified=2026-06-23 14:17:15.094329  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #37                            - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - order: carnivora - family: felidae - genus: felis - species: felis catus [section: the
   ↳                                 comprehensive feline compendium > 2. taxonomy and evolutionary background > 2.1 scientific classification]
   ⚪ #38                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #38                            file=Meerkats.md  type=md  lang=en
   ⚪ #38                            path=D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ #38                            chunk_id=22b675e3-a6dd-4dca-b625-cd261f786d9d  file_hash=f4a851480e92f93546e640f8fab5e41a27bdf00af73b17a4b6c14878b87aa597
   ⚪ #38                            score=0.0003 chroma=0.0093 rerank=0.0003 rrf=0.0093  sources=Vector
   ⚪ #38                            ImageOCR=True  FileModified=2026-11-30 18:36:41.382418  CreationDate=Mon Nov 30 10:49:22 2026  MyChunk=5
   ↳                                 ImageFilePath=D:\RAG-LCC\TestDocsRefPics\Meerkats-observation-a.png  HeadingPath=Meerkats: a small desert mammal > Field observation card A  WordCount=222
   ↳                                 ImageSource=../TestDocsRefPics/Meerkats-observation-a.png  FileSizeBytes=1627  ImageLine=25
   ⚪ #38                            meerkats: lookout duty a meerkat sentry stands upright on a raised lookout. the sentry watches for predators while the mob forages. alarm calls warn the group
   ↳                                 about approaching danger. other meerkats can then retreat into nearby burrows. [section: Meerkats: a small desert mammal > Field observation card A]
   ⚪ #39                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #39                            file=Apes.docx  type=docx  lang=en
   ⚪ #39                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #39                            chunk_id=bdae7d69-553f-404e-b9ab-5068cac27e0c  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #39                            score=0.0003 chroma=0.0400 rerank=0.0003 rrf=0.0400  sources=Vector,BM25,Graph
   ⚪ #39                            Author=python-docx  DocModified=2013-12-23 23:15:00+00:00  WordCount=329  MyChunk=5  DocCreated=2013-12-23 23:15:00+00:00  CreationDate=Tue Jun 23 14:17:15 2026
   ↳                                 HeadingPath=Great Apes: Our Closest Relatives > Conservation
   ⚪ #39                            All great ape species are either endangered or critically endangered. The primary threats are habitat destruction, bushmeat hunting, and disease. Ebola outbreaks
   ↳                                 have killed thousands of gorillas and chimpanzees. Conservation efforts include habitat protection, anti-poaching patrols, and ecotourism programs that provide
   ↳                                 economic incentives for local communities. [section: Great Apes: Our Closest Relatives > Conservation]
   ⚪ #40                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #40                            file=Fish.txt  type=txt  lang=en
   ⚪ #40                            path=D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ #40                            chunk_id=74c5a588-7641-405e-90ed-d8bbd4e81a45  file_hash=a05c8a38b77016a66cd3b99abbf1eda464254cfb5aed58897441e49c06b0f48b
   ⚪ #40                            score=0.0002 chroma=0.0222 rerank=0.0002 rrf=0.0222  sources=Vector,Graph
   ⚪ #40                            MyChunk=4  FileModified=2026-06-23 14:17:15.094329  CreationDate=Tue Jun 23 14:17:15 2026  WordCount=477  FileSizeBytes=3474
   ⚪ #40                            ectotherm: the preferred scientific term for animals that rely mainly on external heat sources to regulate body temperature; includes most fish, amphibians,
   ↳                                 reptiles, and many invertebrates. poikilotherm: a term describing organisms whose internal temperature varies considerably; often used interchangeably with
   ↳                                 ectotherm in ecological contexts.
   ⚪ #41                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #41                            file=Cats.md  type=md  lang=en
   ⚪ #41                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #41                            chunk_id=5ada46d1-6af8-4793-9878-af3e71a26744  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #41                            score=0.0002 chroma=0.0105 rerank=0.0002 rrf=0.0105  sources=Vector
   ⚪ #41                            HeadingPath=the comprehensive feline compendium > 5. breeds and genetic diversity > 5.1 natural breeds  FileModified=2026-06-23 14:17:15.094329  CreationDate=Tue
   ↳                                 Jun 23 14:17:15 2026  MyChunk=13  WordCount=1048  FileSizeBytes=7323
   ⚪ #41                            these breeds emerged without heavy human intervention: - maine coon - norwegian forest cat - siberian - turkish van [section: the comprehensive feline compendium >
   ↳                                 5. breeds and genetic diversity > 5.1 natural breeds]
   ⚪ #42                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #42                            file=Cats.md  type=md  lang=en
   ⚪ #42                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #42                            chunk_id=a87edd37-5eac-438b-80b1-e6148ec58d54  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #42                            score=0.0002 chroma=0.0101 rerank=0.0002 rrf=0.0101  sources=Vector
   ⚪ #42                            FileModified=2026-06-23 14:17:15.094329  WordCount=1048  FileSizeBytes=7323  MyChunk=33  HeadingPath=the comprehensive feline compendium > 11. myths and
   ↳                                 misconceptions > 11.3 “milk is good for cats.”  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #42                            most adult cats are lactose intolerant. [section: the comprehensive feline compendium > 11. myths and misconceptions > 11.3 “milk is good for cats.”]
   ⚪ #43                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #43                            file=Cats.md  type=md  lang=en
   ⚪ #43                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #43                            chunk_id=69c09179-c53b-4df5-a60f-9ca2a6502983  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #43                            score=0.0002 chroma=0.0119 rerank=0.0002 rrf=0.0119  sources=Vector
   ⚪ #43                            WordCount=1048  CreationDate=Tue Jun 23 14:17:15 2026  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium > 7. nutrition and feeding behavior >
   ↳                                 7.2 hunting instincts  FileModified=2026-06-23 14:17:15.094329  MyChunk=20
   ⚪ #43                            even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4. pounce 5. kill 6. consume (or present as a “gift”) [section: the comprehensive feline
   ↳                                 compendium > 7. nutrition and feeding behavior > 7.2 hunting instincts]
   ⚪ #44                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #44                            file=Mealworm.pdf  type=pdf  lang=en
   ⚪ #44                            path=D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ #44                            chunk_id=f8d47b5f-664e-4ddf-981c-96aae38e270f  file_hash=f32cad103d30bad0488d885843d1ed5a46a5226df6aaab4f62db94b1f36726b4
   ⚪ #44                            score=0.0001 chroma=0.0207 rerank=0.0001 rrf=0.0207  sources=Vector,Graph
   ⚪ #44                            PageLabel=  PageNumber=2  MyChunk=1  Pages=3  WordCount=168  CreationDate=Mon Nov 30 18:40:36 2026  Producer=pypdf
   ⚪ #44                            PDF page 2 Additional Mealworm Reference Data The OCR images contain unique facts not fully repeated in the PDF text. Retrieval and grounding systems should be
   ↳                                 able to associate answers with either document text or image OCR output.
   ⚪ #45                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #45                            file=Cats.md  type=md  lang=en
   ⚪ #45                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #45                            chunk_id=97e0b35c-4506-42b9-90ad-60690a29e07b  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #45                            score=0.0001 chroma=0.0181 rerank=0.0001 rrf=0.0181  sources=Vector,Graph
   ⚪ #45                            MyChunk=16  CreationDate=Tue Jun 23 14:17:15 2026  HeadingPath=the comprehensive feline compendium > 6. cats in human culture > 6.1 ancient egypt
   ↳                                 FileSizeBytes=7323  WordCount=1048  FileModified=2026-06-23 14:17:15.094329
   ⚪ #45                            cats were revered, often associated with: - bastet (goddess of protection) - fertility - household safety [section: the comprehensive feline compendium > 6. cats
   ↳                                 in human culture > 6.1 ancient egypt]
   ⚪ #46                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #46                            file=Dogs.png  type=png  lang=en
   ⚪ #46                            path=D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ #46                            chunk_id=1407522a-2b26-42e6-bba4-e1051a68e984  file_hash=636167a2f923f56518403cada9c20770cbee888b319e7d66e03959358f3a3d41
   ⚪ #46                            score=0.0001 chroma=0.0205 rerank=0.0001 rrf=0.0205  sources=Vector,Graph
   ⚪ #46                            FileSizeBytes=634064  WordCount=842  CreationDate=Tue Jun 23 14:17:15 2026  FileModified=2026-06-23 14:17:15.110956  MyChunk=2
   ⚪ #46                            impact dogs human well-being. despite many strengths, dogs also face challenges modern society. behavioral issues often arise insufficient socialization, lack
   ↳                                 mental stimulation, misunderstanding canine needs. many dogs require structured routines, clear communication, opportunities physical cognitive enrichment. ethical
   ↳                                 concerns also surround breeding practices, particularly aesthetic traits compromise health. responsible breeding prioritizes genetic diversity, temperament,
   ↳                                 long-term welfare appearance. culturally, dogs occupy wide range symbolic roles. societies, revered protectors spiritual guides; others, working animals essential
   ↳                                 agriculture hunting. literature mythology frequently portray dogs loyal companions, guardians underworld, embodiments cour- age. cultural diversity reflects
   ↳                                 adaptability dogs depth integration human life. research continues, understanding canine cognition, emotion, welfare grows nuanced. dogs simply domesticated
   ↳                                 wolves; species shaped millennia co-evolution humans. abilities, needs, behaviors reflect complex interplay biology, environment, social learning. whether serving
   ↳                                 working partners beloved companions, dogs remain one
   ⚪ #47                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #47                            file=Apes.docx  type=docx  lang=en
   ⚪ #47                            path=D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ #47                            chunk_id=4ac816cb-cf60-4367-8468-1731f2d6fbf5  file_hash=96a200216ae310275272bf68244adc8c4bbe0cd753def3f59e7552ee59ba4abb
   ⚪ #47                            score=0.0001 chroma=0.0094 rerank=0.0001 rrf=0.0094  sources=Vector
   ⚪ #47                            Author=python-docx  CreationDate=Tue Jun 23 14:17:15 2026  DocModified=2013-12-23 23:15:00+00:00  MyChunk=4  HeadingPath=Great Apes: Our Closest Relatives >
   ↳                                 Intelligence and Tool Use  DocCreated=2013-12-23 23:15:00+00:00  WordCount=329
   ⚪ #47                            All great apes demonstrate remarkable cognitive abilities including self-recognition in mirrors, problem-solving, planning for the future, and cultural
   ↳                                 transmission of learned behaviors. Captive apes have been taught sign language and can communicate using hundreds of symbols. In the wild, different populations
   ↳                                 develop distinct tool-use traditions passed from generation to generation, constituting primate cultures. [section: Great Apes: Our Closest Relatives >
   ↳                                 Intelligence and Tool Use]
   ⚪ #48                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #48                            file=Cats.md  type=md  lang=en
   ⚪ #48                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #48                            chunk_id=5eb2c9f1-01f7-4242-813a-8ff5c8997229  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #48                            score=0.0001 chroma=0.0084 rerank=0.0001 rrf=0.0084  sources=Vector
   ⚪ #48                            MyChunk=25  CreationDate=Tue Jun 23 14:17:15 2026  HeadingPath=the comprehensive feline compendium > 9. environmental enrichment > 9.1 physical enrichment
   ↳                                 WordCount=1048  FileSizeBytes=7323  FileModified=2026-06-23 14:17:15.094329
   ⚪ #48                            - climbing structures - scratching posts - window perches [section: the comprehensive feline compendium > 9. environmental enrichment > 9.1 physical enrichment]
   ⚪ #49                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #49                            file=Cats.md  type=md  lang=en
   ⚪ #49                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #49                            chunk_id=87ef856c-a3cd-49ff-bbfb-7cc2029dc399  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #49                            score=0.0001 chroma=0.0247 rerank=0.0001 rrf=0.0247  sources=Vector,BM25
   ⚪ #49                            HeadingPath=the comprehensive feline compendium > 8. health and lifespan > 8.3 lifespan  FileSizeBytes=7323  WordCount=1048  MyChunk=24  FileModified=2026-06-23
   ↳                                 14:17:15.094329  CreationDate=Tue Jun 23 14:17:15 2026
   ⚪ #49                            indoor cats often live 12–18 years; some exceed 20. [section: the comprehensive feline compendium > 8. health and lifespan > 8.3 lifespan]
   ⚪ #50                            ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ #50                            file=Cats.md  type=md  lang=en
   ⚪ #50                            path=D:/RAG-LCC/TestDocs/Cats.md
   ⚪ #50                            chunk_id=42b96294-10f1-4457-a7e3-29490b570526  file_hash=55bd0d666e41f6ee78aa9470fa02d8f1f33380aedde380b89a4b9dbbbb48b1f9
   ⚪ #50                            score=0.0001 chroma=0.0076 rerank=0.0001 rrf=0.0076  sources=Vector
   ⚪ #50                            WordCount=1048  FileSizeBytes=7323  HeadingPath=the comprehensive feline compendium  CreationDate=Tue Jun 23 14:17:15 2026  FileModified=2026-06-23 14:17:15.094329
   ↳                                 MyChunk=0
   ⚪ #50                            a deep, structured exploration of domestic cats (felis catus) [section: the comprehensive feline compendium]
   ⚪ Chunk content                  ──────────────────────────────────────────────────────────────────────────────────────────
   ⚪ KeywordActionSplitter          Final context query_id=0: 50 associated chunks for 'What do hedgehogs eat?' (association is not proof of answer support)
   ⚪ KeywordActionSplitter          Final context query_id=1: 50 associated chunks for 'Where do hedgehogs live?' (association is not proof of answer support)
   ⚪ ChunkSelect                    After chunk selection: 50/78 kept
🔵 Selection Confidence           🟢 HIGH C_final=0.78 evidence_chunks=50 rerank_fallback=off
🔵 Retrieval Orchestration        language: en      retrieval completed chosen=50 context_chars=42484
🔵 TokenBudget                    [openai/qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈8695 → max_output_tokens=2048
🔵 Resolved token params          max_output_tokens(api: max_tokens)=2048  num_ctx=32768  (override: max_tokens=None  num_ctx=None)
🔵 LLM Plan                       Answer generation: producing the final grounded response from retrieved context chunks.
🔵 TokenBudget                    [openai/qwen2_5_14b_instruct] num_ctx=32768 prompt≈8695 → num_predict=2048
🔵 Call LLM                       Stage: Run user prompt
🔵 Call LLM                       Model: openai/qwen2_5_14b_instruct prompt template: _PROMPT_CHAT purpose: Inference
🔵 Call LLM                       options: {'temperature': 0.1, 'top_k': 40, 'top_p': 0.92, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_14b_instruct took 00:17
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_compliance_language): HIGH (confidence: 100%, threshold: 60%)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PIPELINE_CHECK
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
   ⚪ Grounding                      Inference answer before grounding validation:
   ↳                                 ### Answer
   ↳                                 Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails. They may also consume eggs and fruit. Hedgehogs are found across parts of
   ↳                                 Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban gardens, and agricultural edges. They prefer environments that
   ↳                                 provide cover, like hedgerows and mixed vegetation. Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.
   ↳
   ↳                                 ### Sources
   ↳                                 - **FileName**: Hedgehogs.pdf
   ↳                                   - **FilePath**: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ↳                                   - **Page**: 1
   ↳                                 - **FileName**: Hedgehogs.pdf
   ↳                                   - **FilePath**: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ↳                                   - **Page**: 2
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_grounding_language): HIGH (confidence: 100%, threshold: 60%)
   ⚪ Grounding                      Answer already in document language (en); no translation required for grounding against this language.
   ⚪ Grounding                      Timing evidence validation: 15.2 ms
🔵 Deleted chat context           Deleted chat context for MyFirstChat in Test_embedder_bge_m3_ChatContext
   ⚪ QueryRewrite                   Stored conversation annotations for turn 1 (8521 bytes).
   ⚪ ChatHistoryMetadata            Stored ChatHistoryMetadata for turn 1:
   ↳                                 {
   ↳                                   "version": 3,
   ↳                                   "source_digest": "2f7ca2e925db6b8fe02815cc889d38cee10b5edb47879a68ed9cfae7886ca92c",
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
   ↳                                       "sentence": "what do hedgehogs eat and where do they live?",
   ↳                                       "prominence": 1.0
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
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "diet",
   ↳                                       "head": "diet",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 27,
   ↳                                       "end": 31,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "beetles",
   ↳                                       "head": "beetle",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 46,
   ↳                                       "end": 53,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "caterpillars",
   ↳                                       "head": "caterpillar",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 55,
   ↳                                       "end": 67,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "earthworms",
   ↳                                       "head": "earthworm",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 69,
   ↳                                       "end": 79,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "slugs",
   ↳                                       "head": "slug",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 81,
   ↳                                       "end": 86,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "snails",
   ↳                                       "head": "snail",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 92,
   ↳                                       "end": 98,
   ↳                                       "sentence": "### Answer\nHedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "eggs",
   ↳                                       "head": "egg",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 122,
   ↳                                       "end": 126,
   ↳                                       "sentence": "They may also consume eggs and fruit.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "fruit",
   ↳                                       "head": "fruit",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 131,
   ↳                                       "end": 136,
   ↳                                       "sentence": "They may also consume eggs and fruit.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "hedgehogs",
   ↳                                       "head": "hedgehog",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 138,
   ↳                                       "end": 147,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "parts",
   ↳                                       "head": "part",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 165,
   ↳                                       "end": 170,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Europe",
   ↳                                       "head": "europe",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 174,
   ↳                                       "end": 180,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Asia",
   ↳                                       "head": "asia",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 182,
   ↳                                       "end": 186,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Africa",
   ↳                                       "head": "africa",
   ↳                                       "root_pos": "PROPN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 192,
   ↳                                       "end": 198,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "wide range",
   ↳                                       "head": "range",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 212,
   ↳                                       "end": 222,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "habitats",
   ↳                                       "head": "habitat",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 226,
   ↳                                       "end": 234,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "woodlands",
   ↳                                       "head": "woodland",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 243,
   ↳                                       "end": 252,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "grasslands",
   ↳                                       "head": "grassland",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 254,
   ↳                                       "end": 264,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "suburban gardens",
   ↳                                       "head": "garden",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 266,
   ↳                                       "end": 282,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "agricultural edges",
   ↳                                       "head": "edge",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 288,
   ↳                                       "end": 306,
   ↳                                       "sentence": "Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban
   ↳                                 gardens, and agricultural edges.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "environments",
   ↳                                       "head": "environment",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 320,
   ↳                                       "end": 332,
   ↳                                       "sentence": "They prefer environments that provide cover, like hedgerows and mixed vegetation.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "cover",
   ↳                                       "head": "cover",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 346,
   ↳                                       "end": 351,
   ↳                                       "sentence": "They prefer environments that provide cover, like hedgerows and mixed vegetation.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "hedgerows",
   ↳                                       "head": "hedgerow",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 358,
   ↳                                       "end": 367,
   ↳                                       "sentence": "They prefer environments that provide cover, like hedgerows and mixed vegetation.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "mixed vegetation",
   ↳                                       "head": "vegetation",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Sing",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 372,
   ↳                                       "end": 388,
   ↳                                       "sentence": "They prefer environments that provide cover, like hedgerows and mixed vegetation.",
   ↳                                       "prominence": 0.4
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "Urban and suburban areas",
   ↳                                       "head": "area",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 390,
   ↳                                       "end": 414,
   ↳                                       "sentence": "Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "green spaces",
   ↳                                       "head": "space",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 443,
   ↳                                       "end": 455,
   ↳                                       "sentence": "Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "hedges",
   ↳                                       "head": "hedge",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 457,
   ↳                                       "end": 463,
   ↳                                       "sentence": "Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "gardens",
   ↳                                       "head": "garden",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "assistant",
   ↳                                       "turn": 1,
   ↳                                       "start": 469,
   ↳                                       "end": 476,
   ↳                                       "sentence": "Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.",
   ↳                                       "prominence": 0.4
   ↳                                     }
   ↳                                   ],
   ↳                                   "action": "",
   ↳                                   "resumed_query": "",
   ↳                                   "resolutions": [],
   ↳                                   "subject_query": "What do hedgehogs eat?\nWhere do hedgehogs live?",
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
   ↳                                       "sentence": "What do hedgehogs eat?\n",
   ↳                                       "prominence": 1.0
   ↳                                     },
   ↳                                     {
   ↳                                       "text": "hedgehogs",
   ↳                                       "head": "hedgehog",
   ↳                                       "root_pos": "NOUN",
   ↳                                       "number": "Plur",
   ↳                                       "role": "user_subject",
   ↳                                       "turn": 1,
   ↳                                       "start": 32,
   ↳                                       "end": 41,
   ↳                                       "sentence": "Where do hedgehogs live?",
   ↳                                       "prominence": 1.0
   ↳                                     }
   ↳                                   ],
   ↳                                   "references": [],
   ↳                                   "ellipsis": []
   ↳                                 }
🔵 Add chat context               Upserted turn 1 for chat_name=MyFirstChat file_tag='' lang='english' to Test_embedder_bge_m3_ChatContext
   ⚪ Retrieval Orchestration        Stored query history forms orig='what do hedgehogs eat and where do they live?' t1='What do hedgehogs eat?\nWhere do hedgehogs live?' t2='What do hedgehogs
   ↳                                 eat?\nWhere do hedgehogs live?' effective_reason='rewritten'
🔵 TokenBudget                    Authoritative budget=256 vs caller estimate=0; using authoritative value
🔵 TokenBudget                    [openai/qwen2_5_7b_instruct] num_ctx=8192 prompt≈452 → num_predict=256
🔵 Call LLM                       Stage: Answer-text LLM review
🔵 Call LLM                       Model: openai/qwen2_5_7b_instruct prompt template: None purpose: Judge
🔵 Call LLM                       options: {'temperature': 0.0, 'num_predict': 256, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_7b_instruct took 00:00
   ⚪ Grounding                      Timing CLI answer marks: 1.1 ms
   ⚪ VisualMarker                   _mark_sources called: 50 chunk(s)
   ⚪ Grounding                      chunk_texts_for_grounding=50  last_answer_content=True  answer_mark_color='orange'
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=1  ['Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.']
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  pdf_snippets=1  (chunk sentences matched)
   ⚪ Grounding                        answer[0]: 'Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails.'
   ⚪ Grounding                          → pdf:   'their diet includes beetles, caterpillars, earthworms, slugs and snails.'
   ⚪ Grounding                          → match: >>>includes beetles caterpillars earthworms slugs<<<
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=2  ['Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands,
   ↳                                 suburban gardens, and agricultural edges.', 'Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.']
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  pdf_snippets=2  (chunk sentences matched)
   ⚪ Grounding                        answer[0]: 'Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban gardens, and
   ↳                                 agricultural edges.'
   ⚪ Grounding                          → pdf:   'Habitat and distribution Different hedgehog species occupy a wide range of habitats, from woodlands and grasslands to suburban gardens and
   ↳                                 agricultural edges.'
   ⚪ Grounding                          → match: >>>a wide range of habitats<<<
   ⚪ Grounding                        answer[1]: 'Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.'
   ⚪ Grounding                          → pdf:   'Urban and suburban areas can be hospitable when green spaces, hedges, and gardens are available, though fragmentation and human activity create new
   ↳                                 risks.'
   ⚪ Grounding                          → match: >>>urban and suburban areas can<<<
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=1  ['Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands,
   ↳                                 suburban gardens, and agricultural edges.']
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  pdf_snippets=1  (chunk sentences matched)
   ⚪ Grounding                        answer[0]: 'Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a wide range of habitats such as woodlands, grasslands, suburban gardens, and
   ↳                                 agricultural edges.'
   ⚪ Grounding                          → pdf:   'Members of the family Erinaceidae occur across parts of Europe, Asia and Africa.'
   ⚪ Grounding                          → match: >>>across parts of europe asia<<<
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Hedgehogs.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Elephants.jpg'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Lions.pptx'  matched=0  (none)
   ⚪ Grounding                      chunk 'LionsAndApes.xlsx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Meerkats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Fish.txt'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Mealworm.pdf'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Dogs.png'  matched=0  (none)
   ⚪ Grounding                      chunk 'Apes.docx'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      chunk 'Cats.md'  matched=0  (none)
   ⚪ Grounding                      Timing grounded source snippets: 14.0 ms
   ⚪ Grounding                      grounded_paths=1  total_orange_snippets=4  only_grounded=True  grouped_files=['D:/RAG-LCC/TestDocs/Hedgehogs.pdf', 'D:/RAG-LCC/TestDocs/Mealworm.pdf',
   ↳                                 'D:/RAG-LCC/TestDocs/Apes.docx', 'D:/RAG-LCC/TestDocs/Elephants.jpg', 'D:/RAG-LCC/TestDocs/Meerkats.md', 'D:/RAG-LCC/TestDocs/Fish.txt',
   ↳                                 'D:/RAG-LCC/TestDocs/Lions.pptx', 'D:/RAG-LCC/TestDocs/LionsAndApes.xlsx', 'D:/RAG-LCC/TestDocs/Cats.md', 'D:/RAG-LCC/TestDocs/Dogs.png']
   ⚪ Grounding                      marking 'Hedgehogs.pdf': yellow=6  orange=4  marker=PdfVisualMarker
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Mealworm.pdf'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Apes.docx'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Elephants.jpg'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Meerkats.md'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Fish.txt'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Lions.pptx'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/LionsAndApes.xlsx'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Cats.md'
   ⚪ Grounding                      skipping (no grounded sentences): 'D:/RAG-LCC/TestDocs/Dogs.png'
🔵 VisualMarker                   Hedgehogs.pdf: 63 new highlights on physical pages 1, 2, 3.
   ⚪ Grounding                      Timing document marking: 614.1 ms
🔵 VisualMarker                   Prepared 1 highlighted document(s) (in memory)
💬 >
 📄 *Original query: "what do hedgehogs eat and where do they live?"*
 🔍 *Rewritten query: "What do hedgehogs eat? Where do hedgehogs live?"*

 🔎 *Expanded / alternate retrieval queries (executed):*
 • "What do hedgehogs eat?"
 • "Was essen Igel?"
 • "Where do hedgehogs live?"
 • "Wo leben Igel?"
 • "hedgehog diet habitat distribution"
 • "Hedgehog-Diät Habitatverteilung"

 ⚡ *Action: "(none)"*
 📋 Self-contained answer instruction: Using only the retrieved context, describe what hedgehogs eat and where they live.
 🎯 Resolved information subject: What do hedgehogs eat? Where do hedgehogs live?

 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


 Answer:

 Answer

 Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails. They may also consume eggs and fruit. Hedgehogs are found across parts of Europe, Asia, and Africa, occupying a
 wide range of habitats such as woodlands, grasslands, suburban gardens, and agricultural edges. They prefer environments that provide cover, like hedgerows and mixed vegetation. Urban and suburban
 areas can also be hospitable when green spaces, hedges, and gardens are available.

 Sources

  • FileName: Hedgehogs.pdf
     • FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
     • Page: 1
  • FileName: Hedgehogs.pdf
     • FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
     • Page: 2
   ⚪ Grounding                      Timing HTML answer marks: 0.6 ms
🔵 Grounded answer                Grounded browser page (click to open; expires after 1800 s or at shutdown):
   http://127.0.0.1:11436/marked/WnOnlnUx2JGZe9iK4IE3eqq16JleMRrQFg7D7nUV2Ec.html
🔵 Marked sources                 1 highlighted document(s) (click a link to open; use 'Save As' in the viewer to keep a copy):
   📎 Hedgehogs.pdf (highlighted): file:///D:/RAG-LCC/tmp/ragchat/rag_marked_haohd6pz/Hedgehogs_marked.pdf


---
### Document metadata

- **Hedgehogs.pdf**
    - FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
    - DocTitle: Hedgehog Overview
    - Subject: Hedgehog facts and embedded-image OCR
    - Creator: Matplotlib v3.11.2, https://matplotlib.org
    - Producer: Matplotlib pdf backend v3.11.2
    - DocCreated: 2026-12-02 09:59:19+02:00
    - Pages: 1, 2, 3
- **Mealworm.pdf**
    - FilePath: D:/RAG-LCC/TestDocs/Mealworm.pdf
    - Producer: pypdf
    - Pages: 1, 2, 3
- **Apes.docx**
    - FilePath: D:/RAG-LCC/TestDocs/Apes.docx
    - Author: python-docx
    - DocCreated: 2013-12-23 23:15:00+00:00
    - DocModified: 2013-12-23 23:15:00+00:00
- **Elephants.jpg**
    - FilePath: D:/RAG-LCC/TestDocs/Elephants.jpg
    - FileSizeBytes: 282341
    - FileModified: 2026-06-23 14:17:15.110956
- **Meerkats.md**
    - FilePath: D:/RAG-LCC/TestDocs/Meerkats.md
    - FileSizeBytes: 1627
    - FileModified: 2026-11-30 18:36:41.382418
- **Fish.txt**
    - FilePath: D:/RAG-LCC/TestDocs/Fish.txt
    - FileSizeBytes: 3474
    - FileModified: 2026-06-23 14:17:15.094329
- **Lions.pptx**
    - FilePath: D:/RAG-LCC/TestDocs/Lions.pptx
    - DocCreated: 2013-01-27 09:14:16
    - DocModified: 2013-01-27 09:15:58
    - LastModifiedBy: Steve Canny
- **LionsAndApes.xlsx**
    - FilePath: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
    - Author: openpyxl
    - DocCreated: 2026-04-15 12:24:52
    - DocModified: 2026-04-15 12:24:52
- **Cats.md**
    - FilePath: D:/RAG-LCC/TestDocs/Cats.md
    - FileSizeBytes: 7323
    - FileModified: 2026-06-23 14:17:15.094329
- **Dogs.png**
    - FilePath: D:/RAG-LCC/TestDocs/Dogs.png
    - FileSizeBytes: 634064
    - FileModified: 2026-06-23 14:17:15.110956

 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

 Filter chain algo results

 Query compliance check



  ───────────────────────────────────────────────────────
  ✅ Depth    🟢 0 algos passed threshold  vs. required 2
  ✅ Breadth  🟢 1 algos had a score       vs. required 3


 Answer compliance check



  ───────────────────────────────────────────────────────
  ✅ Depth    🟢 0 algos passed threshold  vs. required 4
  ✅ Breadth  🟢 1 algos had a score       vs. required 4


 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

 Answer confidence: 🟢 HIGH

 Heuristic Confidence:

  • C_final=0.78            : final confidence in [0,1] after penalties.
  • C_top=0.37              : weighted best-chunk signal (0.50 x top_score).
  • C_mean_top3=0.22        : weighted top-3 stability (0.30 x mean_top3).
  • C_coverage=0.15         : weighted evidence coverage (0.15 x coverage).
  • C_local=0.05            : weighted local-source share (0.05 x local_share).
  • C_fallback_penalty=0.00 : subtraction when low-confidence rerank fallback was used.
  • top_score=0.73          : strongest selected chunk confidence.
  • mean_top3=0.73          : average confidence of the top 3 selected chunks.
  • coverage=1.00           : selected_chunks / final_chunks_to_llm, capped at 1.00.
  • local_share=1.00        : fraction of selected chunks from local files.
  • evidence_chunks=50      : number of selected evidence chunks.
  • rerank_fallback=off     : whether fallback rerank logic was triggered.

 Static retrieval diagnostics (not answer-quality verification):

  • Evidence relevance   : heuristic=0.76 Top retrieval scores and fallback status; does not verify answer accuracy.
  • Retrieval coverage   : heuristic=1.00 Selected chunk count relative to the target, plus evidence quantity; does not measure answer completeness.
  • Evidence availability: heuristic=0.81 Retrieval relevance and chunk availability; does not verify citations or claim-to-source support.

 LLM review - answer text only (judge model: openai/qwen2_5_7b_instruct):

  • Internal consistency: llm=1.00 Judge rating of contradictions within the answer; does not verify factual correctness.
  • Explanation clarity : not assessed Judge rating of how understandable the explanation is; does not verify reasoning validity. Subjective ratings, not probabilities. The judge sees neither the
    question nor source evidence and may share the generator's blind spots. Accuracy, answer completeness, reasoning validity, and citation support: not assessed.
help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >debug_level!
? Choose debug level: Standard
? Choose comparison mode (level 0 is silent): le — show messages at or below the selected level (<= 3000)
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>  what do hedgehogs eat and where do they live?

🔵                                Chatter RAG Query LMM: openai/qwen2_5_14b_instruct
🔵 Retrieval Orchestration        Chosen orchestration flow: NATIVE_ALL
🔵 Orchestration Flow             ----------------------------------------------------
↳                                 NATIVE_ALL baseline: Keep query normalization in the user's language; enable splitting and reference resolution and rewriting according to the active rewrite mode.
↳                                 Search with vector, BM25, graph and regex; vector alternates are enabled when eligible. Shape and translate indexed queries per language bucket without WordNet. No
↳                                 secondary or original-language leg. Enable reranking against the rewritten query, fallback, rescue and grounding.
↳                                 Session overrides and runtime gates may change what runs.
↳                                 ----------------------------------------------------
🔵 Retrieval Orchestration        language: en      start retrieval turn
🔵 Retrieval Orchestration        language: en      prepare session context
🔵 Retrieval Orchestration        language: en      normalize user query
🔵 UserQuery                      Original user query: 'what do hedgehogs eat and where do they live?'
   ⚪ QueryRewrite                   Rewrite mode=salient_fallback: run deterministic referent resolution before splitting.
🔵 LangDetect                     Detected language: English (en) — confidence: 42% below threshold 64% — falling back to English
🔵 LangDetect                     Confidence level (raw_user_query): LOW (confidence: 42%, threshold: 64%)
   ⚪ QueryRewrite                   Original query: 'what do hedgehogs eat and where do they live?'
   ↳                                 spaCy analysis (english):
   ↳                                 'what':      POS=PRON  TAG=WP  DEP=dobj   MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux    MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'hedgehogs': POS=NOUN  TAG=NNS DEP=nsubj  MORPH=Number=Plur
   ↳                                 'eat':       POS=VERB  TAG=VB  DEP=ROOT   MORPH=VerbForm=Inf
   ↳                                 'and':       POS=CCONJ TAG=CC  DEP=cc     MORPH=ConjType=Cmp
   ↳                                 'where':     POS=SCONJ TAG=WRB DEP=advmod MORPH=
   ↳                                 'do':        POS=AUX   TAG=VBP DEP=aux    MORPH=Mood=Ind|Tense=Pres|VerbForm=Fin
   ↳                                 'they':      POS=PRON  TAG=PRP DEP=nsubj  MORPH=Case=Nom|Number=Plur|Person=3|PronType=Prs
   ↳                                 'live':      POS=VERB  TAG=VB  DEP=conj   MORPH=VerbForm=Inf
   ↳                                 '?':         POS=PUNCT TAG=.   DEP=punct  MORPH=PunctType=Peri
   ⚪ QueryRewrite                   Technical identifier detection: identified=False; matches=[]; query='what do hedgehogs eat and where do they live?'
   ⚪ QueryRewrite                   Referent resolution: not_needed  mode=salient_fallback  fallback=not_needed  sources=3  history_allowed=True  skipped_turns=0  threshold=0.75  margin=0.05
   ↳                                 input='what do hedgehogs eat and where do they live?'  output='what do hedgehogs eat and where do they live?'  use_chat_context=True  force_skip_rewrite=False
   ↳                                 enable_query_rewrite=True  enable_pronoun_substitution=True
   ↳                                 History annotations: cached_turns=[1], reparsed_turns=[], skipped_turns=[], cached_mentions=31
   ↳                                 References: none
🔵 TokenBudget                    Authoritative budget=2048 vs caller estimate=1024; using authoritative value
🔵 TokenBudget                    [openai/qwen2_5_7b_instruct] num_ctx=8192 prompt≈2477 → num_predict=2048
🔵 Call LLM                       Stage: Keyword/action splitting
🔵 Call LLM                       Model: openai/qwen2_5_7b_instruct prompt template: _PROMPT_KEYWORD_ACTION_SPLITTER purpose: Local retrieval decomposition
🔵 Call LLM                       options: {'temperature': 0.05, 'top_k': 10, 'top_p': 0.9, 'num_predict': 2048, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_7b_instruct took 00:02
🔵 KeywordActionSplitter          Query: What do hedgehogs eat?
↳                                 Query: Where do hedgehogs live?
↳                                 Action: (none)
   ⚪ QueryRewrite                   Self-contained request; skipping conversation history for all decomposed retrieval questions.
   ⚪ QueryPlan                      Step 1: detected query language=english; query='What do hedgehogs eat?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='What do hedgehogs eat?'
🔵 LangDrift                      raw_query_language=english  orig_translated_query_en='What do hedgehogs eat?'
🔵 LangDrift                      rewrite_language=english  rewritten_query='What do hedgehogs eat?'
🔵 LangDrift                      post_rewrite_query_en='What do hedgehogs eat?'
🔵 FinalQuery                     Final query for retrieval: 'What do hedgehogs eat?' (was: 'what do hedgehogs eat and where do they live?')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryPlan                      Step 1: detected query language=english; query='Where do hedgehogs live?'
   ⚪ QueryPlan                      Step 2: rewrite completed; language=english; query='Where do hedgehogs live?'
🔵 LangDrift                      raw_query_language=english  orig_translated_query_en='Where do hedgehogs live?'
🔵 LangDrift                      rewrite_language=english  rewritten_query='Where do hedgehogs live?'
🔵 LangDrift                      post_rewrite_query_en='Where do hedgehogs live?'
🔵 FinalQuery                     Final query for retrieval: 'Where do hedgehogs live?' (was: 'what do hedgehogs eat and where do they live?')
   ⚪ QueryPlan                      Step 3: generated 0 alternatives after rewrite: []
   ⚪ QueryRewrite                   Rewrite mode: salient_fallback
   ↳                                 Final rewritten retrieval query (before retrieval gates):
   ↳                                   1: 'What do hedgehogs eat?'
   ↳                                   2: 'Where do hedgehogs live?'
   ↳                                 Final action: (none)
🔵 QueryRewrite                   query rewrite flow:
↳                                 seed_en='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 rewritten='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 final_en='What do hedgehogs eat? Where do hedgehogs live?'
↳                                 alternate_count=0
🔵 Retrieval Orchestration        language: en      apply retrieval gates
🔵 LangDetect                     Detected language: English (en) — confidence: 25% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 25%, threshold: 86%)
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [llama_guard3_8b] context=1024 reserved_sys=64 prompt≈5 → max_output_tokens=64
🔵 LLM Plan                       Prompt validation: running the guard model to classify the user prompt as allow/block.
🔵 TokenBudget                    [llama_guard3_8b] num_ctx=1024 prompt≈5 → num_predict=64
🔵 Call LLM                       Stage: Check provided prompt
🔵 Call LLM                       Model: llama_guard3_8b prompt template: _PROMPT_CHECK_CHAT_LLAMA_GUARD purpose: Prompt check
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 64, 'num_ctx': 1024} streaming: False
🔵 Call LLM                       Elapsed time calling: llama_guard3_8b took 00:00
🟢 CheckPrompt                    Provided prompt is considered compliant by: llama_guard3_8b. Reason: Detected safe keywords
🔵 LangDetect                     Detected language: English (en) — confidence: 23% below threshold 86% — falling back to English
🔵 LangDetect                     Confidence level (default): LOW (confidence: 23%, threshold: 86%)
🟢 KeyWrdChk Depth                PROMPT_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [llama_guard3_8b] context=1024 reserved_sys=64 prompt≈5 → max_output_tokens=64
🔵 LLM Plan                       Prompt validation: running the guard model to classify the user prompt as allow/block.
🔵 TokenBudget                    [llama_guard3_8b] num_ctx=1024 prompt≈5 → num_predict=64
🔵 Call LLM                       Stage: Check provided prompt
🔵 Call LLM                       Model: llama_guard3_8b prompt template: _PROMPT_CHECK_CHAT_LLAMA_GUARD purpose: Prompt check
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 64, 'num_ctx': 1024} streaming: False
🔵 Call LLM                       Elapsed time calling: llama_guard3_8b took 00:00
🟢 CheckPrompt                    Provided prompt is considered compliant by: llama_guard3_8b. Reason: Detected safe keywords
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
🔵 Retrieval Orchestration        original-language vector leg: off lang=en query='What do hedgehogs eat? Where do hedgehogs live?' reason=disabled by orchestration flow
🔵 Retrieval Orchestration        language: en      stage plan flow=NATIVE_ALL mode=ALL guardrail=off original_leg=off rewrite=on pronouns=on rerank=on low_score_fallback=on low_recall_rescue=on
↳                                 grounding=on indexed_shape=on indexed_translate=on indexed_wordnet=off alt_queries=0 retrievers=v=on,b=on,g=on,r=on
🟢 Chroma Collection              Using Chroma DB collection Test_embedder_bge_m3
🔵 VectorStore                    Set Chroma vector store. Name: Test_embedder_bge_m3 Path: D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3
🔵 Retrieval Orchestration        effective stage gates: flow=NATIVE_ALL mode=ALL web_mode=local_only local_stage=on web_stage=off
🔵 Retrieval Orchestration        language: en      retrieve local candidates mode=ALL
   ⚪ KeywordActionSplitter          Local query_id=0: 'What do hedgehogs eat?'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'What do hedgehogs eat?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'What do hedgehogs eat?'
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance                Retrievers   File
   ⚪ Chroma                         ------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.7664     0.2336    0.2336  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              2        0.6000     0.4000    0.4000  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              3        0.5993     0.4007    0.4007  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              4        0.5849     0.4151    0.4151  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              5        0.5266     0.4734    0.4734  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              6        0.5218     0.4782    0.4782  Vector                     Mealworm.pdf
   ⚪ Chroma                              7        0.5198     0.4802    0.4802  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              8        0.5128     0.4872    0.4872  Vector                     Lions.pptx
   ⚪ Chroma                              9        0.5074     0.4926    0.4926  Vector                     Meerkats.md
   ⚪ Chroma                             10        0.4957     0.5043    0.5043  Vector                     Kamele.txt
   ⚪ Chroma                             11        0.4896     0.5104    0.5104  Vector                     Mealworm.pdf
   ⚪ Chroma                             12        0.4720     0.5280    0.5280  Vector                     Apes.docx
   ⚪ Chroma                             13        0.4703     0.5297    0.5297  Vector                     Mealworm.pdf
   ⚪ Chroma                             14        0.4575     0.5425    0.5425  Vector                     Cats.md
   ⚪ Chroma                             15        0.4550     0.5450    0.5450  Vector                     Mealworm.pdf
   ⚪ Chroma                             16        0.4531     0.5469    0.5469  Vector                     Elephants.jpg
   ⚪ Chroma                             17        0.4411     0.5589    0.5589  Vector                     Fish.txt
   ⚪ Chroma                             18        0.4370     0.5630    0.5630  Vector                     Cats.md
   ⚪ Chroma                             19        0.4339     0.5661    0.5661  Vector                     Cats.md
   ⚪ Chroma                             20        0.4256     0.5744    0.5744  Vector                     Fish.txt
   ⚪ Chroma                             21        0.4239     0.5761    0.5761  Vector                     Cats.md
   ⚪ Chroma                             22        0.4213     0.5787    0.5787  Vector                     Kamele.txt
   ⚪ Chroma                             23        0.4164     0.5836    0.5836  Vector                     Fish.txt
   ⚪ Chroma                             24        0.4158     0.5842    0.5842  Vector                     Kamele.txt
   ⚪ Chroma                             25        0.4121     0.5879    0.5879  Vector                     Cats.md
   ⚪ Chroma                             26        0.4090     0.5910    0.5910  Vector                     Cats.md
   ⚪ Chroma                             27        0.4089     0.5911    0.5911  Vector                     Dogs.png
   ⚪ Chroma                             28        0.4068     0.5932    0.5932  Vector                     Lions.pptx
   ⚪ Chroma                             29        0.4051     0.5949    0.5949  Vector                     Meerkats.md
   ⚪ Chroma                             30        0.4036     0.5964    0.5964  Vector                     Apes.docx
   ⚪ Chroma                             31        0.4026     0.5974    0.5974  Vector                     Cats.md
   ⚪ Chroma                             32        0.4019     0.5981    0.5981  Vector                     Kamele.txt
   ⚪ Chroma                             33        0.4006     0.5994    0.5994  Vector                     Meerkats.md
   ⚪ Chroma                             34        0.3987     0.6013    0.6013  Vector                     Meerkats.md
   ⚪ Chroma                             35        0.3964     0.6036    0.6036  Vector                     Cats.md
   ⚪ Chroma                             36        0.3940     0.6060    0.6060  Vector                     Apes.docx
   ⚪ Chroma                             37        0.3938     0.6062    0.6062  Vector                     Apes.docx
   ⚪ Chroma                             38        0.3930     0.6070    0.6070  Vector                     LionsAndApes.xlsx
   ⚪ Chroma                             39        0.3911     0.6089    0.6089  Vector                     Kamele.txt
   ⚪ Chroma                             40        0.3894     0.6106    0.6106  Vector                     Apes.docx
   ⚪ Chroma                             41        0.3851     0.6149    0.6149  Vector                     Cats.md
   ⚪ Chroma                             42        0.3702     0.6298    0.6298  Vector                     Cats.md
   ⚪ Chroma                             43        0.3679     0.6321    0.6321  Vector                     Dogs.png
   ⚪ Chroma                             44        0.3677     0.6323    0.6323  Vector                     Cats.md
   ⚪ Chroma                             45        0.3620     0.6380    0.6380  Vector                     Cats.md
   ⚪ Chroma                             46        0.3619     0.6381    0.6381  Vector                     Lions.pptx
   ⚪ Chroma                             47        0.3558     0.6442    0.6442  Vector                     Cats.md
   ⚪ Chroma                             48        0.3540     0.6460    0.6460  Vector                     Cats.md
   ⚪ Chroma                             49        0.3532     0.6468    0.6468  Vector                     Fish.txt
   ⚪ Chroma                             50        0.3528     0.6472    0.6472  Vector                     Dogs.png
   ⚪ Chroma                             51        0.3506     0.6494    0.6494  Vector                     Fish.txt
   ⚪ Chroma                             52        0.3503     0.6497    0.6497  Vector                     Cats.md
   ⚪ Chroma                             53        0.3500     0.6500    0.6500  Vector                     Cats.md
   ⚪ Chroma                             54        0.3485     0.6515    0.6515  Vector                     Apes.docx
   ⚪ Chroma                             55        0.3478     0.6522    0.6522  Vector                     Cats.md
   ⚪ Chroma                             56        0.3429     0.6571    0.6571  Vector                     Cats.md
   ⚪ Chroma                             57        0.3426     0.6574    0.6574  Vector                     Meerkats.md
   ⚪ Chroma                             58        0.3425     0.6575    0.6575  Vector                     Cats.md
   ⚪ Chroma                             59        0.3424     0.6576    0.6576  Vector                     Cats.md
   ⚪ Chroma                             60        0.3398     0.6602    0.6602  Vector                     Cats.md
   ⚪ Chroma                             61        0.3398     0.6602    0.6602  Vector                     Cats.md
   ⚪ Chroma                             62        0.3397     0.6603    0.6603  Vector                     Cats.md
   ⚪ Chroma                             63        0.3357     0.6643    0.6643  Vector                     Cats.md
   ⚪ Chroma                             64        0.3349     0.6651    0.6651  Vector                     Lions.pptx
   ⚪ Chroma                             65        0.3348     0.6652    0.6652  Vector                     Meerkats.md
   ⚪ Chroma                             66        0.3341     0.6659    0.6659  Vector                     Mealworm.pdf
   ⚪ Chroma                             67        0.3327     0.6673    0.6673  Vector                     Lions.pptx
   ⚪ Chroma                             68        0.3309     0.6691    0.6691  Vector                     Cats.md
   ⚪ Chroma                             69        0.3278     0.6722    0.6722  Vector                     Cats.md
   ⚪ Chroma                             70        0.3275     0.6725    0.6725  Vector                     Pferde.pdf
   ⚪ Chroma                             71        0.3275     0.6725    0.6725  Vector                     Cats.md
   ⚪ Chroma                             72        0.3218     0.6782    0.6782  Vector                     Meerkats.md
   ⚪ Chroma                             73        0.3215     0.6785    0.6785  Vector                     Cats.md
   ⚪ Chroma                             74        0.3207     0.6793    0.6793  Vector                     Cats.md
   ⚪ Chroma                             75        0.3183     0.6817    0.6817  Vector                     Cats.md
   ⚪ Chroma                             76        0.3115     0.6885    0.6885  Vector                     Pferde.pdf
   ⚪ Chroma                             77        0.2993     0.7007    0.7007  Vector                     Pferde.pdf
   ⚪ Chroma                             78        0.2977     0.7023    0.7023  Vector                     Kamele.txt
   ⚪ Chroma                             79        0.2931     0.7069    0.7069  Vector                     Cats.md
   ⚪ Chroma                             80        0.2905     0.7095    0.7095  Vector                     Cats.md
   ⚪ Chroma                             81        0.2865     0.7135    0.7135  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             82        0.2759     0.7241    0.7241  Vector                     Fish.txt
   ⚪ Chroma                             83        0.2668     0.7332    0.7332  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             84        0.2662     0.7338    0.7338  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             85        0.2659     0.7341    0.7341  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             86        0.2611     0.7389    0.7389  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             87        0.2354     0.7646    0.7646  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             88        0.2184     0.7816    0.7816  Vector                     Pferde.pdf
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='What do hedgehogs eat?'
↳                                   staged='What do hedgehogs eat?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='What do hedgehogs eat?'
↳                                   staged='Was essen Igel?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'What do hedgehogs eat?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Was essen Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'What do hedgehogs eat?'
🟢 BM25                           BM25 retrieval returned 11 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        7.6994         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        6.7626         BM25                Mealworm.pdf
   ⚪ BM25                                3        4.7332         BM25                Meerkats.md
   ⚪ BM25                                4        3.6922         BM25                Lions.pptx
   ⚪ BM25                                5        3.4623         BM25                Hedgehogs.pdf
   ⚪ BM25                                6        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                7        2.6113         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                                9        2.4508         BM25                Fish.txt
   ⚪ BM25                               10        2.1181         BM25                Fish.txt
   ⚪ BM25                               11        1.6779         BM25                Hedgehogs.pdf
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='What do hedgehogs eat?'; hits={'BM25': 11, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Was essen Igel?'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🔵 Graph                          Query: 'What do hedgehogs eat?'
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               2     2186.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               3     1369.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               4      725.0000              Graph          Fish.txt
   ⚪ Graph                               5      687.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               6      536.0000              Graph          Fish.txt
   ⚪ Graph                               7      528.0000              Graph          Fish.txt
   ⚪ Graph                               8      502.0000              Graph          Mealworm.pdf
   ⚪ Graph                               9      456.0000              Graph          Mealworm.pdf
   ⚪ Graph                              10      411.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              11      337.0000              Graph          Mealworm.pdf
   ⚪ Graph                              12      317.0000              Graph          Apes.docx
   ⚪ Graph                              13      296.0000              Graph          Fish.txt
   ⚪ Graph                              14      289.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              15      261.0000              Graph          Fish.txt
   ⚪ Graph                              16      201.0000              Graph          Cats.md
   ⚪ Graph                              17      183.0000              Graph          Mealworm.pdf
   ⚪ Graph                              18      179.0000              Graph          Mealworm.pdf
   ⚪ Graph                              19      177.0000              Graph          Cats.md
   ⚪ Graph                              20      158.0000              Graph          Apes.docx
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🔵 Regex                          Query: 'What do hedgehogs eat?'
🟢 Regex                          Regex retrieval returned 2 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ Regex                               1        3.2500         1         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               2        3.2500         1         1                    Regex    Mealworm.pdf
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='What do hedgehogs eat?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 2}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Was essen Igel?'
🟢 Graph                          Graph retrieval returned 10 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     1792.0000              Graph          Pferde.pdf
   ⚪ Graph                               2     1771.0000              Graph          Kamele.txt
   ⚪ Graph                               3      326.0000              Graph          Kamele.txt
   ⚪ Graph                               4      311.0000              Graph          Pferde.pdf
   ⚪ Graph                               5      261.0000              Graph          Pferde.pdf
   ⚪ Graph                               6      207.0000              Graph          Kamele.txt
   ⚪ Graph                               7      202.0000              Graph          Kamele.txt
   ⚪ Graph                               8      140.0000              Graph          Pferde.pdf
   ⚪ Graph                               9       89.0000              Graph          Kamele.txt
   ⚪ Graph                              10       76.0000              Graph          Kamele.txt
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 10, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Was essen Igel?'
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Was essen Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=0 hits: {'vector': 88, 'bm25': 11, 'graph': 60, 'regex': 2}
   ⚪ KeywordActionSplitter          Local query_id=1: 'Where do hedgehogs live?'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        query language flow: user=en current=en rewrite=en retrieval=en
🔵 Retrieval Orchestration        retriever: Vector     query: 'Where do hedgehogs live?' dispatch query
🔵 Chroma                         Querying Chroma DB on vector store D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3 for language en
🔵 Chroma                         Query: 'Where do hedgehogs live?'
   ⚪ Chroma                            Pos   ChromaScore  ChromaSim  Distance                Retrievers   File
   ⚪ Chroma                         ------------------------------------------------------------------------------------------
   ⚪ Chroma                              1        0.6889     0.3111    0.3111  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              2        0.6844     0.3156    0.3156  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              3        0.6225     0.3775    0.3775  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              4        0.6034     0.3966    0.3966  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              5        0.6020     0.3980    0.3980  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              6        0.5869     0.4131    0.4131  Vector                     Hedgehogs.pdf
   ⚪ Chroma                              7        0.4994     0.5006    0.5006  Vector                     Apes.docx
   ⚪ Chroma                              8        0.4972     0.5028    0.5028  Vector                     Apes.docx
   ⚪ Chroma                              9        0.4918     0.5082    0.5082  Vector                     Meerkats.md
   ⚪ Chroma                             10        0.4891     0.5109    0.5109  Vector                     Lions.pptx
   ⚪ Chroma                             11        0.4665     0.5335    0.5335  Vector                     Apes.docx
   ⚪ Chroma                             12        0.4499     0.5501    0.5501  Vector                     Apes.docx
   ⚪ Chroma                             13        0.4335     0.5665    0.5665  Vector                     Elephants.jpg
   ⚪ Chroma                             14        0.4323     0.5677    0.5677  Vector                     Fish.txt
   ⚪ Chroma                             15        0.4292     0.5708    0.5708  Vector                     Kamele.txt
   ⚪ Chroma                             16        0.4237     0.5763    0.5763  Vector                     Fish.txt
   ⚪ Chroma                             17        0.4223     0.5777    0.5777  Vector                     Apes.docx
   ⚪ Chroma                             18        0.4143     0.5857    0.5857  Vector                     Mealworm.pdf
   ⚪ Chroma                             19        0.4120     0.5880    0.5880  Vector                     Mealworm.pdf
   ⚪ Chroma                             20        0.4041     0.5959    0.5959  Vector                     Lions.pptx
   ⚪ Chroma                             21        0.4038     0.5962    0.5962  Vector                     Lions.pptx
   ⚪ Chroma                             22        0.4037     0.5963    0.5963  Vector                     Fish.txt
   ⚪ Chroma                             23        0.4007     0.5993    0.5993  Vector                     Cats.md
   ⚪ Chroma                             24        0.3982     0.6018    0.6018  Vector                     Cats.md
   ⚪ Chroma                             25        0.3980     0.6020    0.6020  Vector                     Cats.md
   ⚪ Chroma                             26        0.3963     0.6037    0.6037  Vector                     LionsAndApes.xlsx
   ⚪ Chroma                             27        0.3927     0.6073    0.6073  Vector                     Cats.md
   ⚪ Chroma                             28        0.3923     0.6077    0.6077  Vector                     Cats.md
   ⚪ Chroma                             29        0.3899     0.6101    0.6101  Vector                     Dogs.png
   ⚪ Chroma                             30        0.3797     0.6203    0.6203  Vector                     Cats.md
   ⚪ Chroma                             31        0.3785     0.6215    0.6215  Vector                     Pferde.pdf
   ⚪ Chroma                             32        0.3772     0.6228    0.6228  Vector                     Meerkats.md
   ⚪ Chroma                             33        0.3747     0.6253    0.6253  Vector                     Mealworm.pdf
   ⚪ Chroma                             34        0.3739     0.6261    0.6261  Vector                     Cats.md
   ⚪ Chroma                             35        0.3738     0.6262    0.6262  Vector                     Dogs.png
   ⚪ Chroma                             36        0.3692     0.6308    0.6308  Vector                     Cats.md
   ⚪ Chroma                             37        0.3659     0.6341    0.6341  Vector                     Cats.md
   ⚪ Chroma                             38        0.3656     0.6344    0.6344  Vector                     Apes.docx
   ⚪ Chroma                             39        0.3647     0.6353    0.6353  Vector                     Cats.md
   ⚪ Chroma                             40        0.3608     0.6392    0.6392  Vector                     Meerkats.md
   ⚪ Chroma                             41        0.3587     0.6413    0.6413  Vector                     Meerkats.md
   ⚪ Chroma                             42        0.3566     0.6434    0.6434  Vector                     Cats.md
   ⚪ Chroma                             43        0.3532     0.6468    0.6468  Vector                     Cats.md
   ⚪ Chroma                             44        0.3505     0.6495    0.6495  Vector                     Mealworm.pdf
   ⚪ Chroma                             45        0.3497     0.6503    0.6503  Vector                     Fish.txt
   ⚪ Chroma                             46        0.3492     0.6508    0.6508  Vector                     Meerkats.md
   ⚪ Chroma                             47        0.3489     0.6511    0.6511  Vector                     Cats.md
   ⚪ Chroma                             48        0.3455     0.6545    0.6545  Vector                     Fish.txt
   ⚪ Chroma                             49        0.3448     0.6552    0.6552  Vector                     Kamele.txt
   ⚪ Chroma                             50        0.3427     0.6573    0.6573  Vector                     Meerkats.md
   ⚪ Chroma                             51        0.3414     0.6586    0.6586  Vector                     Meerkats.md
   ⚪ Chroma                             52        0.3395     0.6605    0.6605  Vector                     Lions.pptx
   ⚪ Chroma                             53        0.3387     0.6613    0.6613  Vector                     Cats.md
   ⚪ Chroma                             54        0.3373     0.6627    0.6627  Vector                     Kamele.txt
   ⚪ Chroma                             55        0.3354     0.6646    0.6646  Vector                     Dogs.png
   ⚪ Chroma                             56        0.3319     0.6681    0.6681  Vector                     Cats.md
   ⚪ Chroma                             57        0.3314     0.6686    0.6686  Vector                     Cats.md
   ⚪ Chroma                             58        0.3313     0.6687    0.6687  Vector                     Kamele.txt
   ⚪ Chroma                             59        0.3310     0.6690    0.6690  Vector                     Cats.md
   ⚪ Chroma                             60        0.3286     0.6714    0.6714  Vector                     Cats.md
   ⚪ Chroma                             61        0.3279     0.6721    0.6721  Vector                     Cats.md
   ⚪ Chroma                             62        0.3277     0.6723    0.6723  Vector                     Lions.pptx
   ⚪ Chroma                             63        0.3245     0.6755    0.6755  Vector                     Cats.md
   ⚪ Chroma                             64        0.3234     0.6766    0.6766  Vector                     Cats.md
   ⚪ Chroma                             65        0.3212     0.6788    0.6788  Vector                     Cats.md
   ⚪ Chroma                             66        0.3199     0.6801    0.6801  Vector                     Kamele.txt
   ⚪ Chroma                             67        0.3180     0.6820    0.6820  Vector                     Cats.md
   ⚪ Chroma                             68        0.3180     0.6820    0.6820  Vector                     Kamele.txt
   ⚪ Chroma                             69        0.3176     0.6824    0.6824  Vector                     Cats.md
   ⚪ Chroma                             70        0.3158     0.6842    0.6842  Vector                     Pferde.pdf
   ⚪ Chroma                             71        0.3153     0.6847    0.6847  Vector                     Cats.md
   ⚪ Chroma                             72        0.3139     0.6861    0.6861  Vector                     Cats.md
   ⚪ Chroma                             73        0.3112     0.6888    0.6888  Vector                     Cats.md
   ⚪ Chroma                             74        0.3013     0.6987    0.6987  Vector                     Cats.md
   ⚪ Chroma                             75        0.2993     0.7007    0.7007  Vector                     Cats.md
   ⚪ Chroma                             76        0.2990     0.7010    0.7010  Vector                     Cats.md
   ⚪ Chroma                             77        0.2981     0.7019    0.7019  Vector                     Cats.md
   ⚪ Chroma                             78        0.2793     0.7207    0.7207  Vector                     Cats.md
   ⚪ Chroma                             79        0.2788     0.7212    0.7212  Vector                     Pferde.pdf
   ⚪ Chroma                             80        0.2753     0.7247    0.7247  Vector                     Fish.txt
   ⚪ Chroma                             81        0.2555     0.7445    0.7445  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             82        0.2507     0.7493    0.7493  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             83        0.2495     0.7505    0.7505  Vector                     Mealworm.pdf
   ⚪ Chroma                             84        0.2352     0.7648    0.7648  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             85        0.2164     0.7836    0.7836  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             86        0.2124     0.7876    0.7876  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             87        0.2044     0.7956    0.7956  Vector                     BlazingFast_Workstation.md
   ⚪ Chroma                             88        0.1825     0.8175    0.8175  Vector                     Pferde.pdf
🟢 Chroma                         Querying Chroma DB query returned 88 chunks
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Where do hedgehogs live?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='Where do hedgehogs live?'
↳                                   staged='Wo leben Igel?'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: en      query: 'Where do hedgehogs live?'
🔵 Retrieval Orchestration        retrievers='BM25/Graph/Regex' language: de      query: 'Wo leben Igel?'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'Where do hedgehogs live?'
🟢 BM25                           BM25 retrieval returned 22 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        7.1285         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        5.3120         BM25                Fish.txt
   ⚪ BM25                                3        3.6922         BM25                Lions.pptx
   ⚪ BM25                                4        3.3358         BM25                Hedgehogs.pdf
   ⚪ BM25                                5        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                6        2.9300         BM25                Mealworm.pdf
   ⚪ BM25                                7        2.6113         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                                9        2.4929         BM25                Cats.md
   ⚪ BM25                               10        2.2591         BM25                Meerkats.md
   ⚪ BM25                               11        2.2516         BM25                Elephants.jpg
   ⚪ BM25                               12        2.2212         BM25                Cats.md
   ⚪ BM25                               13        2.0337         BM25                Apes.docx
   ⚪ BM25                               14        1.9879         BM25                Cats.md
   ⚪ BM25                               15        1.9731         BM25                Lions.pptx
   ⚪ BM25                               16        1.7989         BM25                Apes.docx
   ⚪ BM25                               17        1.7113         BM25                Fish.txt
   ⚪ BM25                               18        1.6954         BM25                Apes.docx
   ⚪ BM25                               19        1.6779         BM25                Hedgehogs.pdf
   ⚪ BM25                               20        1.5560         BM25                Cats.md
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='Where do hedgehogs live?'; hits={'BM25': 22, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Wo leben Igel?'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language en
🔵 Graph                          Query: 'Where do hedgehogs live?'
🟢 Graph                          Graph retrieval returned 50 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ Graph                               1     2475.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               2     2186.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               3     1369.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               4      725.0000              Graph          Fish.txt
   ⚪ Graph                               5      687.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                               6      536.0000              Graph          Fish.txt
   ⚪ Graph                               7      528.0000              Graph          Fish.txt
   ⚪ Graph                               8      502.0000              Graph          Mealworm.pdf
   ⚪ Graph                               9      456.0000              Graph          Mealworm.pdf
   ⚪ Graph                              10      411.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              11      337.0000              Graph          Mealworm.pdf
   ⚪ Graph                              12      317.0000              Graph          Apes.docx
   ⚪ Graph                              13      296.0000              Graph          Fish.txt
   ⚪ Graph                              14      289.0000              Graph          Hedgehogs.pdf
   ⚪ Graph                              15      261.0000              Graph          Fish.txt
   ⚪ Graph                              16      201.0000              Graph          Cats.md
   ⚪ Graph                              17      183.0000              Graph          Mealworm.pdf
   ⚪ Graph                              18      179.0000              Graph          Mealworm.pdf
   ⚪ Graph                              19      177.0000              Graph          Cats.md
   ⚪ Graph                              20      158.0000              Graph          Apes.docx
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 50, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language en
🔵 Regex                          Query: 'Where do hedgehogs live?'
🟢 Regex                          Regex retrieval returned 7 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ Regex                               1        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               2        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               3        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               4        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               5        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               6        1.0000         0         1                    Regex    Hedgehogs.pdf
   ⚪ Regex                               7        1.0000         0         1                    Regex    Mealworm.pdf
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=en; query='Where do hedgehogs live?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 7}
🔵 Graph                          Querying graph index on collection Test_embedder_bge_m3 for language de
🔵 Graph                          Query: 'Wo leben Igel?'
🟢 Graph                          Graph retrieval returned 0 chunks
   ⚪ Graph                             Pos    GraphScore                Retrievers   File
   ⚪ Graph                          -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Graph; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Regex                          Querying regex index on collection Test_embedder_bge_m3 for language de
🔵 Regex                          Query: 'Wo leben Igel?'
🟢 Regex                          Regex retrieval returned 0 chunks
   ⚪ Regex                             Pos    RegexScore   VerbHit   NounHit                Retrievers   File
   ⚪ Regex                          ----------------------------------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=Regex; language=de; query='Wo leben Igel?'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
   ⚪ KeywordActionSplitter          query_id=1 hits: {'vector': 88, 'bm25': 22, 'graph': 50, 'regex': 7}
   ⚪ KeywordActionSplitter          BM25 keyword query: 'hedgehog diet habitat distribution'
   ⚪ QueryPlan                      Step 4: document languages=['de', 'en']; active/present=['de', 'en']; metadata limit=whole collection
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=en retrievers=BM25/Graph/Regex shaping=on changed=0
↳                                 primary_query source=REWRITTEN_QUERY lang=en->en
↳                                   original='hedgehog diet habitat distribution'
↳                                   staged='hedgehog diet habitat distribution'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->en
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->en count=0
🔵 Retrieval Orchestration        idx_stage flow=NATIVE_ALL language=de retrievers=BM25/Graph/Regex shaping=on changed=1
↳                                 primary_query source=REWRITTEN_QUERY lang=en->de
↳                                   original='hedgehog diet habitat distribution'
↳                                   staged='Hedgehog-Diät Habitatverteilung'
↳                                 guardrail_query source=TRANSLATED_QUERY lang=en->de
↳                                   value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)
↳                                 alternatives source=REWRITTEN_QUERY lang=en->de count=0
🔵 Retrieval Orchestration        retrievers='BM25' language: en      query: 'hedgehog diet habitat distribution'
🔵 Retrieval Orchestration        retrievers='BM25' language: de      query: 'Hedgehog-Diät Habitatverteilung'
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language en
🔵 BM25                           Query: 'hedgehog diet habitat distribution'
🟢 BM25                           BM25 retrieval returned 15 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ BM25                                1        8.0581         BM25                Hedgehogs.pdf
   ⚪ BM25                                2        7.3605         BM25                Hedgehogs.pdf
   ⚪ BM25                                3        4.2429         BM25                Hedgehogs.pdf
   ⚪ BM25                                4        3.5639         BM25                Mealworm.pdf
   ⚪ BM25                                5        3.4958         BM25                Apes.docx
   ⚪ BM25                                6        3.4623         BM25                Hedgehogs.pdf
   ⚪ BM25                                7        3.1683         BM25                Hedgehogs.pdf
   ⚪ BM25                                8        3.0847         BM25                Lions.pptx
   ⚪ BM25                                9        2.9300         BM25                Mealworm.pdf
   ⚪ BM25                               10        2.6122         BM25                Lions.pptx
   ⚪ BM25                               11        2.5934         BM25                Hedgehogs.pdf
   ⚪ BM25                               12        2.4029         BM25                Fish.txt
   ⚪ BM25                               13        1.9496         BM25                Meerkats.md
   ⚪ BM25                               14        1.9432         BM25                Dogs.png
   ⚪ BM25                               15        1.4848         BM25                Fish.txt
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=en; query='hedgehog diet habitat distribution'; hits={'BM25': 15, 'Graph': 0, 'Regex': 0}
🔵 BM25                           Querying bm25 index on collection Test_embedder_bge_m3 for language de
🔵 BM25                           Query: 'Hedgehog-Diät Habitatverteilung'
🟢 BM25                           BM25 retrieval returned 0 chunks
   ⚪ BM25                              Pos     BM25Score                Retrievers   File
   ⚪ BM25                           -----------------------------------------------------------------------
   ⚪ QueryPlan                      Step 6: retriever=BM25; language=de; query='Hedgehog-Diät Habitatverteilung'; hits={'BM25': 0, 'Graph': 0, 'Regex': 0}
🔵 Retrieval Orchestration        language: en      local docs fetched vector=88 bm25=28 graph=60 regex=7
🔵 Retrieval Orchestration        language: en      web stage skipped (web_mode=local_only)
🔵 Retrieval Orchestration        language: en      merge candidates and build context
🔵 Merge                          Language-scoped RRF candidate pool languages=2 per_language={'en': 78, 'de': 10} interleaved=88/100
   ⚪ Merge                             Pos    RRFScore                            Retrievers  File
   ⚪ Merge                          ----------------------------------------------------------------------------------
   ⚪ Merge                               1      0.0635              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               2      0.0323              Vector      Graph         Kamele.txt
   ⚪ Merge                               3      0.0627              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               4      0.0313              Vector      Graph         Kamele.txt
   ⚪ Merge                               5      0.0618              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               6      0.0312              Vector      Graph         Pferde.pdf
   ⚪ Merge                               7      0.0614              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                               8      0.0311              Vector      Graph         Pferde.pdf
   ⚪ Merge                               9      0.0612              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                              10      0.0310              Vector      Graph         Kamele.txt
   ⚪ Merge                              11      0.0602              Vector BM25 Graph Regex   Hedgehogs.pdf
   ⚪ Merge                              12      0.0306              Vector      Graph         Kamele.txt
   ⚪ Merge                              13      0.0595              Vector BM25 Graph Regex   Mealworm.pdf
   ⚪ Merge                              14      0.0303              Vector      Graph         Kamele.txt
   ⚪ Merge                              15      0.0430              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              16      0.0299              Vector      Graph         Pferde.pdf
   ⚪ Merge                              17      0.0416              Vector BM25 Graph         Lions.pptx
   ⚪ Merge                              18      0.0292              Vector      Graph         Kamele.txt
   ⚪ Merge                              19      0.0410              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              20      0.0290              Vector      Graph         Pferde.pdf
   ⚪ Merge                              21      0.0408              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              22      0.0405              Vector BM25 Graph         Mealworm.pdf
   ⚪ Merge                              23      0.0400              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              24      0.0399              Vector BM25 Graph         Fish.txt
   ⚪ Merge                              25      0.0378              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              26      0.0375              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              27      0.0375              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              28      0.0369              Vector BM25 Graph         Elephants.jpg
   ⚪ Merge                              29      0.0366              Vector BM25 Graph         Lions.pptx
   ⚪ Merge                              30      0.0352              Vector BM25 Graph         Apes.docx
   ⚪ Merge                              31      0.0342              Vector BM25 Graph         Meerkats.md
   ⚪ Merge                              32      0.0341              Vector BM25 Graph         Cats.md
   ⚪ Merge                              33      0.0334              Vector BM25 Graph         Cats.md
   ⚪ Merge                              34      0.0330              Vector BM25 Graph         Cats.md
   ⚪ Merge                              35      0.0299              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              36      0.0266              Vector      Graph         Apes.docx
   ⚪ Merge                              37      0.0264              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              38      0.0256              Vector BM25               Lions.pptx
   ⚪ Merge                              39      0.0247              Vector BM25               Cats.md
   ⚪ Merge                              40      0.0236              Vector      Graph         Cats.md
   ⚪ Merge                              41      0.0227              Vector BM25               Dogs.png
   ⚪ Merge                              42      0.0224              Vector BM25               Cats.md
   ⚪ Merge                              43      0.0223              Vector      Graph         Fish.txt
   ⚪ Merge                              44      0.0222              Vector      Graph         Fish.txt
   ⚪ Merge                              45      0.0213              Vector      Graph         Cats.md
   ⚪ Merge                              46      0.0210              Vector      Graph         Cats.md
   ⚪ Merge                              47      0.0209              Vector      Graph         Cats.md
   ⚪ Merge                              48      0.0207              Vector      Graph         Mealworm.pdf
   ⚪ Merge                              49      0.0205              Vector      Graph         Meerkats.md
   ⚪ Merge                              50      0.0205              Vector      Graph         Dogs.png
   ⚪ Merge                              51      0.0200              Vector      Graph         Cats.md
   ⚪ Merge                              52      0.0197              Vector      Graph         Cats.md
   ⚪ Merge                              53      0.0196              Vector      Graph         Cats.md
   ⚪ Merge                              54      0.0193              Vector      Graph         Cats.md
   ⚪ Merge                              55      0.0193              Vector      Graph         Lions.pptx
   ⚪ Merge                              56      0.0187              Vector      Graph         Cats.md
   ⚪ Merge                              57      0.0184              Vector      Graph         Cats.md
   ⚪ Merge                              58      0.0181              Vector      Graph         Cats.md
   ⚪ Merge                              59      0.0180              Vector      Graph         Lions.pptx
   ⚪ Merge                              60      0.0176              Vector      Graph         Cats.md
   ⚪ Merge                              61      0.0176              Vector      Graph         Cats.md
   ⚪ Merge                              62      0.0175              Vector      Graph         Fish.txt
   ⚪ Merge                              63      0.0171              Vector      Graph         Cats.md
   ⚪ Merge                              64      0.0170              Vector      Graph         Cats.md
   ⚪ Merge                              65      0.0127              Vector                    Cats.md
   ⚪ Merge                              66      0.0119              Vector                    Cats.md
   ⚪ Merge                              67      0.0108              Vector                    LionsAndApes.xlsx
   ⚪ Merge                              68      0.0105              Vector                    Cats.md
   ⚪ Merge                              69      0.0103              Vector                    Dogs.png
   ⚪ Merge                              70      0.0101              Vector                    Cats.md
   ⚪ Merge                              71      0.0099              Vector                    Meerkats.md
   ⚪ Merge                              72      0.0098              Vector                    Cats.md
   ⚪ Merge                              73      0.0094              Vector                    Apes.docx
   ⚪ Merge                              74      0.0093              Vector                    Cats.md
   ⚪ Merge                              75      0.0093              Vector                    Meerkats.md
   ⚪ Merge                              76      0.0092              Vector                    Cats.md
   ⚪ Merge                              77      0.0091              Vector                    Cats.md
   ⚪ Merge                              78      0.0087              Vector                    Cats.md
   ⚪ Merge                              79      0.0085              Vector                    Meerkats.md
   ⚪ Merge                              80      0.0084              Vector                    Cats.md
   ⚪ Merge                              81      0.0081              Vector                    Cats.md
   ⚪ Merge                              82      0.0076              Vector                    Cats.md
   ⚪ Merge                              83      0.0075              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              84      0.0075              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              85      0.0074              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              86      0.0074              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              87      0.0073              Vector                    BlazingFast_Workstation.md
   ⚪ Merge                              88      0.0072              Vector                    BlazingFast_Workstation.md
🔵 ChunkDedup                     Removed 1 near-duplicate chunk(s) (threshold=0.85, include_web=on, kept 87)
🔵 Rerank                         Pre-rerank pool local=87 web=0 total=87 original_leg=off lang=en added[V/B/G/R]=0/0/0/0
🔵 Rerank                         Rerank query: 'What do hedgehogs eat?\nWhere do hedgehogs live?'
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='What do hedgehogs eat?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9984), 2:Mealworm.pdf (raw=0.6254), 3:Hedgehogs.pdf (raw=0.0726), 4:Hedgehogs.pdf (raw=0.0658), 5:Hedgehogs.pdf (raw=0.0286)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Was essen Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=de top5=[1:Kamele.txt (raw=0.0043), 2:Kamele.txt (raw=0.0014), 3:Kamele.txt (raw=0.0005), 4:Kamele.txt (raw=0.0002), 5:Pferde.pdf (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9984     0.5655     0.0244
🔵 Rerank summary                 de                      9     0.0043     0.0021     0.0007
🔵 Rerank                         Passing language=en chunks=78 to reranker; query='Where do hedgehogs live?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 78 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=en top5=[1:Hedgehogs.pdf (raw=0.9675), 2:Hedgehogs.pdf (raw=0.9603), 3:Hedgehogs.pdf (raw=0.3416), 4:Hedgehogs.pdf (raw=0.3023), 5:Hedgehogs.pdf
↳                                 (raw=0.0836)]
🔵 Rerank                         Passing language=de chunks=9 to reranker; query='Wo leben Igel?'
🔵 Call LLM                       Stage: Cross-encode
🔵 Call LLM                       Model: bge-reranker prompt template: None purpose: Scoring 9 (query, passage) pair(s) via http://192.168.100.50:4000/v1/rerank
🔵 Rerank                         language=de top5=[1:Pferde.pdf (raw=0.0005), 2:Kamele.txt (raw=0.0004), 3:Kamele.txt (raw=0.0002), 4:Kamele.txt (raw=0.0002), 5:Kamele.txt (raw=0.0000)]
🔵 Rerank summary                 Language           Chunks    Top raw  Mean top3   Mean raw
🔵 Rerank summary                 en                     78     0.9675     0.7565     0.0357
🔵 Rerank summary                 de                      9     0.0005     0.0004     0.0002
🔵 Rerank                         Selected language=en by highest top raw reranker score=0.9984; top chunk='Hedgehogs.pdf'; passing 78 matching-language local candidates + 0 web candidates to chunk
↳                                 selection.
   ⚪ Rerank                            Pos    RawScore    AdjScore                Retrievers  File                                      Text
   ⚪ Rerank                         --------------------------------------------------------------------------------------------------------------
   ⚪ Rerank                              1      0.9984      1.0000  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their
   ⚪ Rerank                              2      0.9675      0.9691  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 hibernation in colder climate
   ⚪ Rerank                              3      0.9603      0.9619  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs a
   ⚪ Rerank                              4      0.6254      0.6264  Vector BM25 Graph Regex   Mealworm.pdf                              PDF page 2 mealworm biology and uses * l
   ⚪ Rerank                              5      0.3416      0.3422  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedg
   ⚪ Rerank                              6      0.3023      0.3028  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighb
   ⚪ Rerank                              7      0.0799      0.0800  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs
   ⚪ Rerank                              8      0.0258      0.0258  Vector BM25 Graph         Mealworm.pdf                              PDF page 1 mealworm husbandry facts * pr
   ⚪ Rerank                              9      0.0209      0.0209  Vector      Graph         Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test
   ⚪ Rerank                             10      0.0112      0.0112  Vector      Graph         Apes.docx                                 Orangutans are the only great apes found
   ⚪ Rerank                             11      0.0093      0.0093  Vector BM25 Graph         Elephants.jpg                             elephants large, long-lived mammals fami
   ⚪ Rerank                             12      0.0091      0.0091  Vector BM25 Graph         Meerkats.md                               meerkats: finding food meerkats dig thro
   ⚪ Rerank                             13      0.0075      0.0075  Vector BM25 Graph         Apes.docx                                 Gorillas are the largest living primates
   ⚪ Rerank                             14      0.0067      0.0067  Vector BM25 Graph         Apes.docx                                 Chimpanzees (Pan troglodytes) are found
   ⚪ Rerank                             15      0.0051      0.0051  Vector BM25 Graph         Fish.txt                                  ecological roles and importance fish are
   ⚪ Rerank                             16      0.0041      0.0041  Vector BM25 Graph         Meerkats.md                               meerkats are small members of the mongoo
   ⚪ Rerank                             17      0.0029      0.0029  Vector BM25 Graph         Lions.pptx                                Slide 3: Hunting and Diet Lions are coop
   ⚪ Rerank                             18      0.0021      0.0021  Vector BM25 Graph         Fish.txt                                   what fish are fish are a diverse group
   ⚪ Rerank                             19      0.0017      0.0017  Vector BM25               Lions.pptx                                Slide 1: Lions: The King of the Savanna
   ⚪ Rerank                             20      0.0014      0.0014  Vector BM25 Graph         Fish.txt                                  diversity: fish include jawless fishes (
   ⚪ Rerank                             21      0.0013      0.0013  Vector BM25 Graph         Lions.pptx                                Slide 4: Conservation Status Lions are c
   ⚪ Rerank                             22      0.0012      0.0012  Vector                    LionsAndApes.xlsx                         category detail value taxonomy scientifi
   ⚪ Rerank                             23      0.0010      0.0010  Vector                    Cats.md                                   - free feeding can lead to obesity. - pu
   ⚪ Rerank                             24      0.0008      0.0008  Vector BM25 Graph         Cats.md                                   cats have lived alongside humans for tho
   ⚪ Rerank                             25      0.0008      0.0008  Vector BM25 Graph         Apes.docx                                 Great apes (Hominidae) are the closest l
   ⚪ Rerank                             26      0.0008      0.0008  Vector BM25 Graph         Meerkats.md                               **are meerkats mammals?** yes. meerkats
   ⚪ Rerank                             27      0.0007      0.0007  Vector BM25               Dogs.png                                  tasks. understanding breed-specific ende
   ⚪ Rerank                             28      0.0007      0.0007  Vector                    Meerkats.md                               this reference points to an image outsid
   ⚪ Rerank                             29      0.0006      0.0006  Vector      Graph         Meerkats.md                               the following picture contains additiona
   ⚪ Rerank                             30      0.0006      0.0006  Vector                    Meerkats.md                               this second picture contains a different
   ⚪ Rerank                             31      0.0005      0.0005  Vector BM25 Graph         Cats.md                                   as placental mammals, cats give live bir
   ⚪ Rerank                             32      0.0005      0.0004  Vector      Graph         Cats.md                                   cats suffered during periods of supersti
   ⚪ Rerank                             33      0.0004      0.0004  Vector      Graph         Mealworm.pdf                              PDF page 3 Mealworm Classification Are m
   ⚪ Rerank                             34      0.0004      0.0004  Vector      Graph         Fish.txt                                  terminology explained cold-blooded: a co
   ⚪ Rerank                             35      0.0004      0.0004  Vector                    Dogs.png                                  , comprehensive text dogs dogs accompani
   ⚪ Rerank                             36      0.0004      0.0003  Vector      Graph         Cats.md                                   cats require: - taurine - arachidonic ac
   ⚪ Rerank                             37      0.0003      0.0003  Vector      Graph         Cats.md                                   - kingdom: animalia - phylum: chordata -
   ⚪ Rerank                             38      0.0003      0.0003  Vector                    Meerkats.md                               meerkats: lookout duty a meerkat sentry
   ⚪ Rerank                             39      0.0003      0.0003  Vector BM25 Graph         Apes.docx                                 All great ape species are either endange
   ⚪ Rerank                             40      0.0002      0.0002  Vector      Graph         Fish.txt                                  ectotherm: the preferred scientific term
   ⚪ Rerank                             41      0.0002      0.0002  Vector                    Cats.md                                   these breeds emerged without heavy human
   ⚪ Rerank                             42      0.0002      0.0002  Vector                    Cats.md                                   most adult cats are lactose intolerant.
   ⚪ Rerank                             43      0.0002      0.0002  Vector                    Cats.md                                   even well-fed cats hunt. the sequence: 1
   ⚪ Rerank                             44      0.0002      0.0001  Vector      Graph         Mealworm.pdf                              PDF page 2 Additional Mealworm Reference
   ⚪ Rerank                             45      0.0002      0.0001  Vector      Graph         Cats.md                                   cats were revered, often associated with
   ⚪ Rerank                             46      0.0002      0.0001  Vector      Graph         Dogs.png                                  impact dogs human well-being. despite ma
   ⚪ Rerank                             47      0.0001      0.0001  Vector                    Apes.docx                                 All great apes demonstrate remarkable co
   ⚪ Rerank                             48      0.0001      0.0001  Vector                    Cats.md                                   - climbing structures - scratching posts
   ⚪ Rerank                             49      0.0001      0.0001  Vector BM25               Cats.md                                   indoor cats often live 12–18 years; some
   ⚪ Rerank                             50      0.0001      0.0001  Vector                    Cats.md                                   a deep, structured exploration of domest
🔵 Rerank                         Reranking with bge-reranker returned 78 chunks
🔵 Chunk selection                Strategy 'DEFAULT' → ScoreRankedSelector
🔵 Score select                   logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)
🟣 Score select                         Logit [Sigmoid]       Thr      ΔProb  Retrievers                File                                      Text
🟣 Score select                   --------------------------------------------------------------------------------------------------------------------
🟣 Score select                    ✅    0.9984 [0.731]  (0.5000)    +0.2307  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their
🟣 Score select                    ✅    0.9675 [0.725]  (0.5000)    +0.2246  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 hibernation in colder climate
🟣 Score select                    ✅    0.9603 [0.723]  (0.5000)    +0.2232  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs a
🟣 Score select                    ✅    0.6254 [0.651]  (0.5000)    +0.1514  Vector BM25 Graph Regex   Mealworm.pdf                              PDF page 2 mealworm biology and uses * l
🟣 Score select                    ✅    0.3416 [0.585]  (0.5000)    +0.0846  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedg
🟣 Score select                    ✅    0.3023 [0.575]  (0.5000)    +0.0750  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighb
🟣 Score select                   ⬆✅    0.2325+[0.558]  (0.5000)    +0.0579  Vector BM25 Graph         Elephants.jpg                             elephants large, long-lived mammals fami
🟣 Score select                   ⬆✅    0.2243+[0.556]  (0.5000)    +0.0559  Vector                    LionsAndApes.xlsx                         category detail value taxonomy scientifi
🟣 Score select                    ✅    0.0799 [0.520]  (0.5000)    +0.0200  Vector BM25 Graph Regex   Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs
🟣 Score select                    ✅    0.0258 [0.506]  (0.5000)    +0.0064  Vector BM25 Graph         Mealworm.pdf                              PDF page 1 mealworm husbandry facts * pr
🟣 Score select                    ✅    0.0209 [0.505]  (0.5000)    +0.0052  Vector      Graph         Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test
🟣 Score select                    ✅    0.0112 [0.503]  (0.5000)    +0.0028  Vector      Graph         Apes.docx                                 Orangutans are the only great apes found
🟣 Score select                    ✅    0.0091 [0.502]  (0.5000)    +0.0023  Vector BM25 Graph         Meerkats.md                               meerkats: finding food meerkats dig thro
🟣 Score select                    ✅    0.0075 [0.502]  (0.5000)    +0.0019  Vector BM25 Graph         Apes.docx                                 Gorillas are the largest living primates
🟣 Score select                    ✅    0.0067 [0.502]  (0.5000)    +0.0017  Vector BM25 Graph         Apes.docx                                 Chimpanzees (Pan troglodytes) are found
🟣 Score select                    ✅    0.0051 [0.501]  (0.5000)    +0.0013  Vector BM25 Graph         Fish.txt                                  ecological roles and importance fish are
🟣 Score select                    ✅    0.0041 [0.501]  (0.5000)    +0.0010  Vector BM25 Graph         Meerkats.md                               meerkats are small members of the mongoo
🟣 Score select                    ✅    0.0029 [0.501]  (0.5000)    +0.0007  Vector BM25 Graph         Lions.pptx                                Slide 3: Hunting and Diet Lions are coop
🟣 Score select                    ✅    0.0021 [0.501]  (0.5000)    +0.0005  Vector BM25 Graph         Fish.txt                                   what fish are fish are a diverse group
🟣 Score select                    ✅    0.0017 [0.500]  (0.5000)    +0.0004  Vector BM25               Lions.pptx                                Slide 1: Lions: The King of the Savanna
🟣 Score select                    ✅    0.0014 [0.500]  (0.5000)    +0.0003  Vector BM25 Graph         Fish.txt                                  diversity: fish include jawless fishes (
🟣 Score select                    ✅    0.0013 [0.500]  (0.5000)    +0.0003  Vector BM25 Graph         Lions.pptx                                Slide 4: Conservation Status Lions are c
🟣 Score select                    ✅    0.0010 [0.500]  (0.5000)    +0.0003  Vector                    Cats.md                                   - free feeding can lead to obesity. - pu
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Cats.md                                   cats have lived alongside humans for tho
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Apes.docx                                 Great apes (Hominidae) are the closest l
🟣 Score select                    ✅    0.0008 [0.500]  (0.5000)    +0.0002  Vector BM25 Graph         Meerkats.md                               **are meerkats mammals?** yes. meerkats
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  Vector BM25               Dogs.png                                  tasks. understanding breed-specific ende
🟣 Score select                    ✅    0.0007 [0.500]  (0.5000)    +0.0002  Vector                    Meerkats.md                               this reference points to an image outsid
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0002  Vector      Graph         Meerkats.md                               the following picture contains additiona
🟣 Score select                    ✅    0.0006 [0.500]  (0.5000)    +0.0001  Vector                    Meerkats.md                               this second picture contains a different
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  Vector BM25 Graph         Cats.md                                   as placental mammals, cats give live bir
🟣 Score select                    ✅    0.0005 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   cats suffered during periods of supersti
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Mealworm.pdf                              PDF page 3 Mealworm Classification Are m
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Fish.txt                                  terminology explained cold-blooded: a co
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector                    Dogs.png                                  , comprehensive text dogs dogs accompani
🟣 Score select                    ✅    0.0004 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   cats require: - taurine - arachidonic ac
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector      Graph         Cats.md                                   - kingdom: animalia - phylum: chordata -
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector                    Meerkats.md                               meerkats: lookout duty a meerkat sentry
🟣 Score select                    ✅    0.0003 [0.500]  (0.5000)    +0.0001  Vector BM25 Graph         Apes.docx                                 All great ape species are either endange
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  Vector      Graph         Fish.txt                                  ectotherm: the preferred scientific term
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0001  Vector                    Cats.md                                   these breeds emerged without heavy human
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   most adult cats are lactose intolerant.
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   even well-fed cats hunt. the sequence: 1
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Mealworm.pdf                              PDF page 2 Additional Mealworm Reference
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats were revered, often associated with
🟣 Score select                    ✅    0.0002 [0.500]  (0.5000)    +0.0000  Vector      Graph         Dogs.png                                  impact dogs human well-being. despite ma
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Apes.docx                                 All great apes demonstrate remarkable co
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - climbing structures - scratching posts
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25               Cats.md                                   indoor cats often live 12–18 years; some
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   a deep, structured exploration of domest
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25               Cats.md                                   outdoor access: - pros: exercise, stimul
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector BM25 Graph         Cats.md                                   cats are often described as solitary, bu
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   they have a righting reflex, but falls f
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   free-roaming cats are estimated to kill
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   whiskers are deeply rooted sensory hairs
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - puzzle toys - training sessions - nove
🟣 Score select                    ✅    0.0001 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   spaying/neutering is essential to reduce
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Lions.pptx                                Slide 5: Lion Cubs and Reproduction Gest
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Lions.pptx                                Slide 2: Physical Characteristics Male l
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats dominate digital culture: - memes (
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats are crepuscular hunters with: - a h
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats are complex, adaptable, and endless
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats can detect frequencies up to ~64 kh
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats were not bred for specific tasks ea
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - human interaction - multi-cat househol
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats communicate through: - vocalization
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   kittens engage in: - stalking. - pouncin
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - dental disease - kidney disease - hype
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   the mechanism of purring is still debate
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    Cats.md                                   - regular veterinary checkups - vaccinat
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Cats.md                                   cats form strong bonds but express affec
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector      Graph         Fish.txt                                  poikilotherm: a term describing organism
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **os support**: certified for ubuntu 2
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **processors**: dual enterprise platin
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **storage subsystem**: 8x 4tb nvme u.2
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **graphics**: accommodates up to quad-
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                - **power delivery**: dual 2000w redunda
🟣 Score select                    ✅    0.0000 [0.500]  (0.5000)    +0.0000  Vector                    BlazingFast_Workstation.md                the blazingfast workstation is an enterp
🔵 Strategy: default              78 chunks selected after thresholding  0.5000  single-chunk boost ×1.25
🔵 Chunk selector: Score          Ranked     Selected 50 chunks.
🔵 Selected                       50 chunks selected
   ⚪ Selected                        #   Score [Sigmoid]  File                                      Text
   ⚪ Selected                       --------------------------------------------------------------------------------------------------------------------------------------------
   ⚪ Selected                        1    1.0000 [0.731]  Hedgehogs.pdf                             PDF page 1 hedgehogs are mammals. their diet includes beetles, caterpi
   ⚪ Selected                        2    0.9691 [0.725]  Hedgehogs.pdf                             PDF page 2 hibernation in colder climates, reducing metabolic rate to
   ⚪ Selected                        3    0.9619 [0.723]  Hedgehogs.pdf                             PDF page 1 Hedgehog Overview Hedgehogs are small animals known for the
   ⚪ Selected                        4    0.6264 [0.651]  Mealworm.pdf                              PDF page 2 mealworm biology and uses * life cycle: egg larva pupa beet
   ⚪ Selected                        5    0.3422 [0.585]  Hedgehogs.pdf                             PDF page 3 Conservation and threats Hedgehog populations face multiple
   ⚪ Selected                        6    0.3028 [0.575]  Hedgehogs.pdf                             PDF page 3 hedgehogs move between neighbouring spaces. Cultural and sc
   ⚪ Selected                        7    0.0800 [0.520]  Hedgehogs.pdf                             PDF page 2 Biology and anatomy Hedgehogs have a body plan optimized fo
   ⚪ Selected                        8    0.0258 [0.506]  Mealworm.pdf                              PDF page 1 mealworm husbandry facts * preferred diet: wheat bran and o
   ⚪ Selected                        9    0.0209 [0.505]  Mealworm.pdf                              PDF page 1 Mealworm Knowledge Base Test Document Information-rich RAG
   ⚪ Selected                       10    0.0112 [0.503]  Apes.docx                                 Orangutans are the only great apes found in Asia, inhabiting the rainf
   ⚪ Selected                       11    0.0093 [0.502]  Elephants.jpg                             elephants large, long-lived mammals family elephantidae, represented t
   ⚪ Selected                       12    0.0091 [0.502]  Meerkats.md                               meerkats: finding food meerkats dig through sand and soil with strong
   ⚪ Selected                       13    0.0075 [0.502]  Apes.docx                                 Gorillas are the largest living primates, with males weighing up to 20
   ⚪ Selected                       14    0.0067 [0.502]  Apes.docx                                 Chimpanzees (Pan troglodytes) are found across equatorial Africa. They
   ⚪ Selected                       15    0.0051 [0.501]  Fish.txt                                  ecological roles and importance fish are central to aquatic food webs:
   ⚪ Selected                       16    0.0041 [0.501]  Meerkats.md                               meerkats are small members of the mongoose family. their scientific na
   ⚪ Selected                       17    0.0029 [0.501]  Lions.pptx                                Slide 3: Hunting and Diet Lions are cooperative hunters, working toget
   ⚪ Selected                       18    0.0021 [0.501]  Fish.txt                                   what fish are fish are a diverse group of aquatic vertebrates that li
   ⚪ Selected                       19    0.0017 [0.500]  Lions.pptx                                Slide 1: Lions: The King of the Savanna Lions (Panthera leo) are the o
   ⚪ Selected                       20    0.0014 [0.500]  Fish.txt                                  diversity: fish include jawless fishes (lampreys, hagfish), cartilagin
   ⚪ Selected                       21    0.0013 [0.500]  Lions.pptx                                Slide 4: Conservation Status Lions are classified as Vulnerable by the
   ⚪ Selected                       22    0.0012 [0.500]  LionsAndApes.xlsx                         category detail value taxonomy scientific name panthera leo taxonomy f
   ⚪ Selected                       23    0.0010 [0.500]  Cats.md                                   - free feeding can lead to obesity. - puzzle feeders encourage natural
   ⚪ Selected                       24    0.0008 [0.500]  Cats.md                                   cats have lived alongside humans for thousands of years, yet they rema
   ⚪ Selected                       25    0.0008 [0.500]  Apes.docx                                 Great apes (Hominidae) are the closest living relatives to humans, sha
   ⚪ Selected                       26    0.0008 [0.500]  Meerkats.md                               **are meerkats mammals?** yes. meerkats are mammals; they belong to th
   ⚪ Selected                       27    0.0007 [0.500]  Dogs.png                                  tasks. understanding breed-specific endencies essential training, welf
   ⚪ Selected                       28    0.0007 [0.500]  Meerkats.md                               this reference points to an image outside both the project and doc_dir
   ⚪ Selected                       29    0.0006 [0.500]  Meerkats.md                               the following picture contains additional searchable information that
   ⚪ Selected                       30    0.0006 [0.500]  Meerkats.md                               this second picture contains a different set of facts. it should be in
   ⚪ Selected                       31    0.0005 [0.500]  Cats.md                                   as placental mammals, cats give live birth and nurse their young with
   ⚪ Selected                       32    0.0004 [0.500]  Cats.md                                   cats suffered during periods of superstition, especially black cats. i
   ⚪ Selected                       33    0.0004 [0.500]  Mealworm.pdf                              PDF page 3 Mealworm Classification Are mealworms mammals? No. Mealworm
   ⚪ Selected                       34    0.0004 [0.500]  Fish.txt                                  terminology explained cold-blooded: a common everyday phrase meaning a
   ⚪ Selected                       35    0.0004 [0.500]  Dogs.png                                  , comprehensive text dogs dogs accompanied humans tens thousands years
   ⚪ Selected                       36    0.0003 [0.500]  Cats.md                                   cats require: - taurine - arachidonic acid - preformed vitamin a - hig
   ⚪ Selected                       37    0.0003 [0.500]  Cats.md                                   - kingdom: animalia - phylum: chordata - class: mammalia (mammals) - o
   ⚪ Selected                       38    0.0003 [0.500]  Meerkats.md                               meerkats: lookout duty a meerkat sentry stands upright on a raised loo
   ⚪ Selected                       39    0.0003 [0.500]  Apes.docx                                 All great ape species are either endangered or critically endangered.
   ⚪ Selected                       40    0.0002 [0.500]  Fish.txt                                  ectotherm: the preferred scientific term for animals that rely mainly
   ⚪ Selected                       41    0.0002 [0.500]  Cats.md                                   these breeds emerged without heavy human intervention: - maine coon -
   ⚪ Selected                       42    0.0002 [0.500]  Cats.md                                   most adult cats are lactose intolerant. [section: the comprehensive fe
   ⚪ Selected                       43    0.0002 [0.500]  Cats.md                                   even well-fed cats hunt. the sequence: 1. detect 2. stalk 3. chase 4.
   ⚪ Selected                       44    0.0001 [0.500]  Mealworm.pdf                              PDF page 2 Additional Mealworm Reference Data The OCR images contain u
   ⚪ Selected                       45    0.0001 [0.500]  Cats.md                                   cats were revered, often associated with: - bastet (goddess of protect
   ⚪ Selected                       46    0.0001 [0.500]  Dogs.png                                  impact dogs human well-being. despite many strengths, dogs also face c
   ⚪ Selected                       47    0.0001 [0.500]  Apes.docx                                 All great apes demonstrate remarkable cognitive abilities including se
   ⚪ Selected                       48    0.0001 [0.500]  Cats.md                                   - climbing structures - scratching posts - window perches [section: th
   ⚪ Selected                       49    0.0001 [0.500]  Cats.md                                   indoor cats often live 12–18 years; some exceed 20. [section: the comp
   ⚪ Selected                       50    0.0001 [0.500]  Cats.md                                   a deep, structured exploration of domestic cats (felis catus) [section
   ⚪ KeywordActionSplitter          Final context query_id=0: 50 associated chunks for 'What do hedgehogs eat?' (association is not proof of answer support)
   ⚪ KeywordActionSplitter          Final context query_id=1: 50 associated chunks for 'Where do hedgehogs live?' (association is not proof of answer support)
   ⚪ ChunkSelect                    After chunk selection: 50/78 kept
🔵 Selection Confidence           🟢 HIGH C_final=0.78 evidence_chunks=50 rerank_fallback=off
🔵 Retrieval Orchestration        language: en      retrieval completed chosen=50 context_chars=42484
🔵 TokenBudget                    [openai/qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈8695 → max_output_tokens=2048
🔵 Resolved token params          max_output_tokens(api: max_tokens)=2048  num_ctx=32768  (override: max_tokens=None  num_ctx=None)
🔵 LLM Plan                       Answer generation: producing the final grounded response from retrieved context chunks.
🔵 TokenBudget                    [openai/qwen2_5_14b_instruct] num_ctx=32768 prompt≈8695 → num_predict=2048
🔵 Call LLM                       Stage: Run user prompt
🔵 Call LLM                       Model: openai/qwen2_5_14b_instruct prompt template: _PROMPT_CHAT purpose: Inference
🔵 Call LLM                       options: {'temperature': 0.1, 'top_k': 40, 'top_p': 0.92, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_14b_instruct took 00:17
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_compliance_language): HIGH (confidence: 100%, threshold: 60%)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at http://192.168.100.50:4000/v1
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
   ⚪ Grounding                      Inference answer before grounding validation:
   ↳                                 ### Answer
   ↳                                 Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails. They may also consume eggs and fruit. Hedgehogs are found in a wide range
   ↳                                 of habitats, including woodlands, grasslands, suburban gardens, and agricultural edges. They are native to parts of Europe, Asia, and Africa, with species adapted
   ↳                                 to local climates. Hedgehogs prefer environments that provide cover, such as hedgerows and mixed vegetation. Urban and suburban areas can also be hospitable when
   ↳                                 green spaces, hedges, and gardens are available.
   ↳
   ↳                                 ### Sources
   ↳                                 - **FileName**: Hedgehogs.pdf
   ↳                                   - **FilePath**: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ↳                                   - **Page**: 1
   ↳                                 - **FileName**: Hedgehogs.pdf
   ↳                                   - **FilePath**: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ↳                                   - **Page**: 2
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (answer_grounding_language): HIGH (confidence: 100%, threshold: 60%)
   ⚪ QueryRewrite                   Stored conversation annotations for turn 2 (8664 bytes).
🔵 Add chat context               Upserted turn 2 for chat_name=MyFirstChat file_tag='' lang='english' to Test_embedder_bge_m3_ChatContext
   ⚪ Retrieval Orchestration        Stored query history forms orig='what do hedgehogs eat and where do they live?' t1='What do hedgehogs eat?\nWhere do hedgehogs live?' t2='What do hedgehogs
   ↳                                 eat?\nWhere do hedgehogs live?' effective_reason='rewritten'
🔵 TokenBudget                    Authoritative budget=256 vs caller estimate=0; using authoritative value
🔵 TokenBudget                    [openai/qwen2_5_7b_instruct] num_ctx=8192 prompt≈464 → num_predict=256
🔵 Call LLM                       Stage: Answer-text LLM review
🔵 Call LLM                       Model: openai/qwen2_5_7b_instruct prompt template: None purpose: Judge
🔵 Call LLM                       options: {'temperature': 0.0, 'num_predict': 256, 'num_ctx': 8192} streaming: False
🔵 Call LLM                       Elapsed time calling: openai/qwen2_5_7b_instruct took 00:00
🔵 VisualMarker                   Hedgehogs.pdf: 67 new highlights on physical pages 1, 2, 3.
🔵 VisualMarker                   Prepared 1 highlighted document(s) (in memory)
💬 >
 📄 *Original query: "what do hedgehogs eat and where do they live?"*
 🔍 *Rewritten query: "What do hedgehogs eat? Where do hedgehogs live?"*

 🔎 *Expanded / alternate retrieval queries (executed):*
 • "What do hedgehogs eat?"
 • "Was essen Igel?"
 • "Where do hedgehogs live?"
 • "Wo leben Igel?"
 • "hedgehog diet habitat distribution"
 • "Hedgehog-Diät Habitatverteilung"

 ⚡ *Action: "(none)"*
 📋 Self-contained answer instruction: Using only the retrieved context, describe what hedgehogs eat and where they live.
 🎯 Resolved information subject: What do hedgehogs eat? Where do hedgehogs live?

 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------


 Answer:

 Answer

 Hedgehogs eat a diet that includes beetles, caterpillars, earthworms, slugs, and snails. They may also consume eggs and fruit. Hedgehogs are found in a wide range of habitats, including woodlands,
 grasslands, suburban gardens, and agricultural edges. They are native to parts of Europe, Asia, and Africa, with species adapted to local climates. Hedgehogs prefer environments that provide cover,
 such as hedgerows and mixed vegetation. Urban and suburban areas can also be hospitable when green spaces, hedges, and gardens are available.

 Sources

  • FileName: Hedgehogs.pdf
     • FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
     • Page: 1
  • FileName: Hedgehogs.pdf
     • FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
     • Page: 2
🔵 Grounded answer                Grounded browser page (click to open; expires after 1800 s or at shutdown):
   http://127.0.0.1:11436/marked/Kkux9yh9mcfm5WtWxv2llrvP8Y5sM7IDqlcFYE8oJpU.html
🔵 Marked sources                 1 highlighted document(s) (click a link to open; use 'Save As' in the viewer to keep a copy):
   📎 Hedgehogs.pdf (highlighted): file:///D:/RAG-LCC/tmp/ragchat/rag_marked_gva3hog5/Hedgehogs_marked.pdf


---
### Document metadata

- **Hedgehogs.pdf**
    - FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
    - DocTitle: Hedgehog Overview
    - Subject: Hedgehog facts and embedded-image OCR
    - Creator: Matplotlib v3.11.2, https://matplotlib.org
    - Producer: Matplotlib pdf backend v3.11.2
    - DocCreated: 2026-12-02 09:59:19+02:00
    - Pages: 1, 2, 3
- **Mealworm.pdf**
    - FilePath: D:/RAG-LCC/TestDocs/Mealworm.pdf
    - Producer: pypdf
    - Pages: 1, 2, 3
- **Apes.docx**
    - FilePath: D:/RAG-LCC/TestDocs/Apes.docx
    - Author: python-docx
    - DocCreated: 2013-12-23 23:15:00+00:00
    - DocModified: 2013-12-23 23:15:00+00:00
- **Elephants.jpg**
    - FilePath: D:/RAG-LCC/TestDocs/Elephants.jpg
    - FileSizeBytes: 282341
    - FileModified: 2026-06-23 14:17:15.110956
- **Meerkats.md**
    - FilePath: D:/RAG-LCC/TestDocs/Meerkats.md
    - FileSizeBytes: 1627
    - FileModified: 2026-11-30 18:36:41.382418
- **Fish.txt**
    - FilePath: D:/RAG-LCC/TestDocs/Fish.txt
    - FileSizeBytes: 3474
    - FileModified: 2026-06-23 14:17:15.094329
- **Lions.pptx**
    - FilePath: D:/RAG-LCC/TestDocs/Lions.pptx
    - DocCreated: 2013-01-27 09:14:16
    - DocModified: 2013-01-27 09:15:58
    - LastModifiedBy: Steve Canny
- **LionsAndApes.xlsx**
    - FilePath: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
    - Author: openpyxl
    - DocCreated: 2026-04-15 12:24:52
    - DocModified: 2026-04-15 12:24:52
- **Cats.md**
    - FilePath: D:/RAG-LCC/TestDocs/Cats.md
    - FileSizeBytes: 7323
    - FileModified: 2026-06-23 14:17:15.094329
- **Dogs.png**
    - FilePath: D:/RAG-LCC/TestDocs/Dogs.png
    - FileSizeBytes: 634064
    - FileModified: 2026-06-23 14:17:15.110956

 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

 Filter chain algo results

 Query compliance check



  ───────────────────────────────────────────────────────
  ✅ Depth    🟢 0 algos passed threshold  vs. required 2
  ✅ Breadth  🟢 1 algos had a score       vs. required 3


 Answer compliance check



  ───────────────────────────────────────────────────────
  ✅ Depth    🟢 1 algos passed threshold  vs. required 4
  ✅ Breadth  🟢 1 algos had a score       vs. required 4


 --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

 Answer confidence: 🟢 HIGH

 Heuristic Confidence:

  • C_final=0.78            : final confidence in [0,1] after penalties.
  • C_top=0.37              : weighted best-chunk signal (0.50 x top_score).
  • C_mean_top3=0.22        : weighted top-3 stability (0.30 x mean_top3).
  • C_coverage=0.15         : weighted evidence coverage (0.15 x coverage).
  • C_local=0.05            : weighted local-source share (0.05 x local_share).
  • C_fallback_penalty=0.00 : subtraction when low-confidence rerank fallback was used.
  • top_score=0.73          : strongest selected chunk confidence.
  • mean_top3=0.73          : average confidence of the top 3 selected chunks.
  • coverage=1.00           : selected_chunks / final_chunks_to_llm, capped at 1.00.
  • local_share=1.00        : fraction of selected chunks from local files.
  • evidence_chunks=50      : number of selected evidence chunks.
  • rerank_fallback=off     : whether fallback rerank logic was triggered.

 Static retrieval diagnostics (not answer-quality verification):

  • Evidence relevance   : heuristic=0.76 Top retrieval scores and fallback status; does not verify answer accuracy.
  • Retrieval coverage   : heuristic=1.00 Selected chunk count relative to the target, plus evidence quantity; does not measure answer completeness.
  • Evidence availability: heuristic=0.81 Retrieval relevance and chunk availability; does not verify citations or claim-to-source support.

 LLM review - answer text only (judge model: openai/qwen2_5_7b_instruct):

  • Internal consistency: llm=1.00 Judge rating of contradictions within the answer; does not verify factual correctness.
  • Explanation clarity : not assessed Judge rating of how understandable the explanation is; does not verify reasoning validity. Subjective ratings, not probabilities. The judge sees neither the
    question nor source evidence and may share the generator's blind spots. Accuracy, answer completeness, reasoning validity, and citation support: not assessed.
help? for help   show? for current values
key=value to set (e.g. strategy=default)   key! to pick (e.g. strategy! / orchestrator_flow!)   key- to unset (e.g. file-)   strategy*preset for quick defaults (e.g. strategy*narrow)
Press ↵ on an empty line to proceed to your query prompt
 🛠️  >
type new: your question to start a new topic
type summarize: [file name or path] (alias: summary:) to summarize a file
  No argument: use the pinned document, or open the path picker if none is pinned.
clear: clear terminal output  ·  b: back to settings
↵ to enter query  ·  ↵↵ to quit RAGChat
💬 Your actual query>

Exiting HarinezumIgel RAG chat.

🟢 RAG_CHAT_QUERIES:              0
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261202_105724.xlsx
🔵 Logs                           Have a look at RAG_CHAT_QUERIES .xlsx / .csv file D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261202_105724.xlsx /
↳                                 D:\RAG-LCC\logs\RAGChat\RAGChat_HUMAN_REVIEW_20261202_105724.csv
🔵 Logs                           Confidence log CSV: D:\RAG-LCC\logs\RAGChat\RAGChat_CONFIDENCE_FLAT_20261202_105724.csv
🔵 Logs                           Performance log: D:\RAG-LCC\logs\Performance\RAGChat_Performance_20261202_095752.log

🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_gva3hog5' deleted.
🟢                                Directory 'D:\RAG-LCC\tmp\ragchat\rag_marked_haohd6pz' deleted.
(.venv) PS D:\RAG-LCC>
```
