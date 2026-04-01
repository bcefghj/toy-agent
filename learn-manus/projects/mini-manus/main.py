import asyncio

from agent import MiniManus
from config import Config
from llm import LLM


async def main() -> None:
    config = Config().validate()
    llm = LLM(api_key=config.api_key, model=config.model, base_url=config.base_url)
    agent = MiniManus(llm=llm, max_steps=config.max_steps)

    print("🤖 Mini-Manus 启动！（输入 'quit' 退出）")
    print(f"   模型：{config.model}")
    print(f"   最大步数：{config.max_steps}\n")

    while True:
        try:
            task = input("请输入任务：").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n再见！")
            break

        if task.lower() in {"quit", "exit", "q", "退出"}:
            print("再见！")
            break
        if not task:
            continue

        await agent.run(task)


if __name__ == "__main__":
    asyncio.run(main())
