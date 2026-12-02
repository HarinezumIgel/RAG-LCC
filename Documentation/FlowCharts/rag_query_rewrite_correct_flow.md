# Query Rewrite, Referent Resolution, and Splitting

The chart shows the shared query path before retrieval. The selected rewrite
mode and session controls determine which branches run; unresolved references
are not guessed. See [`Orchestrator.py`](../../src/Orchestrator/Orchestrator.py),
[`QueryNormalizer.py`](../../src/Chat/Query/QueryNormalizer.py), and
[`KeywordActionSplitter.py`](../../src/Chat/Query/KeywordActionSplitter.py).

Illustrative conversation (the final answer is not supplied as rewrite history):

> **User:** Tell me about hedgehogs  
> **Assistant:** Provides information about hedgehogs.  
> **User:** What do *they* eat?  
> **Assistant:** Earthworms, beetles, slugs, caterpillars, millipedes,
> earwigs, and spiders. Snails if nothing else is available.

The example follows successful, validated resolution and evidence retrieval;
it does not guarantee a particular model response.

```mermaid
flowchart TD
    PRIOR["Earlier compatible turn<br/>User: Tell me about hedgehogs<br/>Assistant: Information about hedgehogs"] --> A["Current request<br/>What do they eat?"]
    A --> B["Prepare turn<br/>new: clears history and prevents reuse"]
    B --> C{"Rewrite mode"}

    C -- "salient / salient_fallback" --> D{"History and rewrite controls allow context?"}
    D -- Yes --> E["Consume a matching pending choice, if any;<br/>load scoped history and validated annotations"]
    D -- No --> F["No prior history available"]
    E --> G["Resolve references deterministically<br/>in the user's language"]
    F --> G
    G --> H{"Reference resolved or absent?"}
    H -- Yes --> I["Keep request or use expanded request<br/>What do hedgehogs eat?"]
    H -- No --> J{"Mode is salient_fallback?"}
    J -- No --> K["Keep unresolved request"]
    J -- Yes --> L["When history is eligible, try latest compatible answer;<br/>validate JSON fields, references, query content and action"]
    L --> M{"Fallback accepted?"}
    M -- Yes --> I
    M -- No --> K

    C -- last_answer --> N["Skip deterministic pre-pass;<br/>defer latest-answer LLM rewrite to normalization"]
    C -- off --> O["Skip query rewriting"]

    I --> P{"Unresolved and splitter enabled?"}
    K --> P
    P -- Yes --> CLARIFY["Clarify; do not retrieve"]
    P -- No --> Q{"Keyword/action splitter enabled?"}
    N --> Q
    O --> Q

    Q -- No --> WHOLE["Normalize the whole request"]
    Q -- Yes --> R["Split request<br/>salient modes use expanded request;<br/>other modes use original request"]
    R --> S{"Splitter response parses and<br/>matches its schema?"}
    S -- No --> CLARIFY
    S -- Yes --> T{"Entities absent from casefolded,<br/>whitespace-normalized input,<br/>or required references dropped?"}
    T -- No --> V["Check preservation of resolved referents<br/>and accepted fallback terms"]
    T -- Yes --> U["Retry with correction once"]
    U --> W{"Corrected response parses?"}
    W -- No --> CLARIFY
    W -- Yes --> X{"Still invented entities or dropped references?"}
    X -- No --> V
    X -- Yes --> UNSUPPORTED{"Only unsupported entities remain,<br/>with no action or history dependency?"}
    UNSUPPORTED -- Yes --> SIMPLE{"Original is a single simple question<br/>with an explicit noun subject<br/>and no unresolved reference?"}
    SIMPLE -- Yes --> NARROW["Warn and discard model decomposition;<br/>retrieve the original standalone question"]
    SIMPLE -- No --> CLARIFY
    UNSUPPORTED -- No --> CLARIFY
    NARROW --> V
    V -- "Not preserved" --> CLARIFY
    V -- "Preserved" --> HAS_QUESTIONS{"Retrieval questions present?"}
    HAS_QUESTIONS -- Yes --> EACH["Normalize each retrieval question"]
    HAS_QUESTIONS -- No --> ACTION_ONLY{"Action-only request and eligible prior subject?"}
    ACTION_ONLY -- Yes --> SUBJECT["Reuse prior subject for fresh retrieval"]
    ACTION_ONLY -- No --> CLARIFY

    WHOLE --> NORMALIZE["Detect input language;<br/>English retrieval translates before rewrite;<br/>native retrieval skips translation"]
    EACH --> NORMALIZE
    SUBJECT --> NORMALIZE
    NORMALIZE --> TRACE{"Deterministic resolver trace exists?"}
    TRACE -- Yes --> KEEP["Preserve resolver decision;<br/>no further LLM rewrite"]
    TRACE -- No --> ELIGIBLE{"History eligible and last_answer mode?<br/>Split: contextual and not inherited;<br/>unsplit: latest-answer attempt allowed"}
    ELIGIBLE -- Yes --> LATEST["Resolve contextual question from latest answer;<br/>subjectless/modifier fragments use previous subject;<br/>validate model fields and reference grounding"]
    ELIGIBLE -- No --> UNCHANGED["Keep normalized question;<br/>mark context-dependent split failures"]
    LATEST --> POST["English retrieval translates rewritten<br/>output when needed; native skips translation"]
    POST --> ALT{"Split request or resolver decisions?"}
    KEEP --> ALT
    UNCHANGED --> ALT
    ALT -- Yes --> NOALT["No MultiQuery alternates"]
    ALT -- No --> MULTI["Generate alternates only if enabled"]
    NOALT --> GATES{"Every retrieval query passes its gates?"}
    MULTI --> GATES
    GATES -- No --> CLARIFY
    GATES -- Yes --> RETRIEVE["Run enabled retrieval stages"]
```

For English retrieval, normalization translates the incoming query before a
mode-eligible LLM rewrite and translates rewritten output directly when needed.
Native retrieval skips translation. Self-contained **split** questions and
already-inherited subjects do not consult history; an unsplit `last_answer`
question may still be offered to the latest-answer rewriter when history is
eligible. Possessive/reflexive pronouns bound to a subject in the same question
do not, by themselves, require earlier context. Invalid model fields are rejected
with a warning rather than accepted as a rewrite.

The rolling-history rewrite and strict native-language retry remain in code but
are not reached by orchestrated turns; this diagram does not activate them. A
deterministic resolver trace prevents a later LLM rewrite from replacing its
decision. Split requests never generate MultiQuery alternates.
