
import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            print("Fetching DOM structure...")
            # We don't need to be logged in to see the "Sign in" page structure, 
            # but we want to see if we can find ANY planner-like elements or the base layout.
            await page.goto("https://planner.cloud.microsoft/webui/plan/bBSwgMB7WkmTSo2Nmc3pBckAEvAH/view/board", timeout=60000)
            await page.wait_for_timeout(5000)
            
            # Dump the accessibility tree - very useful for finding buttons
            snapshot = await page.accessibility.snapshot()
            with open("accessibility_tree.json", "w", encoding="utf-8") as f:
                import json
                json.dump(snapshot, f, indent=2)
            
            # Also dump a list of all button texts
            buttons = await page.evaluate("() => Array.from(document.querySelectorAll('button')).map(b => b.innerText)")
            print(f"Buttons found: {buttons}")
            
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
