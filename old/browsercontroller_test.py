from browser_controller import BrowserController
import asyncio

link = "https://dev.to/trismegistus/how-to-build-an-ai-agent-that-can-browse-the-web-and-extract-data-1d3c"

async def run():
    controller = BrowserController()
    await controller.start()

    await controller.navigate(link)
    text = await controller.get_text()
    print("Text retrieved: \n\n {} \n".format(text))

    await controller.close()

if __name__ == '__main__':
    asyncio.run(run())