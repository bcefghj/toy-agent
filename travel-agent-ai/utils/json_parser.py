"""
Robust JSON parsing with multiple fallback strategies.
"""
import json
import re
import logging

logger = logging.getLogger(__name__)


def robust_json_parse(text: str, fallback=None) -> dict:
    if not text:
        if fallback is not None:
            return fallback
        raise ValueError("Empty text")

    if isinstance(text, dict):
        return text

    text = text.strip()
    for prefix in ("```json", "```"):
        if text.startswith(prefix):
            text = text[len(prefix):]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or start >= end:
        if fallback is not None:
            return fallback
        raise ValueError("No JSON object found in text")

    json_str = text[start : end + 1]

    # Strategy 1: direct parse
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass

    # Strategy 2: remove control characters
    try:
        cleaned = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", json_str)
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Strategy 3: remove trailing commas
    try:
        fixed = re.sub(r",(\s*[}\]])", r"\1", json_str)
        return json.loads(fixed)
    except json.JSONDecodeError:
        pass

    # Strategy 4: json5
    try:
        import json5
        return json5.loads(json_str)
    except (ImportError, Exception):
        pass

    if fallback is not None:
        return fallback
    raise ValueError(f"All JSON parsing attempts failed for: {json_str[:200]}")
