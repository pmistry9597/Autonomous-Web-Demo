import asyncio
from playwright.async_api import async_playwright

"""
    Initially taken from https://dev.to/trismegistus/how-to-build-an-ai-agent-that-can-browse-the-web-and-extract-data-1d3c
    Has changes now of course
"""

class BrowserController:
    def __init__(self):
        self.browser = None
        self.page = None

    async def start(self):
        self.pw = await async_playwright().start()
        self.browser = await self.pw.chromium.launch(headless=False)
        self.page = await self.browser.new_page()

    async def navigate(self, url: str) -> str:
        await self.page.goto(url, wait_until="networkidle")
        return await self.page.content()

    async def get_text(self) -> str:
        return await self.page.inner_text("body")

    async def back(self):
        await self.page.go_back()

    async def click(self, selector: str):
        await self.page.click(selector)
        await self.page.wait_for_load_state("networkidle")

    # async def click_by_role(self, role: str, name: str):
    #     await self.page.get_by_role(role, name=name).click()
    #     await self.page.wait_for_load_state("networkidle")

    async def click_by_locator(self, locator: str, timeout=30000):
        await self.page.locator(locator).click(timeout=timeout)
    
    async def fill_text(self, locator: str, text: str):
        """Fill text into an element identified by locator."""
        await self.page.locator(locator).fill(text)
        # Optional: wait for any navigation/updates
        await self.page.wait_for_load_state("networkidle", timeout=5000)

    async def get_links(self) -> list[dict]:
        links = await self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('a')).map(a => ({
                text: a.textContent.trim(),
                href: a.href
            })).filter(l => l.href.startsWith('http'))
        }""")
        return links

    async def screenshot(self, path: str):
        await self.page.screenshot(path=path, full_page=True)

    async def get_root_aria(self):
        return await self.page.locator(":root").aria_snapshot(mode="ai", depth=10)
        # return await self.page.locator(":root").aria_snapshot(mode="ai")

    async def get_aria_by_locator(self, locator: str):
        return await self.page.locator(locator).aria_snapshot(mode="ai", depth=30)

    # async def get_aria(self, role: str, name: str):
    #     await self.page.locator(role, name).aria_snapshot(mode="ai")

    async def close(self):
        if self.browser:
            await self.browser.close()
        await self.pw.stop()