#!/usr/bin/env python3
"""
Multi-Platform Search + MiniMax M2.5 Summary Tool
搜索小红书、GitHub、牛客，并用 MiniMax M2.5 AI 总结回答
"""

import os
import sys
import json
import urllib.parse
import re
import argparse
import time
import warnings

import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

warnings.filterwarnings("ignore")
load_dotenv()

MINIMAX_API_KEY = os.environ.get("MINIMAX_API_KEY", "")
MINIMAX_API_URL = "https://api.minimaxi.com/v1/chat/completions"
MODEL = "MiniMax-M2.5"

PLATFORMS = {
    "xiaohongshu": {"name": "小红书", "keyword": "小红书"},
    "github":      {"name": "GitHub",  "keyword": "github"},
    "nowcoder":    {"name": "牛客",    "keyword": "牛客网"},
}


def baidu_search_all(query, num_results=3):
    """用百度搜索所有平台，复用同一个浏览器实例"""
    all_results = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        ctx = browser.new_context(locale="zh-CN")
        page = ctx.new_page()

        for key, platform in PLATFORMS.items():
            keyword = platform["keyword"]
            name = platform["name"]
            print(f"  🔍 正在搜索 {name} ...", flush=True)

            encoded = urllib.parse.quote_plus(f"{keyword} {query}")
            url = f"https://www.baidu.com/s?wd={encoded}&rn={max(num_results, 10)}"

            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                results = page.evaluate("""() => {
                    const res = [];
                    document.querySelectorAll('.result, .c-container').forEach(item => {
                        const a = item.querySelector('h3 a, .t a');
                        const snippet = item.querySelector('.c-abstract, .content-right_8Zs40');
                        if (a) {
                            res.push({
                                title: a.textContent.trim(),
                                url: a.href,
                                snippet: snippet ? snippet.textContent.trim() : ''
                            });
                        }
                    });
                    return res;
                }""")

                results = results[:num_results]
                print(f"  {'✅' if results else '⚠️ '} {name} 找到 {len(results)} 条结果")
                all_results[key] = results

            except Exception as e:
                print(f"  ❌ {name} 搜索出错: {e}")
                all_results[key] = []

            time.sleep(1)

        browser.close()

    return all_results


def resolve_baidu_url(url, timeout=8):
    """解析百度跳转链接，获取真实 URL"""
    if "baidu.com/link" not in url:
        return url
    try:
        resp = requests.head(url, allow_redirects=True, timeout=timeout, verify=False)
        return resp.url
    except Exception:
        return url


def fetch_page_content(url, max_chars=1500):
    """抓取页面正文内容"""
    try:
        resp = requests.get(
            url, timeout=10, verify=False,
            headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"},
        )
        resp.encoding = resp.apparent_encoding
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript", "nav", "header", "footer"]):
            tag.decompose()
        text = re.sub(r'\s+', ' ', soup.get_text(separator=" ", strip=True)).strip()
        return text[:max_chars]
    except Exception:
        return ""


def enrich_results(raw_results, fetch_content=True):
    """解析真实 URL 并抓取页面内容"""
    enriched = {}
    for key, items in raw_results.items():
        enriched_items = []
        for item in items:
            real_url = resolve_baidu_url(item["url"])
            content = fetch_page_content(real_url) if fetch_content else ""
            enriched_items.append({
                "title": item["title"],
                "url": real_url,
                "content": content or item.get("snippet", "") or "(无法获取内容)",
            })
        enriched[key] = enriched_items
    return enriched


def build_context(search_results):
    """将搜索结果构建为 LLM 上下文"""
    parts = []
    for key, items in search_results.items():
        name = PLATFORMS[key]["name"]
        if not items:
            parts.append(f"## {name}\n无相关结果\n")
            continue
        section = f"## {name}\n"
        for i, item in enumerate(items, 1):
            section += f"\n### 结果 {i}: {item['title']}\n"
            section += f"链接: {item['url']}\n"
            if item["content"]:
                section += f"内容摘要: {item['content'][:800]}\n"
        parts.append(section)
    return "\n".join(parts)


def call_minimax(query, context):
    """调用 MiniMax M2.5 API 进行总结"""
    if not MINIMAX_API_KEY:
        return "❌ 未设置 MINIMAX_API_KEY，请在 .env 文件中配置。"

    system_prompt = (
        "你是一个专业的技术知识助手。用户会提出一个问题，"
        "我会提供从小红书、GitHub、牛客网搜索到的相关内容。\n"
        "请根据搜索到的内容，给出全面、准确、有条理的中文回答。\n"
        "要求：综合多来源信息，标注信息来源，结构清晰，不要输出 <think> 标签。"
    )

    user_message = f"我的问题是：{query}\n\n以下是从各平台搜索到的相关内容：\n\n{context}\n\n请综合回答我的问题。"

    try:
        resp = requests.post(
            MINIMAX_API_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "temperature": 0.7,
                "max_tokens": 4096,
            },
            headers={
                "Authorization": f"Bearer {MINIMAX_API_KEY}",
                "Content-Type": "application/json",
            },
            timeout=120,
            verify=False,
        )
        result = resp.json()
        if "choices" in result and result["choices"]:
            content = result["choices"][0]["message"]["content"]
            return re.sub(r'<think>.*?</think>', '', content, flags=re.DOTALL).strip()
        return f"API 错误: {result.get('base_resp', {}).get('status_msg', json.dumps(result, ensure_ascii=False)[:200])}"
    except Exception as e:
        return f"调用 MiniMax API 失败: {e}"


def run(question, num_results=3, fetch_content=True):
    """主流程"""
    print(f"\n{'='*60}")
    print(f"📋 问题: {question}")
    print(f"{'='*60}\n")

    print("📡 第一步：搜索各平台...\n")
    raw_results = baidu_search_all(question, num_results)

    print("\n📥 第二步：抓取页面内容...\n")
    search_results = enrich_results(raw_results, fetch_content=fetch_content)

    total = sum(len(v) for v in search_results.values())
    print(f"📊 共找到 {total} 条结果\n")

    print("🤖 第三步：调用 MiniMax M2.5 总结...\n")
    answer = call_minimax(question, build_context(search_results))

    print(f"{'='*60}\n💡 回答：\n{'='*60}\n")
    print(answer)
    print(f"\n{'='*60}")

    if total > 0:
        print("\n📎 参考链接：")
        for key, items in search_results.items():
            name = PLATFORMS[key]["name"]
            for item in items:
                print(f"  [{name}] {item['title']}")
                print(f"         {item['url']}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="多平台搜索 + MiniMax M2.5 智能总结",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python search.py "Python 面试常见问题"
  python search.py "React hooks 最佳实践" -n 5
  python search.py "如何准备秋招" --no-fetch
        """,
    )
    parser.add_argument("question", help="你想问的问题")
    parser.add_argument("-n", "--num-results", type=int, default=3, help="每平台结果数量 (默认: 3)")
    parser.add_argument("--no-fetch", action="store_true", help="不抓取页面详情，速度更快")

    args = parser.parse_args()
    run(args.question, num_results=args.num_results, fetch_content=not args.no_fetch)


if __name__ == "__main__":
    main()
