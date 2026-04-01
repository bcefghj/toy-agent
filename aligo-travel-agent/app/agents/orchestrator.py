"""编排器 — 主规划智能体，协调多个子智能体协同工作（参考 AliGo 架构）

工作流程：
1. 接收用户输入
2. 意图识别（快/慢车道）
3. 根据意图路由到对应子智能体
4. 收集结果并通过 SSE 流式返回
"""
import json
import uuid
from typing import AsyncGenerator, Dict, List, Optional

from app.schemas import SSEEvent, Session, TravelContext
from app.agents.intent import IntentAgent
from app.agents.planner import PlannerAgent
from app.agents.budget import BudgetAgent
from app.agents.qa import QAAgent
from app import llm

# 行程规划所需的必填字段
_REQUIRED_FIELDS = {"destination", "days"}

# 友好字段名映射
_FIELD_LABELS = {
    "destination": "目的地",
    "start_date": "出发日期",
    "end_date": "返回日期",
    "days": "旅行天数",
    "people_count": "出行人数",
    "budget": "预算",
    "preferences": "偏好（如海边、美食、亲子等）",
}


class Orchestrator:
    """多智能体编排器"""

    def __init__(self):
        self.intent_agent = IntentAgent()
        self.planner_agent = PlannerAgent()
        self.budget_agent = BudgetAgent()
        self.qa_agent = QAAgent()
        self.sessions: Dict[str, Session] = {}

    def get_or_create_session(self, session_id: str = "") -> Session:
        if not session_id:
            session_id = str(uuid.uuid4())[:8]
        if session_id not in self.sessions:
            self.sessions[session_id] = Session(session_id=session_id)
        return self.sessions[session_id]

    async def process(
        self, message: str, session_id: str = ""
    ) -> AsyncGenerator[str, None]:
        """处理用户消息，通过 SSE 流式返回"""
        session = self.get_or_create_session(session_id)
        session.messages.append({"role": "user", "content": message})

        # ── 阶段1: 意图识别 ──
        yield self._sse(SSEEvent(type="thinking", content="正在分析您的需求..."))

        intent_result = await self.intent_agent.recognize(
            message, session.context.model_dump()
        )
        intent = intent_result.get("intent", "general_chat")
        ctx_update = intent_result.get("context_update", {})
        missing = intent_result.get("missing_fields", [])

        yield self._sse(
            SSEEvent(type="thinking", content=f"识别到意图：{self._intent_label(intent)}")
        )

        # 更新会话上下文
        self._update_context(session, ctx_update)

        # ── 路由到对应智能体 ──
        if intent == "trip_plan":
            async for event in self._handle_trip_plan(session, missing):
                yield event
        elif intent == "budget_query":
            async for event in self._handle_budget(session):
                yield event
        elif intent == "info_query":
            async for event in self._handle_info(session, message):
                yield event
        elif intent == "modify_plan":
            async for event in self._handle_modify(session, message):
                yield event
        else:
            async for event in self._handle_chat(session, message):
                yield event

        yield self._sse(SSEEvent(type="done"))

    async def _handle_trip_plan(
        self, session: Session, missing: List[str]
    ) -> AsyncGenerator[str, None]:
        ctx = session.context

        missing_required = [
            f for f in _REQUIRED_FIELDS if not getattr(ctx, f, None)
        ]

        if missing_required:
            labels = [_FIELD_LABELS.get(f, f) for f in missing_required]
            optional_missing = [
                f
                for f in ["people_count", "budget", "preferences"]
                if not getattr(ctx, f, None) or getattr(ctx, f, None) == 0
            ]
            opt_labels = [_FIELD_LABELS.get(f, f) for f in optional_missing]

            reply = f"好的！我来帮您规划行程。为了更好地规划，还需要以下信息：\n\n"
            reply += f"**必填信息：**\n"
            for l in labels:
                reply += f"- {l}\n"
            if opt_labels:
                reply += f"\n**可选信息（会让规划更精准）：**\n"
                for l in opt_labels:
                    reply += f"- {l}\n"
            reply += f"\n您可以一次性告诉我，比如：*\"下周五出发，3天2晚，两个人，预算5000元\"*"

            yield self._sse(SSEEvent(type="text", content=reply))
            session.messages.append({"role": "assistant", "content": reply})
            return

        # 有足够信息 → 规划行程
        yield self._sse(SSEEvent(type="thinking", content="行程规划师正在为您规划路线..."))

        try:
            plan = await self.planner_agent.plan(ctx.model_dump())
            session.plan = plan
            yield self._sse(SSEEvent(type="plan", content=plan))
        except Exception as e:
            yield self._sse(SSEEvent(type="error", content=f"行程规划出错：{e}"))
            return

        # 同步进行预算分析
        yield self._sse(SSEEvent(type="thinking", content="预算分析师正在计算费用..."))
        try:
            budget = await self.budget_agent.analyze(ctx.model_dump(), plan)
            yield self._sse(SSEEvent(type="budget", content=budget))
        except Exception as e:
            yield self._sse(SSEEvent(type="error", content=f"预算分析出错：{e}"))

        # 生成总结
        summary = self._build_summary(plan)
        yield self._sse(SSEEvent(type="text", content=summary))
        session.messages.append({"role": "assistant", "content": summary})

    async def _handle_budget(
        self, session: Session
    ) -> AsyncGenerator[str, None]:
        yield self._sse(SSEEvent(type="thinking", content="预算分析师正在计算..."))
        try:
            budget = await self.budget_agent.analyze(
                session.context.model_dump(), session.plan
            )
            yield self._sse(SSEEvent(type="budget", content=budget))

            tips = budget.get("save_tips", [])
            if tips:
                text = "**省钱小贴士：**\n" + "\n".join(f"- {t}" for t in tips)
                yield self._sse(SSEEvent(type="text", content=text))
        except Exception as e:
            yield self._sse(SSEEvent(type="error", content=f"预算分析出错：{e}"))

    async def _handle_info(
        self, session: Session, message: str
    ) -> AsyncGenerator[str, None]:
        yield self._sse(SSEEvent(type="thinking", content="旅行顾问正在为您查询..."))
        text = ""
        async for chunk in self.qa_agent.answer_stream(
            message, session.context.model_dump()
        ):
            text += chunk
            yield self._sse(SSEEvent(type="text_stream", content=chunk))
        yield self._sse(SSEEvent(type="text_end", content=""))
        session.messages.append({"role": "assistant", "content": text})

    async def _handle_modify(
        self, session: Session, message: str
    ) -> AsyncGenerator[str, None]:
        if not session.plan:
            yield self._sse(
                SSEEvent(type="text", content="您还没有行程计划，要不先告诉我您想去哪里旅行？")
            )
            return

        yield self._sse(SSEEvent(type="thinking", content="正在修改行程方案..."))

        modify_prompt = (
            f"用户的修改需求：{message}\n\n"
            f"当前行程计划：{json.dumps(session.plan, ensure_ascii=False)}\n\n"
            f"请根据用户需求修改行程计划，保持与原计划相同的 JSON 格式输出。"
        )
        messages = [
            {"role": "system", "content": self.planner_agent.system_prompt},
            {"role": "user", "content": modify_prompt},
        ]
        try:
            plan = await llm.chat_json(messages, temperature=0.5)
            session.plan = plan
            yield self._sse(SSEEvent(type="plan", content=plan))

            yield self._sse(SSEEvent(type="thinking", content="重新计算预算..."))
            budget = await self.budget_agent.analyze(
                session.context.model_dump(), plan
            )
            yield self._sse(SSEEvent(type="budget", content=budget))
            yield self._sse(
                SSEEvent(type="text", content="行程已按您的要求修改完成！如需继续调整，请随时告诉我。")
            )
        except Exception as e:
            yield self._sse(SSEEvent(type="error", content=f"修改行程出错：{e}"))

    async def _handle_chat(
        self, session: Session, message: str
    ) -> AsyncGenerator[str, None]:
        yield self._sse(SSEEvent(type="thinking", content="正在思考..."))
        text = ""
        async for chunk in self.qa_agent.answer_stream(
            message, session.context.model_dump()
        ):
            text += chunk
            yield self._sse(SSEEvent(type="text_stream", content=chunk))
        yield self._sse(SSEEvent(type="text_end", content=""))
        session.messages.append({"role": "assistant", "content": text})

    # ── 工具方法 ──────────────────────────────────────────────

    def _update_context(self, session: Session, update: Dict):
        for key, val in update.items():
            if val and hasattr(session.context, key):
                current = getattr(session.context, key)
                if isinstance(current, (int, float)) and val == 0:
                    continue
                if isinstance(current, str) and val == "":
                    continue
                setattr(session.context, key, val)

    @staticmethod
    def _sse(event: SSEEvent) -> str:
        return f"data: {event.model_dump_json(ensure_ascii=False)}\n\n"

    @staticmethod
    def _intent_label(intent: str) -> str:
        labels = {
            "trip_plan": "行程规划",
            "budget_query": "预算咨询",
            "info_query": "信息查询",
            "modify_plan": "修改行程",
            "general_chat": "一般对话",
        }
        return labels.get(intent, intent)

    @staticmethod
    def _build_summary(plan: Dict) -> str:
        title = plan.get("title", "旅行计划")
        summary = plan.get("summary", "")
        total = plan.get("total_budget", "")
        tips = plan.get("tips", [])

        parts = [f"**{title}**"]
        if summary:
            parts.append(f"\n{summary}")
        if total:
            parts.append(f"\n预估总花费：**¥{total}**")
        if tips:
            parts.append("\n**温馨提示：**")
            for t in tips:
                parts.append(f"- {t}")
        parts.append("\n---\n如需修改行程或了解更多详情，请随时告诉我！")
        return "\n".join(parts)
