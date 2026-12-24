# Local module import
import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Callable, List, Optional, cast

from chromadb.api import Collection  # type: ignore
# 3rd party module import
from langchain_core.documents import Document as LangchainDocument
from markdown_it import MarkdownIt

from AI.ModelsCache import ModelsCache
from Commons.SingletonMixin import SingletonMixin
from Config.Config import Config
from Globals.Session import Session
from Grounding.Grounder import Grounder
from Gui.Colors import BRIGHT_MAGENTA, BROWN
from Gui.PrettyWriter import PrettyWriter
from Helpers.ChromaDBHelper import ChromaDBHelper
from Helpers.DebugHelper import DebugHelper


def fetch_rewrite_history(
    chat_context: "ChatContext", session: Session
) -> List[LangchainDocument]:
    """Fetch scoped history and apply the rewrite-specific turn limit."""
    docs = chat_context.fetch_context_docs(session)
    maximum = session.max_history_turns or 0
    return docs[-maximum:] if maximum > 0 else docs


class ChatContext(SingletonMixin):

    def __init__(
        self, *, cfg: "Config | None" = None, pretty: "PrettyWriter | None" = None
    ) -> None:
        """Initialize conversation-history storage and its model dependencies."""
        if self._initialized:
            return

        self.models_cache: ModelsCache = ModelsCache()
        self.cfg: Config = cfg or Config()
        self.embedder: Any = self.models_cache.get_hf_embeddings()
        self.pretty: PrettyWriter = pretty or PrettyWriter()
        self.chromaDBHelper: ChromaDBHelper = ChromaDBHelper()

        # Chromadb collection & client
        self.client: Any = None
        # conversation state
        self.conversation_id: Optional[str] = None
        self.turn_index: int = 0
        self.initalized_collections: List[str] = []

        # RAG parameters (defaults, but overridable via session)
        self._initialized = True
        self.collection: Collection | None = None
        self.collection_name: str = ""

    def _start_conversation(self, conversation_id: Optional[str] = None) -> str:
        """
        Begin or resume a conversation, resetting turn counter on fresh start.
        """
        self.conversation_id = conversation_id or str(uuid.uuid4())
        self.turn_index = 0
        return self.conversation_id

    def reset_conversation(self) -> None:
        """Discard the current conversation history and start a fresh one.

        Old ChromaDB entries are retained in the collection (natural pruning
        will remove them) but will never be fetched again because all queries
        filter by conversation_id.
        """
        self._start_conversation()

    def _init_chat_collection(self, session: "Session") -> "Collection":
        """
        Prepare or create a Chroma collection for chat turns.
        On the first in-process invocation for a given collection name,
        call self.deleted(). Uses self.initalized_collections: List[str].
        """
        # create/ensure collection directory and name
        self.collection_name, persist_dir = (
            self.chromaDBHelper.chroma_coll_name_and_mkdir_or_del(
                "create", f"{session.collection_name}_ChatContext"
            )
        )

        # get client and collection
        self.client, self.collection = (
            self.chromaDBHelper.get_chroma_client_and_collection(
                persist_dir, self.collection_name, stamp=True
            )
        )

        # If we've already initialized this collection in this process, skip deletion
        if self.collection_name in self.initalized_collections:
            return self.collection

        # Mark as initialized now that we are about to perform first-invocation work
        self.initalized_collections.append(self.collection_name)
        self._delete_collection(session)
        return self.collection

    def _upsert_to_collection(
        self,
        session: Session,
        docs: list[str],  # now just raw text strings
        ids: list[str],
        metadatas: list[dict[str, Any]],
    ) -> None:
        """
        Upsert embeddings + documents into Chroma, filtering out complex metadata.
        """
        # Clean metadata for Chroma compatibility
        cleaned_metas = [self.chromaDBHelper.clean_metadata(m) for m in metadatas]

        # Embed all docs in one go
        embeddings = self.embedder.embed_documents(docs)
        coll = self._init_chat_collection(session)
        # Add directly to the existing collection
        coll.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=cast(Any, cleaned_metas),
            documents=docs,
        )

    @staticmethod
    def _strip_sources_section(answer: str) -> str:
        """Keep answer content, excluding Markdown Sources sections and metadata."""
        tokens = MarkdownIt("commonmark").parse(answer)
        headings = [
            (
                token.map[0],
                int(token.tag[1:]),
                tokens[index + 1].content.strip().rstrip(":").casefold(),
            )
            for index, token in enumerate(tokens[:-1])
            if token.type == "heading_open"
            and token.level == 0
            and token.map is not None
        ]
        lines = answer.splitlines(keepends=True)
        excluded: set[int] = set()
        for index, (start, level, title) in enumerate(headings):
            if title not in {
                "sources",
                "document metadata",
                "sources and metadata",
                "grounded docs, sources and metadata",
            }:
                continue
            end = next(
                (line for line, depth, _ in headings[index + 1 :] if depth <= level),
                len(lines),
            )
            excluded.update(range(start, end))
        if not excluded:
            return answer
        return "".join(
            line for index, line in enumerate(lines) if index not in excluded
        ).rstrip()

    @staticmethod
    def _clean_assistant_response(answer: str) -> str:
        """Remove generated verification notices and source lists from history."""
        for partial in (True, False):
            notice = Grounder.unverified_answer_notice(partial=partial)
            _, _, body = notice.partition("**")
            match = re.match(
                r"(?:\u26a0\ufe0f?|\u2757|!) " + re.escape("**" + body),
                answer,
            )
            if match:
                answer = answer[match.end() :]
                break
        return ChatContext._strip_sources_section(answer)

    @staticmethod
    def split_history_turn(text: str, original: object) -> tuple[str, str, str] | None:
        """Split a stored turn only when its original user message is identifiable."""
        if not isinstance(original, str):
            return None
        prefix, separator, answer = text.partition(f"\nUSER: {original}\nASSISTANT: ")
        return (prefix, separator, answer) if separator else None

    def add_chat_turn(
        self,
        session: Session,
        chat_message: str,
        assistant_response: str,
        *,
        metadata_json: str | None = None,
    ) -> None:
        """
        Store one chat_name+assistant turn with an internal turn counter,
        and tag it with session.chat_name.

        History text keeps the raw user turn for generation history.
        Generated verification notices and source listings are omitted from
        assistant history; the displayed answer is unchanged.
        The action-free resolved subject is stored separately for rewriting.
        """
        if not self.conversation_id:
            self._start_conversation()

        self._prune_chat_context(session)
        self.turn_index += 1
        self._init_chat_collection(session)

        assistant_response = self._clean_assistant_response(assistant_response)
        file_tag = session.file_name or session.file_path or ""
        if file_tag:
            combined = f"[File: {file_tag}]\nUSER: {chat_message}\nASSISTANT: {assistant_response}"
        else:
            combined = f"[No file filter]\nUSER: {chat_message}\nASSISTANT: {assistant_response}"
        query_lang: str = getattr(session, "current_query_lang", None) or "english"
        history_rewrite_input_query: str = str(
            getattr(session, "history_rewrite_input_query", None)
            or (
                getattr(session, "final_retrieval_query", None)
                if getattr(session, "keyword_action_split", None) is not None
                else ""
            )
            or ""
        ).strip()
        final_retrieval_query: str = str(
            getattr(session, "final_retrieval_query", None) or ""
        ).strip()
        effective_query: str = str(
            getattr(session, "effective_query", None) or ""
        ).strip()
        effective_query_reason: str = str(
            getattr(session, "effective_query_reason", None) or ""
        ).strip()
        resolution: dict[str, Any] | None = getattr(
            session, "referent_resolution", None
        )
        expanded = (
            resolution.get("expanded_query") if isinstance(resolution, dict) else None
        )
        expanded_query = str(
            expanded
            if isinstance(expanded, str)
            else getattr(session, "referent_expanded_query", None) or ""
        ).strip()
        meta: dict[str, Any] = {
            "conversation_id": self.conversation_id,
            "turn_index": self.turn_index,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "chat_name": session.chat_name,
            "file_tag": file_tag,
            "query_lang": query_lang,
            "query_user_original": chat_message,
            "query_orig_translated_en": history_rewrite_input_query,
            "query_post_rewrite_en": final_retrieval_query,
            "query_effective": effective_query,
            "query_effective_reason": effective_query_reason,
            # Empty marks a successful turn without a validated subject.
            "resolved_subject_query": str(
                getattr(session, "resolved_subject_query", None) or ""
            ).strip(),
            "referent_expanded_query": expanded_query,
            "subject_web_search": bool(getattr(session, "web_search", False)),
            "subject_fetch_page_content": bool(
                getattr(session, "fetch_page_content", False)
            ),
        }
        if metadata_json is not None:
            meta["conversation_metadata"] = metadata_json
        doc_id = str(uuid.uuid4())
        self._upsert_to_collection(
            session=session,
            docs=[combined],
            ids=[doc_id],
            metadatas=[meta],
        )
        if metadata_json is not None and DebugHelper.check_session(session, 2900):
            self.pretty.write(
                "D",
                "QueryRewrite",
                f"Stored conversation annotations for turn {self.turn_index} "
                f"({len(metadata_json.encode('utf-8'))} bytes).",
                color=BROWN,
            )
        if metadata_json is not None and DebugHelper.check_session(session, 3010):
            self.pretty.write(
                "D",
                "ChatHistoryMetadata",
                f"Stored ChatHistoryMetadata for turn {self.turn_index}:\n"
                f"{json.dumps(json.loads(metadata_json), ensure_ascii=False, indent=2)}",
                color=BROWN,
            )

        if DebugHelper.check_session(session, 3000):
            self.pretty.write(
                "I",
                "Add chat context",
                f"Upserted turn {self.turn_index} for chat_name={session.chat_name} "
                f"file_tag='{file_tag}' lang='{query_lang}' to {session.collection_name}_ChatContext",
            )

        if DebugHelper.check_session(session, 2800):
            self.pretty.write(
                "D",
                "Retrieval Orchestration",
                "Stored query history forms "
                f"orig={chat_message!r} "
                f"flow_translation_source={history_rewrite_input_query!r} "
                f"final_retrieval_query={final_retrieval_query!r} "
                f"effective_reason={effective_query_reason!r}",
                color=BRIGHT_MAGENTA,
            )

    def fetch_context_docs(self, session: Session) -> List[LangchainDocument]:
        """Public entry point for retrieving conversation context documents."""
        return self._fetch_context_docs(session)

    def _latest_compatible_turn(
        self, session: Session, *, include_document: bool
    ) -> tuple[dict[str, Any], str] | None:
        """Return the newest turn's metadata (and document) if its context matches.

        The turn must share the file filter, query language and web/page-fetch
        settings of the current session; older turns are never consulted.
        """
        if not session.use_chat_context or not self.conversation_id:
            return None
        coll = self._init_chat_collection(session)
        result = coll.get(
            where={
                "$and": [
                    {"conversation_id": self.conversation_id},
                    {"chat_name": session.chat_name},
                ]
            },
            include=["documents", "metadatas"] if include_document else ["metadatas"],
        )
        metadatas = cast(list[dict[str, Any]], result.get("metadatas") or [])
        documents = result.get("documents") or []
        if include_document and len(metadatas) != len(documents):
            raise ValueError("Chat history documents and metadata are misaligned")
        if not metadatas:
            return None
        index = max(
            range(len(metadatas)),
            key=lambda i: int((metadatas[i] or {}).get("turn_index", 0)),
        )
        newest = metadatas[index]
        if (
            newest.get("file_tag") != (session.file_name or session.file_path or "")
            or newest.get("query_lang")
            != (getattr(session, "current_query_lang", None) or "english")
            or newest.get("subject_web_search") != bool(session.web_search)
            or newest.get("subject_fetch_page_content")
            != bool(session.fetch_page_content)
        ):
            return None
        return newest, documents[index] if include_document else ""

    def fetch_previous_subject(self, session: Session) -> str | None:
        """Read only the newest turn's subject metadata, never its raw history."""
        latest = self._latest_compatible_turn(session, include_document=False)
        if latest is None:
            return None
        newest, _ = latest
        return str(newest.get("resolved_subject_query") or "").strip() or None

    def fetch_previous_answer(self, session: Session) -> str | None:
        """Return the newest answer only when it belongs to the current context."""
        latest = self._latest_compatible_turn(session, include_document=True)
        if latest is None:
            return None
        newest, document = latest
        turn = self.split_history_turn(document, newest.get("query_user_original"))
        if turn is None:
            return None
        _, _, answer = turn
        return self._clean_assistant_response(answer).strip() or None

    def _fetch_context_docs(self, session: Session) -> List[LangchainDocument]:
        """
        Pull up to `session.turns` chat turns for this chat_name,
        sort by turn_index, then return as LangchainDocument list.
        """
        if not self.conversation_id or not self.collection_name:
            return []

        coll = self._init_chat_collection(session)
        file_tag = session.file_name or session.file_path or ""
        query_lang: str = getattr(session, "current_query_lang", None) or "english"
        res = coll.get(
            where={
                "$and": [
                    {"conversation_id": self.conversation_id},
                    {"chat_name": session.chat_name},
                    {"file_tag": file_tag},
                    {"query_lang": query_lang},
                ]
            },
            include=["documents", "metadatas"],
        )
        texts: list[Any] = res["documents"] or []
        metas: list[Any] = res["metadatas"] or []

        # Select the newest turns after sorting; Chroma's limit is insertion-ordered.
        batch: list[tuple[Any, Any]] = list(zip(texts, metas))
        batch.sort(key=lambda x: x[1].get("turn_index", 0))
        if session.turns and session.turns > 0:
            batch = batch[-session.turns :]

        docs: List[LangchainDocument] = []
        for text, meta in batch:
            turn = self.split_history_turn(text, meta.get("query_user_original"))
            if turn is not None:
                prefix, separator, answer = turn
                text = prefix + separator + self._clean_assistant_response(answer)
            docs.append(
                LangchainDocument(
                    page_content=text, metadata=meta, id=str(uuid.uuid4())
                )
            )
        return docs

    def _prune_chat_context(
        self, session: Session, summary_model: Callable[[str], str] = lambda x: x
    ) -> None:
        """
        Aggregate older turns in the current language when context exceeds max_turns.
        """
        if not self.conversation_id:
            return

        coll = self._init_chat_collection(session)
        file_tag = session.file_name or session.file_path or ""
        query_lang: str = getattr(session, "current_query_lang", None) or "english"
        results = coll.get(
            where={
                "$and": [
                    {"conversation_id": self.conversation_id},
                    {"chat_name": session.chat_name},
                    {"file_tag": file_tag},
                    {"query_lang": query_lang},
                ]
            },
            include=["documents", "metadatas"],
        )
        ids, docs, metas = (
            results["ids"],
            results["documents"] or [],
            results["metadatas"] or [],
        )
        if len(ids) <= (session.turns or 0):
            return

        entries: list[tuple[int, str, str, Any]] = []
        for entry_id, doc, meta in zip(ids, docs, metas):
            turn_index = meta.get("turn_index")
            if not isinstance(turn_index, int) or isinstance(turn_index, bool):
                raise ValueError(
                    f"Invalid turn_index for chat history entry {entry_id}"
                )
            entries.append((turn_index, entry_id, doc, meta))
        entries.sort(key=lambda entry: entry[0])
        entries = entries[: session.prune_batch]
        to_sum = [doc for _, _, doc, _ in entries]
        sum_metas = [meta for _, _, _, meta in entries]
        summary_in = "\n\n".join(to_sum)
        summary_txt = summary_model(summary_in)

        summary_id = str(uuid.uuid4())
        turns = [m["turn_index"] for m in sum_metas]
        summary_meta: dict[str, Any] = {
            "conversation_id": self.conversation_id,
            "turn_index": sum_metas[-1]["turn_index"],
            "is_summary": True,
            "summarized_turns": turns,
            "chat_name": session.chat_name,
            "file_tag": file_tag,
            "query_lang": query_lang,
        }

        self._upsert_to_collection(
            session=session,
            docs=[summary_txt],
            ids=[summary_id],
            metadatas=[summary_meta],
        )

        if DebugHelper.check_session(session, 3000):
            self.pretty.write(
                "I",
                "Prune chat context",
                f"Aggregated {len(entries)} turns for chat_name {session.chat_name} in {self.collection_name}. Turns: {turns}",
            )

        # Delete only the entries included in the aggregate.
        ids_to_delete = [entry_id for _, entry_id, _, _ in entries]
        coll.delete(ids=ids_to_delete)
        self.pretty.write(
            "I",
            "Prune chat context",
            f"Deleted {len(ids_to_delete)} aggregated turns for chat_name {session.chat_name} in {self.collection_name}",
        )

    def annotate_chunks(self, hits: Any) -> list[Any]:
        """Attach vector similarity scores to retrieved chunk documents."""
        chunk_docs: list[Any] = []
        for doc, sim in hits:
            score = 1.0 - sim
            doc.metadata["chroma_score"] = score
            doc.metadata["chroma_sim"] = sim
            chunk_docs.append(doc)
        return chunk_docs

    def _delete_collection(
        self,
        session: Session,
    ) -> None:
        """
        Delete the context of a chat.
        """
        if not self.conversation_id:
            return

        # delete only those fetched IDs
        assert self.collection is not None, "collection not initialized"
        ids = self.collection.get(include=[])["ids"]
        if ids:
            self.collection.delete(ids=ids)
            if DebugHelper.check_session(session, 3000):
                self.pretty.write(
                    "I",
                    "Deleted chat context",
                    f"Deleted chat context for {session.chat_name} in {self.collection_name}",
                )
