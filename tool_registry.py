from typing import Callable, Awaitable, Dict, Any
from dataclasses import dataclass
import util

@dataclass
class Tool:
    name: str
    description: str
    args_schema: str
    handler: Callable[[str, int], Awaitable[Any]]


class ToolRegistry:
    def __init__(self, browser):
        self.browser = browser
        self._tools: Dict[str, Tool] = {}
        self._register_default_tools()

    def _register_default_tools(self):
        self.register(Tool(
            name="navigate",
            description="Go to a URL",
            args_schema="url",
            handler=self._handle_navigate
        ))
        self.register(Tool(
            name="click",
            description="Click an element, aria-ref arg is directly extracted from given ARIA snapshot",
            args_schema="aria-ref",
            handler=self._handle_click,
        ))
        self.register(Tool(
            name="done",
            description="Task is complete. Please answer in an organized format where the user can easily understand what you are saying.",
            args_schema="final_result",
            handler=self._handle_done,
        ))
        self.register(Tool(
            name="back",
            description="Back button in browser",
            args_schema="",
            handler=self._handle_back,
        ))
        self.register(Tool(
            name="inspect",
            description="inspect an element in depth, aria-ref arg is directly extracted from given ARIA snapshot. Has bigger depth limit in aria tree, and the returned content you get should NOT be truncated.",
            args_schema="aria-ref",
            handler=self._handle_inspect,
        ))
        self.register(Tool(
            name="fill_text",
            description="Fill text into an input/textarea element. **Args must be JSON** with 'locator' (aria-ref from snapshot) and 'text' (value to fill).",
            args_schema='{"aria-ref": "...", "text": "value"}',
            handler=self._handle_text_fill
        ))

    def register(self, tool: Tool):
        self._tools[tool.name] = tool

    def get_handler(self, name: str):
        tool = self._tools.get(name)
        return tool.handler if tool else None

    def build_tool_descriptions(self) -> str:
        # tool_descriptions = "\n".join(
        #     f"- {t.name}: {t.description} (args: {t.args_schema})"
        #     for t in self._tools.values()
        # )
        return "\n".join(
            f"- {t.name}: {t.description} (args: {t.args_schema})"
            for t in self._tools.values()
        )
    
    async def _handle_inspect(self, args: str, step: int):
        try:
            locator = f"""aria-ref={args}"""
            aria = await self.browser.get_aria_by_locator(locator)
            return util.content_to_last_result(aria)
        except Exception as e:
            return util.exception_to_last_result(e)

    # --- Handler methods ---
    async def _handle_navigate(self, args: str, step: int):
        try:
            html = await self.browser.navigate(args)
            # Return snippet of new page content for LLM context
            # snippet = html[:2000] if html else ""
            # return {"status": "success", "content": snippet, "error": None}
            return util.content_to_last_result(None)
        except Exception as e:
            # return {"status": "failed", "content": None, "error": str(e)}
            return util.exception_to_last_result(e)

    async def _handle_text_fill(self, args: dict, step: int):
        """
        Args expected as JSON: {"aria-ref": "...", "text": "value to fill"}
        """
        # import json
        # parsed = json.loads(args)
        aria_ref = args["aria-ref"]
        text = args["text"]
        
        try:            
            await self.browser.fill_text(f"aria-ref={aria_ref}", text)
            return util.content_to_last_result(f"Filled '{text}' into aria-ref={aria_ref}")
        # except json.JSONDecodeError:
        #     return util.error_message_to_last_result("Invalid JSON args for fill_text. Expected: {'aria_ref': '...', 'text': '...'}")
        # except KeyError as e:
        #     return util.error_message_to_last_result(f"Missing required field in fill_text args: {e}")
        except Exception as e:
            return util.exception_to_last_result(e)


    async def _handle_click(self, args: str, step: int):
        try:
            # await self.browser.click(args)
            # role, name = args.split(" ", 1)
            locator = f"""aria-ref={args}"""
            await self.browser.click_by_locator(locator, timeout=10000)
            # return {"status": "success", "content": f"Clicked element: {args}", "error": None}
            return util.content_to_last_result(f"Clicked element: {args}")
        except Exception as e:
            # return {"status": "failed", "content": None, "error": str(e)}
            return util.exception_to_last_result(e)

    async def _handle_back(self, args: str, step: int):
        try:
            await self.browser.back()
            # return {"status": "success", "content": "Navigated back", "error": None}
            return util.content_to_last_result("Navigated back")
        except Exception as e:
            # return {"status": "failed", "content": None, "error": str(e)}
            return util.exception_to_last_result(e)

    async def _handle_done(self, args: str, step: int):
        # return {"status": "success", "content": args, "error": None}
        return util.content_to_last_result(args)