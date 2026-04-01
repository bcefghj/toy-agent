/**
 * AliGo 智能差旅助手 — 前端交互
 *
 * 职责：
 *   1. 管理聊天会话
 *   2. 通过 SSE 接收流式响应
 *   3. 渲染行程卡片和预算图表
 *   4. 展示智能体思考链
 */

/* ── 全局状态 ──────────────────────────────────────────────── */
let sessionId = "";
let isProcessing = false;
let chartInstances = [];

/* ── 初始化 ────────────────────────────────────────────────── */
window.addEventListener("DOMContentLoaded", () => {
  createSession();
});

async function createSession() {
  try {
    const res = await fetch("/api/sessions", { method: "POST" });
    const data = await res.json();
    sessionId = data.session_id;
  } catch {
    sessionId = Date.now().toString(36);
  }
}

function newSession() {
  sessionId = "";
  document.getElementById("messages").innerHTML = buildWelcome();
  clearChain();
  chartInstances.forEach((c) => c.destroy());
  chartInstances = [];
  createSession();
}

/* ── 发送消息 ──────────────────────────────────────────────── */
function sendExample(btn) {
  const text = btn.textContent.trim();
  document.getElementById("userInput").value = text;
  sendMessage();
}

function handleKeyDown(e) {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
}

function autoResize(el) {
  el.style.height = "auto";
  el.style.height = Math.min(el.scrollHeight, 120) + "px";
}

async function sendMessage() {
  const input = document.getElementById("userInput");
  const text = input.value.trim();
  if (!text || isProcessing) return;

  isProcessing = true;
  input.value = "";
  input.style.height = "auto";
  document.getElementById("sendBtn").disabled = true;

  appendUserMessage(text);
  clearChain();

  const assistantEl = appendAssistantMessage();
  const contentEl = assistantEl.querySelector(".message-content");

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let streamText = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const raw = line.slice(6).trim();
        if (raw === "[DONE]") continue;

        try {
          const evt = JSON.parse(raw);
          handleSSEEvent(evt, contentEl, assistantEl, () => {
            streamText = "";
          });
          if (evt.type === "text_stream") {
            streamText += evt.content;
            contentEl.innerHTML = renderMarkdown(streamText);
          }
        } catch {
          /* skip malformed */
        }
      }
    }
  } catch (err) {
    contentEl.innerHTML = `<p style="color:var(--error)">请求出错：${err.message}</p>`;
    addChainNode("error", "请求失败");
  }

  isProcessing = false;
  document.getElementById("sendBtn").disabled = false;
  scrollToBottom();
}

/* ── SSE 事件处理 ──────────────────────────────────────────── */
function handleSSEEvent(evt, contentEl, assistantEl, resetStream) {
  switch (evt.type) {
    case "thinking":
      addChainNode("thinking", evt.content);
      break;

    case "text":
      resetStream();
      contentEl.innerHTML = renderMarkdown(evt.content);
      markLastChainDone();
      break;

    case "text_stream":
      break; // handled in caller

    case "text_end":
      markLastChainDone();
      break;

    case "plan":
      resetStream();
      markLastChainDone();
      addChainNode("done", "行程规划完成");
      const planHtml = renderPlan(evt.content);
      const planDiv = document.createElement("div");
      planDiv.innerHTML = planHtml;
      assistantEl.querySelector(".message-body").appendChild(planDiv);
      scrollToBottom();
      break;

    case "budget":
      markLastChainDone();
      addChainNode("done", "预算分析完成");
      const budgetHtml = renderBudget(evt.content);
      const budgetDiv = document.createElement("div");
      budgetDiv.innerHTML = budgetHtml;
      assistantEl.querySelector(".message-body").appendChild(budgetDiv);
      setTimeout(() => initBudgetCharts(evt.content), 100);
      scrollToBottom();
      break;

    case "error":
      contentEl.innerHTML = `<p style="color:var(--error)">${evt.content}</p>`;
      addChainNode("error", evt.content);
      break;

    case "done":
      markLastChainDone();
      scrollToBottom();
      break;
  }
}

/* ── 消息渲染 ──────────────────────────────────────────────── */
function appendUserMessage(text) {
  const el = document.createElement("div");
  el.className = "message user";
  el.innerHTML = `
    <div class="message-avatar">&#x1F464;</div>
    <div class="message-body">
      <div class="message-content">${escapeHtml(text)}</div>
    </div>`;
  document.getElementById("messages").appendChild(el);
  scrollToBottom();
}

function appendAssistantMessage() {
  const el = document.createElement("div");
  el.className = "message assistant";
  el.innerHTML = `
    <div class="message-avatar">&#x1F916;</div>
    <div class="message-body">
      <div class="message-content">
        <div class="typing-indicator">
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
          <div class="typing-dot"></div>
        </div>
      </div>
    </div>`;
  document.getElementById("messages").appendChild(el);
  scrollToBottom();
  return el;
}

/* ── 行程计划渲染 ──────────────────────────────────────────── */
function renderPlan(plan) {
  if (!plan || typeof plan !== "object") return "";

  let html = `<div class="plan-cards">`;

  // Header
  html += `<div class="plan-header">
    <h2>${plan.title || "旅行计划"}</h2>
    <p>${plan.summary || ""}</p>
    <div class="plan-meta">
      <span>&#x1F4CD; ${plan.destination || ""}</span>
      <span>&#x1F4C5; ${plan.days || ""}天</span>
      <span>&#x1F465; ${plan.people_count || ""}人</span>
      <span>&#x1F4B0; ¥${plan.total_budget || ""}</span>
    </div>
  </div>`;

  // Daily plans
  const days = plan.daily_plans || [];
  days.forEach((day) => {
    html += `<div class="day-card">
      <div class="day-header" onclick="toggleDay(this)">
        <div class="day-number">D${day.day}</div>
        <div>
          <div class="day-title">${day.theme || "第" + day.day + "天"}</div>
          <div style="font-size:12px;color:var(--text-secondary)">${day.date || ""}</div>
        </div>
      </div>
      <div class="day-body">`;

    // Activities
    const activities = day.activities || [];
    activities.forEach((a) => {
      const highlight = a.highlight ? " activity-highlight" : "";
      html += `<div class="activity-item${highlight}">
        <div class="activity-time">${a.time || ""}</div>
        <div class="activity-detail">
          <div class="activity-name">${a.activity || ""}</div>
          <div class="activity-meta">${a.location || ""} ${a.duration ? "· " + a.duration : ""} ${a.tips ? "· " + a.tips : ""}</div>
        </div>
        ${a.cost ? `<div class="activity-cost">¥${a.cost}</div>` : ""}
      </div>`;
    });

    // Meals
    const meals = day.meals || [];
    if (meals.length) {
      html += `<div style="margin-top:10px;padding-top:10px;border-top:1px solid #f1f5f9">`;
      meals.forEach((m) => {
        html += `<div class="meal-row">
          <span>&#x1F37D;</span>
          <strong>${m.type || ""}</strong>
          <span>${m.restaurant || ""}</span>
          ${m.recommendation ? `<span style="color:var(--text-light)">· ${m.recommendation}</span>` : ""}
          ${m.cost_per_person ? `<span style="color:var(--warning)">¥${m.cost_per_person}/人</span>` : ""}
        </div>`;
      });
      html += `</div>`;
    }

    // Hotel
    if (day.hotel) {
      const h = day.hotel;
      html += `<div class="hotel-row">
        <span>&#x1F3E8;</span>
        <strong>${h.name || ""}</strong>
        <span>${h.area || ""}</span>
        ${h.cost_per_night ? `<span style="color:var(--info)">¥${h.cost_per_night}/晚</span>` : ""}
        ${h.rating ? `<span>&#11088; ${h.rating}</span>` : ""}
      </div>`;
    }

    html += `</div></div>`;
  });

  // Tips
  const tips = plan.tips || [];
  if (tips.length) {
    html += `<div class="plan-tips"><h4>&#x1F4A1; 温馨提示</h4><ul>`;
    tips.forEach((t) => (html += `<li>${t}</li>`));
    html += `</ul></div>`;
  }

  html += `</div>`;
  return html;
}

function toggleDay(header) {
  const body = header.nextElementSibling;
  body.style.display = body.style.display === "none" ? "block" : "none";
}

/* ── 预算图表渲染 ──────────────────────────────────────────── */
function renderBudget(budget) {
  if (!budget || typeof budget !== "object") return "";
  const bd = budget.breakdown || {};
  const uid = Date.now();

  let html = `<div class="budget-section">
    <div class="budget-header"><h3>&#x1F4CA; 预算分析报告</h3></div>
    <div class="budget-body">
      <div class="budget-total">
        <div class="label">${budget.people_count || ""}人出行 · 预估总花费</div>
        <div class="amount">¥${(budget.total_estimated || 0).toLocaleString()}</div>
        <div class="label">人均 ¥${(budget.per_person || 0).toLocaleString()} · 日均 ¥${(budget.daily_cost || 0).toLocaleString()}</div>
      </div>
      <div class="budget-charts">
        <div class="chart-container">
          <h4>费用构成</h4>
          <div class="chart-wrapper"><canvas id="pieChart${uid}"></canvas></div>
        </div>
        <div class="chart-container">
          <h4>各项花费</h4>
          <div class="chart-wrapper"><canvas id="barChart${uid}"></canvas></div>
        </div>
      </div>`;

  // Comparison table
  const cmp = budget.price_comparison || [];
  if (cmp.length) {
    html += `<table class="comparison-table">
      <tr><th>方案</th><th>总价</th><th>说明</th></tr>`;
    cmp.forEach((c) => {
      const active = c.option === budget.budget_level ? ' class="active"' : "";
      html += `<tr${active}>
        <td><strong>${c.option}</strong></td>
        <td style="color:var(--success);font-weight:600">¥${(c.total || 0).toLocaleString()}</td>
        <td>${c.description || ""}</td>
      </tr>`;
    });
    html += `</table>`;
  }

  // Save tips
  const tips = budget.save_tips || [];
  if (tips.length) {
    html += `<div class="save-tips"><h4>&#x1F4B0; 省钱攻略</h4>`;
    tips.forEach((t) => {
      html += `<div class="tip-item"><span class="tip-icon">&#x2705;</span><span>${t}</span></div>`;
    });
    html += `</div>`;
  }

  html += `</div></div>`;

  // Store chart data for later init
  window._pendingBudgetChart = { uid, budget };
  return html;
}

function initBudgetCharts(budget) {
  if (!window._pendingBudgetChart) return;
  const { uid } = window._pendingBudgetChart;
  const bd = budget.breakdown || {};

  const labels = [];
  const values = [];
  const colors = ["#6366f1", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899"];
  const nameMap = {
    transport: "交通",
    hotel: "住宿",
    food: "餐饮",
    activities: "活动",
    misc: "其他",
  };

  Object.entries(bd).forEach(([k, v]) => {
    const amt = typeof v === "object" ? v.amount : v;
    labels.push(nameMap[k] || k);
    values.push(amt || 0);
  });

  // Pie chart
  const pieCanvas = document.getElementById(`pieChart${uid}`);
  if (pieCanvas) {
    const c = new Chart(pieCanvas, {
      type: "doughnut",
      data: {
        labels,
        datasets: [
          {
            data: values,
            backgroundColor: colors.slice(0, labels.length),
            borderWidth: 2,
            borderColor: "#fff",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom", labels: { font: { size: 12 }, padding: 12 } },
        },
      },
    });
    chartInstances.push(c);
  }

  // Bar chart
  const barCanvas = document.getElementById(`barChart${uid}`);
  if (barCanvas) {
    const c = new Chart(barCanvas, {
      type: "bar",
      data: {
        labels,
        datasets: [
          {
            label: "花费 (¥)",
            data: values,
            backgroundColor: colors.slice(0, labels.length).map((c) => c + "cc"),
            borderColor: colors.slice(0, labels.length),
            borderWidth: 1,
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
        },
        scales: {
          y: { beginAtZero: true, ticks: { callback: (v) => "¥" + v } },
        },
      },
    });
    chartInstances.push(c);
  }

  delete window._pendingBudgetChart;
}

/* ── 思考链 ────────────────────────────────────────────────── */
function clearChain() {
  const el = document.getElementById("agent-chain");
  el.innerHTML = "";
}

function addChainNode(status, text) {
  const chain = document.getElementById("agent-chain");
  const placeholder = chain.querySelector(".chain-placeholder");
  if (placeholder) placeholder.remove();

  // 如果有前一个 thinking 节点且当前不是连接器后面的，添加连接线
  const existing = chain.querySelectorAll(".chain-node");
  if (existing.length > 0) {
    const connector = document.createElement("div");
    connector.className = "chain-connector";
    chain.appendChild(connector);
  }

  const icons = {
    thinking: "&#x23F3;",
    done: "&#x2705;",
    error: "&#x274C;",
  };

  const node = document.createElement("div");
  node.className = "chain-node";
  node.setAttribute("data-status", status);
  node.innerHTML = `
    <div class="chain-dot ${status}">${icons[status] || "&#x2699;"}</div>
    <div class="chain-info">
      <div class="chain-label">${text}</div>
    </div>`;
  chain.appendChild(node);
  chain.scrollTop = chain.scrollHeight;
}

function markLastChainDone() {
  const nodes = document.querySelectorAll('.chain-node[data-status="thinking"]');
  nodes.forEach((n) => {
    n.setAttribute("data-status", "done");
    const dot = n.querySelector(".chain-dot");
    if (dot) {
      dot.className = "chain-dot done";
      dot.innerHTML = "&#x2705;";
    }
  });
}

/* ── 工具函数 ──────────────────────────────────────────────── */
function renderMarkdown(text) {
  if (typeof marked !== "undefined") {
    return marked.parse(text || "");
  }
  return escapeHtml(text || "").replace(/\n/g, "<br>");
}

function escapeHtml(str) {
  const d = document.createElement("div");
  d.textContent = str;
  return d.innerHTML;
}

function scrollToBottom() {
  const el = document.getElementById("messages");
  requestAnimationFrame(() => {
    el.scrollTop = el.scrollHeight;
  });
}

function buildWelcome() {
  return `<div class="message assistant">
    <div class="message-avatar">&#x1F916;</div>
    <div class="message-body">
      <div class="message-content">
        <h3>你好！我是 AliGo 智能差旅助手</h3>
        <p>我可以帮你：</p>
        <ul>
          <li><strong>规划行程</strong> — 生成详细的旅行日程和推荐</li>
          <li><strong>分析预算</strong> — 费用分析和省钱建议</li>
          <li><strong>解答疑问</strong> — 目的地信息、天气、交通等</li>
          <li><strong>修改方案</strong> — 随时调整已有行程</li>
        </ul>
        <p>试试点击下面的示例开始体验：</p>
      </div>
      <div class="example-buttons">
        <button class="example-btn" onclick="sendExample(this)">我想去三亚旅游，3天2晚，两个人，预算6000元</button>
        <button class="example-btn" onclick="sendExample(this)">帮我规划一个成都5天美食之旅</button>
        <button class="example-btn" onclick="sendExample(this)">北京出差3天，预算3000，住国贸附近</button>
        <button class="example-btn" onclick="sendExample(this)">三亚有什么好玩的景点？</button>
      </div>
    </div>
  </div>`;
}
