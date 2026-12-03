from openai import AsyncOpenAI
import json
import asyncio

# model_name = "nvidia/nemotron-3-ultra-550b-a55b:free"
model_name = "nvidia/nemotron-3.5-super-vl:free"
# model_name = "recursive/flint-v1.0:free"

### Models that did not work as well
# model_name = "baidu/ernie-5.5-flash-preview:free"
# model_name = "particle-ai/particle-1:free"

"""
    Inspired by https://dev.to/trismegistus/how-to-build-an-ai-agent-that-can-browse-the-web-and-extract-data-1d3c
"""

class WebAgent:
    def __init__(self, goal: str, api_key: str, system_prompt: str):
        self.client = AsyncOpenAI(
            base_url="https://openrouter.ai/api/v1",
            # api_key=os.getenv("OPENROUTER_API_KEY"),
            api_key=api_key,
            default_headers={
                # Required for app attribution to show up on OpenRouter
                "HTTP-Referer": "localhost", 
                # The actual display name that will appear in OpenRouter
                "X-OpenRouter-Title": "Its MEEEEEE" 
            }
        )
        self.goal = goal

        self.history = []
        self.system_prompt = system_prompt

    async def decide(self, state: dict):
        page_content = state.get("page_content", "")
        last_result = state.get("last_result")
        
        # content = page_content[:8000]
        content = page_content[:]
        
        # Build structured user message
        user_message = {
            "page_content": content,
        }
        if last_result:
            user_message["last_result"] = last_result
        
        self.history.append({
            "role" : "user",
            "content" : json.dumps(user_message),
        })

        context = [{
            "role" : "system",
            "content" : self.system_prompt,
        }] + self.history

        ##### The big cheese is here
        stream = await self.client.chat.completions.create(
            model=model_name,
            messages=context,
            extra_body={
                "reasoning" : {
                    "effort" : "low",
                }
            },
            stream=True,
        )

        ##### Reading the big cheese
        # decision_raw = response.choices[0].message.content
        decision_raw = await self._stream_response(stream)
        ### Remove any JSON markers
        decision_raw = self._remove_chars(decision_raw)

        self.history.append({
            "role": "assistant", 
            "content": json.dumps(decision_raw)
        })

        try:
            decision = json.loads(decision_raw, strict=False)
            # if isinstance(decision, str): ## Because sometimes model response is double-encoded, annoying its not determinisic
            #     decision = json.loads(decision)
            while isinstance(decision, str):
                decision = json.loads(decision, strict=False)
            return {"decision_succeeded": True, "decision": decision}
        except Exception as e:
            print("Exception:", e)
            with open("outputs/web_agent_exception", "wb+") as f:
                import pickle
                pickle.dump(decision_raw, f)
            # exit(1)
            # last_result = {"status": "failed", "content": None, "error": str(e)}
            return {"decision_succeeded": False, "error": str(e)}

    @staticmethod
    def _remove_chars(input_str: str):
        ### Some models wrap json in this
        to_remove = ["```json", "```"]
        for item in to_remove:
            input_str = input_str.replace(item, "")
        return input_str

    async def _stream_chars(self, text: str, delay: float = 0.005):
        """Stream text character-by-character with delay."""
        for c in text:
            print(c, end="", flush=True)
            await asyncio.sleep(delay)

    async def _stream_response(self, stream):
        print("")

        chunks = []
        reasoning_buffer = ""
        content_buffer = ""
        reasoning_done = False
        reasoning_started = False
        
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta:
                delta = chunk.choices[0].delta
                reasoning = getattr(delta, "reasoning", None)
                content = delta.content
                
                # Phase 1: Reasoning streaming
                if reasoning:
                    if not reasoning_started:
                        print("🧠 Reasoning: \n", end="", flush=True)  # Prefix on new line
                        reasoning_started = True
                    reasoning_buffer += reasoning
                    await self._stream_chars(reasoning_buffer, delay=0.003)
                    reasoning_buffer = ""
                
                # Phase 2: Transition to content
                elif content and not reasoning_done:
                    if reasoning_started:
                        print("\n\n🎯 Final Result:")  # Separate reasoning from content
                    reasoning_done = True
                    content_buffer += content
                    chunks.append(content)
                    await self._stream_chars(content_buffer, delay=0.001)
                    content_buffer = ""
                
                # Phase 3: Continue content
                elif content and reasoning_done:
                    content_buffer += content
                    chunks.append(content)
                    await self._stream_chars(content_buffer, delay=0.001)
                    content_buffer = ""

        # Flush any remaining
        if reasoning_buffer:
            await self._stream_chars(reasoning_buffer)
        if content_buffer:
            await self._stream_chars(content_buffer)
        
        print("\n")

        return "".join(chunks)