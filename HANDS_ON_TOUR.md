# Hands-On Tour

A short route through RAG-LCC with the documents in `TestDocs`. Each stop shows what to try
and what to watch for. Details are in the linked guides.

> ⚠️ This is a lab setup. Results vary by model, configuration, data and hardware, and
> nothing here guarantees correctness or safety.

1. [Ask your first question](#ask-your-first-question)
2. [Commands](#commands)
3. [Narrow the search](#narrow-the-search)
4. [Summarize an indexed document](#summarize-an-indexed-document)
5. [Compare strategies and flows](#compare-strategies-and-flows)
6. [Add web results](#add-web-results)
7. [Use a second collection or chat](#use-a-second-collection-or-chat)
8. [Check sources and confidence](#check-sources-and-confidence)
9. [Load only selected documents](#load-only-selected-documents)
10. [Reset the settings](#reset-the-settings)
11. [More experiments](#more-experiments)

## Ask your first question

Load the documents and start the chat:

```Windows
python ./src/Apps/RAGLoad.py --doc-dir TestDocs
python ./src/Apps/RAGChat.py
```

RAGChat starts at the **Settings** prompt. Press `Enter` on the empty line to open the
question prompt. After each answer you are back at **Settings**, so press `Enter` again
before the next question:

```text
💬 Your question> where do hedgehogs live?
💬 Your question> what do they eat?
💬 Your question> new: which animals live in the desert?
```

**Watch for:** RAGChat understands "they" from the previous question. `new:` starts a new
topic without the earlier conversation.

## Commands

| Settings prompt | Effect |
| --- | --- |
| `chat` or `c:` | Collection, pinned file or path, metadata filter, web search, history, summary, display and debug settings |
| `flow` or `f:` | Retrieval, reranking and answer settings |
| `strategy` | Open a single setting by its name |
| `top_k=20 temperature=0.2` | Set one or more values directly |
| `help` or `h:` | Explain all settings and commands |
| `Enter` | Go to the question prompt |

| Question prompt | Effect |
| --- | --- |
| `new: your question` | Start a new topic |
| `summarize:` or `s:` | Summarize a document |
| `chat:` or `c:`, `flow:` or `f:` | Change settings, then return to the question |
| `back:` or `b:` | Return to the settings prompt |
| `clear:` or `cl:` | Clear the terminal; the chat is kept |
| `help:` or `h:` | Explain all settings and commands |
| `Enter` | Quit RAGChat |

In `chat` and `flow`, select a setting with the arrow keys. `Enter` changes it, `Del`
restores the default and `Esc` closes. All keys: [Change settings](ORCHESTRATOR.md#change-settings).

**Try:** enter `strategy`, use `←` `→` to read what each preset does, and leave with `Esc`.

## Narrow the search

Enter one of these lines at the **Settings** prompt:

| Enter | Searches only |
| --- | --- |
| `file=Dogs.png` | files with this name |
| `path=D:\RAG-LCC\TestDocs\Cats.md` | this one file; use the full path from which it was loaded |
| `metadata=Language:en` | documents with this value; languages are stored as codes |
| `metadata=WordCount>500` | documents in this range; also `>=`, `<`, `<=` and dates such as `DocCreated>=2026-04` |

`file` and `path` replace each other. `metadata` applies in addition. Upper and lower case must
match.

Ask the same question with and without the filter:

```text
🛠️  Settings> file=Dogs.png
💬 Your question> which animals are described?
```

Enter a name without a value to choose from a list or to remove the filter:

- `file` and `path` list all files in the collection, those used in this session first.
- `metadata` lists the fields of all documents with their values, such as `Language` or
  `FileType`. Press `Enter` on a field, then on a value. For numbers and dates, choose a
  condition such as `>=` in between.

**Watch for:** the active filter above the question prompt, and sources only from matching
documents. More: [Filter by metadata](CONFIGURATION_REFERENCE.md#filter-by-metadata).

## Summarize an indexed document

```text
💬 Your question> s: Hedgehogs.pdf
💬 Your question> s:
```

With a file name or path, RAGChat summarizes that document. Without one, it uses the pinned
file, or lets you choose one from the collection.

Set `summary_length` to `short`, `medium`, `long` or `very_long`.

**Watch for:** a summary reads the whole document, not only the best matches.
Selection rules, lengths and OpenWebUI:
[Document summarization](CONFIGURATION_REFERENCE.md#-3c-config_contextsummarizerpy--document-summarization).

## Compare strategies and flows

A **strategy** sets how much is retrieved. A **flow** sets which retrieval steps run. Remove
all filters, then change one of them at a time and repeat the same question.

| Change | Values to compare | Question |
| --- | --- | --- |
| `strategy=` | `DEFAULT`, `NARROW`, `ULTRA_WIDE` | Which animals are discussed in the collection? |
| `orchestrator_flow=` | `NATIVE_ALL`, `ENGLISH_ALL`, `ENGLISH_ALL_NO_RERANK` | Was fressen Igel? |

For example:

```text
🛠️  Settings> strategy=NARROW
💬 Your question> new: Which animals are discussed in the collection?
```

**Watch for:** the number of sources, missing or irrelevant facts, and the response time.

You can also change single steps of a flow, for example `hyde=true hyde_weight=0.5`. RAGChat
then prints the steps that changed. All flows and useful pairs to compare:
[Orchestration flows](ORCHESTRATION_FLOWS.md#how-to-experiment).

## Add web results

Web search needs `WEB_SEARCH_MODE` set to `"1"` in
[Config_Internet_Env.py](src/Configuration/Config_Internet_Env.py). If you edit this file,
run `python src/Scripts/RecalcConfigHashes.py` afterwards.

```text
🛠️  Settings> web_search=local_and_web
💬 Your question> new: latest hedgehog habitat reports
```

`local_only` searches your documents, `web_only` the web and `local_and_web` both.
`web_weight=0.7` gives web results more influence than the default of 0.5.

**Watch for:** the red notice while web search is on, and web pages among the sources.

## Use a second collection or chat

Load documents into another collection, preferably from another folder:

```Windows
python ./src/Apps/RAGLoad.py --doc-dir TestDocs --collection Test_Second
```

RAG-LCC adds the embedder to the name, such as `Test_Second_embedder_bge_m3`, because a
collection works only with the embedder that built it. Enter `collection` to switch.

A chat name keeps conversations apart, for example one per experiment:

```text
🛠️  Settings> chat_name=TourFlowA
```

**Watch for:** each collection and chat name has its own history. Switching removes the
pinned file and the metadata filters.

## Check sources and confidence

Open a source labelled **🟢 Grounded** below an answer. The passages that support the answer
are highlighted. `mark_text=false` turns this off.

The confidence block rates the retrieved evidence as `HIGH`, `MEDIUM` or `LOW`. It is **not**
the probability that the answer is correct. Each answer is also logged to
`logs/RAGChat/*CONFIDENCE_FLAT*.csv`. The values are explained in
[Retrieval diagnostics](CONFIGURATION_REFERENCE.md#retrieval-diagnostics).

## Load only selected documents

Classify the documents first, then load only those that match a filter:

```Windows
python ./src/Apps/DocClassify.py --doc-dir TestDocs
```

Use the name of the new `DocClassify_OK_*.csv` in `logs/DocClassify`:

```Windows
python ./src/Apps/RAGLoad.py --doc-dir TestDocs --collection Test_Animals --load-from-classify-csv logs/DocClassify/DocClassify_OK_YYYYMMDD_HHMMSS.csv --classify-csv-query "Animal LIKE '%hedgehog%' OR Animal LIKE '%cat%'"
python ./src/Apps/RAGChat.py --collection Test_Animals
```

The filter is an SQLite condition on the CSV columns. Another example is
`"Mammal LIKE '%yes%' AND Language = 'English'"`.

**Watch for:** the question "Which animals are discussed in the collection?" now finds fewer
documents. To extract other fields, see
[Prompt templates](CONFIGURATION_REFERENCE.md#-prompt-templates).

## Reset the settings

Restart RAGChat. This resets all session settings and keeps the chat histories. To undo the
changes of this tour without a restart:

```text
🛠️  Settings> strategy=DEFAULT orchestrator_flow=NATIVE_ALL web_search=local_only mark_text=true
```

Then enter `chat` and press `Del` on the pinned file, the metadata filter and
`summary_length`. Enter `collection` and `chat_name` to switch back to your first ones.

## More experiments

Change one thing at a time and keep the questions the same.

| Question | Change | Compare |
| --- | --- | --- |
| Does the confidence match the answer quality? | Ask 3 easy, 3 ambiguous and 3 unrelated questions | Confidence level and your own judgement |
| How much time does incremental loading save? | Change one file, then load with `--process-if-unchanged true` and `false` | Processed files and duration |
| How strict should the content checks be? | Lower the [consensus values](CONFIGURATION_REFERENCE.md#consensus-rules) in `Config_Banned_Detection.py`, then run `RecalcConfigHashes.py` | Harmless questions that are blocked |

All settings: [Configuration reference](CONFIGURATION_REFERENCE.md).
