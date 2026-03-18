
import pandas as pd

# Data for the 4-sprint plan based on "Digital Learning Assessment System"
tasks = [
    # Sprint 1 – Project Setup & Core Infrastructure
    ["Initialize Git repository and project structure", "Sprint 1 – Project Setup & Core Infrastructure", "Urgent", "Setup Git, folder structure, and base configuration.", "", "2026-03-09", "2026-03-10", "Create repo; Define folder structure; Add .gitignore"],
    ["Setup Backend Framework (Node.js/Django)", "Sprint 1 – Project Setup & Core Infrastructure", "Urgent", "Initialize the backend environment and core dependencies.", "", "2026-03-10", "2026-03-12", "Init framework; Install libraries; Setup base entry point"],
    ["Design and setup Database Schema", "Sprint 1 – Project Setup & Core Infrastructure", "High", "Create ER diagram and initialize database tables.", "", "2026-03-12", "2026-03-14", "Design Users/Questions/Scores; Migration scripts; DB connection"],
    ["Configure Authentication and Authorization", "Sprint 1 – Project Setup & Core Infrastructure", "High", "Implement secure login/registration and RBAC.", "", "2026-03-14", "2026-03-16", "JWT/OAuth setup; User roles; Protected routes"],
    ["Initialize Frontend with UI component library", "Sprint 1 – Project Setup & Core Infrastructure", "Medium", "Setup React/Vue and install UI kits like Material UI/Tailwind.", "", "2026-03-16", "2026-03-18", "Frontend init; Component library; Theme config"],
    ["Setup CI/CD Pipeline for automated builds", "Sprint 1 – Project Setup & Core Infrastructure", "Medium", "Configure GitHub Actions or GitLab CI for testing and builds.", "", "2026-03-18", "2026-03-20", "Build script; Test workflow; Deployment trigger"],

    # Sprint 2 – Core Application Features
    ["Implement User Registration and Login", "Sprint 2 – Core Application Features", "Urgent", "Build frontend UI and backend logic for user accounts.", "", "2026-03-23", "2026-03-25", "Auth forms; API integration; Session management"],
    ["Build Student Dashboard UI", "Sprint 2 – Core Application Features", "High", "Main landing page for students with status overviews.", "", "2026-03-25", "2026-03-27", "Stat cards; Recent activity; Navigation sidebar"],
    ["Develop Coding Problem View with Code Editor", "Sprint 2 – Core Application Features", "Urgent", "Integrate Monaco/Ace editor for problem-solving.", "", "2026-03-27", "2026-03-31", "Editor embedding; Language selector; Syntax highlighting"],
    ["Implement Quiz Module for MCQs", "Sprint 2 – Core Application Features", "High", "Feature for multiple-choice and fill-in-the-blank assessments.", "", "2026-03-31", "2026-04-02", "Quiz logic; Question rendering; Timer logic"],
    ["Setup Code Execution Engine using Docker Sandbox", "Sprint 2 – Core Application Features", "Urgent", "Backend service to safely run and evaluate code.", "", "2026-04-02", "2026-04-04", "Docker image; Execution API; Resource limits"],
    ["Implement Auto-grading and score calculation", "Sprint 2 – Core Application Features", "High", "Algorithm to verify outputs and award points.", "", "2026-04-04", "2026-04-06", "Test case runner; Score calculation; Persist scores"],

    # Sprint 3 – Integration & Advanced Features
    ["Integrate AI Chatbot Assistant for students", "Sprint 3 – Integration & Advanced Features", "High", "AI helper for coding hints and general assistance.", "", "2026-04-09", "2026-04-12", "API connection (Gemini/OpenAI); Chat UI; Contextual hints"],
    ["Implement Leaderboard for performance ranking", "Sprint 3 – Integration & Advanced Features", "Medium", "Show student standings based on assessment results.", "", "2026-04-12", "2026-04-14", "Ranking logic; Leaderboard UI; Filter by class/global"],
    ["Create Progress Analytics Visualization", "Sprint 3 – Integration & Advanced Features", "Medium", "Visual charts to show student performance trends.", "", "2026-04-14", "2026-04-16", "Data aggregation; Chart.js/D3 integration; Trend reports"],
    ["Build Admin Panel for question management", "Sprint 3 – Integration & Advanced Features", "High", "Interface for instructors to add/remove assessment questions.", "", "2026-04-16", "2026-04-18", "CRUD for questions; Batch upload; Test case editor"],
    ["Integrate all microservices with API Gateway", "Sprint 3 – Integration & Advanced Features", "High", "Final orchestration of system components.", "", "2026-04-18", "2026-04-20", "Routing; Load balancing; Aggregated logs"],

    # Sprint 4 – Testing, Deployment & Documentation
    ["Write Unit and Integration Tests", "Sprint 4 – Testing, Deployment & Documentation", "High", "Ensure code reliability across all modules.", "", "2026-04-23", "2026-04-25", "backend tests; frontend tests; API tests"],
    ["Conduct Performance and Security testing", "Sprint 4 – Testing, Deployment & Documentation", "Urgent", "Assess system under load and check for vulnerabilities.", "", "2026-04-25", "2026-04-27", "Load test; Pentest; XSS/SQLi audit"],
    ["Deploy application to Cloud (Azure/AWS)", "Sprint 4 – Testing, Deployment & Documentation", "Urgent", "Finalize production hosting and environment.", "", "2026-04-27", "2026-04-29", "Prod config; DNS setup; SSL certs"],
    ["Create technical and user documentation", "Sprint 4 – Testing, Deployment & Documentation", "Medium", "Help guides and API docs for users and developers.", "", "2026-04-29", "2026-05-01", "User manual; API swagger; README update"],
    ["Final Bug Fixing and UX Polish", "Sprint 4 – Testing, Deployment & Documentation", "High", "Address feedback and refine UI transitions.", "", "2026-05-01", "2026-05-03", "Bug triage; Visual polish; Final sign-off"]
]

columns = ["Task Name", "Bucket", "Priority", "Description", "Assigned To", "Start Date", "Due Date", "Checklist"]

df = pd.DataFrame(tasks, columns=columns)

# Write to Excel
df.to_excel("Sprint_Plan.xlsx", index=False)
print("File 'Sprint_Plan.xlsx' has been successfully generated with the requested sprint plan.")

