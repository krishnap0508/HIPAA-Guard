# Testing HIPAA-Guard

This guide explains how to trigger and test HIPAA-Guard in GitLab.

---

## Prerequisites

- Access to the GitLab project: [gitlab-ai-hackathon/participants/35372501](https://gitlab.com/gitlab-ai-hackathon/participants/35372501)
- HIPAA-Guard flow enabled in the project (already done)

---

## Option 1 — Test from a Merge Request (Recommended)

This is the most realistic test — it scans actual code changes.

### Step 1 — Create a branch with vulnerable code

```bash
git clone https://gitlab.com/gitlab-ai-hackathon/participants/35372501.git
cd 35372501
git checkout main
git pull origin main
git checkout -b test/hipaa-scan
```

### Step 2 — Add a test file

Copy any file from the `examples/` folder or create your own:

```python
# test_patient.py
import logging
import requests

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}
```

### Step 3 — Push and open MR

```bash
git add test_patient.py
git commit -m "test: add vulnerable code for HIPAA-Guard scan"
git push origin test/hipaa-scan
```

Open the MR link GitLab gives you in the terminal output.

### Step 4 — Trigger HIPAA-Guard

In the MR comment box, post **exactly once** — replace `<MR_NUMBER>` with your actual MR number (visible in the MR title, e.g. `!12`):

```
@ai-hipaa-guard-gitlab-ai-hackathon please scan merge request !<MR_NUMBER> in project 80354045 for HIPAA violations.
```

Example:
```
@ai-hipaa-guard-gitlab-ai-hackathon please scan merge request !12 in project 80354045 for HIPAA violations.
```

**Do not post this comment more than once** — each mention triggers a full scan.

### Step 5 — Watch the results

HIPAA-Guard will:
1. Scan the MR diff
2. Detect violations
3. Block the merge with label `hipaa::blocked`
4. Create an auto-fix MR
5. Post a full compliance report

---

## Option 2 — Test from an Issue

Useful for testing without creating a branch.

1. Go to **Plan → Issues → New Issue**
2. Title: `HIPAA-Guard test scan`
3. Create the issue
4. In a comment, paste any code and mention HIPAA-Guard with the project ID:

```
@ai-hipaa-guard-gitlab-ai-hackathon please scan this code for HIPAA violations in project 80354045

def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}
```

---

## Test Cases

Use files from the `examples/` folder to test different severity levels:

| File | Expected Result | Score |
|---|---|---|
| `examples/critical_demo.py` | 🔴 CRITICAL — merge blocked, auto-fix MR created | 0/100 |
| `examples/high_demo.py` | 🟠 HIGH — review required | ~40/100 |
| `examples/medium_demo.py` | 🟡 MEDIUM — warning posted | ~70/100 |
| `examples/low_demo.py` | 🟢 LOW — informational note | ~90/100 |
| `examples/clean_demo.py` | ✅ CLEAN — approved | 100/100 |

---

## Test the HIPAA-Guard Advisor

1. Go to any page in your GitLab project
2. Click the **GitLab Duo** icon (top right)
3. Make sure **Agentic toggle is ON**
4. Select **HIPAA-Guard Advisor** from the dropdown
5. Ask a question:

```
Why was my MR blocked?
Is date of birth always PHI?
Do I need a BAA with Sentry?
```

---

## Run the Local Demo App

```bash
cd 35372501
python3 -m venv venv
source venv/bin/activate
pip install flask
python3 app.py
```

Open `http://localhost:5001` — paste any code and see an instant compliance report.

---

## Monitoring Flow Progress

After triggering HIPAA-Guard, monitor progress at:

**Automate → Sessions** in your GitLab project

Each agent logs its actions in real time.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| Flow not triggering | Check HIPAA-Guard is enabled: Automate → Flows |
| MR diff unavailable | Resolve merge conflicts before scanning |
| Agent not in Duo Chat | Enable via Explore → AI Catalog → Agents |
| Duplicate reports | Only mention `@ai-hipaa-guard` once per scan |