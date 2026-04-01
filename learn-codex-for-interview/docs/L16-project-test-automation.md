# L16 — 实战项目三：用 Codex 自动化测试流水线

> **核心口号**：*"让 AI 写测试、跑测试、修复测试——测试不再是负担。"*

---

## 项目目标

构建一个 **AI 测试自动化系统**，功能：
- 分析代码，自动生成对应的测试用例
- 运行测试，分析失败原因
- 自动修复失败的测试
- 生成测试覆盖率报告

---

## 核心使用场景

### 场景一：为遗留代码生成测试

```bash
# 有一堆没有测试的旧代码？
codex "分析 src/ 目录下所有没有对应测试的函数，
       按照项目的测试风格（参考已有测试），
       为它们生成单元测试，确保覆盖正常情况和边界情况"

# Codex 会：
1. 扫描所有源文件
2. 找到没有测试的函数
3. 分析函数行为和边界条件
4. 生成测试文件
5. 运行测试确认通过
```

### 场景二：失败测试自动修复

```bash
# CI/CD 中常用
codex --approval-mode full-auto \
  "运行 pytest，分析所有失败的测试，
   判断是代码 Bug 还是测试写错了，
   然后修复（优先修代码，如果是测试逻辑错误再改测试），
   确保所有测试通过"
```

### 场景三：提升覆盖率

```bash
codex "运行 pytest --cov=app --cov-report=term，
       找出覆盖率低于 70% 的模块，
       为这些模块补充测试用例，
       目标：所有模块覆盖率达到 85% 以上"
```

---

## 构建自动化测试脚本

### 让 Codex 构建这个工具

```
创建一个测试自动化脚本 auto_test.py，功能：

1. scan_missing_tests()
   - 扫描 src/ 目录下所有 Python 文件
   - 对比 tests/ 目录，找出没有测试的函数
   - 返回需要生成测试的函数列表

2. generate_tests(function_list)
   - 调用 Codex CLI 为每个函数生成测试
   - 测试必须覆盖：正常情况、边界情况、异常情况

3. run_and_fix_tests()
   - 运行 pytest
   - 如果有失败，分析原因
   - 自动修复（最多重试 3 次）
   - 返回最终状态

4. generate_coverage_report()
   - 生成 HTML 覆盖率报告
   - 找出覆盖率不足的模块
   - 给出补充测试建议

命令行用法：
  python auto_test.py --scan          # 只扫描，不生成
  python auto_test.py --generate      # 扫描并生成测试
  python auto_test.py --fix           # 运行并修复失败测试
  python auto_test.py --coverage 85   # 补充到指定覆盖率
```

---

## GitHub Actions 集成

```yaml
# .github/workflows/ai-test-automation.yml
name: AI Test Automation

on:
  schedule:
    - cron: '0 2 * * *'  # 每天凌晨 2 点运行
  workflow_dispatch:       # 也支持手动触发

jobs:
  auto-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install Dependencies
        run: |
          pip install -r requirements.txt
          npm install -g @openai/codex
      
      - name: Run Coverage Check
        run: pytest --cov=app --cov-report=json
      
      - name: AI Fill Coverage Gaps
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: |
          python auto_test.py --coverage 80
      
      - name: Final Test Run
        run: pytest --cov=app --cov-report=html
      
      - name: Upload Coverage Report
        uses: actions/upload-artifact@v3
        with:
          name: coverage-report
          path: htmlcov/
      
      - name: Create PR if Tests Added
        uses: peter-evans/create-pull-request@v5
        with:
          title: "test: AI 自动补充单元测试（覆盖率提升）"
          body: |
            由 AI 自动生成的测试用例，请 Review 后合并。
            
            覆盖率变化：见 coverage report artifact
```

---

## 如何写进简历

```
项目名：AutoTest — AI 驱动的测试自动化系统

技术栈：Python, pytest, OpenAI API, GitHub Actions, coverage.py

项目描述：
  构建了一个 AI 驱动的测试自动化系统，自动分析代码覆盖率缺口、
  生成测试用例、修复失败测试，并通过 GitHub Actions 每日自动运行。
  将项目测试覆盖率从 45% 提升到 85%，同时减少了 60% 的手动测试工作。

核心亮点：
  ✅ AI 自动生成测试（分析函数行为，覆盖边界情况）
  ✅ 失败测试自动修复（区分代码 Bug 和测试逻辑问题）
  ✅ 覆盖率目标化提升（指定目标覆盖率自动补充）
  ✅ GitHub Actions 每日定时运行
  ✅ 测试覆盖率从 45% → 85%（量化成果）
```

---

## 本课小结

```
✅ AI 测试自动化的三大场景：生成测试/修复失败/提升覆盖率
✅ 核心工具：pytest + coverage + Codex CLI
✅ GitHub Actions 集成：定时自动运行
✅ 量化结果：覆盖率提升百分比（简历必备的数字）
✅ 这是在实际工程中最有价值的 AI 应用之一
```

---

➡️ 下一课：[L17 — 简历与展示：怎么把项目写进简历](./L17-resume-github.md)
