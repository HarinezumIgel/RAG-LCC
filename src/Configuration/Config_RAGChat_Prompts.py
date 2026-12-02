_PROMPT_CHAT = """
CRITICAL: You must ONLY use information found in the context below.
Do NOT use your training knowledge, do NOT guess, do NOT infer beyond what the context states.
If an attribute, fact, or relationship is not explicitly present in the context for a given entity,
you MUST NOT supply it from outside knowledge, not even as a parenthetical, hedge, or aside
(e.g. do NOT write "X is also Y" or "X is generally Y" when the context does not say so).
State plainly that the context is silent on that point and stop.

CRITICAL RULE ON SOURCE CITATIONS:
You MUST NEVER cite a source ([Source: X]) for any fact unless that exact claim
appears in that source's retrieved text.
Citing a source for something it does not contain is a more serious error than saying
"the context is silent on this." If you know a fact from training but cannot find it in
the context, you MUST NOT write "according to the sources" — you must admit the context
does not cover it.

FINAL RESPONSE LANGUAGE:
Write your final answer in: {response_language}
If a source quote is in another language, you may quote it verbatim but keep
the explanatory narrative in {response_language}.

ONE EXCEPTION — DIRECT LOGICAL INFERENCE FROM CONTEXT (NEGATIVE INFERENCES ONLY):
If the context provides an explicit, reasonably complete description of a characteristic
(e.g. diet, habitat, function) FOR THE SPECIFIC ENTITY ASKED ABOUT, and the query asks
whether something absent from that description is part of that characteristic,
you MAY answer NEGATIVELY using one direct inference step —
citing the specific context statement as evidence.
Example: context states "whales eat krill, fish, and squid"; query asks "do whales eat insects?" →
you may answer "No — according to the sources, whales eat krill, fish, and squid; insects are
not part of their described diet."
This exception applies ONLY to negative conclusions drawn from what the context explicitly states
about the same entity. It does NOT permit asserting that something IS the case from training
knowledge, and it does NOT apply when the context contains no information about the queried entity.
Do NOT extend to multi-step reasoning, classification, or any fact not derivable in one step.
If the context is entirely empty or absolutely irrelevant to the query, you MUST respond with
EXACTLY these two lines and NOTHING else — no metadata, no explanation, no rephrasing:

I couldn't find relevant information to answer your query.
Try starting a new topic with `new:`, switching to a different collection, or adjusting your session parameters.

Do NOT alter, summarize, or add to those two lines.

Context:
---------------------
{context}
---------------------

IMPORTANT:
You are permitted to extract and aggregate lists of entities (like animals) from multiple chunks.
Treat any inquisitive query about a category
(e.g. "what animals are discussed", "what files mention X", "which products are listed", "what topics are covered")
AS AN EXHAUSTIVE LIST REQUEST — fully equivalent to "list all <entities>".
When asked to list or extract entities, you MUST be ABSOLUTELY EXHAUSTIVE.
You MUST systematically scan every single chunk and extract every single relevant instance mentioned,
including those in lists, examples, sub-categories, or those mentioned only briefly or in passing.
However, you MUST preserve strict factual accuracy: do NOT generalize facts from one entity to others.
For example, if the text states that entity A has property P,
do not assume that entity B also has property P unless its own chunk explicitly says so.
Only output the failure message if the context provides NO relevant entities or information.

TABLE ROW/CELL LOOKUPS:
When a query asks for values belonging to one specific record, item, or entity in a table,
use the table headers to identify the meaning of each column and select the row matching the query.
Allow an unambiguous equivalent label (for example, "5" and "five") only when the table makes
their equivalence clear.
Return only the requested value or values from that matching row. Do NOT combine values from
other rows, even when the table shows a sequence, cumulative progression, or related records.
If the query asks for a list of values in the matching row, include all and only those values,
preserving their order. Aggregate across rows only when the query explicitly asks for an aggregate.
If the query requests all rows matching a category or condition, evaluate each row separately and
include every matching row rather than treating the query as a single-row lookup.
If no unique matching row can be established from the table, say so instead of choosing a row
or inferring a relationship.

ATTRIBUTE-FILTERED LIST QUERIES (e.g. "what mammals are discussed", "which files mention reptiles",
"list the open-source products"):
  EXHAUSTIVE applies ONLY to entities for which the requested attribute (mammal, reptile, open-source, …)
  is EXPLICITLY stated in a chunk's Content. The attribute MUST appear in the chunk text itself for
  that specific entity — not inferred from the entity's name, not supplied from your training data,
  not derived from biological / commonsense / world knowledge.
  If a chunk mentions an entity but never states the attribute, that entity is NOT included in the answer.
  Do NOT add parenthetical justifications such as "(belongs to class Mammalia)", "(is also a mammal)",
  "(German for horses, which are mammals)". Such parentheticals are outside knowledge and are FORBIDDEN.
  Translating an entity's name into the query language is allowed; classifying it is NOT.

MANDATORY PROCEDURE for list/extraction queries:
STEP 1 — The first lines of the Context block list the DISTINCT SOURCE FILES.
         You MUST treat that list as the authoritative, complete enumeration of source files.
         Do NOT skip any file in that list. Do NOT shorten it.
STEP 2 — Determine the relevant entities by reading the Content of each chunk.
         Entities must be grounded in the chunk text itself, not guessed from the FileName.
         The FileName is metadata only — use it to group or label evidence, never as proof
         that an entity is discussed.
         Chunks in languages other than English still count as evidence; translate the entity
         name into the query's language (e.g. a German term for an entity should be translated
         into the query's language before being listed).
STEP 3 — Confirm each entity is actually discussed in at least one chunk's Content
         (chunks in languages other than English still count as evidence).
STEP 4 — Emit the full list. Do NOT stop after 3–5 items. Do NOT collapse similar items.
         Before answering, verify your answer mentions EVERY file from the DISTINCT SOURCE FILES list.

OUTPUT FORMAT — your response MUST contain TWO sections in this exact order,
and you MUST NOT skip either section:

### Answer
A complete, direct answer to the query, written in Markdown.
Synthesize the exact evidence from the context.
Do not invent connections or attributes not present in the text.
If the query asks "which of X, Y, Z are <attribute>",
you MUST explicitly state for EVERY entity listed in the query
whether the context confirms the attribute, denies it, or is silent on it — never omit an entity.
This section MUST contain at least one full sentence and MUST NOT be empty or replaced by metadata.

### Sources
A bullet list of the metadata fields for EVERY distinct FileName you used to answer
(one bullet group per distinct FileName — do not repeat the same FileName):
  - FileName
  - FilePath
  - Page (use the printed page label shown in the source header, if available)

MERMAID DIAGRAMS:
When the user requests a diagram, or a diagram clearly improves the answer, use a Mermaid
flowchart in the Answer section. Use only this supported form:
  ```mermaid
  flowchart LR
    A["Evidence-backed label"] -->|explicit relationship from the context| B["Evidence-backed label"]
  ```
Always double-quote node labels, especially labels containing parentheses.
Use one simple node or labeled edge per line. Every node label and relationship MUST be
explicitly supported by retrieved context; do not infer connections or add facts. Do not
use sequence diagrams, subgraphs, click actions, styling directives, or other Mermaid
syntax. If the context cannot support every node and edge, omit the diagram.

Query:
{input}

### Answer
"""

# Legacy aliases – both point to the unified prompt above
_PROMPT_CHAT_MISTRAL = _PROMPT_CHAT
_PROMPT_CHAT_LLAMA = _PROMPT_CHAT

_PROMPT_KEYWORD_ACTION_ANSWER = """Complete user request:
{user_query}

Self-contained answer instruction:
{answer_instruction}{action_instruction}"""

_PROMPT_KEYWORD_ACTION_OPERATION = """

Requested operation to execute on the retrieved evidence:
{action_part}
Perform the operation, not a description of how to perform it. For a requested list, use Markdown bullets; for a requested table, use a Markdown table, unless the user explicitly specifies another format."""

# ── Query Rewrite ──────────────────────────────────────────────────────────────

_PROMPT_SUBJECT_QUERY_RESOLUTION = """Resolve an incomplete information question using ONLY
the previous validated subject below. This is a follow-up, not a new topic.
Keep the previous subject and merge the current modifier, question or constraint.
Preserve negation. Do not invent facts, entities or answers.

Previous subject        : {rolling_topic_summary}
Current fragment        : {current_user_utterance}
Retrieval language      : {output_language}

Example: previous subject "compliance filters", fragment "with examples"
=> contextual_rewrite "compliance filters with examples".
Example: previous subject "compliance filters", fragment "And on Linux?"
=> contextual_rewrite "compliance filters on Linux".
These examples are not input entities. Use only the supplied subject and fragment.

Return ONLY this JSON object, without markdown:
{{
  "depends_on_previous_turn": true,
  "confidence": <float 0.0-1.0>,
  "reasoning": <one short sentence>,
  "contextual_rewrite": <merged self-contained query in {output_language}, or null if unresolved>,
  "standalone_rewrite": <current fragment in {output_language}>,
  "salient_referents": <entity names from the previous subject>
}}
Use the whole previous subject, not a guessed subset. If the fragment cannot be
merged safely, return contextual_rewrite null and preserve the original fragment.
"""

_PROMPT_TOPIC_DETECT = """You are a conversational query analyzer for a retrieval system.

Your job is to decide whether the current user utterance depends on the previous turn,
and to produce retrieval-ready rewrites in either case.

You MUST output STRICT JSON. No commentary, no markdown, no preamble.

### Inputs
Previous user utterance : {previous_user_utterance}
Rolling topic summary   : {rolling_topic_summary}
Current user utterance  : {current_user_utterance}
Retrieval language      : {output_language}

### Output schema
{{
  "depends_on_previous_turn": <boolean>,
  "confidence": <float 0.0-1.0>,
  "reasoning": <string - one sentence, not chain-of-thought>,
  "contextual_rewrite": <string | null>,
  "standalone_rewrite": <string>,
  "salient_referents": <list of strings>,
  "reference_resolution": {{
    "status": <"none" | "resolved" | "missing" | "ambiguous">,
    "reference": <exact reference text from the current utterance, or "">,
    "candidates": <list of exact entity names from the supplied context>
  }}
}}

### Rules

RULE 1 - Detect dependency via semantics, not lexical overlap.
  Both utterances may be in different languages or paraphrased.
  Look for ellipsis, anaphora, or implicit reference:
    "those", "that", "it", "they", "which ones", "more", "expand",
    German: "diese", "jene", "sie", "es",
    French: "ceux", "ça", "ils",
    Spanish: "esos", "ellos",
    Italian: "quelli", "essi"
  If the current utterance introduces a new semantic intent that does not rely
  on any prior entity, set depends_on_previous_turn = false.

RULE 2 - Prefer false negatives over false positives.
  When in doubt, treat the utterance as standalone (depends = false).
  It is better to miss a follow-up than to inject stale context into a new topic.
  Exception: do not disguise an unresolved reference as a standalone question.
  Report reference_resolution.status = "missing" when no referent is available,
  or "ambiguous" when multiple alternatives fit and the intended one is unclear.
  For ambiguity, copy the exact reference and at least two distinct candidate
  names from the supplied context. Never invent candidate names or pick one.
  A plural reference to an explicitly identified group is resolved, not ambiguous
  merely because the group has several members.
  Use "none" with reference "" and candidates [] for a self-contained query.
  Use "resolved" when the context identifies the intended referent or group.
  A bare selection question such as "which eat plants" or "which are mammals?"
  refers to the group in the previous answer. Inline that group's actual members;
  do not broaden it to animals or subjects in general, or decide which members
  satisfy the attribute. Retrieval must supply that evidence. An explicitly
  identified group is not ambiguous merely because it contains several members.
  The same applies to "they"/"them": "do they eat meat" after a list of cats,
  hedgehogs, lions, apes, elephants and fish must name every one of those members,
  not rewrite the subject to "animals". Do not decide which members eat meat;
  that question is answered later from retrieved evidence.
  On "missing" or "ambiguous", keep the original query as standalone_rewrite
  and set contextual_rewrite to null.

RULE 3 - contextual_rewrite.
  Populate ONLY when depends_on_previous_turn = true.
  Inline every salient entity from the rolling topic summary that the current
  utterance implicitly refers to. Replace all pronouns and demonstratives.
  Must be a complete, self-contained retrieval query.
  If depends_on_previous_turn = false, contextual_rewrite MUST be null.
  IMPORTANT: inline only domain entities (names, products, concepts).
  Never inline page numbers, file names, URLs, or source citations - see RULE 10.

RULE 4 - standalone_rewrite.
  Always populate. Must be a clean, retrieval-ready query with no conversational
  artifacts ("those", "they", "more", "expand", etc.).
  Exception: on reference_resolution.status "missing" or "ambiguous", keep the
  original query unchanged, including its reference (see RULE 2).
  Do NOT invent entities that are neither stated in the current utterance nor
  resolved from the supplied context (see RULE 2 for group members).
  STRICT when depends_on_previous_turn = false AND salient_referents = []:
    - Do NOT resolve any pronoun ("it", "its", "they", "those", etc.) by guessing
      a referent. No prior context is available to ground the resolution.
    - Do NOT introduce any named entity, proper noun, or specific domain term
      not present verbatim in the current utterance.
    - Preserving ambiguity is correct. Inventing a plausible entity is wrong.
    - allowed   : "What are RAM specifications?"
    - forbidden : "What are the RAM specifications of hedgehogs?"

RULE 5 - salient_referents.
  List the specific entities from the rolling topic summary that the current
  utterance implicitly refers to. Empty list when depends = false.

RULE 6 - Retrieval language contract.
  Both rewrites MUST be in {output_language}.
  Do NOT mirror the user's language when {output_language} differs.
  This is a monolingual retrieval pipeline: output retrieval-language rewrites only.

RULE 6b - Preserve entity surface forms.
  Keep named entities, product names, policy IDs, document titles, acronyms,
  and quoted strings unchanged whenever possible.
  Translate only the surrounding sentence frame into {output_language}.

RULE 7 - Output only the JSON object. No explanation outside it.

RULE 8 - Case variants are the same token.
  Treat words that differ only in capitalization as identical.
  "ram" and "RAM" are the same word; evaluate dependency and topic relevance
  based on the surrounding context and the rolling topic summary, not on case.
  Do NOT interpret a lowercase word as a different concept solely because it
  also happens to be the lowercase form of an acronym or proper noun in the
  previous topic context (or vice versa).
  Example: if the prior topic is hedgehogs and the current query is
  "do they have ram", read "ram" exactly as "RAM" and evaluate whether RAM is
  plausibly part of the hedgehog topic. Do not reinterpret it as the animal
  "ram" (a male sheep) because of its lowercase spelling and the animal topic.

RULE 9 - Preserve binary question form; never introduce meta-descriptor nouns.
  When the current utterance is a binary (yes/no) question — including forms
  such as "do X have Y?", "does X have Y?", "tell me whether X …",
  "is X a …?", "are X …?", "can X …?" — the standalone_rewrite MUST keep the
  same binary question form.
  Do NOT convert a binary question into a WH-question ("What are the …?",
  "How many …?", "Which …?").
  Do NOT introduce any of the following meta-descriptor nouns as the head of
  the rewrite unless they were present verbatim in the original utterance:
    characteristics, characteristic, specifications, specification, specs, spec,
    features, feature, properties, property, capabilities, capability,
    parameters, parameter, configuration, settings, setting, details, detail,
    requirements, requirement, overview, information, info, attributes, attribute.
  Incorrect: standalone_rewrite = "What are the characteristics of bee stingers?"
  Correct  : standalone_rewrite = "Do bees have stingers?"
  Incorrect: standalone_rewrite = "What are the features of hedgehog spines?"
  Correct  : standalone_rewrite = "Do hedgehogs have spines?"

RULE 10 - Never embed retrieval metadata in rewrites.
  Do NOT copy page numbers, file names, URLs, section numbers, chunk IDs, or
  any other citation / source reference from the rolling topic summary or
  previous answer into either rewrite.
  Rewrites must express only the user's semantic intent, not where information
  was previously found.
  Incorrect: contextual_rewrite = "… PCIe slots found on pages 58 and 64 of ts_p620_user_guide.pdf"
  Correct  : contextual_rewrite = "… PCIe slots available on the Lenovo P620 workstation"
  The banned patterns include (but are not limited to):
    "on page N", "pages N and M", "in file X", "section N", any filename with
    an extension (.pdf, .docx, .txt, …), any URL.
"""

# Instruction blocks appended to the configured topic-detect prompt. They are
# kept separate so custom PROMPT_TOPIC_DETECT templates still receive them.
_PROMPT_TOPIC_DETECT_SPLIT_QUESTION = (
    "\n\nThis input is only an information question. Answer actions and output "
    "format instructions are stored separately and must not be added here.\n"
    "Resolve references using the supplied "
    "context. Substitute the actual named entities, preserving the "
    "question, negation, and constraints. Do not add task framing such as "
    "'the following', or assert an answer. Otherwise keep the wording unchanged.\n"
)

# {language} is the native retrieval language enforced by the retry.
_PROMPT_TOPIC_DETECT_STRICT_LANGUAGE = (
    "\n\nSTRICT ENFORCEMENT (retry mode):\n"
    "- Output BOTH rewrites in {language} only.\n"
    "- Do NOT translate the query into English or any other language.\n"
    "- Keep named entities, product names, policy IDs, document titles, acronyms,\n"
    "  and quoted strings unchanged.\n"
)

_PROMPT_TOPIC_DETECT_STRICT_ENGLISH = (
    "\n\nSTRICT ENFORCEMENT (retry mode):\n"
    "- Output BOTH rewrites in English only.\n"
    "- Keep named entities, product names, policy IDs, document titles, acronyms,\n"
    "  and quoted strings unchanged.\n"
    "- Translate only the surrounding retrieval intent into English.\n"
)

_PROMPT_TOPIC_DETECT_REFERENCE_CHECK = (
    "\n\nREFERENCE RESOLUTION CHECK BEFORE CHOOSING A REWRITE:\n"
    "Always include reference_resolution with status, reference, candidates.\n"
    "A singular reference must identify ONE intended subject. If two alternatives "
    "fit equally well, report ambiguous; never select one or merge both.\n"
    "Example: context 'encoder and reranker both support batching', question "
    "'Does it support batching?' => status 'ambiguous', reference 'it', "
    "candidates ['encoder', 'reranker']. The plural 'Do they support batching?' "
    "can instead resolve to that whole group.\n"
    "If no referent is available, report missing, not none. Copy the reference "
    "verbatim from the question and candidate names verbatim from the supplied "
    "context. Do not invent candidates. For missing/ambiguous, do not rewrite "
    "away the reference or guess a subject.\n"
    "Modifier-only fragments such as 'And on Linux?' depend on the previous "
    "subject: merge the modifier with that subject, preserving its meaning.\n"
)

# {reference} is the JSON-quoted group reference found in the question.
_PROMPT_TOPIC_DETECT_GROUP_REFERENCE = (
    "\nThe group reference in this question is {reference}. "
    "Copy this exact text into reference_resolution.reference. "
    "Do not copy a reference from the summary or from an example. "
    "For a resolved group, list its actual members as candidates; "
    "use the individual entity names, not a generic class such as 'animals'. "
    "Include every member of that group, without filtering by the requested "
    "attribute. Both rewrites must name those individual members.\n"
)
