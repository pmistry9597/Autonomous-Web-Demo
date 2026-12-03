"""Test script for the Agent class - interactive chat loop."""

import asyncio
from agent import Agent


# TODO: Replace this with your actual system prompt
SYSTEM_PROMPT = """
You are a helpful AI assistant.
"""


async def main():
    """Run an interactive chat loop with the Agent."""
    print("Initializing Agent...")
    agent = Agent(system_prompt=SYSTEM_PROMPT)
    print("Agent ready! Type 'exit' or 'quit' to end the conversation.\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if user_input.lower() in ("exit", "quit"):
                print("Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("Agent: ", end="", flush=True)
            response = await agent.new_user_response(user_input)
            print(response)
            print()  # Empty line for readability
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    asyncio.run(main())