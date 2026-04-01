"""
OrchestrationAgent — dispatches sub-agents according to the schedule
produced by IntentionAgent.  Same-priority agents run concurrently.
"""
import asyncio
import json
import logging
from typing import Any, Dict, List

from agents.base import BaseAgent

logger = logging.getLogger(__name__)


class OrchestrationAgent(BaseAgent):
    def __init__(self, agent_registry: Dict[str, BaseAgent], memory_manager=None, **kwargs):
        super().__init__(name="OrchestrationAgent")
        self.registry = agent_registry
        self.memory = memory_manager

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        input_data: full intention result from IntentionAgent.
        """
        schedule = input_data.get("agent_schedule", [])
        if not schedule:
            return {"status": "no_agents", "results": []}

        sorted_schedule = sorted(schedule, key=lambda x: x.get("priority", 999))
        context = self._build_context(input_data)
        all_results: List[Dict] = []

        # Group by priority, execute each group in parallel
        current_pri = None
        batch: List[Dict] = []
        for task in sorted_schedule:
            pri = task.get("priority", 0)
            if current_pri is not None and pri != current_pri:
                batch_res = await self._run_batch(batch, context, all_results)
                all_results.extend(batch_res)
                batch = []
            current_pri = pri
            batch.append(task)
        if batch:
            batch_res = await self._run_batch(batch, context, all_results)
            all_results.extend(batch_res)

        final = self._aggregate(all_results, input_data)
        if self.memory:
            self._update_memory(all_results)
        return final

    def _build_context(self, intention: Dict) -> Dict[str, Any]:
        ctx = {
            "reasoning": intention.get("reasoning", ""),
            "intents": intention.get("intents", []),
            "key_entities": intention.get("key_entities", {}),
            "rewritten_query": intention.get("rewritten_query", ""),
        }
        if self.memory:
            ctx["recent_dialogue"] = self.memory.short_term.get_recent(3)
            ctx["user_preferences"] = self.memory.long_term.get_preference()
        return ctx

    async def _run_batch(self, tasks: List[Dict], context: Dict, previous: List[Dict]) -> List[Dict]:
        async def _call(task: Dict) -> Dict:
            name = task.get("agent_name", "")
            agent = self.registry.get(name)
            if agent is None:
                return {"agent_name": name, "status": "error", "data": {"error": f"Agent '{name}' not found"}}
            try:
                payload = {
                    "context": context,
                    "reason": task.get("reason", ""),
                    "expected_output": task.get("expected_output", ""),
                    "previous_results": previous,
                }
                result = await agent.run(payload)
                if isinstance(result, dict) and "error" in result:
                    return {"agent_name": name, "status": "error", "data": result}
                return {"agent_name": name, "status": "success", "data": result}
            except Exception as e:
                logger.error("Agent %s failed: %s", name, e)
                return {"agent_name": name, "status": "error", "data": {"error": str(e)}}

        results = await asyncio.gather(*[_call(t) for t in tasks], return_exceptions=False)
        return list(results)

    def _aggregate(self, results: List[Dict], intention: Dict) -> Dict[str, Any]:
        return {
            "status": "completed",
            "intention": {
                "intents": intention.get("intents", []),
                "key_entities": intention.get("key_entities", {}),
            },
            "agents_executed": len(results),
            "results": results,
        }

    def _update_memory(self, results: List[Dict]):
        for r in results:
            name = r.get("agent_name")
            data = r.get("data", {})
            if r.get("status") != "success":
                continue

            if name == "preference":
                prefs = data.get("preferences", [])
                if isinstance(prefs, list):
                    for p in prefs:
                        pt, pv = p.get("type"), p.get("value")
                        if pt and pv:
                            action = p.get("action", "replace")
                            if action == "append":
                                cur = self.memory.long_term.get_preference(pt)
                                if isinstance(cur, list):
                                    if pv not in cur:
                                        cur.append(pv)
                                    self.memory.long_term.save_preference(pt, cur)
                                else:
                                    self.memory.long_term.save_preference(pt, [cur, pv] if cur else [pv])
                            else:
                                self.memory.long_term.save_preference(pt, pv)

            elif name == "itinerary_planning" and data.get("itinerary"):
                event = next((x["data"] for x in results if x.get("agent_name") == "event_collection"
                              and x.get("status") == "success"), {})
                dest = event.get("destination")
                if dest:
                    self.memory.long_term.save_trip({
                        "origin": event.get("origin"),
                        "destination": dest,
                        "start_date": event.get("start_date"),
                        "end_date": event.get("end_date"),
                        "purpose": event.get("trip_purpose", "旅游"),
                    })
