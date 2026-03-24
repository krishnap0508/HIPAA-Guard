# HIPAA-Guard Architecture

## System Overview

HIPAA-Guard is a 5-agent AI enforcement flow built on the GitLab Duo Agent Platform. Each agent has a single responsibility and passes structured output to the next agent in the chain.

```
Developer opens MR / mentions @ai-hipaa-guard-gitlab-ai-hackathon
                          │
                          ▼
            ┌─────────────────────────┐
            │      GitLab Duo         │
            │   Agent Platform        │
            │                         │
            │  Triggers HIPAA-Guard   │
            │       Flow              │
            └────────────┬────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                     HIPAA-Guard Flow                           │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Agent 1: PHI Scanner                                   │  │
│  │                                                         │  │
│  │  Tools: list_merge_request_diffs                        │  │
│  │         get_merge_request                               │  │
│  │         get_issue                                       │  │
│  │                                                         │  │
│  │  Input:  goal (trigger context)                         │  │
│  │  Output: context_metadata + findings + clean_files      │  │
│  │                                                         │  │
│  │  Detects:                                               │  │
│  │  - Direct PHI (names, SSNs, DOBs in code)               │  │
│  │  - Combination Risk (ZIP + DOB + gender)                │  │
│  │  - Inference Attacks (rare disease + location)          │  │
│  │  - Third-Party Leaks (Sentry, Mixpanel without BAA)     │  │
│  └──────────────────────────┬──────────────────────────────┘  │
│                             │ scanner_output                   │
│                             ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Agent 2: Risk Classifier                               │  │
│  │                                                         │  │
│  │  Tools: none (reasoning only)                           │  │
│  │                                                         │  │
│  │  Input:  scanner_output                                 │  │
│  │  Output: classified_findings + overall severity         │  │
│  │                                                         │  │
│  │  Produces:                                              │  │
│  │  - CRITICAL / HIGH / MEDIUM / LOW / CLEAN               │  │
│  │  - Exact 45 CFR citations per finding                   │  │
│  │  - Compliance score 0-100                               │  │
│  │  - should_block_merge: true/false                       │  │
│  └──────────────────────────┬──────────────────────────────┘  │
│                             │ risk_classification              │
│                             ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Agent 3: Fix Suggester                                 │  │
│  │                                                         │  │
│  │  Tools: get_repository_file                             │  │
│  │         create_commit                                   │  │
│  │         create_merge_request                            │  │
│  │                                                         │  │
│  │  Input:  scanner_output + risk_classification           │  │
│  │  Output: fix_status + fix_mr_reference                  │  │
│  │                                                         │  │
│  │  Actions:                                               │  │
│  │  - Reads affected files (exact paths only)              │  │
│  │  - Generates minimal compliant fixes                    │  │
│  │  - Commits fixes to duo/fix/hipaa-guard-{mr_iid}        │  │
│  │  - Opens auto-fix Merge Request                         │  │
│  └──────────────────────────┬──────────────────────────────┘  │
│                             │ fix_status                       │
│                             ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Agent 4: Re-scan Verifier                              │  │
│  │                                                         │  │
│  │  Tools: list_merge_request_diffs                        │  │
│  │         get_merge_request                               │  │
│  │         get_repository_file                             │  │
│  │                                                         │  │
│  │  Input:  scanner_output + risk_classification           │  │
│  │          + fix_status                                   │  │
│  │  Output: verification + compliance delta                │  │
│  │                                                         │  │
│  │  Produces:                                              │  │
│  │  - VERIFIED / PARTIAL / FAILED / BLOCKED_BY_MISSING_CTX │  │
│  │  - Score before vs after (e.g. 0/100 → 95/100)         │  │
│  │  - Proof that only compliance lines changed             │  │
│  └──────────────────────────┬──────────────────────────────┘  │
│                             │ verification                     │
│                             ▼                                  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  Agent 5: Comment Poster                                │  │
│  │                                                         │  │
│  │  Tools: create_merge_request_note                       │  │
│  │         create_issue_note                               │  │
│  │         update_merge_request                            │  │
│  │                                                         │  │
│  │  Input:  all previous agent outputs                     │  │
│  │  Output: posted compliance report + merge label         │  │
│  │                                                         │  │
│  │  Actions:                                               │  │
│  │  - Posts full compliance report to MR/issue             │  │
│  │  - Applies merge label:                                 │  │
│  │    CRITICAL → hipaa::blocked                            │  │
│  │    HIGH     → hipaa::review-required                    │  │
│  │    MEDIUM   → hipaa::warning                            │  │
│  │    LOW      → hipaa::approved                           │  │
│  │    CLEAN    → hipaa::clean                              │  │
│  └─────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

---

## Context Metadata Flow

Every agent passes a structured context block to the next agent. This prevents path guessing and ensures write actions only happen when valid GitLab context exists.

```
context_metadata:
  project_id:      80354045
  mr_iid:          11
  source_branch:   demo/final-clean-run
  target_branch:   main
  trigger_type:    merge_request
  changed_files:   [examples/level4_demo.py]
  scan_mode:       REAL_DIFF
```

---

## Merge Policy Enforcement

```
Claude Risk Classification
          │
          ├── CRITICAL ──► label: hipaa::blocked
          │                merge: 🚫 BLOCKED
          │
          ├── HIGH ────►  label: hipaa::review-required
          │                merge: ⚠️ REVIEW REQUIRED
          │
          ├── MEDIUM ──►  label: hipaa::warning
          │                merge: 🟡 WARNING
          │
          ├── LOW ──────► label: hipaa::approved
          │                merge: ✅ APPROVED
          │
          └── CLEAN ───► label: hipaa::clean
                          merge: ✅ CLEAN
```

---

## Auto-Fix Flow

```
CRITICAL/HIGH findings detected
          │
          ▼
Fix Suggester reads exact file paths from scanner
          │
          ▼
Generates minimal compliant fixes
(only compliance-related lines changed)
          │
          ▼
create_commit → branch: duo/fix/hipaa-guard-{mr_iid}
          │
          ▼
create_merge_request → "HIPAA-Guard Auto-Fix: PHI violations resolved"
          │
          ▼
Re-scan Verifier reads fixed files
          │
          ├── VERIFIED ──► Score delta posted (e.g. 0/100 → 95/100)
          │
          ├── PARTIAL ───► Partial fix confirmed, remaining issues listed
          │
          └── FAILED ────► Manual fix instructions provided
```

---

## HIPAA-Guard Advisor

A separate companion agent for developer Q&A.

```
Developer question
          │
          ▼
HIPAA-Guard Advisor (GitLab Duo Chat)
          │
          ▼
Claude reasons about HIPAA context
          │
          ▼
Structured response:
  1. Direct answer (plain English)
  2. Exact 45 CFR citation
  3. Why it matters in practice
  4. Safest developer action
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Agent Runtime | GitLab Duo Agent Platform |
| AI Reasoning | Claude via GitLab AI Gateway |
| MR Reading | GitLab API — list_merge_request_diffs |
| Auto-Fix | GitLab API — create_commit, create_merge_request |
| Reporting | GitLab API — create_merge_request_note |
| Policy Enforcement | GitLab API — update_merge_request |
| Local Demo | Python / Flask |