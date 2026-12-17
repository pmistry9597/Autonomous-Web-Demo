from openai import AsyncOpenAI
import json
import asyncio

model_name = "nvidia/nemotron-3-ultra-550b-a55b:free"
api_key = "BLAHHHH"

class Agent:
    def __init__(self, system_prompt: str):
        self.client = AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            # api_key=os.getenv("OPENROUTER_API_KEY"),
            api_key=api_key,
            default_headers={
                # Required for app attribution to show up on OpenRouter
                "HTTP-Referer": "localhost", 
                # The actual display name that will appear in OpenRouter
                "X-OpenRouter-Title": "Autonomous Web Agent"
            },
        )
        # self.goal = goal

        self.history = []
        self.system_prompt = system_prompt

    async def new_user_response(self, user_message: str):
        # content = page_content[:8000]
        self.history.append({
            "role" : "user",
            "content" : user_message,
        })

        context = [{
            "role" : "system",
            "content" : self.system_prompt,
        }] + self.history

        ##### The big cheese is here
        response = await self.client.chat.completions.create(
            model=model_name,
            messages=context,
            extra_body={
                "reasoning" : {
                    "enabled" : True,
                }
            }
        )

        ##### Reading the big cheese
        decision = response.choices[0].message.content
        self.history.append({
            "role": "assistant", 
            "content": json.dumps(decision)
        })
        return decision