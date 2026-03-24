# HIPAA-Guard 🔐

> **AI enforcement layer for healthcare code. Detect. Explain. Block. Fix.**

HIPAA-Guard is a 5-agent AI flow built on the GitLab Duo Agent Platform that automatically scans merge requests for HIPAA compliance violations, explains them with compliance and code reasoning powered by Claude, auto-generates compliant fixes, verifies the fixes worked, and enforces merge policy — all before a single line of vulnerable code ships.

📹 **Demo Video:** [Watch on YouTube](#) <!-- replace with your link -->
🔗 **Project:** [gitlab.com/gitlab-ai-hackathon/participants/35372501](https://gitlab.com/gitlab-ai-hackathon/participants/35372501)

---

## The Problem

Healthcare developers handle sensitive patient data every day. A single careless line of code can expose thousands of records:

```python
logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
```

This logs a patient's name and Social Security Number into application logs — accessible to IT staff, developers, and support teams who should never see patient data. Under HIPAA, exposing patient records like this can result in significant regulatory fines and mandatory breach notifications.

This happens at healthcare companies regularly. Developers don't intend to violate HIPAA. They just don't have a safety net.

**HIPAA-Guard is that safety net.**

---

## How It Works

Mention `@ai-hipaa-guard-gitlab-ai-hackathon` on any GitLab issue or MR and 5 agents activate:

```
Agent 1: PHI Scanner        → reads actual MR diffs, detects 4 types of PHI risk
Agent 2: Risk Classifier    → classifies severity with exact 45 CFR citations
Agent 3: Fix Suggester      → generates compliant fixes, auto-opens a fix MR
Agent 4: Re-scan Verifier   → verifies fixes resolved the violations
Agent 5: Comment Poster     → posts full compliance report + enforces merge policy
```

**One trigger. Five agents. Complete enforcement loop.**

---

## What HIPAA-Guard Detects

Most compliance tools catch obvious PHI. HIPAA-Guard uses Claude to catch what others miss:

| Risk Type | Example | Why It Matters |
|---|---|---|
| **Direct PHI** | `logger.info(patient.name, patient.ssn)` | Explicit identifiers in logs = potential breach |
| **Combination Risk** | `zip + dob + gender` in API response | These three fields together can re-identify most individuals |
| **Inference Attacks** | Rare disease query + city filter | Rare condition + location = identifiable patient |
| **Third-Party Leaks** | PHI sent to Sentry without BAA | Unauthorized disclosure = HIPAA compliance risk |

> **Why Claude?** Combination risk and inference attacks require compliance and code reasoning — not keyword matching. No regex tool can catch these. Claude can.

---

## Sample Output

```
🔐 HIPAA-Guard Compliance Report

Executive Summary
MR !12 introduces three blocking HIPAA violations: CRITICAL SSN exposed in
unencrypted API responses, CRITICAL complete PHI set disclosure, and CRITICAL
re-identification triplet in bulk patient list. All violations auto-remediated
in fix MR !13.

Overall Risk:       CRITICAL 🔴
Compliance Score:   0/100 → 95/100 (after fix)
Merge Status:       🚫 BLOCKED (MR !12) / ✅ APPROVED (fix MR !13)
Auto-Fix Status:    Created — MR !13

CRITICAL  SSN Exposure — examples/level4_demo.py:15,26
Rule:     45 CFR §164.502(a), §164.312(a)(1)
Fix:      Remove SSN from API responses. Use patient_id references only.

CRITICAL  Complete PHI Set Disclosure — examples/level4_demo.py:14-18
Rule:     45 CFR §164.514(b), §164.312(e)(1)
Fix:      Redesign API to return only de-identified metadata.

CRITICAL  Re-identification Risk — examples/level4_demo.py:24-27
Rule:     45 CFR §164.514(b)(2) — Safe Harbor De-identification
Fix:      Remove direct identifiers. Implement Safe Harbor de-identification.

Verification
All three violations resolved in fix MR !13. Only compliance-related
lines changed. Business logic preserved. Score: 0/100 → 95/100.

Final Recommendation: DO NOT MERGE MR !12
                      Review and merge fix MR !13 instead.
```

See [OUTPUTS.md](OUTPUTS.md) for full demo screenshots.

---

## Architecture

```
MR opened / @mention in issue
          ↓
  ┌────────────────────────────────────────────┐
  │           HIPAA-Guard Flow                 │
  │                                            │
  │  1. PHI Scanner                            │
  │     ├── Reads actual MR diff               │
  │     ├── Extracts GitLab context metadata   │
  │     └── Detects 4 PHI risk types           │
  │                  ↓                         │
  │  2. Risk Classifier                        │
  │     ├── CRITICAL / HIGH / MEDIUM / LOW     │
  │     ├── Exact 45 CFR citations             │
  │     └── Compliance score 0-100             │
  │                  ↓                         │
  │  3. Fix Suggester                          │
  │     ├── Reads affected files               │
  │     ├── Generates minimal compliant fixes  │
  │     └── Auto-opens fix MR on new branch    │
  │                  ↓                         │
  │  4. Re-scan Verifier                       │
  │     ├── Reads fixed files                  │
  │     ├── Compares before vs after           │
  │     └── Produces proof of resolution       │
  │                  ↓                         │
  │  5. Comment Poster                         │
  │     ├── Posts full compliance report       │
  │     ├── Applies merge label                │
  │     └── CRITICAL → hipaa::blocked          │
  └────────────────────────────────────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for full diagrams.

---

## Merge Enforcement

Claude's risk classification directly controls GitLab merge policy:

| Severity | Label Applied | Developer Action |
|---|---|---|
| 🔴 CRITICAL | `hipaa::blocked` | Must fix before merge |
| 🟠 HIGH | `hipaa::review-required` | Security review required |
| 🟡 MEDIUM | `hipaa::warning` | Warning, allowed with acknowledgment |
| 🟢 LOW | `hipaa::approved` | Informational, safe to merge |
| ✅ CLEAN | `hipaa::clean` | No action needed |

---

## How to Test This Project

See [TESTING.md](TESTING.md) for full step-by-step instructions.

**Quick start — from a Merge Request:**

```
@ai-hipaa-guard-gitlab-ai-hackathon please scan merge request !<MR_NUMBER> in project 80354045 for HIPAA violations.
```

The `examples/` folder contains ready-made test files at every severity level:

| File | Expected Result |
|---|---|
| `examples/critical_demo.py` | 🔴 CRITICAL — merge blocked, auto-fix MR created |
| `examples/high_demo.py` | 🟠 HIGH — review required |
| `examples/medium_demo.py` | 🟡 MEDIUM — warning posted |
| `examples/low_demo.py` | 🟢 LOW — informational |
| `examples/clean_demo.py` | ✅ CLEAN — 100/100, approved |

---

## Project Structure

```
krishnap0508/
├── agents/
│   └── hipaa-advisor.agent.yml     ← HIPAA-Guard Advisor chat agent
├── flows/
│   └── hipaa-guard.flow.yml        ← 5-agent enforcement flow
├── examples/
│   ├── base_demo.py                ← Base healthcare code template
│   ├── critical_demo.py            ← Triggers CRITICAL findings + merge block
│   ├── high_demo.py                ← Triggers HIGH findings
│   ├── medium_demo.py              ← Triggers MEDIUM warning
│   ├── low_demo.py                 ← Triggers LOW informational
│   └── clean_demo.py               ← Passes with 100/100
├── outputs/
│   └── *.png                       ← 15 live demo screenshots
├── static/
│   └── hipaa-guard_logo.png        ← Project logo
├── app.py                          ← Local demo web application (Flask)
├── .ai-catalog-mapping.json        ← GitLab AI Catalog registration
├── requirements.txt
├── LICENSE
├── README.md
├── TESTING.md                      ← Step-by-step testing guide
├── ARCHITECTURE.md                 ← System architecture and flow diagrams
├── PROJECT_STRUCTURE.MD            ← Annotated file tree
└── OUTPUTS.md                      ← Live demo screenshots and results
```

---

## HIPAA-Guard Advisor

A companion Claude-powered chat agent that explains findings in plain English.

**Open GitLab Duo Chat → select HIPAA-Guard Advisor**

Ask it anything:
- *"Why was this MR blocked?"*
- *"Is DOB always PHI?"*
- *"Do I need a BAA with Sentry?"*
- *"Why is this fix HIPAA-compliant?"*

Every answer includes: direct answer → 45 CFR citation → why it matters → safest action.

---

## Why Claude Is Central

HIPAA compliance is a **reasoning problem**, not a pattern matching problem.

Claude powers every agent because:

1. **Combination risk detection** — Claude understands that `zip + DOB + gender` together can re-identify most individuals, even though no single field is PHI. Regex does not understand this.

2. **Legal citation generation** — Every finding cites the exact 45 CFR section and explains the compliance consequence in plain English a developer can act on.

3. **Compliant fix generation** — Claude generates fixes that are both technically correct and compliance-aligned — not just syntactically different.

4. **Honest verification** — The re-scan verifier uses `VERIFIED / PARTIAL / FAILED / BLOCKED_BY_MISSING_CONTEXT` statuses and never claims a violation is fixed without reading the fixed code.

---

## HIPAA Rules Checked

- 45 CFR 164.312(a)(1) — Access Control
- 45 CFR 164.312(a)(2)(iv) — Encryption and Decryption
- 45 CFR 164.312(b) — Audit Controls
- 45 CFR 164.312(e)(1) — Transmission Security
- 45 CFR 164.502(a) — Minimum Necessary Standard
- 45 CFR 164.502(e) — Disclosures to Business Associates
- 45 CFR 164.514(b) — De-identification Methods
- 45 CFR 164.308(b)(1) — Business Associate Agreements
- HITECH §13402 — Breach Notification

---

## Built With

- **GitLab Duo Agent Platform** — flow orchestration and agent runtime
- **Claude (via GitLab Duo)** — reasoning engine for all 5 agents
- **GitLab API** — MR diff reading, commit creation, MR creation, label enforcement
- **Flask** — local demo web application

---

## License

MIT — see [LICENSE](LICENSE)

---

*🔐 HIPAA-Guard — Built for the GitLab AI Hackathon 2026 by [krishnap0508](https://gitlab.com/krishnap0508)*
*Powered by GitLab Duo + Claude*