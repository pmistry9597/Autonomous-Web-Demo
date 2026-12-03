from web_agent_controller import WebAgentController
import disk_read
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()  # Load .env file

async def main():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in .env file")
    
    prompt_section = "isaac-arthur-book-search"
    assistant_overview = disk_read.extract_file(f"prompt-infos/{prompt_section}/assistant-overview.md")
    goal = disk_read.extract_file(f"prompt-infos/{prompt_section}/goal.md")

    agent = WebAgentController(
        api_key=api_key,
        assistant_overview=assistant_overview,
        goal=goal,
        max_steps=50,
    )
    result = await agent.run("https://isaacarthur.net/")
    print(f"Result: {result}")
    print(f"Extracted: {agent.extracted_data}")

asyncio.run(main())