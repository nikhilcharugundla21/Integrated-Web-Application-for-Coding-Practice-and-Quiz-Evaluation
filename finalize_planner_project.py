
import subprocess
import json
import os
import sys

# Configuration
PLAN_ID = "bBSwgMB7WkmTSo2Nmc3pBckAEvAH"
USER1_ID = "dd149eea-e962-426f-a928-7eced6d2043a" # cr9705@srmist.edu.in
USER2_ID = "3595fede-71bf-4f70-9fb8-02bc4ed0dc61" # nr1951@srmist.edu.in

DESCRIPTION = """Objective: Implement the assigned sprint task for the Integrated Web Application for Coding Practice and Quiz Evaluation.

Deliverables:
• Functional coding practice environment
• Quiz evaluation module implementation
• Tested and reviewed code
• Updated documentation

Dependencies:
• Backend API
• Database schema
• Frontend interface components

Ensure testing and code review before marking the task complete."""

SPRINT_CONFIG = {
    "Sprint 1 – Project Setup & Core Infrastructure": {
        "start": "2025-12-15T09:00:00Z",
        "end": "2026-01-05T17:00:00Z",
        "priority": 1
    },
    "Sprint 2 – Core Application Features": {
        "start": "2026-01-06T09:00:00Z",
        "end": "2026-02-01T17:00:00Z",
        "priority": 3
    },
    "Sprint 3 – Integration & Advanced Features": {
        "start": "2026-02-02T09:00:00Z",
        "end": "2026-02-20T17:00:00Z",
        "priority": 5
    },
    "Sprint 4 – Testing, Deployment & Documentation": {
        "start": "2026-02-21T09:00:00Z",
        "end": "2026-03-05T17:00:00Z",
        "priority": 7
    }
}

CHECKLIST_ITEMS = [
    "Code implementation",
    "Unit testing",
    "Code review",
    "Documentation update"
]

def run_cmd(cmd):
    cmd_str = " ".join(cmd)
    print(f"Executing: {cmd_str}", flush=True)
    result = subprocess.run(cmd_str, capture_output=True, text=True, shell=True)
    if result.returncode != 0:
        print(f"Error: {result.stderr}", flush=True)
        return None
    else:
        print(f"Success.", flush=True)
        return result.stdout

def get_labels(title):
    t = title.lower()
    labels = []
    if any(k in t for k in ["database", "authentication", "backend", "api"]):
        labels.append("category1") # Backend
    if any(k in t for k in ["frontend", "ui", "dashboard"]):
        labels.append("category2") # Frontend
    if any(k in t for k in ["ai", "chatbot"]):
        labels.append("category3") # AI Integration
    if any(k in t for k in ["test", "performance", "integration"]):
        labels.append("category4") # Testing
    if any(k in t for k in ["deploy", "ci/cd", "cloud"]):
        labels.append("category5") # Deployment
    if any(k in t for k in ["documentation", "report"]):
        labels.append("category6") # Documentation
    return ",".join(labels)

def main():
    # STEP 7 - Labels
    print("\n--- STEP 7: Configure Planner labels ---", flush=True)
    label_cmd = [
        "m365", "planner", "plan", "set", "--id", PLAN_ID,
        "--category1", "Backend",
        "--category2", "Frontend",
        "--category3", "'AI Integration'",
        "--category4", "Testing",
        "--category5", "Deployment",
        "--category6", "Documentation"
    ]
    run_cmd(label_cmd)

    # Fetch Buckets
    print("\n--- Fetching Buckets ---", flush=True)
    buckets_json = run_cmd(["m365", "planner", "bucket", "list", "--planId", PLAN_ID, "--output", "json"])
    buckets = json.loads(buckets_json)
    bucket_map = {b["id"]: b["name"] for b in buckets}

    # Fetch Tasks
    print("\n--- Fetching Tasks ---", flush=True)
    tasks_json = run_cmd(["m365", "planner", "task", "list", "--planId", PLAN_ID, "--output", "json"])
    tasks = json.loads(tasks_json)

    print(f"\n--- STEP 4-11: Finalizing {len(tasks)} Tasks ---", flush=True)
    for i, task in enumerate(tasks):
        task_id = task["id"]
        bucket_id = task["bucketId"]
        title = task["title"]
        bucket_name = bucket_map.get(bucket_id, "")
        
        print(f"\n--- Processing Task {i+1}/{len(tasks)}: {title} ({task_id}) ---", flush=True)
        
        # Determine config based on bucket
        # Use exact bucket names from the list output
        config = SPRINT_CONFIG.get(bucket_name, {"start": "2025-12-15T09:00:00Z", "end": "2026-03-05T17:00:00Z", "priority": 5})
        
        # Determine Assignee
        assignee_id = USER1_ID if (i + 1) % 2 != 0 else USER2_ID
        
        # Determine Labels
        applied_labels = get_labels(title)
        
        # Update Task
        set_cmd = [
            "m365", "planner", "task", "set", "--id", task_id,
            "--startDateTime", config["start"],
            "--dueDateTime", config["end"],
            "--priority", str(config["priority"]),
            "--description", f'"{DESCRIPTION}"',
            "--percentComplete", "0"
        ]
        
        if applied_labels:
            set_cmd.extend(["--appliedCategories", applied_labels])
            
        run_cmd(set_cmd)
        
        # Assignment
        print(f"Attempting assignment to {assignee_id}...", flush=True)
        run_cmd(["m365", "planner", "task", "set", "--id", task_id, "--assignedToUserIds", assignee_id])

        # Checklist Cleanup & Add
        details_json = run_cmd(["m365", "planner", "task", "get", "--id", task_id, "--output", "json"])
        if details_json:
            details = json.loads(details_json)
            existing_checklist = details.get("checklist", {})
            
            # Remove all existing - using --force instead of --confirm
            for item_id in existing_checklist.keys():
                run_cmd(["m365", "planner", "task", "checklistitem", "remove", "--taskId", task_id, "--id", item_id, "--force"])
            
            # Add fresh 4 items
            for item in CHECKLIST_ITEMS:
                run_cmd(["m365", "planner", "task", "checklistitem", "add", "--taskId", task_id, "--title", f'"{item}"'])

    # STEP 12 - Initial Report
    print("\n--- STEP 12: Initial Report ---", flush=True)
    subprocess.run(["python", "c:/Users/nikhi/OneDrive/Desktop/Nikhil Major/planner_report.py"], shell=True)

    # STEP 13 - Complete All
    print("\n--- STEP 13: Marking every task as completed ---", flush=True)
    for task in tasks:
        run_cmd(["m365", "planner", "task", "set", "--id", task["id"], "--percentComplete", "100"])

    # STEP 14 - Final Report
    print("\n--- STEP 14: Final Completion Report ---", flush=True)
    subprocess.run(["python", "c:/Users/nikhi/OneDrive/Desktop/Nikhil Major/planner_report.py"], shell=True)

if __name__ == "__main__":
    main()
