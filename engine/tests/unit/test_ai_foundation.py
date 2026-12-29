"""Unit tests for optional local AI foundation (Ollama guardrails & embeddings)."""

import pytest

from testafterlife.ai.models.embeddings import DeterministicHashEmbedder, cosine_similarity
from testafterlife.ai.models.ollama import OllamaProvider


def test_ollama_rejects_non_loopback_by_default() -> None:
    with pytest.raises(ValueError, match="Non-loopback"):
        OllamaProvider("https://api.openai.com/v1")

    provider = OllamaProvider("http://127.0.0.1:11434")
    assert provider.base_url == "http://127.0.0.1:11434"


def test_deterministic_hash_embedder_labeled_non_semantic() -> None:
    emb = DeterministicHashEmbedder(dimension=32)
    assert emb.is_semantic is False
    v1 = emb.embed("deleted session expiration test")
    v2 = emb.embed("deleted session expiration test")
    v3 = emb.embed("unrelated database migration")
    assert len(v1) == 32
    assert cosine_similarity(v1, v2) == pytest.approx(1.0)
    assert cosine_similarity(v1, v3) < cosine_similarity(v1, v2)

    with pytest.raises(ValueError, match="dimension mismatch"):
        cosine_similarity([1.0, 0.0], [1.0, 0.0, 0.0])
