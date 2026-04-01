"""
Unit tests for agent modules (mocked LLM).
"""
import asyncio
import json
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def mock_llm():
    """Patch chat_completion to return canned responses."""
    with patch("utils.llm_client.chat_completion", new_callable=AsyncMock) as mock:
        yield mock


class TestIntentionAgent:
    def test_basic_intent(self, mock_llm):
        mock_llm.return_value = json.dumps({
            "reasoning": "用户想去北京",
            "intents": [{"type": "itinerary_planning", "confidence": 0.9,
                         "description": "规划行程", "reason": "明确表达"}],
            "key_entities": {"destination": "北京"},
            "rewritten_query": "帮我规划去北京的行程",
            "agent_schedule": [
                {"agent_name": "event_collection", "priority": 1, "reason": "收集信息", "expected_output": "行程信息"},
                {"agent_name": "itinerary_planning", "priority": 2, "reason": "规划", "expected_output": "行程"},
            ],
        })

        from agents.intention_agent import IntentionAgent
        agent = IntentionAgent()
        result = asyncio.run(agent.run({"query": "我想去北京", "context": "无"}))

        assert "agent_schedule" in result
        assert len(result["agent_schedule"]) >= 1
        mock_llm.assert_called_once()


class TestEventCollectionAgent:
    def test_extract_info(self, mock_llm):
        mock_llm.return_value = json.dumps({
            "origin": "上海",
            "destination": "北京",
            "start_date": "2026-04-01",
            "end_date": None,
            "duration_days": 3,
            "trip_purpose": "出差",
            "missing_info": ["end_date"],
            "summary": "从上海到北京出差",
        })

        from agents.event_collection_agent import EventCollectionAgent
        agent = EventCollectionAgent()
        result = asyncio.run(agent.run({
            "context": {"rewritten_query": "下周从上海去北京出差三天"}
        }))

        assert result["destination"] == "北京"
        assert result["origin"] == "上海"


class TestMemorySystem:
    def test_short_term(self):
        from context.short_term_memory import ShortTermMemory
        mem = ShortTermMemory(max_turns=3)
        for i in range(10):
            mem.add_message("user", f"msg {i}")
            mem.add_message("assistant", f"reply {i}")
        assert len(mem.messages) == 6  # 3 turns * 2

    def test_long_term(self, tmp_path):
        from context.long_term_memory import LongTermMemory
        ltm = LongTermMemory("test_user", str(tmp_path))
        ltm.save_preference("home_location", "天津")
        assert ltm.get_preference("home_location") == "天津"
        assert ltm.get_preference()["home_location"] == "天津"

        ltm.save_trip({"origin": "天津", "destination": "北京", "start_date": "2026-03-01"})
        trips = ltm.get_trip_history()
        assert len(trips) == 1
        assert trips[0]["destination"] == "北京"


class TestCircuitBreaker:
    def test_opens_after_threshold(self):
        from utils.circuit_breaker import CircuitBreaker, CircuitOpenError
        cb = CircuitBreaker(failure_threshold=3, recovery_timeout_sec=0.1)
        for _ in range(3):
            cb.record_failure()
        assert cb.state.value == "open"

        import pytest as pt
        with pt.raises(CircuitOpenError):
            cb.raise_if_open()


class TestJsonParser:
    def test_basic(self):
        from utils.json_parser import robust_json_parse
        assert robust_json_parse('{"a": 1}') == {"a": 1}

    def test_markdown_wrapped(self):
        from utils.json_parser import robust_json_parse
        text = '```json\n{"key": "value"}\n```'
        assert robust_json_parse(text) == {"key": "value"}

    def test_trailing_comma(self):
        from utils.json_parser import robust_json_parse
        text = '{"a": 1, "b": 2,}'
        result = robust_json_parse(text, fallback={"default": True})
        assert isinstance(result, dict)
