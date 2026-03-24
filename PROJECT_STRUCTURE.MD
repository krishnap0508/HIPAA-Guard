# Project Structure

```
35372501/
├── agents/
│   └── hipaa-advisor.agent.yml
├── examples/
│   ├── base_demo.py
│   ├── clean_demo.py
│   ├── critical_demo.py
│   ├── high_demo.py
│   ├── low_demo.py
│   └── medium_demo.py
├── flows/
│   └── hipaa-guard.flow.yml
├── outputs/
│   ├── 01_flow_triggered.png
│   ├── 02_agent_session.png
│   ├── 03_agent_reasoning.png
│   ├── 04_autofix_commit.png
│   ├── 05_compliance_report.png
│   ├── 06_top_findings.png
│   ├── 07_verification.png
│   ├── 08_full_mr_view.png
│   ├── 09_advisor_agent.png
│   ├── 10_advisor_explaining.png
│   ├── 11_autofix_mr_description.png
│   ├── 12_autofix_mr_ready.png
│   ├── 13_local_app_landing.png
│   ├── 14_local_app_scan.png
│   └── 15_local_app_findings.png
├── static/
│   └── hipaa-guard_logo.png
├── .ai-catalog-mapping.json
├── .gitignore
├── app.py
├── ARCHITECTURE.md
├── LICENSE
├── OUTPUT.md
├── PROJECT_STRUCTURE.MD
├── README.md
├── requirements.txt
└── TESTING.md
```

---

## File Descriptions

### agents/hipaa-advisor.agent.yml
Claude-powered chat agent available in GitLab Duo Chat sidebar. Answers developer questions about PHI findings, merge blocks, and HIPAA regulations in plain English with exact 45 CFR citations.

### flows/hipaa-guard.flow.yml
The core of the project. Defines 5 agents, their tools, prompts, and how they chain together. Triggered by mentioning `@ai-hipaa-guard-gitlab-ai-hackathon` in any MR or issue.

### examples/
Ready-made test files at every severity level. Use these to trigger live scans.

| File | Expected Result |
|---|---|
| `base_demo.py` | Base healthcare code template |
| `critical_demo.py` | CRITICAL — merge blocked, auto-fix MR created |
| `high_demo.py` | HIGH — review required |
| `medium_demo.py` | MEDIUM — warning posted |
| `low_demo.py` | LOW — informational note |
| `clean_demo.py` | CLEAN — 100/100, approved |

### outputs/
15 screenshots showing real HIPAA-Guard output from a live scan on MR !12. Documents the full enforcement loop from trigger to verified fix. See [OUTPUT.md](OUTPUT.md) for full descriptions.

### app.py
Standalone Flask web application for local demos. Run with `python3 app.py` and open `http://localhost:5001`.

### ARCHITECTURE.md
Full system architecture with ASCII diagrams showing the 5-agent flow, context metadata passing, merge policy enforcement, and auto-fix workflow.

### TESTING.md
Step-by-step guide for triggering and testing HIPAA-Guard in GitLab.

### OUTPUT.md
Full walkthrough of the 15 demo screenshots in flow order.