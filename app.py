from __future__ import annotations

from html import escape
from typing import List, Dict
from flask import Flask, request, render_template_string

app = Flask(__name__)


SAMPLE_VULNERABLE_CODE = """import requests
import logging

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}
"""


HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>HIPAA-Guard Demo</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {
      font-family: Arial, sans-serif;
      margin: 0;
      padding: 0;
      background: #f6f8fb;
      color: #1f2937;
    }
    .container {
      max-width: 1100px;
      margin: 40px auto;
      padding: 24px;
    }
    .hero {
      background: white;
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 6px 20px rgba(0,0,0,0.08);
      margin-bottom: 24px;
    }
    .grid {
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 24px;
    }
    .card {
      background: white;
      border-radius: 16px;
      padding: 22px;
      box-shadow: 0 6px 20px rgba(0,0,0,0.08);
    }
    h1, h2, h3 {
      margin-top: 0;
    }
    textarea {
      width: 100%;
      min-height: 360px;
      padding: 14px;
      border-radius: 12px;
      border: 1px solid #d1d5db;
      font-family: monospace;
      font-size: 14px;
      box-sizing: border-box;
      resize: vertical;
    }
    button {
      background: #6d28d9;
      color: white;
      border: none;
      border-radius: 10px;
      padding: 12px 18px;
      font-size: 15px;
      cursor: pointer;
      margin-top: 12px;
    }
    button:hover {
      opacity: 0.95;
    }
    .badge {
      display: inline-block;
      padding: 6px 10px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: bold;
      margin-right: 8px;
    }
    .critical { background: #fee2e2; color: #991b1b; }
    .high { background: #ffedd5; color: #9a3412; }
    .medium { background: #fef3c7; color: #92400e; }
    .clean { background: #dcfce7; color: #166534; }
    .finding {
      border: 1px solid #e5e7eb;
      border-radius: 12px;
      padding: 14px;
      margin-bottom: 12px;
      background: #fafafa;
    }
    pre {
      background: #111827;
      color: #f9fafb;
      padding: 14px;
      border-radius: 12px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }
    .muted {
      color: #6b7280;
      font-size: 14px;
    }
    ul {
      padding-left: 18px;
    }
    @media (max-width: 900px) {
      .grid {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="hero">
      <h1>HIPAA-Guard</h1>
      <p><strong>AI compliance reviewer for healthcare code in GitLab.</strong></p>
      <p class="muted">
        This lightweight demo page shows the kind of code-level risks HIPAA-Guard detects:
        direct PHI exposure, third-party disclosure, and re-identification risk.
      </p>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Paste Code to Scan</h2>
        <form method="post">
          <textarea name="code">{{ code }}</textarea>
          <br>
          <button type="submit">Run Demo Scan</button>
        </form>
      </div>

      <div class="card">
        <h2>What HIPAA-Guard Does</h2>
        <ul>
          <li>Scans merge request code for PHI risk</li>
          <li>Explains why a pattern is risky</li>
          <li>Suggests safer remediation</li>
          <li>Blocks unsafe merges</li>
          <li>Supports auto-fix and verification workflows</li>
        </ul>
        <p class="muted">
          This demo app is only a companion UI. The real workflow runs through your GitLab agent + flow.
        </p>
      </div>
    </div>

    {% if scanned %}
    <div class="card" style="margin-top: 24px;">
      <h2>Demo Scan Result</h2>

      {% if findings %}
        <p>
          <span class="badge {{ overall_class }}">{{ overall_label }}</span>
          <strong>Findings:</strong> {{ findings|length }}
        </p>

        {% for item in findings %}
        <div class="finding">
          <h3>{{ item.title }}</h3>
          <p><strong>Risk:</strong> {{ item.risk }}</p>
          <p><strong>Why it matters:</strong> {{ item.reason }}</p>
          <p><strong>Safer action:</strong> {{ item.fix }}</p>
        </div>
        {% endfor %}
      {% else %}
        <p><span class="badge clean">CLEAN</span> No obvious demo violations detected.</p>
      {% endif %}
    </div>
    {% endif %}
  </div>
</body>
</html>
"""


def run_demo_scan(code: str) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    lower_code = code.lower()

    if "ssn" in lower_code or ("logger.info" in lower_code and "patient.name" in lower_code):
        findings.append(
            {
                "title": "Direct PHI in logs",
                "risk": "CRITICAL",
                "reason": "Logging patient names, SSNs, or similar identifiers can expose PHI to developers, operators, and logging systems.",
                "fix": "Log only internal non-PHI references such as event type or a safe internal ID.",
            }
        )

    if "sentry" in lower_code and any(token in lower_code for token in ["diagnosis", "dob", "patient_id"]):
        findings.append(
            {
                "title": "Third-party disclosure risk",
                "risk": "CRITICAL",
                "reason": "Sending identifiers or patient-related attributes to third-party telemetry tools can create HIPAA risk without the right controls and contracts.",
                "fix": "Send only neutral event metadata, or document a compliant BAA-backed workflow with PHI scrubbing.",
            }
        )

    if '"zip"' in lower_code and ('"dob"' in lower_code or "date_of_birth" in lower_code or '"gender"' in lower_code):
        findings.append(
            {
                "title": "Re-identification / combination risk",
                "risk": "HIGH",
                "reason": "Quasi-identifiers like ZIP code, DOB, and gender can identify individuals when combined.",
                "fix": "Suppress or generalize these fields, for example age range instead of DOB and coarse region instead of ZIP.",
            }
        )

    return findings


@app.route("/", methods=["GET", "POST"])
def index():
    code = SAMPLE_VULNERABLE_CODE
    scanned = False
    findings: List[Dict[str, str]] = []

    if request.method == "POST":
        code = request.form.get("code", "")
        scanned = True
        findings = run_demo_scan(code)

    overall_label = "CLEAN"
    overall_class = "clean"

    if findings:
        if any(item["risk"] == "CRITICAL" for item in findings):
            overall_label = "CRITICAL"
            overall_class = "critical"
        elif any(item["risk"] == "HIGH" for item in findings):
            overall_label = "HIGH"
            overall_class = "high"
        else:
            overall_label = "MEDIUM"
            overall_class = "medium"

    return render_template_string(
        HTML_TEMPLATE,
        code=escape(code),
        scanned=scanned,
        findings=findings,
        overall_label=overall_label,
        overall_class=overall_class,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)