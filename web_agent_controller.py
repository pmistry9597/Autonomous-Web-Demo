import asyncio
import re
from typing import Dict
import copy

from browser_controller import BrowserController
from web_agent import WebAgent
from tool_registry import ToolRegistry
import util


class WebAgentController:
    def __init__(self, api_key: str, goal: str, assistant_overview: str, max_steps: int = 20):
        self.browser = BrowserController()
        self.tools = ToolRegistry(self.browser)
        self.brain = WebAgent(goal, api_key, self.build_system_prompt(assistant_overview, goal))
        self.max_steps = max_steps
        self.extracted_data = []

    def build_system_prompt(self, assistant_overview: str, goal: str):
        return f"""
            <assistant-overview>
            {assistant_overview}
            </assistant-overview>
            
            <user-provided-goal>
            {goal}
            </user-provided-goal>

            <assistant-tools>
            {self.tools.build_tool_descriptions()}
            </assistant-tools>
            <assistant-tools-notes>
            - Keep in mind just output the raw args, don't wrap inner args in JSON:
            </assistant-tools-notes>
            """

    @staticmethod
    def trim_aria_fields(aria_yaml: str, max_content_chars: int) -> str:
        """
        Trim inline text content in ARIA YAML lines matching:
        - role [ref=...]: [inline_text]
        - text: [content]
        
        Preserves structure, annotations, and indentation.
        """
        lines = aria_yaml.split('\n')
        trimmed_lines = []
        
        # Pattern 1: role [ref=...][annotations]: [inline_text]
        # Captures: indent, role, annotations, inline_text
        role_ref_pattern = re.compile(
            r'^(\s*-\s*)'                    # indent + dash
            r'(\w+(?:\s+"[^"]*")?)'          # role (optional quoted name)
            r'(\s+\[ref=[^\]]+\](?:\[[^\]]+\])*)'  # [ref=...] + other annotations
            r':\s*(.*)$'                     # colon + optional inline text
        )
        
        # Pattern 2: text: [content]
        text_pattern = re.compile(r'^(\s*-\s*)text:\s+(.+)$')
        
        for line in lines:
            # Match role [ref]: inline_text
            m = role_ref_pattern.match(line)
            if m:
                indent, role, annotations, inline_text = m.groups()
                if inline_text and len(inline_text) > max_content_chars:
                    inline_text = inline_text[:max_content_chars] + "..."
                    line = f'{indent}{role}{annotations}: {inline_text}'
                trimmed_lines.append(line)
                continue
            
            # Match text: content
            m = text_pattern.match(line)
            if m:
                indent, content = m.groups()
                if len(content) > max_content_chars:
                    content = content[:max_content_chars] + "..."
                    line = f'{indent}text: {content}'
                trimmed_lines.append(line)
                continue
            
            trimmed_lines.append(line)
        
        return '\n'.join(trimmed_lines)

    @staticmethod
    def _process_state_for_llm(state: Dict):
        # state = copy.deepcopy(state)
        del state['last_result']['omit_page']
        return state

    # --- Main loop ---
    async def run(self, start_url: str):
        await self.browser.start()
        await self.browser.navigate(start_url)

        # Initial state: success with no previous result
        last_result = {"status": "success", "content": None, 'omit_page': False}

        try:
            for i in range(self.max_steps):
                print(f"------------- Step {i+1}")

                # Build state object for LLM
                state = {
                    # "page_content": trimmed_page_aria,
                    "last_result": last_result
                }

                # page_text = await self.browser.get_text()

                if not last_result.get('omit_page'):
                    page_aria = await self.browser.get_root_aria()
                    trimmed_page_aria = self.trim_aria_fields(page_aria, 8000)
                    state['page_content'] = trimmed_page_aria

                state = self._process_state_for_llm(state)
                decision_result = await self.brain.decide(state)

                if not decision_result["decision_succeeded"]:
                    error = decision_result["error"]
                    print(f"Last LLM decision failed - reason:", error)
                    last_result = util.error_message_to_last_result(f"{error}")
                    continue
                decision = decision_result["decision"]

                action = decision["action"]
                args = decision.get("args", "")

                handler = self.tools.get_handler(action)
                if handler:
                    print(f"💥 Action for step {i+1}:\n{action} ({args})")
                    try:
                        last_result = await handler(args, i)
                        print(f"\n🏁 Result of action: {last_result}")
                        if action == "done":  # Early return on completion
                            return last_result.get("content")
                    except Exception as e:
                        print("Handler exception:", e)
                        last_result = util.exception_to_last_result(e)
                else:
                    print(f"Action for step {i+1}: Unknown action {action}")
                    # last_result = {"status": "failed", "content": None, "error": f"Unknown action taken by assistant: {action}"}
                    last_result = util.error_message_to_last_result(f"Unknown action taken by assistant: {action}")

                print("")
        finally:
            await self.browser.close()

        return "Max steps reached"