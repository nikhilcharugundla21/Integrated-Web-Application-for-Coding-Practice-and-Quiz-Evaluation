
import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            print("Saving page content...")
            await page.goto("https://planner.cloud.microsoft/", timeout=60000)
            await page.wait_for_timeout(5000)
            content = await page.content()
            with open("planner_content.html", "w", encoding="utf-8") as f:
                f.write(content)
            print("Saved to planner_content.html")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
