# HIPAA-Guard 🔐

> **AI enforcement layer for healthcare code. Detect. Explain. Block. Fix.**

HIPAA-Guard is a 5-agent AI flow built on the GitLab Duo Agent Platform that automatically scans merge requests for HIPAA compliance violations, explains them with Claude-powered clinical and legal reasoning, auto-generates compliant fixes, verifies the fixes worked, and enforces merge policy — all before a single line of vulnerable code ships.

**Built for the GitLab AI Hackathon 2026 · Powered by GitLab Duo + Claude**

---

## The Problem

A developer at a health-tech startup writes this:

```python
logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}, Diagnosis: {patient.diagnosis}")
```

It passes code review. It passes tests. It ships.

Six months later — a HIPAA audit finds patient SSNs in plaintext log files. The fine is **$1.9 million**.

This happens every day at healthcare companies. Developers don't intend to violate HIPAA. They just don't have a safety net.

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
| **Direct PHI** | `logger.info(patient.name, patient.ssn)` | Explicit identifiers in logs = breach |
| **Combination Risk** | `zip + dob + gender` in API response | 87% of Americans identifiable from 3 fields (Sweeney Study) |
| **Inference Attacks** | Rare disease query + city filter | Rare condition + location = identifiable patient |
| **Third-Party Leaks** | PHI sent to Sentry without BAA | Unauthorized disclosure = HIPAA violation |

> **Why Claude?** Combination risk and inference attacks require reasoning about clinical context — not keyword matching. No regex tool can catch these. Claude can.

---

## What Judges Will See

### Comment 1 — Immediate summary

```
## 🔐 HIPAA-Guard Compliance Report

> 🚫 CRITICAL: 2 direct PHI leaks detected — merge blocked

Overall Risk:       CRITICAL 🔴
Compliance Score:   12/100
Merge Status:       🚫 BLOCKED
Estimated Exposure: High

Required Action:
1. Remove PHI from logging statements
2. Remove PHI from Sentry payload or obtain BAA
3. Apply Safe Harbor de-identification to API response
4. Review auto-fix MR → merge → re-trigger scan

Findings:
🔴 DIRECT_PHI     — process_patient.py:8  — SSN + name logged in plaintext
🔴 THIRD_PARTY    — process_patient.py:12 — diagnosis sent to Sentry without BAA
🟠 COMBINATION    — process_patient.py:18 — zip+dob+gender create re-identification risk

Not Flagged:
✅ get_patient_count() — no PHI in scope, returns aggregate only
```

### Comment 2 — Proof of resolution

```
✅ HIPAA-Guard Verification Complete

Previous Score: 12/100 → Current Score: 94/100
Critical Findings: 2 → 0
High Findings: 1 → 0
Status: Blocking violations resolved
Merge Recommendation: Ready for review
```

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

## Project Structure

```
krishnap0508/
├── agents/
│   └── hipaa-advisor.agent.yml     ← HIPAA-Guard Advisor chat agent
├── flows/
│   └── hipaa-guard.flow.yml        ← 5-agent enforcement flow
├── static/
│   └── hipaa-guard-logo.png        ← Project logo
├── process_patient.py              ← Demo file with PHI violations
├── app.py                          ← Sample healthcare app
├── requirements.txt
├── LICENSE
└── README.md
```

---

## HIPAA-Guard Advisor

A companion Claude-powered chat agent that explains findings in plain English.

Ask it anything:
- *"Why was this MR blocked?"*
- *"Is DOB always PHI?"*
- *"Do I need a BAA with Sentry?"*
- *"Why is this fix HIPAA-compliant?"*

Every answer includes: direct answer → 45 CFR citation → why it matters → safest action.

---

## Try It

**Trigger the flow** by mentioning it in any issue or MR:

```
@ai-hipaa-guard-gitlab-ai-hackathon please scan this code for HIPAA violations
```

**Test with vulnerable code:**

```python
# This will trigger CRITICAL findings
def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}
```

**Expected output:** CRITICAL severity, merge blocked, auto-fix MR created, verification proof posted.

---

## Why Claude Is Central

HIPAA compliance is a **reasoning problem**, not a pattern matching problem.

Claude powers every agent because:

1. **Combination risk detection** — Claude understands that `zip + DOB + gender` together identify 87% of Americans, even though no single field is PHI. Regex doesn't know this.

2. **Legal citation generation** — Every finding cites the exact 45 CFR section violated and explains the real-world consequence in plain English a developer can act on.

3. **HIPAA-compliant fix generation** — Claude generates fixes that are both technically correct and legally compliant — not just syntactically different. The fix satisfies the regulation.

4. **Honest verification** — The re-scan verifier uses `VERIFIED / PARTIAL / FAILED / BLOCKED_BY_MISSING_CONTEXT` statuses and never claims a violation is fixed without actually reading the fixed code.

---

## HIPAA Rules Checked

- 45 CFR 164.312(a)(1) — Access Control
- 45 CFR 164.312(a)(2)(iv) — Encryption and Decryption
- 45 CFR 164.312(b) — Audit Controls
- 45 CFR 164.312(e)(1) — Transmission Security
- 45 CFR 164.502(b) — Minimum Necessary Standard
- 45 CFR 164.514(b) — De-identification Methods (Safe Harbor + Expert Determination)
- 45 CFR 164.308(b)(1) — Business Associate Agreements
- HITECH §13402 — Breach Notification

---

## Built With

- **GitLab Duo Agent Platform** — flow orchestration and agent runtime
- **Claude (via GitLab Duo)** — AI reasoning engine for all 5 agents
- **GitLab API** — MR diff reading, commit creation, MR creation, label enforcement

---

## License

MIT — see [LICENSE](LICENSE)

---

*🔐 HIPAA-Guard — Built for the GitLab AI Hackathon 2026 by [krishnap0508](https://gitlab.com/krishnap0508)*
*Powered by GitLab Duo + Claude*