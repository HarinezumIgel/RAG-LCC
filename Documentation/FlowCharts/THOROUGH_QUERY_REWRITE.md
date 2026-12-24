# ENGLISH_ALL_MULTILEG Orchestration Flow

Formerly named `THOROUGH_QUERY_REWRITE` (the old name is still accepted as an alias).
The chart shows the configured profile before session overrides; runtime gates,
backend availability and retrieval results can skip individual stages. See
[`Config_Orchestrator.py`](../../src/Configuration/Config_Orchestrator.py) and
[`Orchestrator.py`](../../src/Orchestrator/Orchestrator.py). The shared rewrite
and split stages are detailed in
[`rag_query_rewrite_correct_flow.md`](rag_query_rewrite_correct_flow.md).

```mermaid
%%{init: {'theme':'base','themeVariables':{'background':'#f5efe3','mainBkg':'#f5efe3','primaryColor':'#ffffff','secondaryColor':'#ffffff','tertiaryColor':'#ffffff','primaryTextColor':'#111111','lineColor':'#333333'}}}%%
flowchart TD
    A["Orchestrator.run"] --> B["Resolve flow profile"]
    B --> Cfg["ENGLISH_ALL_MULTILEG profile<br/>use_secondary_query=on<br/>use_original_language_vector=on<br/>shape_indexed_queries=on<br/>translate_indexed_queries=on<br/>use_vector_alternates=on<br/>use_query_rewrite=on<br/>use_pronoun_substitution=on<br/>run_vector=on<br/>run_bm25=on<br/>run_graph=on<br/>run_regex=on<br/>run_rerank=on<br/>run_low_score_fallback=on<br/>run_low_recall_rescue=on<br/>run_grounding=on"]

    Cfg --> C["Apply flow controls to session flags<br/>keyword/action splitting defaults on"]
    C --> D["Prepare session context"]

    D --> E["Select rewrite mode<br/>salient modes resolve references before splitting;<br/>last_answer defers to normalization; off skips rewriting"]

    E --> EARLY{"Unresolved salient reference<br/>with splitter enabled?"}
    EARLY -- yes --> Abort
    EARLY -- no --> F{"Keyword/action splitting enabled?"}
    F -- yes --> F1["Split request; validate retrieval needs<br/>resolve action-only subject only from eligible history"]
    F1 --> VALID{"Decomposition and resolved references valid?<br/>eligible original-question fallback only"}
    VALID -- no --> Abort["Abort retrieval<br/>clarify or return empty context"]
    VALID -- yes --> F1a["Normalize each validated question<br/>translate to English when needed;<br/>preserve deterministic decisions;<br/>last_answer resolves only eligible contextual needs;<br/>no MultiQuery alternates"]
    F -- no --> F2["Normalize whole query<br/>translate to English when needed;<br/>preserve deterministic decisions;<br/>otherwise eligible last_answer rewrite"]
    F2 --> F2a{"MultiQuery enabled and<br/>no deterministic reference decision?"}
    F2a -- yes --> F2b["Generate eligible alternate queries"]
    F2a -- no --> F2c["Use normalized query only"]

    F1a --> G{"Retrieval gates pass?<br/>every retrieval question"}
    F2b --> G
    F2c --> G
    G -- no --> Abort
    G -- yes --> H["Resolve effective retrieve_mode<br/>no override in flow profile"]

    H --> I["Resolve flow query sources<br/>primary resolved retrieval query<br/>secondary translated query when eligible"]
    I --> J{"Secondary query differs from primary?"}
    J -- yes --> J1["Guardrail leg enabled"]
    J -- no --> J2["Guardrail leg disabled"]

    J1 --> K["Resolve original-language leg eligibility<br/>non-English original query and different text"]
    J2 --> K

    K --> L["Resolve stage execution gates<br/>local and web by retrieve_mode plus web_search plus flow knobs"]

    L --> M{"Run local stage?"}
    L --> N{"Run web stage?"}

    M -- yes --> M6["Indexed stage planning<br/>per-language iterations<br/>query shaping enabled"]
    M6 --> M1["Vector retriever<br/>resolved query plus optional guardrail fusion"]
    M1 --> M2["Vector alternates fanout when eligible"]
    M2 --> M3{"Original-language vector leg active?"}
    M3 -- yes --> M4["Run native-language vector leg<br/>and merge with Vector docs"]
    M3 -- no --> M5["Skip native vector leg"]

    M4 --> M7["Run indexed retrievers<br/>BM25 plus Graph plus Regex"]
    M5 --> M7
    M7 --> M8{"Original-language indexed leg active?"}
    M8 -- yes --> M9["Run native-language BM25 Graph Regex<br/>and merge"]
    M8 -- no --> M10["Use primary indexed results"]

    M9 --> Keywords["Split requests: add combined-keyword BM25 leg<br/>when keywords exist and BM25 is enabled with nonzero weight;<br/>fuse with per-question results"]
    M10 --> Keywords
    Keywords --> LocalOut["Local docs ready"]
    M -- no --> LocalSkip["Local stage skipped"]
    LocalSkip --> LocalOut

    N -- yes --> W1["Run web retriever stage"]
    W1 --> W2{"WEB_SEARCH_MODE allows web retrieval?"}
    W2 -- yes --> W3["Fetch web results<br/>optional BM25 cosine pre-filter"]
    W2 -- no --> W4["No web results"]
    W3 --> WebOut["Web docs ready"]
    W4 --> WebOut
    N -- no --> WebSkip["Web stage skipped"]
    WebSkip --> WebOut

    LocalOut --> Pool["Merge candidate pools<br/>language-scoped local fusion/cap when reranking"]
    WebOut --> Pool

    Pool --> N1["Chunk near-duplicate removal"]
    N1 --> N2{"Resolved rerank enabled?<br/>session override, otherwise run_rerank default"}
    N2 -- yes --> N3["Cross-encoder rerank<br/>local language queries or split needs;<br/>configured source for web/unmatched local chunks"]
    N2 -- no --> N4["Skip rerank"]

    N3 --> Language["When candidates match prepared language queries,<br/>keep winning local language by highest raw score<br/>plus web candidates"]
    Language --> N5["ChunkSelectionService thresholding"]
    N4 --> N5

    N5 --> N6{"Fallback enabled and best local sigmoid<br/>below local threshold?"}
    N6 -- yes --> N7["Fallback action<br/>bypass pool thresholding; use retrieval-score ranking<br/>apply strategy caps; short-circuit rescue"]
    N6 -- no --> N8["Keep strict rerank thresholding"]

    N7 --> O["Build context from selected chunks"]
    N8 --> N9{"Low-recall rescue enabled<br/>and triggered?"}
    N9 -- yes --> N10["Rescue action<br/>add bounded already-retrieved local misses;<br/>scope to represented files when paths exist;<br/>overlap required except reserved table;<br/>normal strategy ranking and caps still apply"]
    N9 -- no --> O
    N10 --> O

    O --> P["Return context and chunk count"]

    P --> Q["Answer generation stage Chatter"]
    Q --> R{"Grounding active?<br/>mark_text and enable_grounding"}
    R -- yes --> S["Grounded answer path<br/>marked-document output enabled"]
    R -- no --> T["Standard answer path"]

    classDef default fill:#ffffff,stroke:#333333,color:#111111
```

The shared plan can return clarification before splitting when salient reference
resolution fails. Self-contained split questions do not consult conversation
history. The rolling-history rewrite and strict native-language retry are not
reachable in the current orchestrated flow; their implementation remains deferred.
For split requests, the main local searches repeat per normalized need;
eligible secondary and original-language legs run only once per turn.
