# HIPAA-Guard

HIPAA-Guard is an AI compliance reviewer for healthcare-related code in GitLab. It detects HIPAA risk in merge requests, explains why the code is risky, recommends safer remediation, verifies whether fixes actually worked, and helps prevent unsafe code from being merged.

## Overview

Healthcare developers can unintentionally introduce risky code patterns such as:
- direct PHI in logs
- PHI sent to third-party observability tools
- quasi-identifiers that enable re-identification
- incomplete “fixes” that still leave compliance gaps

HIPAA-Guard acts like an AI enforcement layer inside the GitLab merge request workflow:
- scans MR diffs
- classifies severity
- explains findings in developer-friendly language
- proposes or creates remediations
- verifies the fix
- posts a final compliance report back to the merge request

## Why It Helps Developers

HIPAA-Guard helps developers catch, understand, and fix risky healthcare code before it reaches production or compliance review.

For developers, that means:
- less guesswork around HIPAA-sensitive code
- earlier feedback directly in merge requests
- faster remediation with code-level guidance
- fewer late-stage review surprises
- safer defaults for healthcare software delivery

## Core Workflow

HIPAA-Guard follows this flow:

1. **Scan**
   - reads the merge request diff
   - detects direct PHI, third-party disclosure, inference risk, and re-identification risk

2. **Classify**
   - assigns severity
   - maps findings to HIPAA/HITECH citations
   - determines whether merge should be blocked

3. **Fix**
   - proposes minimal code changes for critical and high-risk findings
   - can create an auto-fix branch and remediation MR when context is sufficient

4. **Verify**
   - re-reads the changed code
   - checks whether the risk is actually resolved
   - prevents incomplete fixes from being accepted

5. **Report**
   - posts a structured final compliance report
   - supports safer merge decisions

## Project Structure

```text
agents/
  hipaa-advisor.agent.yml

flows/
  hipaa-guard.flow.yml

docs/
  architecture.md
  demo-script.md

examples/
  vulnerable_process_patient.py
  fixed_process_patient.py

static/
  hipaa-guard_logoi.png

app.py
requirements.txt
.gitlab-ci.yml
.gitignore
README.md