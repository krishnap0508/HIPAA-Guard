from __future__ import annotations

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
<html lang="en" data-theme="dark">
<head>
  <meta charset="utf-8">
  <title>HIPAA-Guard Demo</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {
      --bg: #0b1020;
      --panel: #131a2d;
      --panel-2: #1a2338;
      --text: #edf2ff;
      --muted: #9fb0d1;
      --border: #2a3550;
      --accent: #8b5cf6;
      --accent-2: #a78bfa;
      --good-bg: rgba(34, 197, 94, 0.14);
      --good-text: #86efac;
      --warn-bg: rgba(245, 158, 11, 0.14);
      --warn-text: #fcd34d;
      --bad-bg: rgba(239, 68, 68, 0.14);
      --bad-text: #fca5a5;
      --shadow: 0 12px 40px rgba(0, 0, 0, 0.28);
      --code-bg: #0a0f1d;
      --textarea-bg: #0d1426;
    }

    html[data-theme="light"] {
      --bg: #f4f7fb;
      --panel: #ffffff;
      --panel-2: #f8fafc;
      --text: #111827;
      --muted: #5b6475;
      --border: #d8e0ec;
      --accent: #6d28d9;
      --accent-2: #8b5cf6;
      --good-bg: rgba(34, 197, 94, 0.12);
      --good-text: #15803d;
      --warn-bg: rgba(245, 158, 11, 0.12);
      --warn-text: #b45309;
      --bad-bg: rgba(239, 68, 68, 0.12);
      --bad-text: #b91c1c;
      --shadow: 0 12px 34px rgba(20, 31, 61, 0.10);
      --code-bg: #eef2f7;
      --textarea-bg: #ffffff;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      font-family: Inter, Arial, sans-serif;
      background:
        radial-gradient(circle at top left, rgba(139, 92, 246, 0.16), transparent 28%),
        radial-gradient(circle at top right, rgba(59, 130, 246, 0.14), transparent 24%),
        var(--bg);
      color: var(--text);
      min-height: 100vh;
    }

    .container {
      max-width: 1280px;
      margin: 0 auto;
      padding: 28px;
    }

    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 22px;
      gap: 16px;
      flex-wrap: wrap;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .brand-logo {
      width: 76px;
      height: 76px;
      object-fit: contain;
      border-radius: 16px;
      box-shadow: var(--shadow);
      background: transparent;
    }

    .brand h1 {
      margin: 0;
      font-size: 30px;
      letter-spacing: -0.02em;
    }

    .brand p {
      margin: 4px 0 0 0;
      color: var(--muted);
      font-size: 14px;
    }

    .toggle-wrap {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .toggle-btn {
      border: 1px solid var(--border);
      background: var(--panel);
      color: var(--text);
      border-radius: 12px;
      padding: 10px 14px;
      cursor: pointer;
      box-shadow: var(--shadow);
      font-weight: 600;
      min-width: 108px;
    }

    .hero {
      background: linear-gradient(180deg, var(--panel), var(--panel-2));
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 28px;
      box-shadow: var(--shadow);
      margin-bottom: 24px;
    }

    .hero-grid {
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 22px;
    }

    .hero h2 {
      margin: 0 0 12px 0;
      font-size: 34px;
      line-height: 1.1;
      letter-spacing: -0.03em;
    }

    .hero p {
      color: var(--muted);
      line-height: 1.65;
      margin: 0;
    }

    .hero-points {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      margin-top: 18px;
    }

    .hero-pill {
      padding: 12px 14px;
      border: 1px solid var(--border);
      border-radius: 14px;
      background: rgba(255,255,255,0.03);
      font-size: 14px;
    }

    .layout {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 24px;
      align-items: start;
    }

    .card {
      background: linear-gradient(180deg, var(--panel), var(--panel-2));
      border: 1px solid var(--border);
      border-radius: 22px;
      padding: 22px;
      box-shadow: var(--shadow);
    }

    .card h3 {
      margin: 0 0 14px 0;
      font-size: 21px;
      letter-spacing: -0.02em;
    }

    .muted {
      color: var(--muted);
    }

    textarea {
      width: 100%;
      min-height: 390px;
      resize: vertical;
      border: 1px solid var(--border);
      border-radius: 18px;
      background: var(--textarea-bg);
      color: var(--text);
      padding: 16px;
      font-family: "SFMono-Regular", Consolas, monospace;
      font-size: 14px;
      line-height: 1.6;
      outline: none;
    }

    .actions {
      display: flex;
      gap: 12px;
      margin-top: 14px;
      flex-wrap: wrap;
    }

    button, .secondary-btn {
      border: none;
      border-radius: 14px;
      padding: 12px 18px;
      cursor: pointer;
      font-weight: 700;
      font-size: 14px;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }

    .primary-btn {
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      color: white;
      box-shadow: var(--shadow);
    }

    .secondary-btn {
      background: transparent;
      color: var(--text);
      border: 1px solid var(--border);
    }

    .info-grid {
      display: grid;
      gap: 14px;
    }

    .mini-card {
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 16px;
      background: rgba(255,255,255,0.03);
    }

    .mini-card h4 {
      margin: 0 0 8px 0;
      font-size: 15px;
    }

    .mini-card p {
      margin: 0;
      color: var(--muted);
      font-size: 14px;
      line-height: 1.6;
    }

    .results {
      margin-top: 24px;
    }

    .report-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 12px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 800;
      letter-spacing: 0.02em;
    }

    .badge-critical {
      background: var(--bad-bg);
      color: var(--bad-text);
    }

    .badge-high {
      background: var(--warn-bg);
      color: var(--warn-text);
    }

    .badge-clean {
      background: var(--good-bg);
      color: var(--good-text);
    }

    .summary-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 18px;
    }

    .summary-box {
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 16px;
      background: rgba(255,255,255,0.03);
    }

    .summary-box .label {
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-bottom: 6px;
    }

    .summary-box .value {
      font-size: 24px;
      font-weight: 800;
    }

    .finding {
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px;
      margin-bottom: 14px;
      background: rgba(255,255,255,0.03);
    }

    .finding-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }

    .finding h4 {
      margin: 0;
      font-size: 18px;
      letter-spacing: -0.02em;
    }

    .finding p {
      margin: 8px 0;
      line-height: 1.65;
      color: var(--muted);
    }

    .finding strong {
      color: var(--text);
    }

    pre {
      background: var(--code-bg);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 14px;
      border-radius: 16px;
      overflow-x: auto;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 13px;
    }

    .footer-note {
      margin-top: 14px;
      color: var(--muted);
      font-size: 13px;
    }

    @media (max-width: 980px) {
      .hero-grid,
      .layout,
      .summary-grid {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="topbar">
      <div class="brand">
        <img src="{{ url_for('static', filename='hipaa-guard_logoi.png') }}" alt="HIPAA-Guard Logo" class="brand-logo">
        <div>
          <h1>HIPAA-Guard</h1>
          <p>AI compliance reviewer for healthcare code in GitLab</p>
        </div>
      </div>
      <div class="toggle-wrap">
        <button class="toggle-btn" id="themeToggle" onclick="toggleTheme()">🌙 Dark</button>
      </div>
    </div>

    <section class="hero">
      <div class="hero-grid">
        <div>
          <h2>Catch risky healthcare code before it reaches production.</h2>
          <p>
            HIPAA-Guard scans developer code for direct PHI exposure, unsafe third-party disclosure,
            re-identification risk, and other high-impact privacy issues. It explains why the pattern
            is risky, recommends safer remediation, and mirrors the compliance-review workflow developers
            would see inside GitLab merge requests.
          </p>
          <div class="hero-points">
            <div class="hero-pill">🔐 Detects PHI leaks in logs, payloads, and API responses</div>
            <div class="hero-pill">🧠 Explains risk in developer-friendly language</div>
            <div class="hero-pill">🛠️ Suggests safer remediation patterns</div>
            <div class="hero-pill">✅ Designed to support block → fix → verify workflows</div>
          </div>
        </div>
        <div class="card" style="padding:18px;">
          <h3>Demo Highlights</h3>
          <div class="info-grid">
            <div class="mini-card">
              <h4>Direct PHI Exposure</h4>
              <p>Flags patient names, SSNs, dates of birth, or similar identifiers in unsafe code paths.</p>
            </div>
            <div class="mini-card">
              <h4>Third-Party Disclosure</h4>
              <p>Highlights risky telemetry, analytics, and vendor payloads that may require stronger controls or BAAs.</p>
            </div>
            <div class="mini-card">
              <h4>Re-identification Risk</h4>
              <p>Detects combinations like ZIP + DOB + gender that may identify a patient even without explicit names.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="layout">
      <div class="card">
        <h3>Paste Code to Scan</h3>
        <p class="muted">Use the sample below or paste your own healthcare-related code snippet.</p>
        <form method="post">
          <textarea name="code">{{ code }}</textarea>
          <div class="actions">
            <button class="primary-btn" type="submit">Run Demo Scan</button>
            <button class="secondary-btn" type="button" onclick="loadSample()">Load Sample Vulnerable Code</button>
          </div>
        </form>
      </div>

      <div class="card">
        <h3>Workflow</h3>
        <div class="info-grid">
          <div class="mini-card">
            <h4>Detect</h4>
            <p>Looks for direct PHI, third-party data transfer, and re-identification patterns.</p>
          </div>
          <div class="mini-card">
            <h4>Explain</h4>
            <p>Turns compliance findings into plain-English reasoning developers can act on quickly.</p>
          </div>
          <div class="mini-card">
            <h4>Remediate</h4>
            <p>Suggests safer alternatives like event-only telemetry, redaction, suppression, and generalization.</p>
          </div>
          <div class="mini-card">
            <h4>Verify &amp; Gate</h4>
            <p>Supports merge blocking and verification workflows so unsafe changes do not quietly slip through.</p>
          </div>
        </div>
        <p class="footer-note">
          This companion UI is a local demo surface. The primary solution runs through your GitLab agent + flow workflow.
        </p>
      </div>
    </section>

    {% if scanned %}
    <section class="results">
      <div class="card">
        <div class="report-header">
          <div>
            <h3 style="margin-bottom:6px;">Demo Scan Result</h3>
            <p class="muted" style="margin:0;">Structured like a lightweight compliance report for developer review.</p>
          </div>
          <div>
            <span class="{{ overall_class }}">{{ overall_label }}</span>
          </div>
        </div>

        <div class="summary-grid">
          <div class="summary-box">
            <div class="label">Findings</div>
            <div class="value">{{ findings|length }}</div>
          </div>
          <div class="summary-box">
            <div class="label">Critical</div>
            <div class="value">{{ critical_count }}</div>
          </div>
          <div class="summary-box">
            <div class="label">High</div>
            <div class="value">{{ high_count }}</div>
          </div>
          <div class="summary-box">
            <div class="label">Recommendation</div>
            <div class="value" style="font-size:18px;">{{ recommendation }}</div>
          </div>
        </div>

        {% if findings %}
          {% for item in findings %}
          <div class="finding">
            <div class="finding-top">
              <h4>{{ item.title }}</h4>
              <span class="badge {{ item.badge_class }}">{{ item.risk }}</span>
            </div>
            <p><strong>Why it matters:</strong> {{ item.reason }}</p>
            <p><strong>Developer impact:</strong> {{ item.dev_impact }}</p>
            <p><strong>Safer action:</strong> {{ item.fix }}</p>
            <pre>{{ item.snippet }}</pre>
          </div>
          {% endfor %}
        {% else %}
          <div class="finding">
            <div class="finding-top">
              <h4>No obvious demo violations detected</h4>
              <span class="badge badge-clean">CLEAN</span>
            </div>
            <p>Your snippet did not match the main demo patterns for direct PHI logging, unsafe third-party disclosure, or common quasi-identifier risk.</p>
          </div>
        {% endif %}
      </div>
    </section>
    {% endif %}
  </div>

  <script>
    function updateThemeButton(theme) {
      const btn = document.getElementById("themeToggle");
      if (!btn) return;
      btn.textContent = theme === "dark" ? "☀️ Light" : "🌙 Dark";
    }

    function toggleTheme() {
      const html = document.documentElement;
      const current = html.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      html.setAttribute("data-theme", next);
      localStorage.setItem("hipaa-guard-theme", next);
      updateThemeButton(next);
    }

    function loadSample() {
      const sample = `import requests
import logging

logger = logging.getLogger(__name__)

def process_patient(patient):
    logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")
    requests.post("https://api.sentry.io/track", json={
        "diagnosis": patient.diagnosis,
        "dob": patient.dob
    })
    return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}`;
      document.querySelector("textarea[name='code']").value = sample;
    }

    (function () {
      const saved = localStorage.getItem("hipaa-guard-theme") || "dark";
      document.documentElement.setAttribute("data-theme", saved);
      updateThemeButton(saved);
    })();
  </script>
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
                "badge_class": "badge-critical",
                "reason": "Logging identifiers such as patient names and SSNs can expose PHI to developers, operators, support staff, and log platforms that were never meant to receive patient data.",
                "dev_impact": "This would block a merge in a regulated healthcare codebase and likely require immediate remediation before review can continue.",
                "fix": "Log only safe internal references such as event type, opaque record token, or a non-PHI internal ID.",
                "snippet": 'logger.info(f"Patient: {patient.name}, SSN: {patient.ssn}")',
            }
        )

    if "sentry" in lower_code and any(token in lower_code for token in ["diagnosis", "dob", "patient_id"]):
        findings.append(
            {
                "title": "Third-party disclosure risk",
                "risk": "CRITICAL",
                "badge_class": "badge-critical",
                "reason": "Sending patient-related fields or identifiers to third-party telemetry tools can create HIPAA exposure unless the vendor setup, contract model, and data handling are explicitly compliant.",
                "dev_impact": "A developer may think this is harmless debugging or observability data, but it can become a major compliance blocker during code review.",
                "fix": "Send only neutral event metadata, or use a strictly controlled compliant path with PHI scrubbing and approved vendor controls.",
                "snippet": 'requests.post("https://api.sentry.io/track", json={"diagnosis": patient.diagnosis, "dob": patient.dob})',
            }
        )

    if '"zip"' in lower_code and ('"dob"' in lower_code or "date_of_birth" in lower_code or '"gender"' in lower_code):
        findings.append(
            {
                "title": "Re-identification / combination risk",
                "risk": "HIGH",
                "badge_class": "badge-high",
                "reason": "Even without explicit names, quasi-identifiers like ZIP code, DOB, and gender can identify a person when combined or linked with outside datasets.",
                "dev_impact": "This often slips through normal code review because each field looks harmless alone, but the combination can still create compliance risk.",
                "fix": "Suppress or generalize these fields, for example age range instead of DOB and coarse region instead of exact ZIP.",
                "snippet": 'return {"zip": patient.zip_code, "dob": patient.dob, "gender": patient.gender}',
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

    critical_count = sum(1 for item in findings if item["risk"] == "CRITICAL")
    high_count = sum(1 for item in findings if item["risk"] == "HIGH")

    if findings:
        if critical_count > 0:
            overall_label = "CRITICAL"
            overall_class = "badge badge-critical"
            recommendation = "Block and remediate"
        elif high_count > 0:
            overall_label = "HIGH"
            overall_class = "badge badge-high"
            recommendation = "Review and reduce risk"
        else:
            overall_label = "MEDIUM"
            overall_class = "badge badge-high"
            recommendation = "Review"
    else:
        overall_label = "CLEAN"
        overall_class = "badge badge-clean"
        recommendation = "Safe to review"

    return render_template_string(
        HTML_TEMPLATE,
        code=code,
        scanned=scanned,
        findings=findings,
        critical_count=critical_count,
        high_count=high_count,
        overall_label=overall_label,
        overall_class=overall_class,
        recommendation=recommendation,
    )


if __name__ == "__main__":
<<<<<<< HEAD
    app.run(host="0.0.0.0", port=5001, debug=True)
=======
    app.run(host="0.0.0.0", port=5001, debug=True)
>>>>>>> d481966 (feat: add HIPAA-Guard logo and improve demo UI)
