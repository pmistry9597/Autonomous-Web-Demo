from typing import List
from openai import AsyncOpenAI
import asyncio

model_name = "nvidia/nemotron-3-ultra-550b-a55b:free"
api_key = "BLAHHHHH"

def create_client():
    return AsyncOpenAI(
            # model_name=model_name,
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )

def create_request_future(context: List, client: AsyncOpenAI):
    return client.chat.completions.create(
            model=model_name,
            messages=context,
            extra_body={
                "reasoning" : {
                    "effort" : "medium",
                }
            }
        )

async def create_request_stream(context: List, client: AsyncOpenAI):
    return await client.chat.completions.create(
            model=model_name,
            messages=context,
            extra_body={
                "reasoning" : {
                    "enabled" : True,
                }
            },
            stream=True,
        )

async def main():
    client = create_client()

    system_prompt = f""" Just start yapping about something random idk """

    context = [{
        "role" : "system",
        "content" : system_prompt,
    }]

    # return await create_request_future(context, client)
    stream = await create_request_stream(context, client)

    chunks = []
    buffer = ""
    async for chunk in stream:
        if chunk.choices and chunk.choices[0].delta:
            content = chunk.choices[0].delta.content
            if content:
                chunks.append(content)
                buffer += content
                
                # Print complete words from buffer
                while " " in buffer:
                    word, buffer = buffer.split(" ", 1)
                    print(word + " ", end="", flush=True)
                    await asyncio.sleep(0.03)  # ~30ms delay between words
    
    # Print any remaining buffer
    if buffer:
        print(buffer, end="", flush=True)
    print("\n")

    return chunks

def run():
    return asyncio.run(main())
