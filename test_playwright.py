
import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        try:
            print("Navigating to Microsoft Planner...")
            await page.goto("https://planner.cloud.microsoft/webui/plan/bBSwgMB7WkmTSo2Nmc3pBckAEvAH/view/grid?tid=813e6569-4e44-4d95-88a0-16a97bd5277c", timeout=60000)
            await page.wait_for_timeout(5000)
            title = await page.title()
            print(f"Page Title: {title}")
            await page.screenshot(path="planner_screenshot.png")
            print("Screenshot saved as planner_screenshot.png")
            
            # Check if login is required
            if "Sign in" in title or await page.query_selector('input[type="email"]'):
                print("Login required. Cannot proceed with automatic script without credentials.")
            else:
                print("Plan loaded or redirecting...")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
