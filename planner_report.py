
import subprocess
import json

PLAN_ID = "bBSwgMB7WkmTSo2Nmc3pBckAEvAH"

BUCKETS = {
    "QfEaSYTVi0WCY-1V7lYTK8kAJUis": "Sprint 1",
    "rxmAXqO7kEK1UwIjlYs3Y8kADMWC": "Sprint 2",
    "TQvcj91L0EqZ0HfLNreeAskABfNj": "Sprint 3",
    "o8UAHCJ2YUCsJDVWyaB-EMkAMRSi": "Sprint 4"
}

def run_cmd(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    return result.stdout

def main():
    print("Project Progress Report: Digital Learning Assessment System\n")
    
    tasks_json = run_cmd(["m365", "planner", "task" ,"list", "--planId", PLAN_ID, "--output", "json"])
    try:
        tasks = json.loads(tasks_json)
    except:
        print("Error fetching tasks.")
        return

    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.get("percentComplete") == 100])
    in_progress = len([t for t in tasks if 0 < t.get("percentComplete", 0) < 100])
    not_started = len([t for t in tasks if t.get("percentComplete", 0) == 0])

    print(f"Overall Status:")
    print(f"- Total Tasks: {total_tasks}")
    print(f"- Completed: {completed_tasks}")
    print(f"- In Progress: {in_progress}")
    print(f"- Not Started: {not_started}")
    print(f"- Overall Completion: {(completed_tasks / total_tasks * 100) if total_tasks > 0 else 0:.1f}%\n")

    print(f"Sprint Breakdown:")
    for b_id, b_name in BUCKETS.items():
        s_tasks = [t for t in tasks if t["bucketId"] == b_id]
        total = len(s_tasks)
        done = len([t for t in s_tasks if t.get("percentComplete") == 100])
        pct = (done / total * 100) if total > 0 else 0
        print(f"- {b_name}: {done}/{total} completed ({pct:.1f}%)")

if __name__ == "__main__":
    main()
