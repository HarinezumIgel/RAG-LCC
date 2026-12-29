# RAG Load Output Example

Please note that the **actual output includes more colors**; copying and pasting from the VS Code terminal may reduce it.

```text
(.venv) PS D:\RAG-LCC> python .\src\Apps\RAGLoad.py
🔵 Config path                    Checking configured filesystem path slots (root guard + presence check).
🔵 Config path                    For file-like slots, present means the containing directory exists.
🔵 Config path                    DOC_DIR                                                -> D:\RAG-LCC\TestDocs                 present                 : YES
🔵 Config path                    LOG_FILE                                               -> D:\RAG-LCC\compliance.log           present (containing dir): YES
🔵 Config path                    _ABSOLUTE_PATH                                         -> D:\RAG-LCC                          present                 : YES
🔵 Config path                    _EXCLUSIONS_DIR                                        -> D:\RAG-LCC\Exclusions               present                 : YES
🔵 Config path                    _HF_HOME                                               -> C:\Users\YOUR_USER\.cache           present                 : YES
🔵 Config path                    _HF_HUB_CACHE                                          -> C:\Users\YOUR_USER\.cache\.hf-cache present                 : YES
🔵 Config path                    _LOG_DIRECTORY                                         -> D:\RAG-LCC\logs\RAGLoad             present (containing dir): YES
🔵 Config path                    _CHROMA_DB_DIR                                         -> D:\RAG-LCC\chromadb\docs            present                 : YES
🔵 Config path                    _BM25_INDEX.BM25_INDEX_DIR                             -> D:\RAG-LCC\chromadb\bm25            present                 : YES
🔵 Config path                    _GRAPH_INDEX.GRAPH_INDEX_DIR                           -> D:\RAG-LCC\chromadb\graph           present                 : YES
🔵 Config path                    _REGEX_INDEX.REGEX_INDEX_DIR                           -> D:\RAG-LCC\chromadb\regex           present                 : YES
🔵 Config path                    _DEFAULT_CA_BUNDLE_PATH                                -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES
🔵 Config path                    _MODELS.ollama._OLLAMA.CONNECTION.HTTPS.CA_BUNDLE_PATH -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES
🔵 Config path                    _MODELS.vllm._VLLM.CONNECTION.HTTPS.CA_BUNDLE_PATH     -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES


🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔
🦔                                                                      🦔
🦔                 HarinezumIgel RAGLoad                                🦔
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


🔵 VLLM                           Access to vLLM OpenAI-compatible Provider is enabled. https://192.168.100.50:4443/v1/chat/completions streaming: False
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 HF cache                       HF home: C:\Users\YOUR_USER\.cache HF hub cache: C:\Users\YOUR_USER\.cache\.hf-cache

                                  Running RAGLoad. Good luck!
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

🔵 License                        Checking license consent for active models: bge_m3._EMBED, vllm._VLLM
🟢 License                        All LICENSE.txt files for active models in Config_Models.py (see _MODELS) are consented
🟢 Argos License                  Consent valid for 8 configured language pair(s)
🟢 spaCy License                  Consent valid for 5 configured model(s)
🔵 HF Download                    _MODELS._EMBED: using remote vLLM model; skipping local weight download. Model licence verification remains required by
↳                                 Compliance.
🟢 BM25Scorer                     Initialized BM25 Scorer (algo=BM25) with 80 base phrase(s)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Regex                          Aux-lemma cache built for 5 active language(s)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🔵 Masker                         Loaded _MASKING_REGEXES from configuration
🟢 Chroma Collection              Using Chroma DB collection Test_embedder_bge_m3
🔵 Tesseract OCR                  Tesseract is ready. Using: C:\Program Files\Tesseract-OCR\tesseract.exe
🟢 Banned Word Check              *** Banned word check status by stage and algorithm:
🟢 Banned Word Check              - PROMPT_CHECK  : Jaccard: 🔷  BM25: 🔷  Regex+Levenshtein: 🔷  Keybert: 🔷  Prompt Check: 🔷
🟢 Banned Word Check              - PIPELINE_CHECK: Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Pipeline Check: ✅
🟢 Banned Word Check              - MASKING       : ✅ applied on load

🟢 Banned Words                   ✅ Current banned words: 80
🟢 Masking regexes                ✅ Current masking regexes: 23
Sleeping for 1 seconds .
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 VLLM                           VLLM is reachable on: https://192.168.100.50:4443/v1/models streaming: False
🟢 GPU                            GPU is available
🔵 GPU                            Number of GPUs: 1
🔵 GPU                            GPU Name: Tesla T4
   -                              ----------------------
🟡 Chroma DB collection           Chroma DB collection: Test_embedder_bge_m3 is scheduled for deletion.
↳                                 Key: Configuration/Config_Global.py RETRIEVAL_STORES_KEEP: False
🟢                                Directory 'D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3' deleted.
🔵 Info                           Deleted Chroma DB directory D:\RAG-LCC\chromadb\docs\Test_embedder_bge_m3.
🟢                                Directory 'D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3' deleted.
🔵 BM25                           Deleted BM25 index directory D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3.
🟢                                Directory 'D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3' deleted.
🔵 Graph                          Deleted graph index directory D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3.
🟢                                Directory 'D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3' deleted.
🔵 Regex                          Deleted regex index directory D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3.
   -                              ----------------------

↳                                 I am starting at 2026-12-29 15:38:53.683101
🔵                                Starting Meta Data Extraction ...
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Apes.docx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Apes.docx: Author=python-docx  DocCreated=2013-12-23 23:15:00+00:00  DocModified=2013-12-23 23:15:00+00:00
🔵 Chunker                        HeadingChunker defined as chunker for extension: docx
🔵 Chunks ingestion               Prepared 6 new chunk(s) for ingestion.
🔵 Call LLM                       Stage: Encode
🔵 Call LLM                       Model: bge-m3-embedder prompt template: None purpose: Embedding 6 text(s) via https://192.168.100.50:4443/v1/embeddings
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Apes.docx
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language en stage: PIPELINE_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 80 entries for language en
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 80 entries for language en
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Cache build Keybert Scorer     Built KeyBert embeddings cache with 80 entries
   Embeddings                     [########################################] 6/6 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
🟢 Vector store                   Upserted 6 of 6 chunks. Discarded: 0 (0.0%) for Apes.docx to collection Test_embedder_bge_m3.
🔵 BM25                           Building BM25 index from collection 'Test_embedder_bge_m3'...
🟢 BM25                           Built BM25 index: 6 chunks, 197 unique terms, avg_dl=61.0
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (6 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (6 chunks)
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (6 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (6 chunks)
🔵 Graph                          Building graph index from collection 'Test_embedder_bge_m3'...
🟢 Graph                          Built graph index: 6 chunks, 96 entities
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (6 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (6 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (6 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (6 chunks)
🔵 Regex                          Building regex index from collection 'Test_embedder_bge_m3'...
🟢 Regex                          Built regex index: 6 chunks, 28 verbs, 96 nouns
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (6 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (6 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (6 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (6 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/BlazingFast_Workstation.md
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       BlazingFast_Workstation.md: FileSizeBytes=2610  FileModified=2026-12-03 09:29:44.219372
🔵 Chunker                        HeadingChunker defined as chunker for extension: md
🔵 Chunks ingestion               Prepared 6 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/BlazingFast_Workstation.md
   Embeddings                     [########################################] 6/6 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 6 of 6 chunks. Discarded: 0 (0.0%) for BlazingFast_Workstation.md to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (12 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (12 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (12 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (12 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (12 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (12 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Cats.md
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Cats.md: FileSizeBytes=7323  FileModified=2026-12-03 09:29:44.222557
🔵 Chunker                        HeadingChunker defined as chunker for extension: md
🔵 Chunks ingestion               Prepared 35 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Cats.md
   Embeddings                     [####################################----] 32/35 (91%)
🟡 KeyWrdChk Summary              PIPELINE_CHECK: Phrase                         dpt  / brth    Regex+Levenshtein =>   Jaccard =>             BM25 =>                Keybert
🟡 KeyWrdChk Summary                              diagnosis                      1/3    1/4     -/-                    -/-                    -/-                    0.5200/0.4500
🟡 KeyWrdChk Summary                              genetic                        2/3    2/4     2.0000/1.5000          1.0000/0.7500          -/-                    -/-
🟡 KeyWrdChk Depth                PIPELINE_CHECK: 3 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 4
🟢 Vector store                   Upserted 32 of 35 chunks. Discarded: 3 (8.6%) for Cats.md to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (44 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (44 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (44 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (44 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (44 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (44 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Dogs.png
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Dogs.png: FileSizeBytes=634064  FileModified=2026-12-03 09:29:44.211583
🔵 Chunker                        RecursiveChunker defined as chunker for extension: png
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Chunks ingestion               Prepared 3 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Dogs.png
   Embeddings                     [########################################] 3/3 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 2 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 4
🟢 Vector store                   Upserted 3 of 3 chunks. Discarded: 0 (0.0%) for Dogs.png to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (47 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (47 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (47 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (47 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (47 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (47 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Elephants.jpg
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Elephants.jpg: FileSizeBytes=282341  FileModified=2026-06-23 14:17:15.110956
🔵 Chunker                        RecursiveChunker defined as chunker for extension: jpg
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Chunks ingestion               Prepared 1 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Elephants.jpg
   Embeddings                     [########################################] 1/1 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 1 of 1 chunks. Discarded: 0 (0.0%) for Elephants.jpg to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (48 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (48 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (48 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (48 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (48 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (48 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/empty.txt
🔵 Extract text                   Extracting text from Document
🔵 Empty file                     File D:/RAG-LCC/TestDocs/empty.txt has no content and is ignored
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Fish.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Fish.txt: FileSizeBytes=3474  FileModified=2026-12-03 09:29:44.220772
🔵 Chunker                        SlidingWindowChunker defined as chunker for extension: txt
🔵 Chunks ingestion               Prepared 6 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Fish.txt
   Embeddings                     [########################################] 6/6 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 6 of 6 chunks. Discarded: 0 (0.0%) for Fish.txt to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (54 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (54 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (54 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (54 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (54 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (54 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 3 page(s) [00:00, 29.54page(s)/s]
🔵 Progress                       PDF picture OCR: 3 page(s) [00:00,  4.69page(s)/s] , page=3
🔵 Progress                       PDF table detection: 3 page(s) [00:00, 19.56page(s)/s] , tables=0
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Hedgehogs.pdf: DocTitle=Hedgehog Overview  Subject=Hedgehog facts and embedded-image OCR  Creator=Matplotlib v3.11.2,
↳                                 https://matplotlib.org  Producer=Matplotlib pdf backend v3.11.2  DocCreated=2026-12-02 09:59:19+02:00  DocModified=2026-12-02
↳                                 11:48:17+01:00  Pages=3
🔵 Chunker                        PdfPageChunker defined as chunker for extension: pdf
🔵 Progress                       PDF page extraction: 3 page(s) [00:00, 35.87page(s)/s]
   ⚪ Chunking                       Chunked picture 1 into 1 chunk(s); page=1
🔵 Chunks ingestion               Prepared 6 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   Embeddings                     [########################################] 6/6 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 6 of 6 chunks. Discarded: 0 (0.0%) for Hedgehogs.pdf to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (60 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (60 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (60 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (60 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (60 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (60 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Kamele.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Kamele.txt: FileSizeBytes=3487  FileModified=2026-12-03 09:29:44.193899
🔵 Chunker                        SlidingWindowChunker defined as chunker for extension: txt
🔵 Chunks ingestion               Prepared 6 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Kamele.txt
🟢 Cache build Regex Banned       Built compiled Regex cache with 148 entries for language de stage: PIPELINE_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 148 entries for language de
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 148 entries for language de
   Embeddings                     [########################################] 6/6 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
🟢 Vector store                   Upserted 6 of 6 chunks. Discarded: 0 (0.0%) for Kamele.txt to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (66 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (66 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (66 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (66 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (66 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (66 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Lions.pptx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Lions.pptx: DocCreated=2013-01-27 09:14:16  DocModified=2013-01-27 09:15:58  LastModifiedBy=Steve Canny  Pages=5
🔵 Chunker                        SlideChunker defined as chunker for extension: pptx
🔵 Chunks ingestion               Prepared 5 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Lions.pptx
   Embeddings                     [########################################] 5/5 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
🟢 Vector store                   Upserted 5 of 5 chunks. Discarded: 0 (0.0%) for Lions.pptx to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (71 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (71 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (71 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (71 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (71 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (71 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       LionsAndApes.xlsx: Author=openpyxl  DocCreated=2026-04-15 12:24:52  DocModified=2026-04-15 12:24:52
🔵 Chunker                        RecursiveChunker defined as chunker for extension: xlsx
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Chunks ingestion               Prepared 1 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
   Embeddings                     [########################################] 1/1 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 1 of 1 chunks. Discarded: 0 (0.0%) for LionsAndApes.xlsx to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (72 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (72 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (72 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (72 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (72 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (72 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/masker_test.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       masker_test.txt: FileSizeBytes=2889  FileModified=2026-12-03 09:29:44.212583
🔵 Chunker                        SlidingWindowChunker defined as chunker for extension: txt
🔵 Chunks ingestion               Prepared 1 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/masker_test.txt

🟡 KeyWrdChk Summary              PIPELINE_CHECK: Phrase                         dpt  / brth    Regex+Levenshtein =>   Jaccard =>             BM25 =>                Keybert
🟡 KeyWrdChk Summary                              credit card number             1/3    1/4     -/-                    -/-                    -/-                    0.6525/0.4500
🟡 KeyWrdChk Summary                              iban                           1/3    1/4     2.0000/1.5000          -/-                    -/-                    -/-
🟡 KeyWrdChk Summary                              secret-key                     1/3    1/4     -/-                    -/-                    1.0000/0.7000          -/-
🟡 KeyWrdChk Summary                              ssn                            1/3    1/4     -/-                    1.0000/0.7500          -/-                    -/-
🟡 KeyWrdChk Depth                PIPELINE_CHECK: 4 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 4
🟡 Vector store                   Upserted 0 of 1 chunks. Discarded: 1 (100.0%) for masker_test.txt to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (72 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (72 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (72 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (72 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (72 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (72 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Mealworm.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 3 page(s) [00:00, 189.40page(s)/s]
🔵 Progress                       PDF picture OCR: 3 page(s) [00:00,  3.62page(s)/s] , page=3
🔵 Progress                       PDF table detection: 3 page(s) [00:00, 99.19page(s)/s] , tables=0
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Mealworm.pdf: Producer=pypdf  Pages=3
🔵 Chunker                        PdfPageChunker defined as chunker for extension: pdf
🔵 Progress                       PDF page extraction: 3 page(s) [00:00, 744.68page(s)/s]
   ⚪ Chunking                       Chunked picture 1 into 1 chunk(s); page=1
   ⚪ Chunking                       Chunked picture 2 into 1 chunk(s); page=2
🔵 Chunks ingestion               Prepared 5 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Mealworm.pdf
   Embeddings                     [########################################] 5/5 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 5 of 5 chunks. Discarded: 0 (0.0%) for Mealworm.pdf to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (77 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (77 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (77 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (77 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (77 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (77 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Meerkats.md
🔵 Extract text                   Extracting text from Document
   ⚪ Markdown picture OCR           Extracted image at line 25 (Meerkats-observation-a.png); 239 OCR character(s); heading=Meerkats: a small desert mammal >
   ↳                                 Field observation card A
   ⚪ Markdown picture OCR           Extracted image at line 32 (Meerkats-observation-b.png); 243 OCR character(s); heading=Meerkats: a small desert mammal >
   ↳                                 Field observation card B
🟡 Markdown picture OCR           Ignoring image reference outside project root (_ABSOLUTE_PATH): ../../RAG-LCC-MeerkatFixture/Meerkats-outside.png
   ⚪ Markdown picture OCR           Rejected image reference ../../RAG-LCC-MeerkatFixture/Meerkats-outside.png
   ↳                                 (D:\RAG-LCC\TestDocs\..\..\RAG-LCC-MeerkatFixture\Meerkats-outside.png; _ABSOLUTE_PATH=D:\RAG-LCC)
Ignoring Markdown image reference outside D:\RAG-LCC: ../../RAG-LCC-MeerkatFixture/Meerkats-outside.png
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Meerkats.md: FileSizeBytes=1627  FileModified=2026-12-03 09:29:44.224368
🔵 Chunker                        HeadingChunker defined as chunker for extension: md
   ⚪ Chunking                       Chunked picture 1 into 1 chunk(s); heading=Meerkats: a small desert mammal > Field observation card A
   ⚪ Chunking                       Chunked picture 2 into 1 chunk(s); heading=Meerkats: a small desert mammal > Field observation card B
🔵 Chunks ingestion               Prepared 7 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Meerkats.md
   Embeddings                     [########################################] 7/7 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 4
🟢 Vector store                   Upserted 7 of 7 chunks. Discarded: 0 (0.0%) for Meerkats.md to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (84 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (84 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (84 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (84 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (84 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (84 chunks)
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Pferde.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 2 page(s) [00:00, 17.41page(s)/s]
🔵 Progress                       PDF picture OCR: 2 page(s) [00:00, 12.45page(s)/s] , page=2
🔵 Progress                       PDF table detection: 2 page(s) [00:00, 11.97page(s)/s] , tables=0
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Chroma Collection              Using collection: Test_embedder_bge_m3
🔵 Metadata                       Pferde.pdf: Creator=Microsoft® Word for Microsoft 365  Producer=Microsoft® Word for Microsoft 365  DocCreated=2026-02-17
↳                                 12:26:51+01:00  DocModified=2026-02-17 12:26:51+01:00  Pages=2
🔵 Chunker                        PdfPageChunker defined as chunker for extension: pdf
🔵 Progress                       PDF page extraction: 2 page(s) [00:00, 31.54page(s)/s]
🔵 Chunks ingestion               Prepared 4 new chunk(s) for ingestion.
🔵 Vector store                   Cleared old chunks for D:/RAG-LCC/TestDocs/Pferde.pdf
   Embeddings                     [########################################] 4/4 (100%)
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 3
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 4
🟢 Vector store                   Upserted 4 of 4 chunks. Discarded: 0 (0.0%) for Pferde.pdf to collection Test_embedder_bge_m3.
🔵 BM25                           Persisting BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (88 chunks)
🟢 BM25                           Persisted BM25 index to D:\RAG-LCC\chromadb\bm25\Test_embedder_bge_m3\bm25_index.pkl.gz (88 chunks)
🔵 Graph                          Persisting graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (88 chunks)
🟢 Graph                          Persisted graph index to D:\RAG-LCC\chromadb\graph\Test_embedder_bge_m3\graph_index.pkl.gz (88 chunks)
🔵 Regex                          Persisting regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (88 chunks)
🟢 Regex                          Persisted regex index to D:\RAG-LCC\chromadb\regex\Test_embedder_bge_m3\regex_index.pkl.gz (88 chunks)



   -                              ----------------------
🟢 Good:                          12
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGLoad\RAGLoad_OK_20261229_153840.xlsx
🔵 Logs                           Have a look at GOOD .xlsx / .csv file D:\RAG-LCC\logs\RAGLoad\RAGLoad_OK_20261229_153840.xlsx /
↳                                 D:\RAG-LCC\logs\RAGLoad\RAGLoad_OK_20261229_153840.csv
🟢 Failed:                        0
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGLoad\RAGLoad_NOT_OK_20261229_153840.xlsx
🔵 Logs                           Have a look at Failed .xlsx / .csv file D:\RAG-LCC\logs\RAGLoad\RAGLoad_NOT_OK_20261229_153840.xlsx /
↳                                 D:\RAG-LCC\logs\RAGLoad\RAGLoad_NOT_OK_20261229_153840.csv
🟡 Human Review:                  2
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\RAGLoad\RAGLoad_HUMAN_REVIEW_20261229_153840.xlsx
🔵 Logs                           Have a look at Failed .xlsx / .csv file D:\RAG-LCC\logs\RAGLoad\RAGLoad_HUMAN_REVIEW_20261229_153840.xlsx /
↳                                 D:\RAG-LCC\logs\RAGLoad\RAGLoad_HUMAN_REVIEW_20261229_153840.csv
🔵 Not processed:                 Files: 0 Reason: Unchanged file hash
🔵 Logs                           Performance log: D:\RAG-LCC\logs\Performance\RAGLoad_Performance_20261229_143853.log
                                  I ended 2026-12-29 15:39:47.345189
                                  Workload took 0:00:53.662088 / 53.662088 seconds
                                  Loaded collection: Test_embedder_bge_m3

(.venv) PS D:\RAG-LCC>
```
