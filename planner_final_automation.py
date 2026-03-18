
import asyncio
from playwright.async_api import async_playwright
import os

async def run():
    # Path to Edge User Data
    user_data_dir = os.path.join(os.environ['LOCALAPPDATA'], 'Microsoft', 'Edge', 'User Data')
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    
    async with async_playwright() as p:
        print("Launching Edge with existing profile...")
        try:
            # Launch persistent context to use existing cookies
            browser_context = await p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                executable_path=edge_path,
                headless=False, # We want it headed so the user can see/login if needed
                args=["--remote-debugging-port=9222"]
            )
            page = browser_context.pages[0]
            
            plan_url = "https://planner.cloud.microsoft/webui/plan/bBSwgMB7WkmTSo2Nmc3pBckAEvAH/view/board?tid=813e6569-4e44-4d95-88a0-16a97bd5277c"
            print(f"Navigating to {plan_url}...")
            await page.goto(plan_url, timeout=90000)
            await page.wait_for_load_state("networkidle")
            
            # Check for login
            if await page.query_selector('input[type="email"]'):
                print("--- PLEASE LOG IN MANUALLY IN THE BROWSWER WINDOW ---")
                # Wait for user to log in and page to load the plan
                await page.wait_for_selector('text="Add new bucket"', timeout=300000)
            
            print("Successfully loaded the Planner Board.")
            
            sprints = [
                {
                    "name": "Sprint 1 – Project Setup & Core Infrastructure",
                    "tasks": [
                        "Initialize Git repository and project structure",
                        "Setup Backend Framework (Node.js/Django)",
                        "Design and setup Database Schema",
                        "Configure Authentication and Authorization",
                        "Initialize Frontend with UI component library",
                        "Setup CI/CD Pipeline for automated builds"
                    ]
                },
                {
                    "name": "Sprint 2 – Core Application Features",
                    "tasks": [
                        "Implement User Registration and Login",
                        "Build Student Dashboard UI",
                        "Develop Coding Problem View with Code Editor",
                        "Implement Quiz Module for MCQs",
                        "Setup Code Execution Engine using Docker Sandbox",
                        "Implement Auto-grading and score calculation"
                    ]
                },
                {
                    "name": "Sprint 3 – Integration & Advanced Features",
                    "tasks": [
                        "Integrate AI Chatbot Assistant for students",
                        "Implement Leaderboard for performance ranking",
                        "Create Progress Analytics Visualization",
                        "Build Admin Panel for question management",
                        "Integrate all microservices with API Gateway"
                    ]
                },
                {
                    "name": "Sprint 4 – Testing, Deployment & Documentation",
                    "tasks": [
                        "Write Unit and Integration Tests",
                        "Conduct Performance and Security testing",
                        "Deploy application to Cloud (Azure/AWS)",
                        "Create technical and user documentation",
                        "Final Bug Fixing and UX Polish"
                    ]
                }
            ]

            for sprint in sprints:
                print(f"Creating bucket: {sprint['name']}")
                # Click "Add new bucket" if visible
                add_bucket_btn = await page.query_selector('text="Add new bucket"')
                if add_bucket_btn:
                    await add_bucket_btn.click()
                    await page.keyboard.type(sprint['name'])
                    await page.keyboard.press("Enter")
                    await asyncio.sleep(1)
                
                # Now add tasks to this bucket
                # This part is tricky because we need to find the "Add task" button for the specific bucket
                # We'll use a text-based search for the bucket name then find the nearest "Add task"
                bucket_header = await page.get_by_text(sprint['name']).first
                if bucket_header:
                    # In Planner, the "Add task" is usually just below the header
                    # We'll try to click the "+ Add task" button that follows the bucket name
                    # Using a locator relative to the bucket header
                    add_task_btn = page.locator(f"div:has-text('{sprint['name']}')").locator('text="Add task"').first
                    for task_title in sprint['tasks']:
                        print(f"  Adding task: {task_title}")
                        try:
                            await add_task_btn.click()
                            await page.keyboard.type(task_title)
                            await page.keyboard.press("Enter")
                            await asyncio.sleep(0.5)
                        except:
                            print(f"  Failed to add task: {task_title}")

            print("Agile Structuring Complete!")
            await asyncio.sleep(5)
            await browser_context.close()
            
        except Exception as e:
            print(f"Error during automation: {e}")

if __name__ == "__main__":
    asyncio.run(run())
