"""Build backend sampling options shared by auxiliary LLM calls."""

from typing import Any


def build_sampling_options(
    *,
    temperature: float,
    top_k: int,
    top_p: float,
    num_predict: int,
    num_ctx: int,
    uses_gpu: bool,
) -> dict[str, Any]:
    """Return Ollama-style options; ``num_gpu=0`` forces CPU-only inference."""
    options: dict[str, Any] = {
        "temperature": temperature,
        "top_k": top_k,
        "top_p": top_p,
        "num_predict": num_predict,
        "num_ctx": num_ctx,
    }
    if not uses_gpu:
        options["num_gpu"] = 0
    return options
