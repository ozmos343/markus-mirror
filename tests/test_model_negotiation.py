#!/usr/bin/env python3
"""Tests for negotiated model selection in api/respond.py (mocked list).

Run: python3 tests/test_model_negotiation.py  (or pytest)
"""
import importlib.util
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
import respond  # noqa: E402

FAKE_MODELS = [
    # non-chat modalities / other families / aliases: must be excluded
    {"name": "models/gemini-9-picture-image", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 32768, "outputTokenLimit": 32768},
    {"name": "models/gemini-9-voice-tts", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 8192, "outputTokenLimit": 16384},
    {"name": "models/gemini-9-hear-transcribe", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 98304, "outputTokenLimit": 32768},
    {"name": "models/gemini-chat-latest", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "models/other-family-1", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "models/gemini-9-embed-only", "supportedGenerationMethods": ["embedContent"], "inputTokenLimit": 2048, "outputTokenLimit": 1},
    # real chat candidates at different context sizes
    {"name": "models/gemini-9-small", "supportedGenerationMethods": ["generateContent", "countTokens"], "inputTokenLimit": 131072, "outputTokenLimit": 8192},
    {"name": "models/gemini-9-big", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576, "outputTokenLimit": 65536},
    {"name": "models/gemini-9-tiny", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 32768, "outputTokenLimit": 1024},
]


def test_ranking_and_filters(rank):
    # floor 131072 in / 8192 out: only small + big clear it, smallest first
    assert rank(FAKE_MODELS, 131072, 8192) == ["gemini-9-small", "gemini-9-big"]
    # no floor: all chat candidates, smallest sufficient context first
    assert rank(FAKE_MODELS) == ["gemini-9-tiny", "gemini-9-small", "gemini-9-big"]
    # impossible floor: empty, not a hardcoded fallback
    assert rank(FAKE_MODELS, 10**9, 0) == []
    assert rank([]) == [] and rank(None) == []
    print("ranking/filters ok")


def test_negotiated_models_pins_and_cache():
    calls = []
    respond.fetch_gemini_models = lambda key: calls.append(key) or FAKE_MODELS
    respond._MODEL_CACHE.update(models=None, fetched_at=0.0)
    # pin wins and comes first; negotiated fallbacks follow
    got = respond.negotiated_models(
        "k", pins=("operator-pin", ""), min_input_tokens=131072,
        min_output_tokens=8192)
    assert got == ["operator-pin", "gemini-9-small", "gemini-9-big"], got
    # second call inside the TTL reuses the cached list
    respond.negotiated_models("k", min_input_tokens=131072,
                              min_output_tokens=8192)
    assert len(calls) == 1, calls
    print("pins/cache ok")


def test_negotiation_failure_is_clear():
    respond.fetch_gemini_models = lambda key: []
    respond._MODEL_CACHE.update(models=None, fetched_at=0.0)
    try:
        respond.negotiated_models("k", min_input_tokens=131072)
    except RuntimeError as e:
        assert "negotiation" in str(e)
    else:
        raise AssertionError("expected RuntimeError, got a silent fallback")
    # ...but an explicit pin still works when negotiation cannot
    respond._MODEL_CACHE.update(models=None, fetched_at=0.0)
    assert respond.negotiated_models("k", pins=("operator-pin",)) == ["operator-pin"]
    print("failure clarity ok")


if __name__ == "__main__":
    test_ranking_and_filters(respond.rank_gemini_models)
    test_negotiated_models_pins_and_cache()
    test_negotiation_failure_is_clear()
    print("all tests passed")
