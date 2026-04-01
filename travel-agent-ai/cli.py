#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Travel Agent AI — Rich-powered CLI interface.
"""
import asyncio
import json
import uuid
import sys

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from config import RESILIENCE_CONFIG
from utils.llm_client import health_check
from utils.circuit_breaker import CircuitBreaker, CircuitOpenError
from utils.resilience import retry_with_backoff
from context.memory_manager import MemoryManager
from agents.intention_agent import IntentionAgent
from agents.orchestration_agent import OrchestrationAgent
from agents.event_collection_agent import EventCollectionAgent
from agents.preference_agent import PreferenceAgent
from agents.itinerary_agent import ItineraryPlanningAgent
from agents.info_query_agent import InformationQueryAgent
from agents.rag_agent import RAGKnowledgeAgent
from agents.memory_query_agent import MemoryQueryAgent

AGENT_DISPLAY = {
    "event_collection": "事项收集",
    "preference": "偏好管理",
    "itinerary_planning": "行程规划",
    "information_query": "信息查询",
    "rag_knowledge": "知识库查询",
    "memory_query": "记忆查询",
}


class TravelAgentCLI:
    def __init__(self):
        self.console = Console()
        self.memory: MemoryManager = None  # type: ignore
        self.intention: IntentionAgent = None  # type: ignore
        self.orchestrator: OrchestrationAgent = None  # type: ignore
        self.breaker: CircuitBreaker = None  # type: ignore

    async def init(self):
        self.console.print("\n[bold cyan]✈️  Travel Agent AI[/bold cyan] — 智能旅行助手\n")

        user_id = Prompt.ask("用户ID", default="default_user")
        session_id = str(uuid.uuid4())[:8]

        with self.console.status("正在初始化系统...", spinner="dots"):
            self.memory = MemoryManager(user_id, session_id)
            self.intention = IntentionAgent()

            rag = RAGKnowledgeAgent()
            registry = {
                "event_collection": EventCollectionAgent(),
                "preference": PreferenceAgent(memory_manager=self.memory),
                "itinerary_planning": ItineraryPlanningAgent(),
                "information_query": InformationQueryAgent(),
                "rag_knowledge": rag,
                "memory_query": MemoryQueryAgent(memory_manager=self.memory),
            }
            self.orchestrator = OrchestrationAgent(
                agent_registry=registry, memory_manager=self.memory
            )

            rc = RESILIENCE_CONFIG
            self.breaker = CircuitBreaker(
                failure_threshold=rc["circuit_failure_threshold"],
                recovery_timeout_sec=rc["circuit_recovery_timeout_sec"],
                half_open_successes=rc["circuit_half_open_successes"],
            )

        self.console.print(f"[green]✓ 就绪[/green] (用户: {user_id}) — 输入 help 查看帮助\n")

    async def process(self, text: str):
        try:
            self.breaker.raise_if_open()
        except CircuitOpenError:
            self.console.print("[yellow]⚠ 服务暂时不可用，请稍后再试。[/yellow]")
            return

        rc = RESILIENCE_CONFIG

        with self.console.status("思考中...", spinner="dots"):
            # Build context
            lt_summary = await self.memory.get_long_term_summary()
            recent = self.memory.short_term.get_context_string(5)
            ctx_parts = []
            if lt_summary:
                ctx_parts.append(f"[长期记忆]\n{lt_summary}")
            if recent and recent != "无历史对话":
                ctx_parts.append(recent)
            ctx_str = "\n".join(ctx_parts) or "无历史对话"

            # Intention
            try:
                intention = await retry_with_backoff(
                    lambda: self.intention.run({"query": text, "context": ctx_str}),
                    max_retries=rc["max_retries"],
                )
                self.breaker.record_success()
            except CircuitOpenError:
                raise
            except Exception as e:
                self.breaker.record_failure()
                raise

        self.memory.add_message("user", text)

        # Orchestrate
        try:
            result = await retry_with_backoff(
                lambda: self.orchestrator.run(intention),
                max_retries=rc["max_retries"],
            )
            self.breaker.record_success()
        except CircuitOpenError:
            raise
        except Exception as e:
            self.breaker.record_failure()
            raise

        self._display(result)
        self.memory.add_message("assistant", json.dumps(result, ensure_ascii=False))

    def _display(self, result: dict):
        results = result.get("results", [])

        # Show called agents
        names = []
        for r in results:
            n = AGENT_DISPLAY.get(r["agent_name"], r["agent_name"])
            mark = "✓" if r["status"] == "success" else "✗"
            names.append(f"{n} {mark}")
        if names:
            self.console.print(f"\n[dim]🤖 调用: {', '.join(names)}[/dim]")

        if not results:
            self.console.print("[green]✓ 好的，我已记录下来。[/green]")
            return

        for r in results:
            name, status, data = r["agent_name"], r["status"], r.get("data", {})
            if status == "error":
                self.console.print(f"[red]❌ {AGENT_DISPLAY.get(name, name)}: {data.get('error', '未知错误')}[/red]")
                continue

            if name == "itinerary_planning" and data.get("itinerary"):
                itin = data["itinerary"]
                self.console.print(f"\n[bold cyan]✈️  {itin.get('title', '行程')}[/bold cyan]")
                self.console.print(f"时长: {itin.get('duration', '?')}\n")
                for day in itin.get("daily_plans", []):
                    self.console.print(f"[bold yellow]第 {day.get('day', '?')} 天[/bold yellow]")
                    for a in day.get("activities", []):
                        self.console.print(f"  {a.get('time','')} - {a.get('activity','')}")
                        if a.get("description"):
                            self.console.print(f"    {a['description']}", style="dim")
                    meals = day.get("meals", {})
                    if meals.get("lunch"):
                        self.console.print(f"  🍜 {meals['lunch']}", style="dim")
                    if meals.get("dinner"):
                        self.console.print(f"  🍽️  {meals['dinner']}", style="dim")
                    self.console.print()
                for note in itin.get("notes", []):
                    self.console.print(f"  📌 {note}")

            elif name == "preference" and data.get("preferences"):
                self.console.print("[green]✓ 已更新偏好设置[/green]")
                for p in data["preferences"]:
                    self.console.print(f"  • {p.get('type','')}: [cyan]{p.get('value','')}[/cyan]")

            elif name == "event_collection":
                if data.get("destination"):
                    self.console.print("[green]✓ 已收集行程信息[/green]")
                    for k, label in [("origin","出发地"),("destination","目的地"),("start_date","出发"),("end_date","返程")]:
                        if data.get(k):
                            self.console.print(f"  • {label}: [cyan]{data[k]}[/cyan]")
                if data.get("missing_info"):
                    self.console.print(f"  💡 还需: {', '.join(data['missing_info'])}", style="yellow")

            elif name == "information_query":
                res = data.get("results", {})
                if res.get("summary"):
                    self.console.print(f"\n{res['summary']}")
                for s in res.get("sources", [])[:3]:
                    self.console.print(f"  🔗 {s.get('url','')}", style="dim")

            elif name == "rag_knowledge":
                if data.get("answer"):
                    self.console.print(f"\n{data['answer']}")

            elif name == "memory_query":
                if data.get("answer"):
                    self.console.print(f"\n{data['answer']}")

            else:
                for key in ("answer", "content", "summary", "message"):
                    if isinstance(data.get(key), str) and data[key].strip():
                        self.console.print(f"\n{data[key]}")
                        break

        self.console.print()

    def show_help(self):
        tbl = Table(title="命令列表", header_style="bold magenta")
        tbl.add_column("命令", style="cyan", width=18)
        tbl.add_column("说明")
        tbl.add_row("help", "显示帮助")
        tbl.add_row("status", "查看记忆状态")
        tbl.add_row("health", "检查LLM服务")
        tbl.add_row("history", "查看历史行程")
        tbl.add_row("preferences", "查看偏好")
        tbl.add_row("clear", "清空当前会话")
        tbl.add_row("exit", "退出")
        tbl.add_row("", "")
        tbl.add_row("[自然语言]", "直接输入需求，如：")
        tbl.add_row("", "  我要从上海去北京出差")
        tbl.add_row("", "  北京的天气怎么样")
        tbl.add_row("", "  差旅报销标准是多少")
        self.console.print(tbl)

    async def run(self):
        await self.init()
        while True:
            try:
                text = Prompt.ask("\n[cyan]>[/cyan]").strip()
                if not text:
                    continue
                cmd = text.lower()
                if cmd == "exit":
                    self.memory.end_session()
                    self.console.print("[cyan]再见！[/cyan]")
                    break
                elif cmd == "help":
                    self.show_help()
                elif cmd == "health":
                    ok, msg = await health_check()
                    style = "green" if ok else "red"
                    self.console.print(f"LLM: [{style}]{msg}[/{style}]")
                elif cmd == "status":
                    ctx = self.memory.get_full_context()
                    st = ctx["short_term"]["statistics"]
                    lt = ctx["long_term"]["statistics"]
                    self.console.print(f"短期记忆: {st['total_messages']} 条 | 长期行程: {lt.get('total_trips',0)} 次")
                elif cmd == "history":
                    trips = self.memory.long_term.get_trip_history(10)
                    if not trips:
                        self.console.print("[yellow]暂无历史行程[/yellow]")
                    else:
                        for t in trips:
                            self.console.print(f"  {t.get('origin','?')} → {t.get('destination','?')} ({t.get('start_date','')}) {t.get('purpose','')}")
                elif cmd == "preferences":
                    prefs = self.memory.long_term.get_preference()
                    if not any(prefs.values()):
                        self.console.print("[yellow]暂无偏好[/yellow]")
                    else:
                        for k, v in prefs.items():
                            if v:
                                self.console.print(f"  {k}: {v}")
                elif cmd == "clear":
                    self.memory.short_term.clear()
                    self.console.print("[green]✓ 已清空短期记忆[/green]")
                else:
                    await self.process(text)
            except KeyboardInterrupt:
                self.console.print("\n使用 exit 退出", style="dim")
            except CircuitOpenError:
                self.console.print("[yellow]⚠ 服务暂时不可用[/yellow]")
            except Exception as e:
                self.console.print(f"[red]错误: {e}[/red]")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "health":
        ok, msg = asyncio.run(health_check())
        print("OK" if ok else f"FAIL: {msg}")
        sys.exit(0 if ok else 1)
    asyncio.run(TravelAgentCLI().run())


if __name__ == "__main__":
    main()
