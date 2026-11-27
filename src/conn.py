import asyncio

import anthropic
from dotenv import load_dotenv


load_dotenv()

client = anthropic.AsyncAnthropic()

sys_promts = ['''Возвращай ответ с HTML-разметкой,
совместимой с Telegram Bot API.

Используй:
- <b> для заголовков и выделения;
- <i> для курсивного текста;
- <code> для кода;
- <pre> для блоков кода;
- <a href="..."> для ссылок.

Не используй Markdown.
Не используй неподдерживаемые HTML-теги.''']


async def setup():
    print("Some change, no rebuild need")
    print("Setting up your agent")
    agent = await client.beta.agents.create(
        name="Coding Assistant",
        model="claude-opus-5-5",
        system=f"You are a helpful coding assistant. Write clean, well-documented code.\n"+"\n".join(sys_promts),
        tools=[
            {"type": "agent_toolset_20260401"},
        ],
    )
    print(f"Agent ID: {agent.id}, version: {agent.version}")

    environment = await client.beta.environments.create(
        name="quickstart-env",
        config={
            "type": "cloud",
            "networking": {"type": "limited", "allow_package_managers": True},
        },
    )
    print(f"Environment ID: {environment.id}")

    session = await client.beta.sessions.create(
        agent=agent.id,
        environment_id=environment.id,
        title="Quickstart session",
    )
    print(f"Session ID: {session.id}")

    return session


