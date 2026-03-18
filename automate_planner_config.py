
import subprocess
import json
import os
import sys

# Configuration
PLAN_ID = "bBSwgMB7WkmTSo2Nmc3pBckAEvAH"
USER1_ID = "dd149eea-e962-426f-a928-7eced6d2043a" # cr9705@srmist.edu.in
USER2_ID = "3595fede-71bf-4f70-9fb8-02bc4ed0dc61" # nr1951@srmist.edu.in
START_DATE = "2025-12-15T09:00:00Z"
DUE_DATE = "2026-03-05T17:00:00Z"
DESCRIPTION = "Complete implementation according to sprint goals and ensure testing before merge."

# Bucket to Priority mapping
BUCKET_PRIORITY = {
    "QfEaSYTVi0WCY-1V7lYTK8kAJUis": 1, # Sprint 1
    "rxmAXqO7kEK1UwIjlYs3Y8kADMWC": 3, # Sprint 2
    "TQvcj91L0EqZ0HfLNreeAskABfNj": 5, # Sprint 3
    "o8UAHCJ2YUCsJDVWyaB-EMkAMRSi": 7  # Sprint 4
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

def main():
    print("Fetching tasks...", flush=True)
    tasks_json = run_cmd(["m365", "planner", "task" ,"list", "--planId", PLAN_ID, "--output", "json"])
    if not tasks_json: return
    try:
        tasks = json.loads(tasks_json)
    except Exception as e:
        print(f"Failed to parse tasks: {e}", flush=True)
        return

    print(f"Found {len(tasks)} tasks. Processing...", flush=True)

    for i, task in enumerate(tasks):
        task_id = task["id"]
        bucket_id = task["bucketId"]
        title = task["title"]
        
        print(f"\n--- Processing Task {i+1}/{len(tasks)}: {title} ({task_id}) ---", flush=True)
        
        # 1. Fetch details for checklist check
        details_json = run_cmd(["m365", "planner", "task", "get", "--id", task_id, "--output", "json"])
        if not details_json: continue
        try:
            details = json.loads(details_json)
        except: continue

        priority = BUCKET_PRIORITY.get(bucket_id, 5)
        assignee_id = USER1_ID if (i + 1) % 2 != 0 else USER2_ID
        
        # 2. Update task fields (Dates, Priority, Description)
        # We split assignment from fields so field update works even if assignment fails
        field_cmd = [
            "m365", "planner", "task", "set",
            "--id", task_id,
            "--startDateTime", START_DATE,
            "--dueDateTime", DUE_DATE,
            "--priority", str(priority),
            "--description", f'"{DESCRIPTION}"'
        ]
        run_cmd(field_cmd)
        
        # 3. Try to Assign
        print(f"Attempting to assign to {assignee_id}...", flush=True)
        assign_cmd = [
            "m365", "planner", "task", "set",
            "--id", task_id,
            "--assignedToUserIds", assignee_id
        ]
        res = run_cmd(assign_cmd)
        if not res:
            print(f"Assignment to {assignee_id} failed. Skipping assignment for this task.", flush=True)

        # 4. Handle Checklist items
        existing_checklists = details.get("checklist", {})
        existing_titles = [str(item.get("title", "")).strip('"') for item in existing_checklists.values()]
        
        for item in CHECKLIST_ITEMS:
            if item in existing_titles:
                print(f"Checklist item '{item}' already exists. Skipping.")
            else:
                checklist_cmd = [
                    "m365", "planner", "task", "checklistitem", "add",
                    "--taskId", task_id,
                    "--title", f'"{item}"'
                ]
                run_cmd(checklist_cmd)

    print("\nTask configuration complete.", flush=True)

if __name__ == "__main__":
    main()
