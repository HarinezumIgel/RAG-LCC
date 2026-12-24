"""Generate alternate retrieval queries."""

from typing import Any, cast

from AI.LLMOptions import build_sampling_options
from Chat.RagRetrievalContext import RagRetrievalContext
from Globals.Session import Session
from Orchestrator.FlowVisionalizer import FlowVisionalizer


class QueryExpansion(RagRetrievalContext):
    def _generate_alternate_queries(
        self, query: str, mySession: "Session"
    ) -> list[str]:
        """Generate alternate phrasings of *query* using the rewrite LLM.

        Returns a list of up to ``_MULTI_QUERY.num_variants`` strings on
        success, or an empty list on any error or when the feature is disabled.
        """
        import json

        enabled: bool = self.cfg.get_bool("_MULTI_QUERY.enabled")
        if not enabled or not query:
            return []

        num_variants: int = self.cfg.get_int("_MULTI_QUERY.num_variants") or 3
        temperature: float = (
            self.cfg.get_float("_MULTI_QUERY.LLM_PARAM.temperature") or 0.5
        )
        top_k: int = self.cfg.get_int("_MULTI_QUERY.LLM_PARAM.top_k") or 40
        top_p: float = self.cfg.get_float("_MULTI_QUERY.LLM_PARAM.top_p") or 0.95
        num_predict: int = self.cfg.get_int("_MULTI_QUERY.LLM_PARAM.num_predict") or 256
        ollama_uses_gpu: bool = bool(
            self.helperInstance.get_active_endpoint_args().get("OLLAMA_USES_GPU", True)
        )

        # Reuse the same model already loaded for topic detection / query rewrite.
        llm_args: dict[str, Any] = self.helperInstance.get_model_args(
            "_ACTIVE_LLM_REWRITE_PROMPT"
        )
        llm_model: str = llm_args["MODEL"]
        expand_prompt_var: str = llm_args.get(
            "PROMPT_QUERY_EXPAND", "_PROMPT_QUERY_EXPAND"
        )
        prompt_template: str
        prompt_name: str | None
        prompt_template, prompt_name = self.cfg.indirect_get(expand_prompt_var)

        native_mode = (
            str(getattr(mySession, "retrieval_language_mode", "") or "").upper()
            == "NATIVE"
        )
        retrieval_language: str = (
            str(getattr(mySession, "retrieval_language", "") or "english")
            if native_mode
            else "english"
        )
        formatted: str = prompt_template.format(
            num_variants=num_variants,
            query=query,
            output_language=retrieval_language,
        )

        effective_ctx: int = self.tokenBudget.get_effective_context_limit(
            llm_model, mySession
        )

        ollama_options: dict[str, Any] = build_sampling_options(
            temperature=temperature,
            top_k=top_k,
            top_p=top_p,
            num_predict=num_predict,
            num_ctx=effective_ctx,
            uses_gpu=ollama_uses_gpu,
        )

        try:
            from AI.LLMCaller import LLMCaller

            self.pretty.write(
                "I",
                "LLM Plan",
                f"Alternate queries: generating up to {num_variants} retrieval variants from the normalized query.",
            )

            FlowVisionalizer.print_label(mySession, "F08", "started")
            result: dict[str, str] = LLMCaller().call_llm(
                model=llm_model,
                prompt=formatted,
                options=ollama_options,
                answer_is_json=True,
                template_name=prompt_name,
                streaming=False,
                stage="Multi-query expansion",
                purpose="Query alternates",
                model_role="_ACTIVE_LLM_REWRITE_PROMPT",
            )
        except Exception as exc:
            FlowVisionalizer.print_label(mySession, "F08", "failed: query expansion")
            self.pretty.write(
                "W",
                "MultiQuery",
                f"LLM call failed — skipping expansion: {exc}",
            )
            return []

        raw: str = (result.get("content") or "").strip()
        if not raw:
            self.pretty.write(
                "W", "MultiQuery", "Empty LLM response - using the original query only."
            )
            return []

        try:
            variants: Any = json.loads(raw)

            if not isinstance(variants, list) or not all(
                isinstance(v, str) for v in cast(list[object], variants)
            ):
                self.pretty.write(
                    "W",
                    "MultiQuery",
                    "Expected a JSON array of strings - using the original query only.",
                )
                return []
            cleaned: list[str] = []
            seen = {query.strip().casefold()}
            for variant in cast(list[str], variants):
                text = variant.strip()
                if text and text.casefold() not in seen:
                    cleaned.append(text)
                    seen.add(text.casefold())
            if len(cleaned) < num_variants:
                self.pretty.write(
                    "W",
                    "MultiQuery",
                    f"Only {len(cleaned)}/{num_variants} distinct alternatives available; retaining the original query.",
                )
            return cleaned[:num_variants]
        except Exception:
            self.pretty.write(
                "W",
                "MultiQuery",
                f"JSON parse failed — skipping expansion. Raw: {raw[:120]}",
            )
            return []
