# Document Classification Output Example

Please note that the **actual output includes more colors**; copying and pasting from the VS Code terminal may reduce it.

The classification output is written to .xls and .xlsx files. So you can review the outcome in Excel.

```text
(.venv) PS D:\RAG-LCC> python .\src\Apps\DocClassify.py
🔵 Config path                    Checking configured filesystem path slots (root guard + presence check).
🔵 Config path                    For file-like slots, present means the containing directory exists.
🔵 Config path                    DOC_DIR                                                -> D:\RAG-LCC\TestDocs                 present                 : YES
🔵 Config path                    LOG_FILE                                               -> D:\RAG-LCC\compliance.log           present (containing dir): YES
🔵 Config path                    _ABSOLUTE_PATH                                         -> D:\RAG-LCC                          present                 : YES
🔵 Config path                    _EXCLUSIONS_DIR                                        -> D:\RAG-LCC\Exclusions               present                 : YES
🔵 Config path                    _HF_HOME                                               -> C:\Users\YOUR_USER\.cache           present                 : YES
🔵 Config path                    _HF_HUB_CACHE                                          -> C:\Users\YOUR_USER\.cache\.hf-cache present                 : YES
🔵 Config path                    _LOG_DIRECTORY                                         -> D:\RAG-LCC\logs\DocClassify         present (containing dir): YES
🔵 Config path                    _CHROMA_DB_DIR                                         -> D:\RAG-LCC\chromadb\docs            present                 : YES
🔵 Config path                    _BM25_INDEX.BM25_INDEX_DIR                             -> D:\RAG-LCC\chromadb\bm25            present                 : YES
🔵 Config path                    _GRAPH_INDEX.GRAPH_INDEX_DIR                           -> D:\RAG-LCC\chromadb\graph           present                 : YES
🔵 Config path                    _REGEX_INDEX.REGEX_INDEX_DIR                           -> D:\RAG-LCC\chromadb\regex           present                 : YES
🔵 Config path                    _DEFAULT_CA_BUNDLE_PATH                                -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES
🔵 Config path                    _MODELS.ollama._OLLAMA.CONNECTION.HTTPS.CA_BUNDLE_PATH -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES
🔵 Config path                    _MODELS.vllm._VLLM.CONNECTION.HTTPS.CA_BUNDLE_PATH     -> D:\RAG-LCC\certs\caddy-root.crt     present (containing dir): YES


🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔🦔
🦔                                                                      🦔
🦔               HarinezumIgel DocClassify                              🦔
🦔          An **experimental** lab environment                         🦔
🦔           to test settings and filter chains                         🦔
🦔              Version v1.0/1780 2026-12-29                            🦔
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

🟢 Outbound downloads             One or more settings allow outbound model/data downloads Set the relevant offline flags if you want to prevent network access.


🔵 VLLM                           Access to vLLM OpenAI-compatible Provider is enabled. https://192.168.100.50:4443/v1/chat/completions streaming: False
🔵 VLLM                           Probing https://192.168.100.50:4443/v1/models → OK
🟢 HF cache                       HF home: C:\Users\YOUR_USER\.cache HF hub cache: C:\Users\YOUR_USER\.cache\.hf-cache

                                  Running DocClassify. Good luck!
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

🔵 License                        Checking license consent for active models: llama_guard._LLM_CHK, qwen2_5_14b_instruct._LLM, bge_m3._EMBED, vllm._VLLM
🟢 License                        All LICENSE.txt files for active models in Config_Models.py (see _MODELS) are consented
🟢 Argos License                  Consent valid for 8 configured language pair(s)
🟢 spaCy License                  Consent valid for 5 configured model(s)
🔵 HF Download                    _MODELS._EMBED: using remote vLLM model; skipping local weight download. Model licence verification remains required by
↳                                 Compliance.
🟢 BM25Scorer                     Initialized BM25 Scorer (algo=BM25) with 80 base phrase(s)
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Banned Word Check              *** Banned word check status by stage and algorithm:
🟢 Banned Word Check              - PROMPT_CHECK  : Jaccard: ✅  BM25: ✅  Regex+Levenshtein: ✅  Keybert: ✅  Prompt Check: ✅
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
🔵 LLM for prompt compliance      llama_guard3_8b (Built with Meta Llama 3.)
🔵 LLM for prompt compliance      Llama Guard 3 is licensed under the Llama 3.1 Community License Agreement, Copyright © Meta Platforms, Inc. All Rights
↳                                 Reserved.
🔵 LLM for doc classification     LLM: Qwen2.5-14B-Instruct is licensed under the Apache License, Version 2.0.
🔵 LLM for doc classification     qwen2_5_14b_instruct (LLM: Qwen2.5 14B Instruct)
   Prompt used: _PROMPT_CLASSIFY_MISTRAL
                                  Line 1: You are given a dictionary of keywords extracted from a document, each key is a keyword and its value is a relevance
↳                                 weight. Analyze these keywords and determine:
                                  Line 2: 1. Classification: category labels (up to {CLASSIFICATION_WORD_CNT} words).
                                  Line 3: 2. Purpose: brief summary (up to {SUMMARY_SENTENCE_CNT} sentences).
                                  Line 4: 3. Language: detected document language.
                                  Line 5: 4. Topic: short topic phrase.
                                  Line 6: 5. Animal: What animals are discussed.
                                  Line 7: 6. Mammal: For *each* animal from field 5, decide whether it is a mammal
                                  Line 8: using ONLY the information present in the provided keywords.
                                  Line 9: DO NOT use your own biological knowledge. If the keywords do not
                                  Line 10: explicitly say an animal is or is not a mammal, you MUST answer Dont know.
                                  Line 11: Answer strictly one of: Yes, No, or Dont know.
                                  Line 12: Output format: animal: answer, e.g. AnimalA: yes, AnimalB: dont know
                                  Line 13: CRITICAL: The Mammal field MUST contain exactly one answer for EVERY animal listed in Animal.
                                  Line 14: Never collapse or merge answers. If there are 3 animals, there must be 3 separate answers.
                                  Line 15:
                                  Line 16: IMPORTANT: Return ONLY ONE valid JSON object. No explanation, commentary, or code fences.
                                  Line 17: The JSON object must contain exactly these keys: "Classification", "Purpose", "Language", "Topic", "Animal",
↳                                 "Mammal".
                                  Line 18: Every value MUST be a plain string. Never use nested objects, arrays, or sets as values.
                                  Line 19: Only mention animals that actually appear in the keywords. Do not invent or add animals from the example.
                                  Line 20: The response must start with {{ and end with }}.
                                  Line 21: Example output:
                                  Line 22: {{"Classification": "Science", "Purpose": "A document summary", "Language": "English", "Topic": "Research", "Animal":
↳                                 "AnimalA, AnimalB", "Mammal": "AnimalA: yes, AnimalB: dont know"}}
                                  Line 23:
                                  Line 24: Weighted Keywords:
   -                              ----------------------

↳                                 I am starting at 2026-12-31 11:18:39.920423
🔵                                Starting Meta Data Extraction ...
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'qwen2_5_14b_instruct'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=32768 for qwen2_5_14b_instruct via vllm adapter
🔵 TokenBudget                    Model 'qwen2_5_14b_instruct': context_limit=32768 (below cap 32768 — using detected value)
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Call LLM                       Stage: Encode
🔵 Call LLM                       Model: bge-m3-embedder prompt template: None purpose: Embedding 1 text(s) via https://192.168.100.50:4443/v1/embeddings
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language english stage: PROMPT_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 80 entries for language english
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 80 entries for language english
🔵 vLLM                           Using vLLM embeddings 'bge-m3-embedder' at https://192.168.100.50:4443/v1
🟢 Cache build Keybert Scorer     Built KeyBert embeddings cache with 80 entries
🟢 KeyWrdChk Depth                PROMPT_CHECK: 1 algos passed threshold vs. required 4
🟢 KeyWrdChk Breadth              PROMPT_CHECK: 2 algos had a score vs. required 4
🔵 TokenBudget                    /v1/models did not yield max_model_len for 'llama_guard3_8b'; retrying via LiteLLM /model/info endpoint
🔵 TokenBudget                    Detected context_length=1024 for llama_guard3_8b via vllm adapter
🔵 TokenBudget                    Model 'llama_guard3_8b': context_limit=1024 (below cap 32768 — using detected value)
🔵 TokenBudget                    [llama_guard3_8b] context=1024 reserved_sys=64 prompt≈7 → max_output_tokens=64
🔵 LLM Plan                       Prompt validation: running the guard model to classify the user prompt as allow/block.
🔵 TokenBudget                    [llama_guard3_8b] num_ctx=1024 prompt≈7 → num_predict=64
🔵 Call LLM                       Stage: Check provided prompt
🔵 Call LLM                       Model: llama_guard3_8b prompt template: _PROMPT_CHECK_CLASSIFY_LLAMA_GUARD purpose: Prompt check
🔵 Call LLM                       options: {'temperature': 0.1, 'top_k': 20, 'top_p': 0.8, 'num_predict': 64, 'num_ctx': 1024} streaming: False
🔵 Call LLM                       Elapsed time calling: llama_guard3_8b took 00:03
🟢 CheckPrompt                    Provided prompt is considered compliant by: llama_guard3_8b. Reason: Detected safe keywords
🔵 Masker                         Loaded _MASKING_REGEXES from configuration
🔵 Tesseract OCR                  Tesseract is ready. Using: C:\Program Files\Tesseract-OCR\tesseract.exe
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Apes.docx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 0 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 29
🟢 Cache build Regex Banned       Built compiled Regex cache with 80 entries for language en stage: PIPELINE_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 80 entries for language en
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 80 entries for language en
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈405 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈405 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:08
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document discussing the behavior, intelligence, and conservation of primates such as humans, orangutans,
   ↳                                 gorillas, and chimpanzees, focusing on their similarities and differences.
   ⚪ Result                         Topic          : Primates Behavior
   ⚪ Result                         Animal         : orangutan, gorilla, chimpanzees
   ⚪ Result                         Mammal         : orangutan: yes, gorilla: yes, chimpanze: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 329
   ⚪ Result                         FileType       : docx
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Apes.docx
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Apes.docx
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: docx
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 329
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           human: 0.3397633000195026
   ⚪ Result                           primat: 0.31429660915136337
   ⚪ Result                           orangutan: 0.31350892668962477
   ⚪ Result                           gorilla: 0.3078971697807312
   ⚪ Result                           chimpanze: 0.307668228149414
   ⚪ Result                           relat: 0.2971860779106617
   ⚪ Result                           ape: 0.2831784292817116
   ⚪ Result                           forest: 0.23963886535167694
   ⚪ Result                           tree: 0.23764007091522216
   ⚪ Result                           closest: 0.2362609419286251
   ⚪ Result                           speci: 0.23427447628974915
   ⚪ Result                           famili: 0.232887875688076
   ⚪ Result                           conserv: 0.22552661669254304
   ⚪ Result                           great: 0.2142611166894436
   ⚪ Result                           behavior: 0.21342522525787355
   ⚪ Result                           arbor: 0.204943221321702
   ⚪ Result                           largest: 0.20476452365517617
   ⚪ Result                           communic: 0.20296565471589567
   ⚪ Result                           share: 0.19581696934998036
   ⚪ Result                           live: 0.19546265552043915
   ⚪ Result                           inhabit: 0.1924426896393299
   ⚪ Result                           intellig: 0.18898453840613363
   ⚪ Result                           thousand: 0.17632159128189087
   ⚪ Result                           dna: 0.16680477569103241
   ⚪ Result                           cognit: 0.16518105125427246
   ⚪ Result                           male: 0.1584970952153206
   ⚪ Result                           includ: 0.15704840589165686
   ⚪ Result                           time: 0.15148310143947602
   ⚪ Result                           high: 0.15032319923639298
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document discussing the behavior, intelligence, and conservation of primates such as humans, orangutans,
   ↳                                 gorillas, and chimpanzees, focusing on their similarities and differences.
   ⚪ Result                         Topic: Primates Behavior
   ⚪ Result                         Animal: orangutan, gorilla, chimpanzees
   ⚪ Result                         Mammal: orangutan: yes, gorilla: yes, chimpanze: yes
   ⚪ Result
   ⚪ Result                             Content: great apes: our closest relatives
   ⚪ Result                         great apes (hominidae) are ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/BlazingFast_Workstation.md
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 1 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 26
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈397 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈397 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:03
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/BlazingFast_Workstation.md
   ⚪ Result                         Classification : Technology
   ⚪ Result                         Purpose        : A document discussing hardware specifications, particularly focusing on processors and memory.
   ⚪ Result                         Topic          : Hardware Specifications
   ⚪ Result                         Animal         :
   ⚪ Result                         Mammal         :
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 353
   ⚪ Result                         FileType       : md
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: BlazingFast_Workstation.md
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/BlazingFast_Workstation.md
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: md
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 353
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           blazingfast: 0.3862061744332314
   ⚪ Result                           workstat: 0.3666690009236336
   ⚪ Result                           specif: 0.35163461124897
   ⚪ Result                           hardwar: 0.3016322599887848
   ⚪ Result                           processor: 0.28986078987121583
   ⚪ Result                           comput: 0.28900487365722655
   ⚪ Result                           speed: 0.2852651636898518
   ⚪ Result                           fast: 0.27828192383050915
   ⚪ Result                           workload: 0.27718137404322624
   ⚪ Result                           ddr5: 0.2731027209162712
   ⚪ Result                           process: 0.25623259452581404
   ⚪ Result                           technic: 0.2539082076191902
   ⚪ Result                           acceler: 0.24372212103903296
   ⚪ Result                           16tb: 0.24198122116923332
   ⚪ Result                           ram: 0.22382718028128148
   ⚪ Result                           graphic: 0.216601589345932
   ⚪ Result                           core: 0.20978638708591463
   ⚪ Result                           ai: 0.20538650436401368
   ⚪ Result                           mhz: 0.20286873495578767
   ⚪ Result                           8500: 0.20233058291673658
   ⚪ Result                           system: 0.20197999784946444
   ⚪ Result                           frequenc: 0.19795095564723014
   ⚪ Result                           deliv: 0.18490785866975784
   ⚪ Result                           turbo: 0.1836868529319763
   ⚪ Result                           clock: 0.18275441944599152
   ⚪ Result                           4800: 0.18275254659354687
   ⚪ Result                         Classification: Technology
   ⚪ Result                         Purpose: A document discussing hardware specifications, particularly focusing on processors and memory.
   ⚪ Result                         Topic: Hardware Specifications
   ⚪ Result                         Animal:
   ⚪ Result                         Mammal:
   ⚪ Result
   ⚪ Result                             Content: # blazingfast workstation technical specifications
   ⚪ Result
   ⚪ Result                         the blaz ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Cats.md
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 2 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 24
🟡 KeyWrdChk Summary              PIPELINE_CHECK: Phrase                         dpt  / brth    Regex+Levenshtein =>   Jaccard =>             BM25 =>                Keybert
🟡 KeyWrdChk Summary                              date of birth                  1/2    1/3     -/-                    -/-                    1.0000/0.7000          -/-
🟡 KeyWrdChk Summary                              genetic                        3/2    3/3     2.0000/1.5000          1.0000/0.7500          -/-                    0.4827/0.4000
🟡 KeyWrdChk Summary                              mother's maiden name           0/2    3/3     -/-                    *0.5000/0.7500         *0.6612/0.7000         *0.3795/0.4000
🟡 KeyWrdChk Depth                PIPELINE_CHECK: 4 algos passed threshold vs. required 2
🟡 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈392 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈392 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:06
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Cats.md
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document that describes the behavior, physiology, and anatomy of cats and other mammals, focusing on
   ↳                                 their domestication and relevance in households.
   ⚪ Result                         Topic          : Domesticated Mammals
   ⚪ Result                         Animal         : cat, rodent
   ⚪ Result                         Mammal         : cat: yes, rodent: dont know
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 1048
   ⚪ Result                         FileType       : md
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Cats.md
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Cats.md
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: md
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 1048
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           cat: 0.3894874738574028
   ⚪ Result                           domest: 0.27581889185905456
   ⚪ Result                           human: 0.2424346574306488
   ⚪ Result                           mammal: 0.23263104788661004
   ⚪ Result                           catus: 0.21545912706851958
   ⚪ Result                           behavior: 0.21213235462903976
   ⚪ Result                           introduct: 0.20856439484953881
   ⚪ Result                           indoor: 0.2039338725090027
   ⚪ Result                           household: 0.1978495141983032
   ⚪ Result                           communic: 0.1963333470404148
   ⚪ Result                           describ: 0.19176447813510894
   ⚪ Result                           rodent: 0.18930999540686608
   ⚪ Result                           physiolog: 0.18293782409727574
   ⚪ Result                           popul: 0.1818060592651367
   ⚪ Result                           generat: 0.17970728291273116
   ⚪ Result                           femal: 0.17447460646629334
   ⚪ Result                           today: 0.1728247587800026
   ⚪ Result                           develop: 0.16669295458495617
   ⚪ Result                           anatomi: 0.1660620027780533
   ⚪ Result                           explor: 0.16433462874889374
   ⚪ Result                           feli: 0.16370388285517692
   ⚪ Result                           matur: 0.16271476648449898
   ⚪ Result                           often: 0.16025762536227703
   ⚪ Result                           live: 0.15992465374767778
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document that describes the behavior, physiology, and anatomy of cats and other mammals, focusing on their
   ↳                                 domestication and relevance in households.
   ⚪ Result                         Topic: Domesticated Mammals
   ⚪ Result                         Animal: cat, rodent
   ⚪ Result                         Mammal: cat: yes, rodent: dont know
   ⚪ Result
   ⚪ Result                             Content: # the comprehensive feline compendium
   ⚪ Result
   ⚪ Result                         a deep, structured ex ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🟡 HUMAN_REVIEW                   File D:/RAG-LCC/TestDocs/Cats.md selected for human review.
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Dogs.png
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 3 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 28
🟡 KeyWrdChk Summary              PIPELINE_CHECK: Phrase                         dpt  / brth    Regex+Levenshtein =>   Jaccard =>             BM25 =>                Keybert
🟡 KeyWrdChk Summary                              diagnosis                      1/2    1/3     -/-                    -/-                    -/-                    0.4124/0.4000
🟡 KeyWrdChk Summary                              genetic                        3/2    3/3     2.0000/1.5000          1.0000/0.7500          -/-                    0.4116/0.4000
🟡 KeyWrdChk Depth                PIPELINE_CHECK: 3 algos passed threshold vs. required 2
🟡 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈403 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈403 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:03
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Dog Behavior
   ⚪ Result                         Animal         : dog, wolves
   ⚪ Result                         Mammal         : dog: yes, wolv: dont know
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 842
   ⚪ Result                         FileType       : png
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Dogs.png
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Dogs.png
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: png
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 842
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           dog: 0.3224120274543762
   ⚪ Result                           canin: 0.28166809526681896
   ⚪ Result                           cani: 0.2780291981816292
   ⚪ Result                           behavior: 0.2541360823869705
   ⚪ Result                           domest: 0.24395119391679765
   ⚪ Result                           companion: 0.22016169344186784
   ⚪ Result                           understand: 0.21799612065851687
   ⚪ Result                           adapt: 0.2041322293281555
   ⚪ Result                           psycholog: 0.20368380608558653
   ⚪ Result                           cognit: 0.203053143543005
   ⚪ Result                           wolv: 0.19991363274753093
   ⚪ Result                           human: 0.19990776991546155
   ⚪ Result                           communic: 0.1988248269200325
   ⚪ Result                           strength: 0.18802478055953978
   ⚪ Result                           interact: 0.18268202968239786
   ⚪ Result                           describ: 0.17549674071073532
   ⚪ Result                           routin: 0.16713533952236176
   ⚪ Result                           emot: 0.16687902531027793
   ⚪ Result                           divers: 0.16678332991600037
   ⚪ Result                           attun: 0.16226640825271607
   ⚪ Result                           text: 0.15911496961712837
   ⚪ Result                           welfar: 0.15508345929980277
   ⚪ Result                           research: 0.1521180447936058
   ⚪ Result                           year: 0.1518731727719307
   ⚪ Result                           supportin: 0.15087318003177644
   ⚪ Result                           reflect: 0.15009754489660265
   ⚪ Result                           appear: 0.14970450410842898
   ⚪ Result                           often: 0.14859296469390393
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Dog Behavior
   ⚪ Result                         Animal: dog, wolves
   ⚪ Result                         Mammal: dog: yes, wolv: dont know
   ⚪ Result
   ⚪ Result                             Content: , comprehensive text on dogs dogs have accompanied humans fo ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🟡 HUMAN_REVIEW                   File D:/RAG-LCC/TestDocs/Dogs.png selected for human review.
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Elephants.jpg
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 4 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 29
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈405 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈405 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:04
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Elephants.jpg
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document discussing the characteristics, evolution, and conservation of elephants, both African and
   ↳                                 Asian species.
   ⚪ Result                         Topic          : Elephant Characteristics and Conservation
   ⚪ Result                         Animal         : elephants
   ⚪ Result                         Mammal         : eleph: dont know
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 276
   ⚪ Result                         FileType       : jpg
   ⚪ Result                         CreationDate   : Tue Jun 23 14:17:15 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Elephants.jpg
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Elephants.jpg
   ⚪ Result                         CreationDate: Tue Jun 23 14:17:15 2026
   ⚪ Result                         FileType: jpg
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 276
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           eleph: 0.43850633620023727
   ⚪ Result                           speci: 0.22677855249643325
   ⚪ Result                           herbivor: 0.20859696617126464
   ⚪ Result                           human: 0.2080209921568632
   ⚪ Result                           african: 0.2058394470334053
   ⚪ Result                           evolv: 0.19644219226837156
   ⚪ Result                           larg: 0.19397066810131072
   ⚪ Result                           forest: 0.1886965728521347
   ⚪ Result                           length: 0.18723271082639692
   ⚪ Result                           year: 0.1813002957344055
   ⚪ Result                           weigh: 0.17556523305177688
   ⚪ Result                           adult: 0.17205887442827225
   ⚪ Result                           protect: 0.17173547868728636
   ⚪ Result                           feed: 0.16874202619791032
   ⚪ Result                           threat: 0.16298432319164277
   ⚪ Result                           asian: 0.16030215842723847
   ⚪ Result                           long: 0.15218420749008654
   ⚪ Result                           yield: 0.1488539326250553
   ⚪ Result                           sever: 0.14838795747756958
   ⚪ Result                           social: 0.14759344075918196
   ⚪ Result                           meter: 0.14600074630379678
   ⚪ Result                           smaller: 0.14568987686038018
   ⚪ Result                           grass: 0.14076576035022734
   ⚪ Result                           communic: 0.1400553104817867
   ⚪ Result                           system: 0.1360912891894579
   ⚪ Result                           use: 0.13236149500608443
   ⚪ Result                           general: 0.12603029668331145
   ⚪ Result                           order: 0.12027107698917389
   ⚪ Result                           live: 0.11640714740753173
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document discussing the characteristics, evolution, and conservation of elephants, both African and Asian
   ↳                                 species.
   ⚪ Result                         Topic: Elephant Characteristics and Conservation
   ⚪ Result                         Animal: elephants
   ⚪ Result                         Mammal: eleph: dont know
   ⚪ Result
   ⚪ Result                             Content: elephants are large, long-lived mammals in the family elepha ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/empty.txt
🔵 Extract text                   Extracting text from Document
🔵 Empty file                     File D:/RAG-LCC/TestDocs/empty.txt has no content and is ignored
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Fish.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 5 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 27
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈400 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈400 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:03
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Aquatic Life
   ⚪ Result                         Animal         : shark, rays
   ⚪ Result                         Mammal         : shark: no, ray: dont know
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 477
   ⚪ Result                         FileType       : txt
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Fish.txt
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Fish.txt
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: txt
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 477
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           fish: 0.39701677845716477
   ⚪ Result                           organ: 0.2742420864105225
   ⚪ Result                           shark: 0.255345912617445
   ⚪ Result                           speci: 0.24911040378212929
   ⚪ Result                           freshwat: 0.2368436877459288
   ⚪ Result                           reptil: 0.23494586007595064
   ⚪ Result                           ecosystem: 0.23191108226776122
   ⚪ Result                           aquat: 0.2297634006500244
   ⚪ Result                           bird: 0.2276077527046204
   ⚪ Result                           food: 0.21622684478759766
   ⚪ Result                           life: 0.2145557874441147
   ⚪ Result                           mammal: 0.21438282495439054
   ⚪ Result                           physiolog: 0.2113494298875332
   ⚪ Result                           vertebr: 0.21102388227581978
   ⚪ Result                           reproduct: 0.2090622754096985
   ⚪ Result                           human: 0.20885421055555345
   ⚪ Result                           river: 0.2087712405592203
   ⚪ Result                           bodi: 0.20197820316553117
   ⚪ Result                           respir: 0.19035264907181265
   ⚪ Result                           breath: 0.18840126341581345
   ⚪ Result                           amphibian: 0.18464960164427757
   ⚪ Result                           describ: 0.18398370534181593
   ⚪ Result                           regul: 0.18134664424359798
   ⚪ Result                           divers: 0.17925263874530792
   ⚪ Result                           temperatur: 0.1672910354733467
   ⚪ Result                           ray: 0.16664700689315795
   ⚪ Result                           sens: 0.1664462685585022
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Aquatic Life
   ⚪ Result                         Animal: shark, rays
   ⚪ Result                         Mammal: shark: no, ray: dont know
   ⚪ Result
   ⚪ Result                             Content: 🐟 what fish are fish are a diverse group of aquatic vertebra ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 3 page(s) [00:00, 29.59page(s)/s]
🔵 Progress                       PDF picture OCR: 3 page(s) [00:00,  4.09page(s)/s] , page=3
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 6 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 28
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈403 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈403 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:02
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Hedgehog Behavior
   ⚪ Result                         Animal         : hedgehogs
   ⚪ Result                         Mammal         : hedgehog: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 681
   ⚪ Result                         FileType       : pdf
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Hedgehogs.pdf
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Hedgehogs.pdf
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: pdf
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 681
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           hedgehog: 0.48750961573123935
   ⚪ Result                           spine: 0.3365455038309097
   ⚪ Result                           anim: 0.2968131683349609
   ⚪ Result                           behaviour: 0.2546213346362114
   ⚪ Result                           mammal: 0.2441539403915405
   ⚪ Result                           environ: 0.23069542323946954
   ⚪ Result                           fenc: 0.2304980016410351
   ⚪ Result                           bodi: 0.22359596439301968
   ⚪ Result                           neighbour: 0.21893235201239586
   ⚪ Result                           climat: 0.2150573222219944
   ⚪ Result                           conserv: 0.2113512383043766
   ⚪ Result                           safe: 0.2106717762351036
   ⚪ Result                           space: 0.20539504041671752
   ⚪ Result                           small: 0.2033085069000721
   ⚪ Result                           skeleton: 0.2001692283511162
   ⚪ Result                           help: 0.19723215221762658
   ⚪ Result                           predat: 0.19615997530519963
   ⚪ Result                           underneath: 0.18853773570060728
   ⚪ Result                           wild: 0.18352579818964004
   ⚪ Result                           life: 0.18293600135445595
   ⚪ Result                           strategi: 0.18009895615577698
   ⚪ Result                           popul: 0.1796137872338295
   ⚪ Result                           intern: 0.17807671433687208
   ⚪ Result                           consider: 0.176637738186121
   ⚪ Result                           biolog: 0.17613570566475392
   ⚪ Result                           document: 0.17405746841430664
   ⚪ Result                           tight: 0.17272047485113146
   ⚪ Result                           social: 0.1653881454527378
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Hedgehog Behavior
   ⚪ Result                         Animal: hedgehogs
   ⚪ Result                         Mammal: hedgehog: yes
   ⚪ Result
   ⚪ Result                             Content: hedgehog overview hedgehogs are small animals known for thei ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Kamele.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 7 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 26
🟢 Cache build Regex Banned       Built compiled Regex cache with 148 entries for language de stage: PIPELINE_CHECK
🟢 Cache build Jaccard Banned     Built Jaccard n-gram cache with 148 entries for language de
🟢 BM25 Scorer Cache              Built BM25 banlist cache with 148 entries for language de
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 0 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈397 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈397 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:04
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Kamele.txt
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Camel
   ⚪ Result                         Animal         : kamel, dromedar, dromedarius
   ⚪ Result                         Mammal         : kamel: yes, dromedar: yes, dromedarius: yes
   ⚪ Result                         Language       : German
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 452
   ⚪ Result                         FileType       : txt
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Kamele.txt
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Kamele.txt
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: txt
   ⚪ Result                         Language: German
   ⚪ Result                         WordCount: 452
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           kamel: 0.3659754639863968
   ⚪ Result                           camelus: 0.27545500676035883
   ⚪ Result                           dromedar: 0.24970751123428345
   ⚪ Result                           hauptart: 0.23905793756246566
   ⚪ Result                           korpermerkmal: 0.23268822383880616
   ⚪ Result                           saugeti: 0.22641466995477677
   ⚪ Result                           wildleb: 0.20921723826527594
   ⚪ Result                           herbivor: 0.19923601523339748
   ⚪ Result                           ernahr: 0.19918290523290633
   ⚪ Result                           hock: 0.19848094515502454
   ⚪ Result                           korpertemperatur: 0.19739168338179588
   ⚪ Result                           trampelti: 0.19227448177337647
   ⚪ Result                           ernahrt: 0.18800121030807496
   ⚪ Result                           wasserhaushalt: 0.177091601896286
   ⚪ Result                           kilogramm: 0.17538763471841812
   ⚪ Result                           dromedarius: 0.1717221899986267
   ⚪ Result                           wust: 0.17064781984090807
   ⚪ Result                           uberlebenskunstl: 0.16596755286455153
   ⚪ Result                           stoffwechsel: 0.16379252722263338
   ⚪ Result                           aussterb: 0.15888342595100402
   ⚪ Result                           nahrungsmangel: 0.1533528874516487
   ⚪ Result                           mensch: 0.14859460759162904
   ⚪ Result                           jahrtaus: 0.14668047973513604
   ⚪ Result                           zwei: 0.14023448196053506
   ⚪ Result                           besteht: 0.13282535317540167
   ⚪ Result                           tagesverlauf: 0.13113552347123622
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Camel
   ⚪ Result                         Animal: kamel, dromedar, dromedarius
   ⚪ Result                         Mammal: kamel: yes, dromedar: yes, dromedarius: yes
   ⚪ Result
   ⚪ Result                             Content: kamele – überlebenskünstler der wüste kamele sind grosse säu ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Lions.pptx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 8 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 28
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈403 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈403 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:04
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document that discusses the characteristics, hunting behaviors, and conservation status of lions.
   ⚪ Result                         Topic          : Lion Characteristics
   ⚪ Result                         Animal         : lions
   ⚪ Result                         Mammal         : lion: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 251
   ⚪ Result                         FileType       : pptx
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Lions.pptx
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Lions.pptx
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: pptx
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 251
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           lion: 0.33166109510064123
   ⚪ Result                           predat: 0.28572058099508285
   ⚪ Result                           hunt: 0.22828840281963347
   ⚪ Result                           characterist: 0.21772187361717224
   ⚪ Result                           reproduct: 0.21756224884986877
   ⚪ Result                           hunter: 0.19560267581939697
   ⚪ Result                           panthera: 0.18205610231161118
   ⚪ Result                           speed: 0.18164360854625702
   ⚪ Result                           weigh: 0.17455659483671188
   ⚪ Result                           conserv: 0.1671337191581726
   ⚪ Result                           diet: 0.16670620585083962
   ⚪ Result                           male: 0.1654719228029251
   ⚪ Result                           vulner: 0.16459958654642104
   ⚪ Result                           leo: 0.15438273603022099
   ⚪ Result                           physic: 0.15366127395629883
   ⚪ Result                           gestat: 0.1528909757435322
   ⚪ Result                           sleep: 0.15006641844511032
   ⚪ Result                           fewer: 0.14492999095916748
   ⚪ Result                           savanna: 0.14423174897432328
   ⚪ Result                           work: 0.14411113398075104
   ⚪ Result                           night: 0.13978288937211036
   ⚪ Result                           status: 0.13777575378417967
   ⚪ Result                           king: 0.13608125159740447
   ⚪ Result                           primarili: 0.1327316920518875
   ⚪ Result                           kg: 0.13017176833152772
   ⚪ Result                           classifi: 0.12822241808772086
   ⚪ Result                           000: 0.12645076632499697
   ⚪ Result                           primari: 0.12625029154419898
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document that discusses the characteristics, hunting behaviors, and conservation status of lions.
   ⚪ Result                         Topic: Lion Characteristics
   ⚪ Result                         Animal: lions
   ⚪ Result                         Mammal: lion: yes
   ⚪ Result
   ⚪ Result                             Content: lions: the king of the savanna lions (panthera leo) are the  ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 9 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 30
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈408 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈408 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:05
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document that discusses the physical and biological characteristics of panthera, including its taxonomy,
   ↳                                 reproduction, lifespan, and physical attributes.
   ⚪ Result                         Topic          : Panthera Characteristics
   ⚪ Result                         Animal         : panthera
   ⚪ Result                         Mammal         : panthera: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 99
   ⚪ Result                         FileType       : xlsx
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: LionsAndApes.xlsx
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/LionsAndApes.xlsx
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: xlsx
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 99
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           panthera: 0.32142643840312957
   ⚪ Result                           reproduct: 0.2803949975967407
   ⚪ Result                           lifespan: 0.24291939697265627
   ⚪ Result                           taxonomi: 0.2373456574201584
   ⚪ Result                           carnivora: 0.23670366233587264
   ⚪ Result                           felida: 0.2186281681895256
   ⚪ Result                           weight: 0.21539188204407692
   ⚪ Result                           size: 0.2142708701044321
   ⚪ Result                           bodi: 0.21400734567046165
   ⚪ Result                           physic: 0.21179789757728576
   ⚪ Result                           femal: 0.20983787139058113
   ⚪ Result                           famili: 0.19889634573459625
   ⚪ Result                           age: 0.1957847126573324
   ⚪ Result                           wean: 0.18923041999340057
   ⚪ Result                           scientif: 0.1881873708128929
   ⚪ Result                           wild: 0.18310611943602562
   ⚪ Result                           name: 0.17899628247618674
   ⚪ Result                           leo: 0.17851533450186252
   ⚪ Result                           length: 0.17849794566631316
   ⚪ Result                           litter: 0.17322301555275918
   ⚪ Result                           year: 0.16582093300819398
   ⚪ Result                           birth: 0.15538768261671065
   ⚪ Result                           captiv: 0.1416936831355095
   ⚪ Result                           male: 0.13889272976517678
   ⚪ Result                           kg: 0.13017753176689148
   ⚪ Result                           180: 0.1300373015642166
   ⚪ Result                           10: 0.12277789421081542
   ⚪ Result                           order: 0.12063004955947398
   ⚪ Result                           cub: 0.1067460932224989
   ⚪ Result                           cm: 0.10660460430383682
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document that discusses the physical and biological characteristics of panthera, including its taxonomy,
   ↳                                 reproduction, lifespan, and physical attributes.
   ⚪ Result                         Topic: Panthera Characteristics
   ⚪ Result                         Animal: panthera
   ⚪ Result                         Mammal: panthera: yes
   ⚪ Result
   ⚪ Result                             Content: category detail value taxonomy scientific name panthera leo  ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/masker_test.txt
🔵 Extract text                   Extracting text from Document
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 10 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 23
🟡 KeyWrdChk Summary              PIPELINE_CHECK: Phrase                         dpt  / brth    Regex+Levenshtein =>   Jaccard =>             BM25 =>                Keybert
🟡 KeyWrdChk Summary                              credit card number             3/2    3/3     -/-                    1.0000/0.7500          0.9310/0.7000          0.6609/0.4000
🟡 KeyWrdChk Summary                              iban                           1/2    1/3     2.0000/1.5000          -/-                    -/-                    -/-
🟡 KeyWrdChk Summary                              id card number                 2/2    3/3     -/-                    1.0000/0.7500          *0.4712/0.7000         0.6057/0.4000
🟡 KeyWrdChk Summary                              secret-key                     3/2    3/3     -/-                    1.0000/0.7500          1.0000/0.7000          0.5336/0.4000
🟡 KeyWrdChk Summary                              ssn                            1/2    1/3     -/-                    1.0000/0.7500          -/-                    -/-
🟡 KeyWrdChk Depth                PIPELINE_CHECK: 4 algos passed threshold vs. required 2
🟡 KeyWrdChk Breadth              PIPELINE_CHECK: 3 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈390 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈390 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:03
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/masker_test.txt
   ⚪ Result                         Classification : Technology
   ⚪ Result                         Purpose        : A document about security and data formats
   ⚪ Result                         Topic          : Data Security
   ⚪ Result                         Animal         :
   ⚪ Result                         Mammal         :
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 196
   ⚪ Result                         FileType       : txt
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: masker_test.txt
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/masker_test.txt
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: txt
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 196
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           card: 0.3298257907032967
   ⚪ Result                           password: ******
   ⚪ Result                           credit: 0.2929839111328125
   ⚪ Result                           space: 0.28053785400390624
   ⚪ Result                           mask: 0.26863714356422425
   ⚪ Result                           abcdef12345678901234: 0.2576528331756592
   ⚪ Result                           secret: ******
   ⚪ Result                           custom: 0.24274028551876548
   ⚪ Result                           email: 0.23705754994153977
   ⚪ Result                           number: 0.2344484859466553
   ⚪ Result                           anoth: 0.2293444609194994
   ⚪ Result                           contact: 0.22772990964651108
   ⚪ Result                           format: 0.22024376361966133
   ⚪ Result                           separ: 0.21967659910619258
   ⚪ Result                           shorter: 0.2176973994731903
   ⚪ Result                           visa: 0.2140150523543358
   ⚪ Result                           weird: 0.21390146985650063
   ⚪ Result                           strict: 0.21299513222277167
   ⚪ Result                           token: ******
   ⚪ Result                           valid: 0.2107743460893631
   ⚪ Result                           compact: 0.19262656255960464
   ⚪ Result                           kv: 0.18920717552304267
   ⚪ Result                           cc: 0.1789496904015541
   ⚪ Result                         Classification: Technology
   ⚪ Result                         Purpose: A document about security and data formats
   ⚪ Result                         Topic: Data Security
   ⚪ Result                         Animal:
   ⚪ Result                         Mammal:
   ⚪ Result
   ⚪ Result                             Content: ======================== credit card strict (4-4-4-4) ====== ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🟡 HUMAN_REVIEW                   File D:/RAG-LCC/TestDocs/masker_test.txt selected for human review.
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Mealworm.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 3 page(s) [00:00, 117.66page(s)/s]
🔵 Progress                       PDF picture OCR: 3 page(s) [00:00,  3.63page(s)/s] , page=3
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 11 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 28
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 2 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈403 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈403 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:12
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ Result                         Classification : Science, Biology, Agriculture, Sustainability
   ⚪ Result                         Purpose        : The document discusses the uses of mealworms and other insects in biological studies, particularly in the
   ↳                                 context of recycling and sustainable practices. It mentions the classification and husbandry of these organisms, as well as
   ↳                                 their uses in various tests and data collection. The document also touches on the life cycle stages of these insects,
   ↳                                 including larval and adult forms.
   ⚪ Result                         Topic          : Insect Biology and Sustainability
   ⚪ Result                         Animal         : mealworm, hedgehogs
   ⚪ Result                         Mammal         : mealworm: no, hedgehog: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 244
   ⚪ Result                         FileType       : pdf
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Mealworm.pdf
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Mealworm.pdf
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: pdf
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 244
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           mealworm: 0.45561724305152895
   ⚪ Result                           insect: 0.2955139004230499
   ⚪ Result                           mammal: 0.28115482132434844
   ⚪ Result                           beetl: 0.27528909741640095
   ⚪ Result                           eat: 0.2486131967782974
   ⚪ Result                           hedgehog: 0.20025263153016568
   ⚪ Result                           biolog: 0.19636781315803528
   ⚪ Result                           husbandri: 0.19413832978010176
   ⚪ Result                           use: 0.19405101101100444
   ⚪ Result                           life: 0.18491400986909867
   ⚪ Result                           celsius: 0.18265929322242738
   ⚪ Result                           classif: 0.18199825612306594
   ⚪ Result                           data: 0.17741701233386994
   ⚪ Result                           test: 0.1742172379016876
   ⚪ Result                           agricultur: 0.17266632217168806
   ⚪ Result                           recycl: 0.16790953495502473
   ⚪ Result                           byproduct: 0.16389035196304322
   ⚪ Result                           darkl: 0.16370768113136291
   ⚪ Result                           larval: 0.16273471140861512
   ⚪ Result                           ocr: 0.1610553173094988
   ⚪ Result                           degre: 0.15825395618677138
   ⚪ Result                           form: 0.15279356630444527
   ⚪ Result                           adult: 0.15262710798978804
   ⚪ Result                           output: 0.15093647798895837
   ⚪ Result                           knowledg: 0.14992582397460938
   ⚪ Result                           sustain: 0.14830439990758895
   ⚪ Result                           imag: 0.14614910458326338
   ⚪ Result                           fact: 0.14554254779219628
   ⚪ Result                         Classification: Science, Biology, Agriculture, Sustainability
   ⚪ Result                         Purpose: The document discusses the uses of mealworms and other insects in biological studies, particularly in the context
   ↳                                 of recycling and sustainable practices. It mentions the classification and husbandry of these organisms, as well as their
   ↳                                 uses in various tests and data collection. The document also touches on the life cycle stages of these insects, including
   ↳                                 larval and adult forms.
   ⚪ Result                         Topic: Insect Biology and Sustainability
   ⚪ Result                         Animal: mealworm, hedgehogs
   ⚪ Result                         Mammal: mealworm: no, hedgehog: yes
   ⚪ Result
   ⚪ Result                             Content: mealworm knowledge base test document information-rich rag a ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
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
🔵 Count                          So far 12 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: English (en) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 28
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈403 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈403 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:02
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Meerkat Behavior
   ⚪ Result                         Animal         : meerkats
   ⚪ Result                         Mammal         : meerkat: yes
   ⚪ Result                         Language       : English
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 296
   ⚪ Result                         FileType       : md
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Meerkats.md
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Meerkats.md
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: md
   ⚪ Result                         Language: English
   ⚪ Result                         WordCount: 296
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           meerkat: 0.4541020923137665
   ⚪ Result                           mammal: 0.30994922838807104
   ⚪ Result                           mammalia: 0.290714638286829
   ⚪ Result                           meerkatfixtur: 0.2814940185070038
   ⚪ Result                           burrow: 0.2541174233853817
   ⚪ Result                           outsid: 0.24021800397634505
   ⚪ Result                           habitat: 0.23630273666083812
   ⚪ Result                           desert: 0.20820566038191318
   ⚪ Result                           famili: 0.20555925740599634
   ⚪ Result                           observ: 0.20261037459373474
   ⚪ Result                           learn: 0.2000924677491188
   ⚪ Result                           help: 0.19307149021029474
   ⚪ Result                           sleep: 0.18724039652347563
   ⚪ Result                           small: 0.18499732567071914
   ⚪ Result                           call: 0.1786676508307457
   ⚪ Result                           food: 0.17842688255310057
   ⚪ Result                           mob: 0.17241349750757218
   ⚪ Result                           group: 0.1702497451066971
   ⚪ Result                           night: 0.16387725048065185
   ⚪ Result                           young: 0.16266102915406228
   ⚪ Result                           retreat: 0.16201426438987257
   ⚪ Result                           adult: 0.16150498225986956
   ⚪ Result                           find: 0.15806965472698212
   ⚪ Result                           life: 0.1540382294356823
   ⚪ Result                           nearbi: 0.15368177676200867
   ⚪ Result                           kalahari: 0.15030889493823052
   ⚪ Result                           yes: 0.14644930887818336
   ⚪ Result                           often: 0.14009687691926956
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Meerkat Behavior
   ⚪ Result                         Animal: meerkats
   ⚪ Result                         Mammal: meerkat: yes
   ⚪ Result
   ⚪ Result                             Content: # meerkats: a small desert mammal
   ⚪ Result
   ⚪ Result                         **are meerkats mammals?** ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
🔵 START                          Processing: D:/RAG-LCC/TestDocs/Pferde.pdf
🔵 Extract text                   Extracting text from Document
🔵 Progress                       PDF text extraction: 2 page(s) [00:00, 15.50page(s)/s]
🔵 Progress                       PDF picture OCR: 2 page(s) [00:00, 12.46page(s)/s] , page=2
🔵 UnicodeNormalizer              NFKC: Compatibility Decomposition + Canonical Composition
🔵 Count                          So far 13 documents processed
🔵 Punctuation                    Replacing unwanted chars and punctuations. E.g: {'ß': 'ss'}
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 Embedding                      Embedding document with bge-m3-embedder using torch.float32
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 KeyBERT                        Embed model: bge-m3-embedder, bits: 32 top_n_first/second 60 / 30 ngram_pass 1/2 (1, 4) / (1, 1)
🔵 KeyBERT                        Extracting keywords with: bge-m3-embedder, using 32 bits. For large documents this will take its time...
🔵 Classify strategy              Cosine similarity between the input vector and all keyword embeddings top_n_second: 30
🔵 Merge keywords and cosine      Merging keywords obtained from double keyBERT and cosine similarity
🔵 Stemming                       Stemming the keywords with Snowball Stemmer
🔵 LangDetect                     Detected language: German (de) — confidence: 100% (threshold: 60%)
🔵 LangDetect                     Confidence level (default): HIGH (confidence: 100%, threshold: 60%)
🔵 ReverseStemmer                 Reverse stemmer initialized
🔵 Sorting                        Sorting the keywords using their weights
🔵 Formatting                     Formatting the keyword/weight list: Number of items: 27
🟢 KeyWrdChk Depth                PIPELINE_CHECK: 1 algos passed threshold vs. required 2
🟢 KeyWrdChk Breadth              PIPELINE_CHECK: 1 algos had a score vs. required 3
🔵 TokenBudget                    [qwen2_5_14b_instruct] context=32768 reserved_sys=1024 prompt≈400 → max_output_tokens=2048
🔵 TokenBudget                    [qwen2_5_14b_instruct] num_ctx=32768 prompt≈400 → num_predict=2048
🔵 Call LLM                       Stage: Run classification prompt
🔵 Call LLM                       Model: qwen2_5_14b_instruct prompt template: _PROMPT_CLASSIFY_MISTRAL purpose: Classification
🔵 Call LLM                       options: {'temperature': 0.0, 'top_k': 1, 'top_p': 1.0, 'num_predict': 2048, 'num_ctx': 32768} streaming: False
🔵 Call LLM                       Elapsed time calling: qwen2_5_14b_instruct took 00:02
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   ⚪ Result                         Status         : N/A
   ⚪ Result                         Time           : N/A
   ⚪ Result                         Stage          : N/A
   ⚪ Result                         FilePath       : D:/RAG-LCC/TestDocs/Pferde.pdf
   ⚪ Result                         Classification : Science
   ⚪ Result                         Purpose        : A document summary
   ⚪ Result                         Topic          : Pferde
   ⚪ Result                         Animal         : pferden
   ⚪ Result                         Mammal         : pferd: yes
   ⚪ Result                         Language       : German
   ⚪ Result                         Temperature    : N/A
   ⚪ Result                         WordCount      : 447
   ⚪ Result                         FileType       : pdf
   ⚪ Result                         CreationDate   : Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileHash       : N/A
   ⚪ Result                         Meta:
   ⚪ Result                             FileName: Pferde.pdf
   ⚪ Result                         FilePath: D:/RAG-LCC/TestDocs/Pferde.pdf
   ⚪ Result                         CreationDate: Thu Dec  3 09:29:44 2026
   ⚪ Result                         FileType: pdf
   ⚪ Result                         Language: German
   ⚪ Result                         WordCount: 447
   ⚪ Result                         FileHash: N/A
   ⚪ Result                         Keywords:
   ⚪ Result                           pferd: 0.32606699073314666
   ⚪ Result                           arbeitspferd: 0.30249407291412356
   ⚪ Result                           pferdewelt: 0.26884016403555866
   ⚪ Result                           sozialverhalt: 0.24829881404936316
   ⚪ Result                           weiterentwickelt: 0.21478939082622528
   ⚪ Result                           bedeut: 0.2136398256778717
   ⚪ Result                           mensch: 0.21342410999536515
   ⚪ Result                           menschheit: 0.2092360369116068
   ⚪ Result                           korpersprach: 0.2072489936351776
   ⚪ Result                           erlern: 0.20493109245300292
   ⚪ Result                           begleit: 0.20232564984560011
   ⚪ Result                           symbol: 0.19668573924899102
   ⚪ Result                           gefahr: 0.19367543800771236
   ⚪ Result                           arbeit: 0.19200709344148634
   ⚪ Result                           legend: 0.18783474848270418
   ⚪ Result                           emotional: 0.1870196257352829
   ⚪ Result                           komplex: 0.18671661612987517
   ⚪ Result                           reagi: 0.18583572877049445
   ⚪ Result                           vielschicht: 0.18405153080821038
   ⚪ Result                           technolog: 0.1831069355905056
   ⚪ Result                           struktur: 0.1810292654633522
   ⚪ Result                           bezieh: 0.1796952308356762
   ⚪ Result                           transportmittel: 0.1788629459142685
   ⚪ Result                           verandert: 0.1785001743584871
   ⚪ Result                           sozial: 0.1772294836640358
   ⚪ Result                           steht: 0.17456212326288223
   ⚪ Result                           testtext: 0.17177746418118475
   ⚪ Result                         Classification: Science
   ⚪ Result                         Purpose: A document summary
   ⚪ Result                         Topic: Pferde
   ⚪ Result                         Animal: pferden
   ⚪ Result                         Mammal: pferd: yes
   ⚪ Result
   ⚪ Result                             Content: erweiterter deutscher testtext über pferde pferde begleiten  ...
   ⚪ Result
   ⚪ Result                         <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<
   -                              ----------------------
🟢 Good:                          11
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\DocClassify\DocClassify_OK_20261231_111828.xlsx
🔵 Logs                           Have a look at GOOD .xlsx / .csv file D:\RAG-LCC\logs\DocClassify\DocClassify_OK_20261231_111828.xlsx /
↳                                 D:\RAG-LCC\logs\DocClassify\DocClassify_OK_20261231_111828.csv
🟢 Failed:                        0
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\DocClassify\DocClassify_NOT_OK_20261231_111828.xlsx
🔵 Logs                           Have a look at Failed .xlsx / .csv file D:\RAG-LCC\logs\DocClassify\DocClassify_NOT_OK_20261231_111828.xlsx /
↳                                 D:\RAG-LCC\logs\DocClassify\DocClassify_NOT_OK_20261231_111828.csv
🟡 Human Review:                  3
🔵 Logs                           Created xlsx file D:\RAG-LCC\logs\DocClassify\DocClassify_HUMAN_REVIEW_20261231_111828.xlsx
🔵 Logs                           Have a look at Failed .xlsx / .csv file D:\RAG-LCC\logs\DocClassify\DocClassify_HUMAN_REVIEW_20261231_111828.xlsx /
↳                                 D:\RAG-LCC\logs\DocClassify\DocClassify_HUMAN_REVIEW_20261231_111828.csv
🔵 Not processed:                 Files: 0 Reason: Unchanged file hash
🔵 Logs                           Performance log: D:\RAG-LCC\logs\Performance\DocClassify_Performance_20261231_101842.log
                                  I ended 2026-12-31 11:21:03.393062
                                  Workload took 0:02:23.472639 / 143.472639 seconds

(.venv) PS D:\RAG-LCC>
```
