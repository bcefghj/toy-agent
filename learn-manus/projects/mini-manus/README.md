# Mini-Manus

> 500行代码，实现一个真实可运行的 AI Agent。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key
cp .env.example .env
# 编辑 .env，填入你的 API Key

# 3. 运行
python main.py
```

## 功能

- ✅ ReAct 自主循环（最多 20 步）
- ✅ 网络搜索（DuckDuckGo，无需 API Key）
- ✅ Python 代码执行（安全沙箱）
- ✅ 文件读写操作
- ✅ 彩色日志输出（Thought/Action/Observation 清晰区分）

## 示例任务

```
请输入任务：计算前100个质数的总和，并统计其中有多少个是回文数

[14:23:01] [THOUGHT] 第 1 步...
[14:23:02] [ACTION] 调用工具：python_execute(...)
[14:23:02] [OBSERVATION] 前100个质数之和为...
[14:23:03] [FINAL] 任务完成！
```

## 如何添加新工具

1. 在 `tools/` 目录创建新文件
2. 继承 `BaseTool`，实现 `execute()` 方法
3. 在 `agent.py` 中注册工具

详细说明见第11课：[如何添加新工具](../../lessons/lesson-11/README.md)
