# Orchestration Flows – A Guided Explanation

RAG-LCC does not have one fixed retrieval pipeline. Every user turn is driven by a
**flow**: a named recipe that decides which version of the question is searched
with, which search engines run, and which clean-up steps are applied afterwards.
Flows exist so that you can **experiment**. Switch the flow, ask the same
question again, and the difference in the answer tells you what one specific
feature is worth.

This guide explains the ideas behind flows in plain language, walks through
every shipped flow as a short story, and shows how to run the experiments,
including in languages other than English. The flows themselves are defined in
[`src/Configuration/Config_Orchestrator.py`](src/Configuration/Config_Orchestrator.py).
For the orchestration overview and controls, see [ORCHESTRATOR.md](ORCHESTRATOR.md).

- [The vocabulary](#the-vocabulary)
  - [Three versions of the question](#three-versions-of-the-question)
  - [The retrieval language](#the-retrieval-language)
  - [The retrievers](#the-retrievers)
  - [Legs](#legs)
  - [Alternates](#alternates)
  - [After retrieval](#after-retrieval)
- [The flow catalog](#the-flow-catalog)
- [How to experiment](#how-to-experiment)
- [Running the experiments multilingually](#running-the-experiments-multilingually)
- [Choosing and overriding a flow](#choosing-and-overriding-a-flow)
- [Writing your own flow](#writing-your-own-flow)
- [Key reference](#key-reference)
- [Regression checks](#regression-checks)
- [Related documents](#related-documents)

---

## The vocabulary

### Three versions of the question

RAG-LCC exposes up to three query sources to a flow. Their order depends on
rewrite mode, splitting, and retrieval language:

```text
User request
  ├─ salient / salient_fallback → resolve references in the user's language
  │    salient_fallback may use a guarded, validated latest-answer fallback
  └─ last_answer / off → skip deterministic reference resolution
  ↓
Optional split → normalize the full request or each retrieval question
  ↓
English retrieval: translate input, then apply any eligible contextual rewrite;
  translate a non-English rewrite output
Native retrieval: skip translation and apply any eligible rewrite in the
  user's language
```

Contextual rewrite behavior depends on mode: `last_answer` uses the latest answer
when context is needed and available; `off` skips rewriting; salient modes keep
the deterministic result without a second LLM rewrite. Native rewrite language
retry runs only when needed.

The query sources mean:

- **ORIGINAL_QUERY**: the original request or resolved subject, depending on
  reference resolution and splitting.
- **TRANSLATED_QUERY**: the input to contextual rewriting, translated when English
  retrieval requires it. In salient modes it can already contain deterministic
  reference resolution. With split requests this source is the combined
  normalized questions, so a safety-net query does not restore unresolved references.
- **REWRITTEN_QUERY**: the mode-specific result. It may equal the translated
  query when no rewrite runs.

Three flow keys choose between these sources: `main_retrieval_query_source` for the
main search, `secondary_guardrail_query_source` for the optional safety-net search, and
`reranking_query_source` for the rerank query used by web and unmatched local
candidates. Prepared local language queries and split needs take precedence
as described [below](#after-retrieval).

When splitting is enabled, normalization and retrieval gates run on each
information question before retrieval. Local main retrieval uses those normalized
questions rather than `main_retrieval_query_source`. The original request and action
remain available for answer generation. Answer compliance is checked after generation.

### The retrieval language

`retrieval_language` selects the language used for query normalization. Indexed
retrieval can also translate the query for individual document-language buckets.

With **`english`**, the input is translated to English before contextual rewriting;
if a rewrite returns another language, that result is translated to English
before retrieval. This suits English-only embedders and rerankers.

With **`native`**, translation is skipped and rewriting stays in the user's
language. The models must be multilingual. The
shipped multilingual models are the embedders `bge_m3` and `snowflake`
(Snowflake Arctic Embed L v2.0) and the rerankers `bge_reranker` and `mmarco`.
You select them with `_ACTIVE_EMBED` and `_ACTIVE_CROSS` in
[`Config_Models.py`](src/Configuration/Config_Models.py), in any combination.
Changing the embedder requires re-indexing your collection.

One feature is English-only by nature. WordNet synonym expansion is skipped
automatically for non-English questions.

### The retrievers

Four standard local search engines, called *retrievers*, can take part in a turn:

- **Vector** search looks for chunks with a similar *meaning*. It compares
  embeddings stored in ChromaDB and therefore copes well with different wording.
- **BM25** is classic keyword search. It finds chunks that contain the same
  *words* as the question.
- **Graph** search finds chunks that mention the same people, places and things
  together (entity co-occurrence).
- **Regex** search matches verb and noun patterns.
- **HyDE** is an optional fifth retriever: an LLM drafts a hypothetical answer,
  which is embedded and used to search the existing vector store. Only the
  returned corpus chunks are evidence; the draft is not.

HyDE is enabled in `MONSTER` and off in the other shipped flows. After selecting a flow, use
`hyde=true` to enable it; use `hyde=false` to disable it.
Alternatively set `run_hyde` in a flow. Its results participate in the same
fusion and reranking as other local candidates.

HyDE follows the resolved main retrieval query: normally the native language in
native flows, English in English flows, or the selected original query when
that source is used. It asks the model to preserve mixed languages and
identifiers. With indexed query shaping and translation enabled, it uses the
same active corpus-language buckets, translates the draft with Argos for
additional languages, and searches each bucket. The source-language search is
already covered by the primary leg. Uncertain or mixed detected passage
languages skip translation legs with a warning; language detection and model
adherence are heuristic, not guarantees. Missing translation pairs skip only
the affected leg. Translated legs are merged as one HyDE contribution.

HyDE adds one LLM call and embedding/vector searches per enabled language.
The query is sent to the configured rewrite-model endpoint and the generated
draft to the configured embedder and, if enabled, Argos. At debug level 3000,
the draft and successful translations are displayed as search aids and can be
written to application logs; they are not stored in the query-translation
cache. Review the privacy and logging policies of external providers.
Settings and limits are in [`Config_HyDE.py`](src/Configuration/Config_HyDE.py).

BM25, Graph and Regex are called **indexed retrievers**. Their indexes are
built separately for every document language, the *language buckets*. A German
question cannot be matched word-for-word against an English index, so the
question is **shaped** for each bucket: stop words are removed, words are
stemmed for that language and, if allowed, the question is translated into the
bucket's language first. Vector search does not use this indexed-query shaping;
multilingual embeddings can support cross-language semantic retrieval.

The retrievers' results are merged with *Reciprocal Rank Fusion*. A chunk found
by several retrievers rises to the top.

### Legs

A **leg** is a retrieval pass with one query source. A turn can use main,
secondary and original-language legs; split questions and alternates can add
searches. Their results are combined before reranking.

The **main leg** uses `main_retrieval_query_source`, normally the rewritten question,
and enabled retrievers when retrieval passes its gates. Split local retrieval
uses normalized information questions instead.

The **secondary leg** is an optional safety net, sometimes called the
*guardrail*. It runs the same retrievers a second time with
`secondary_guardrail_query_source`, normally the translated but *un-rewritten* question.
Why? An LLM rewrite occasionally drifts, for example by resolving a pronoun to
the wrong entity. The un-rewritten text may find other chunks in that case.
The leg skips itself when its text is empty or identical to the main query.
With splitting, its seed is the normalized query and can match the main query.

The **original-language leg**, controlled by `use_original_language_vector`,
searches with the original or resolved subject query. Enabled vector and
indexed retrievers run it; indexed retrievers use the original-language bucket
without query shaping. It is skipped when the user language is English or
unknown, the query is missing, or the query equals the main or guardrail query.

The shared query-rewrite and split sequence is shown in the
[query rewrite flow](Documentation/FlowCharts/rag_query_rewrite_correct_flow.md).

### Alternates

Optionally, a second LLM call (*MultiQuery*) writes a few paraphrases of the
rewritten question. With `use_vector_alternates` each paraphrase runs as an
additional vector search inside the main leg. The indexed retrievers can use
the paraphrases too (`_INDEXED_QUERY["use_alternates"]`), as long as query
shaping is on and the main leg uses the rewritten question. Paraphrases widen
the net without letting a single repeated hit dominate the ranking. Alternates
are skipped for split requests and whenever deterministic resolution records a
reference decision. They are separate from WordNet synonym expansion, which
adds terms to eligible English indexed queries during shaping.

### Before retrieval: optional keyword/action splitting

Enable `keyword_action_splitter=true` after selecting a flow (API:
`"enable_keyword_action_splitter": true`). The flow key is
`use_keyword_action_splitter`; defaults and the prompt are in
[`Config_KeywordActionSplitter.py`](src/Configuration/Config_KeywordActionSplitter.py).
This feature is on by default. Disable it with `keyword_action_splitter=false`
or the API field `"enable_keyword_action_splitter": false`.

In `salient` and `salient_fallback` modes, deterministic referent resolution runs
before splitting; the splitter receives the expanded request when resolution
ran, otherwise the original request. Other modes split the original request.
Each information question is normalized separately. A context-dependent split
can be rewritten using the latest compatible answer; self-contained questions
skip history-dependent rewriting. The action and answer instruction are
preserved for answer generation and never passed to query rewriting.
Compliance and eligibility gates check each resolved question before any
retrieval starts. All questions survive into local retrieval; they are not
collapsed to one subject. Invalid decomposition stops retrieval with a
clarification request. A valid action-only decomposition can inherit the newest
compatible resolved subject; it still retrieves fresh evidence. Without eligible
history (including after `new:`), it asks the user to name the subject.
Modifier fragments are merged with the previous subject using a focused rewrite
prompt. Missing referents, ambiguous alternatives, and failed/ungrounded rewrites
stop retrieval with a specific reason. Ambiguity hints include only candidate
names verified against the supplied context.
Interrogative words such as "which" are not treated as unresolved references
in the resulting query; actual unresolved pronouns such as "them" still are.

The resolved subject is used for local retrieval and its safety-net legs;
MultiQuery paraphrases are not generated on successful splitting. Web scoring
retains the configured `reranking_query_source` behavior.
When keywords are available and BM25 is enabled with nonzero weight, one extra
BM25-only leg uses their combined text. Its hits are fused with the per-question
results; keyword-only candidates are reranked against all information needs.

At debug level 3000, the splitter's own summary shows `Query:` lines and
`Action:`, not its full input/output object. Pipeline diagnostics additionally
show per-question searches, the BM25 keyword query and selected-context counts.
Failures still emit warnings.

Local reranking uses the corresponding language-shaped information needs,
keeps the maximum raw score per chunk, and retains per-need scores for
diagnostics. Existing fusion, candidate caps,
best-language selection, deduplication, thresholds and chunk strategies remain
unchanged: there is no round-robin selection or context quota per query.
`NARROW` remains single-document focused, so use `DEFAULT`, `WIDE` or
`BALANCED_FILE_CAP` for cross-document comparisons. Decomposition improves the
search representation, not a guarantee that every subject survives selection.
Missing evidence must be reported, not invented.

The final LLM receives both the complete user request and the self-contained
answer instruction over the merged local/web context. If decomposition cannot
identify a retrieval subject, retrieval stops and asks for clarification.
Standard debug level
3000 includes a final summary of the steps actually completed. There is no agent
loop or tool execution, and `summarize:` retains its full-document path.

### After retrieval

Once the candidates are merged, several steps decide what finally reaches the
answering LLM:

- The **reranker**, a cross-encoder, reads every candidate together with the
  question and assigns a relevance score. Local chunks with a prepared
  document-language query use that query even without splitting; split chunks
  use their corresponding language-shaped information needs.
  `reranking_query_source` supplies the query for web results and local chunks
  without a matching language query. When candidates match prepared language
  queries, only the local language with the highest individual raw score
  proceeds to selection, alongside web results.
- The **low-score fallback** runs when local candidates exist and their best
  raw rerank score, mapped through sigmoid, is below the local threshold.
  Web scores do not determine the trigger. It bypasses threshold filtering of
  the candidate pool and uses retrieval-score ordering before strategy caps.
  The session command `rerank_low_score_fallback=true/false` overrides
  `_RERANK_LOW_SCORE_FALLBACK.enabled`; its default restores
  the config value. The effective flow `low_score_fallback` and `rerank`
  switches must also allow it.
- The **low-recall rescue** can restore a bounded number of already-retrieved
  local misses when a sufficiently large pool has sparse surviving local hits.
  Candidates are scoped to files represented by those hits when paths exist.
  Ordinary candidates need query-word overlap; if no table survived, one slot
  can preserve the best retrieval-ranked table fragment without overlap.
  It does not retrieve new chunks or rescue web results.
- **Grounding** looks for answer/source overlap and, with `mark_text`, may
  highlight matching spans in source documents. Overlap does not establish accuracy.
- **Confidence evaluation** (`off`, `heuristic`, `llm` or `both`) adds retrieval
  diagnostics for evidence relevance, count-based coverage and availability,
  and/or answer-only LLM ratings of internal consistency and
  explanation clarity. The judge sees neither the question nor source evidence.
  These signals do not verify factual accuracy, completeness, reasoning validity,
  citations or claim-to-source support, and do not change retrieval. Use them
  alongside evidence-based answer checks, not as a correctness score.

The low-score fallback and the low-recall rescue only make sense when the
reranker runs, so switching off the reranker switches them off as well.
Fallback is evaluated first; if it fires, rescue is skipped. Rescued chunks
still pass through normal strategy ranking and context/per-file caps.

---

## The flow catalog

The catalog is built around one reference flow, **`ENGLISH_ALL`**. Other flows
change one or more related controls; comparisons measure their combined effect.
Session overrides, rewrite mode, splitting and runtime gates affect what runs.

| Flow | Retrieval language | Retrievers | Differs from `ENGLISH_ALL` by |
| --- | --- | --- | --- |
| `NATIVE_ALL` (default) | native | all four | native query normalization; indexed queries can still be translated per document language |
| `ENGLISH_ALL` (baseline) | english | all four | — |
| `ENGLISH_ALL_MULTILEG` | english | all four | adds the secondary and original-language legs |
| `ENGLISH_ALL_WORDNET` | english | all four | WordNet synonym expansion of indexed queries |
| `ENGLISH_ALL_NO_REWRITE` | english | all four | no LLM query rewrite / pronoun substitution |
| `ENGLISH_ALL_NO_RERANK` | english | all four | no cross-encoder, language-scoped candidate fusion, best-language selection or fallback/rescue |
| `ENGLISH_VECTOR` | english | vector only | BM25, Graph and Regex off |
| `ENGLISH_BM25` | english | BM25 only | Vector, Graph and Regex off |
| `ORIGINAL_VECTOR` | english | vector only | selects `ORIGINAL_QUERY`; split local retrieval uses normalized information questions |
| `MONSTER` | english | all four + HyDE | all flow switches enabled, including extra legs and WordNet; runtime gates still apply |

### NATIVE_ALL – the default

*For a multilingual embedder (bge_m3 or snowflake) together with a multilingual
reranker (bge_reranker or mmarco).*

Query normalization stays in the user's language. Reference resolution and
rewriting depend on the selected rewrite mode. The main leg is configured to
search across all four retrievers; vector paraphrases run only when eligible
and are suppressed for split requests. For document buckets in other languages,
the indexed query is translated into the bucket's language, so a German
question can still find English, French or Italian keyword matches. There is no
secondary leg and no original-language leg in the configured baseline.
Finally, local hits use language-matched rerank queries or split needs; web and
unmatched local hits use the configured query source. Fallback, rescue and
grounding follow when applicable.

Compare it with `ENGLISH_ALL` to answer the question: *is a native multilingual
pipeline better than translating everything to English?*

### ENGLISH_ALL – the baseline

*For English-only models, and as the reference point for all comparisons.*

Queries are normalized to English; rewriting depends on the rewrite mode. The
main leg is configured to search across all four retrievers, with paraphrases
when eligible. Indexed queries are shaped per language bucket and translated for
non-English buckets. There are no safety-net legs or WordNet expansion; split
requests can still add the keyword-only BM25 search. Reranking follows the
language/need rules above, then fallback, rescue and grounding when applicable.

`NATIVE_ALL` is exactly this flow with `retrieval_language = native`.

### ENGLISH_ALL_MULTILEG – extra retrieval legs

*`ENGLISH_ALL` plus both extra legs.*
(Formerly `THOROUGH_QUERY_REWRITE`.)

This enables both the translated-query **secondary leg** and the
**original-language leg** in addition to the baseline. Each extra leg
is subject to runtime gates and may be skipped. In particular, splitting can
make the secondary seed identical to the main query. Eligible results are
merged, reranked and processed as in the baseline.

Compare it with `ENGLISH_ALL` to see what the extra legs add, and what they cost
in latency.

### ENGLISH_ALL_WORDNET – synonym expansion

*`ENGLISH_ALL` plus WordNet synonyms for the keyword-style retrievers.*

Everything runs as in the baseline, except that the English indexed queries are
enriched with WordNet synonyms before they are searched. *"car"* becomes
*"car automobile auto"*. Vector search is unaffected, because embeddings already
capture synonyms.

Compare it with `ENGLISH_ALL` to see whether synonyms improve keyword recall or
just add noise.

### ENGLISH_ALL_NO_REWRITE – without the LLM rewrite

*`ENGLISH_ALL` without the rewrite and therefore without pronoun substitution.*

Query rewriting and pronoun substitution are disabled, while splitting and
English normalization remain enabled. A follow-up may therefore require
clarification rather than being searched literally.

Compare it with `ENGLISH_ALL`, ideally over a **multi-turn** conversation, to
see what the rewrite step is worth. Single, self-contained questions will show
little difference. Follow-ups usually show a lot.

### ENGLISH_ALL_NO_RERANK – without the reranker

*`ENGLISH_ALL` without the cross-encoder.*

The same local searches run, but candidate processing also changes: fusion
before the candidate cap is no longer language-scoped, and there is no
reranker-driven best-language selection. The cross-encoder, low-score fallback
and low-recall rescue are off. Deduplication, strategy thresholding, chunk
selection and grounding still apply.

Compare it with `ENGLISH_ALL` to measure the combined effect of this reranking
path, not just cross-encoder ordering, especially on multilingual corpora.

### ENGLISH_VECTOR – the classic dense baseline

Queries are normalized to English and rewritten according to the active mode,
but only the **vector**
retriever runs, without paraphrases. BM25, Graph and Regex stay off. Reranking
and the clean-up steps run normally.

Compare it with `ENGLISH_ALL` to measure what the hybrid retrievers add, and
with `ENGLISH_BM25` for *semantic versus keyword* search.

### ENGLISH_BM25 – the classic keyword baseline

English normalization and mode-dependent rewriting apply, but only **BM25** runs. The query is shaped
per language bucket and translated for non-English buckets. Vector, Graph and
Regex stay off.

Compare it with `ENGLISH_VECTOR` to see where keyword search beats semantic
search (names, codes, exact phrases) and where it loses (paraphrased
questions).

### ORIGINAL_VECTOR – the user's own words

*For testing how well a multilingual embedder handles untranslated questions.*
(Formerly `ORIGINAL_LANGUAGE_VECTOR_ONLY`.)

The profile selects `ORIGINAL_QUERY` for vector retrieval and `REWRITTEN_QUERY`
for reranking. When splitting is enabled, local vector retrieval instead uses
the normalized information questions. Only the vector retriever is enabled,
without vector paraphrases.

This flow differs from `ENGLISH_VECTOR` only in `main_retrieval_query_source`. Comparing
the two can measure the effect of this selector when splitting is disabled.

### MONSTER - all compatible flow features

Select it with `orchestrator_flow=MONSTER`, in the flow picker, or via the API:

```json
{ "orchestrator_flow": "MONSTER" }
```

This opt-in profile enables every flow switch: keyword/action splitting,
mode-dependent rewriting and reference resolution, vector, HyDE, BM25, Graph
and Regex retrieval, secondary and original-language legs, eligible vector
alternates, indexed query shaping and translation, English WordNet expansion,
reranking, low-score fallback, low-recall rescue and grounding.
Confidence evaluation is `both`. Indexed alternates retain their shared
`_INDEXED_QUERY["use_alternates"]` setting, which defaults to true.

English normalization lets WordNet contribute even for non-English requests.
The main and rerank query sources are `REWRITTEN_QUERY`; the secondary source
is `TRANSLATED_QUERY`. These are enabled capabilities, not a requirement that
every stage run on every turn:

- Successful splitting or a recorded reference decision suppresses alternates.
- Empty or duplicate safety-net queries skip their legs.
- Low-score fallback runs before rescue; when fallback fires, rescue is skipped.
- Existing safety checks, model/resource availability and session overrides
  still apply. WordNet resources and the configured HyDE rewrite model are needed;
  original-language vector searches need an appropriate multilingual embedder.

Expect more model calls, searches and latency, not guaranteed better answers.
HyDE sends the query to the configured rewrite-model endpoint; see the privacy
and logging notes above. The profile does not change models, strategy weights,
chunk limits, web-search settings or the default flow (`NATIVE_ALL`).
Set any session overrides after selecting it.

---

## How to experiment

A good flow experiment changes one thing and keeps everything else constant.

1. **Fix a question set.** Prepare five to ten questions that represent your
   real use, including at least one multi-turn follow-up with a pronoun and,
   if relevant, questions in several languages.
2. **Start with the baseline.** Run the set with `ENGLISH_ALL`, or with
   `NATIVE_ALL` if you use multilingual models.
3. **Change one flow.** Run the same set with one variant, for example
   `ENGLISH_ALL_NO_RERANK`. Start a new chat for each run so that chat history
   does not leak between runs.
4. **Compare.** Check answers against source evidence or known reference answers;
   use confidence signals as diagnostics, not proof of improvement. The default
   `confidence_evaluation=both` adds retrieval diagnostics and answer-text review.
   With `_CONFIDENCE_LOGGING.enabled` and `csv_enabled`, turns are written to
   `*_CONFIDENCE_FLAT_*.csv` under the application's log directory
   (`logs/RAGChat/` for the CLI), independently of the evaluation mode.
5. **Repeat** with the next variant.

Typical questions and the flows that answer them:

| Question | Compare |
| --- | --- |
| Native multilingual or translate to English? | `NATIVE_ALL` vs. `ENGLISH_ALL` |
| Are the extra legs worth their latency? | `ENGLISH_ALL_MULTILEG` vs. `ENGLISH_ALL` |
| Do synonyms help keyword search? | `ENGLISH_ALL_WORDNET` vs. `ENGLISH_ALL` |
| How much does the rewrite help follow-ups? | `ENGLISH_ALL_NO_REWRITE` vs. `ENGLISH_ALL` |
| What is the reranker worth? | `ENGLISH_ALL_NO_RERANK` vs. `ENGLISH_ALL` |
| Does hybrid search beat pure vector search? | `ENGLISH_VECTOR` vs. `ENGLISH_ALL` |
| Semantic or keyword search for my corpus? | `ENGLISH_VECTOR` vs. `ENGLISH_BM25` |
| Does my embedder prefer the user's language? | `ORIGINAL_VECTOR` vs. `ENGLISH_VECTOR` |

---

## Running the experiments multilingually

Most shipped flows carry `ENGLISH_` in their name, because the classic ablations
are easiest to read against an English baseline. They can all be run in the
user's own language, too. You only have to change **one** thing: set
`retrieval_language` from `english` to `native`.

**Prerequisite:** a multilingual embedder *and* a multilingual reranker must be
active, for example `_ACTIVE_EMBED = "snowflake"` and `_ACTIVE_CROSS = "mmarco"`
in [`Config_Models.py`](src/Configuration/Config_Models.py). Remember that
changing the embedder requires re-indexing.

There are three ways to switch, from a quick test to a permanent setup:

1. **For one session in the CLI.** Select the flow *first*, then override the
   language. Selecting a flow resets `retrieval_language` to the flow's own
   value, so the order matters:

   ```text
   🛠️  Settings> orchestrator_flow=ENGLISH_BM25
   🛠️  Settings> retrieval_language=native
   ```

2. **For one API request.** Send both fields; the request field overrides the
   flow:

   ```json
   { "orchestrator_flow": "ENGLISH_BM25", "retrieval_language": "native" }
   ```

3. **Permanently.** Copy the flow in `Config_Orchestrator.py`, give it a new
   name such as `NATIVE_BM25` and set `"retrieval_language": "native"`. Keep
   every other key identical, so the comparison with the English original stays
   clean.

Not every flow behaves the same in native mode:

| Flow | With `retrieval_language = native` |
| --- | --- |
| `ENGLISH_ALL` | identical to `NATIVE_ALL` |
| `ENGLISH_ALL_MULTILEG` | secondary and original-language legs remain enabled but can be skipped by runtime gates |
| `ENGLISH_ALL_WORDNET` | WordNet only expands English questions; for other languages it behaves like `NATIVE_ALL` |
| `ENGLISH_ALL_NO_REWRITE` | rewriting stays off; splitting may still change retrieval questions |
| `ENGLISH_ALL_NO_RERANK` | works unchanged, in the user's language |
| `ENGLISH_VECTOR` | works unchanged, in the user's language |
| `ENGLISH_BM25` | works unchanged; the query is translated into each document bucket's language |
| `ORIGINAL_VECTOR` | selects `ORIGINAL_QUERY`; split local retrieval uses normalized information questions |

---

## Choosing and overriding a flow

**Default.** `_DEFAULT_ORCHESTRATION_FLOW` in `Config_Orchestrator.py` (currently
`NATIVE_ALL`) is used whenever a session or request does not choose a flow. The
RAGChatService inherits this value. `Config_RAGChatService.py` contains a
commented line in case the service should use a different default.

**Selecting a flow.** In the CLI, `orchestrator_flow` opens the list of
flows, as `f` does in `flow`. `orchestrator_flow=NAME` selects directly, and reapplies the
defaults of the active flow, subject to the rewrite-mode exception below. Via the API, send the
request field `orchestrator_flow`. `_ALLOWED_ORCHESTRATION_FLOWS` can restrict
which flows users may pick.

**Overriding single settings.** Once a flow is selected, its individual settings
can be overridden for the session:

| What | CLI example | API field |
| --- | --- | --- |
| Retrieval language | `retrieval_language=native` | `retrieval_language` |
| Query versions | `main_retrieval_query_source=ORIGINAL_QUERY`, `secondary_guardrail_query_source=…`, `reranking_query_source=…` | same names |
| Retriever switches | `hyde=true`, `bm25=false` | `enable_hyde_retriever`, `enable_bm25_retriever` |
| HyDE weight | `hyde_weight=0.5` | `hyde_weight` |
| Single stages | `query_rewrite=false`, `bm25=false`, `indexed_wordnet=true`, … | `enable_*`, see [flow switches](CONFIGURATION_REFERENCE.md#-per-request-session-fields) |
| Reranking | `rerank=true` / `rerank=false` (`1` / `0` also accepted) | `rerank` |
| Diagnostics/text review | `confidence_evaluation=llm` | `confidence_evaluation` |

**One rerank control.** The flow's `run_rerank` supplies the default;
session/API `rerank` overrides it in either direction. Its default
inherits the flow again. The same resolved flag controls
language-scoped fusion, cross-encoder execution and eligibility for fallback/rescue.
For example, `rerank=true` enables reranking even with `ENGLISH_ALL_NO_RERANK`;
that flow's separate fallback/rescue defaults remain off.

The former `rerank_stage` / `enable_rerank` control and its aliases are removed;
use only `rerank`. API requests containing either old name return HTTP 400,
even when `rerank` is also supplied. There is no separate session-stage gate.

For web-only retrieval use `web_search=web_only` (web search must be enabled
by the administrator). Select local retrievers using their individual switches.

Selecting a flow again resets these overrides except an explicit
`query_rewrite` mode (`salient`, `salient_fallback`, `last_answer` or `off`).
That mode survives selection and reasserts the rewrite enable/disable state;
for example, `query_rewrite=off` stays off after selecting `ENGLISH_ALL`.
Restore its default **before** selecting the flow to clear the named-mode
override and restore its rewrite baseline. Boolean `query_rewrite=true/false`
settings do not retain a named-mode override, except when enabling rewriting
must replace a configured `off` mode with `salient_fallback`.

**Old names.** Flows that were renamed keep working under their old names
through `_ORCHESTRATION_FLOW_ALIASES`: `BGE_ENC_XENC` → `NATIVE_ALL`,
`THOROUGH_QUERY_REWRITE` → `ENGLISH_ALL_MULTILEG`,
`ORIGINAL_LANGUAGE_VECTOR_ONLY` → `ORIGINAL_VECTOR`. The flows
`TRANSLATION_FOCUSED` and `ORIGINAL_LANGUAGE_ALL_RETRIEVERS` were removed and
have no alias.

---

## Writing your own flow

The easiest way to create a flow is to copy an existing one in
`_ORCHESTRATION_FLOWS`, rename it, and change the keys you want to test. Every
shipped flow lists all keys explicitly, so nothing is hidden behind defaults.

The configuration is **validated at startup**. A misspelled key, a switch that
is not `True`/`False`, an unknown query version, retrieval language or retrieve
mode, an alias pointing to a missing flow, or an unknown default flow stops the
application with a `ConfigurationError` that lists every problem. A key that is
simply *missing* counts as switched on. That is convenient, but listing every
key keeps a flow readable.

If you rename a flow that others already use, add the old name to
`_ORCHESTRATION_FLOW_ALIASES` so that saved scripts and API clients keep
working.

---

## Key reference

Text keys:

| Key | Allowed values | Default | Meaning |
| --- | --- | --- | --- |
| `explanation` | nonempty text | omitted | Flow baseline shown at retrieval start regardless of debug level; overrides and runtime gates can change actual execution. |
| `retrieval_language` | `english`, `native` | `english` | Language the pipeline works in. |
| `main_retrieval_query_source` | `ORIGINAL_QUERY`, `TRANSLATED_QUERY`, `REWRITTEN_QUERY` | `REWRITTEN_QUERY` | Query version of the main leg. |
| `secondary_guardrail_query_source` | same | `TRANSLATED_QUERY` | Query version of the secondary leg. |
| `reranking_query_source` | same | `REWRITTEN_QUERY` | Web/unmatched-local scoring query; prepared language queries or split needs take precedence for matching local chunks. Use `ORIGINAL_QUERY` only with a multilingual reranker. |
| `confidence_evaluation` | `off`, `heuristic`, `llm`, `both` | `both` | Retrieval diagnostics and/or answer-only text ratings; not correctness verification. Does not affect retrieval. |

On/off keys (`True`/`False`; missing means `True`, except `run_hyde`, which defaults to `False`):

| Key | When `True` | CLI name |
| --- | --- | --- |
| `use_query_rewrite` | baseline permission to rewrite; an explicit session mode survives flow selection and reasserts the rewrite state | `query_rewrite` |
| `use_keyword_action_splitter` | split requests into retrieval questions and an answer action | `keyword_action_splitter` |
| `use_pronoun_substitution` | allow contextual reference resolution | `pronoun_subst` |
| `use_secondary_query` | run the secondary leg | `secondary_query` |
| `use_original_language_vector` | enable the original-language leg for active vector and indexed retrievers | `orig_lang_vector` |
| `use_vector_alternates` | MultiQuery paraphrases for vector search | `vector_alternates` |
| `shape_indexed_queries` | per-language query shaping for BM25/Graph/Regex | `per_language_indexed_query` |
| `translate_indexed_queries` | translation into each bucket's language | `indexed_translate` |
| `expand_indexed_queries_with_synonyms` | add English WordNet synonyms during indexed query shaping | `indexed_wordnet` / `indexed_synonyms` |
| `run_vector`, `run_bm25`, `run_graph`, `run_regex` | run that retriever | `vector`, `bm25`, `graph`, `regex` |
| `run_hyde` | run hypothetical-passage vector retrieval | `hyde` |
| `run_rerank` | default rerank state; session `rerank` overrides it, unset inherits | `rerank` |
| `run_low_score_fallback` | low-score fallback | `low_score_fallback` |
| `run_low_recall_rescue` | low-recall rescue | `low_recall_rescue` |
| `run_grounding` | grounding | `grounding` |

The global `_INDEXED_QUERY` block in the same file applies to every flow. It
controls how many chunks are scanned to discover document languages, what
happens when a bucket translation fails (`skip_language` or `stop`), and
whether paraphrases also reach the indexed retrievers.

---

## Regression checks

From the project root on Windows, use the project environment to check flow
defaults, CLI/API overrides, removed-alias rejection, candidate handling and fallback/rescue:

```powershell
$python = ".\.venv\Scripts\python.exe"
$tests = @(
    "tests\test_flow_config.py",
    "tests\test_query_parts_flow_overrides.py",
    "tests\test_chat_completion_handler.py",
    "tests\test_orchestrator.py",
    "tests\test_orchestrator_helpers.py",
    "tests\test_chunk_selector.py",
    "tests\test_merge_dedup_config.py",
    "tests\test_rerank_query_shadow.py"
)
& $python -m pytest @tests -q
& $python -m pyright --pythonpath $python @tests
```

The flow-configuration fixture uses real `Session` instances, while API stubs
declare the fields they exercise. These checks cover control wiring and typing,
not live model or external-service availability.

---

## Related documents

- [CONFIGURATION_REFERENCE.md – Orchestration Flows](CONFIGURATION_REFERENCE.md#-orchestration-flows-config_orchestratorpy):
  slot-by-slot reference, runtime field names and override attribution
- [ARCHITECTURE.md – Orchestration Flows and CLI Override Precedence](ARCHITECTURE.md#orchestration-flows-and-cli-override-precedence):
  how the orchestrator resolves and applies a flow internally
- [HANDS_ON_TOUR.md](HANDS_ON_TOUR.md): a guided session that switches flows live
- [ENGLISH_ALL_MULTILEG flow chart](Documentation/FlowCharts/THOROUGH_QUERY_REWRITE.md):
  the most complete flow as a diagram
