from web_agent_controller import WebAgentController
import disk_read
import asyncio
import os
from dotenv import load_dotenv

"""
    Inspired by https://dev.to/trismegistus/how-to-build-an-ai-agent-that-can-browse-the-web-and-extract-data-1d3c
"""

load_dotenv()  # Load .env file

async def main():
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY not found in .env file")
    
    goal_name = "isaac-arthur-book-search"
    # goal_name = "library-search"
    assistant_overview = disk_read.extract_file(f"prompt-infos/assistant-overview.md")
    goal = disk_read.extract_file(f"prompt-infos/goals/{goal_name}.md")

    agent = WebAgentController(
        api_key=api_key,
        assistant_overview=assistant_overview,
        goal=goal,
        max_steps=50,
    )
    result = await agent.run()
    print(f"🏆 Result: \n{result}")
    print(f"📌 Extracted: {agent.extracted_data}")

asyncio.run(main())