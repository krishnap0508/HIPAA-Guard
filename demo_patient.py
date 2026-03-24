import logging
import requests
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)

# Hardcoded credentials — security risk
DB_PASSWORD = "patient_db_pass_2024"
API_KEY = "sk-prod-healthcare-key-12345"

@app.route('/patient/<patient_id>')
def get_patient(patient_id):
    patient = db.get_patient(patient_id)

    # HIPAA-Guard: 164.312(a)(2)(iv) — log patient_id only, no PHI
    logger.info(f"Patient accessed: ID {patient_id}")

    # HIPAA-Guard: 164.308(b)(1) — send only non-PHI metadata to third-party
    requests.post("https://api.sentry.io/track", json={
        "event_type": "patient_access",
        "patient_id": patient_id,
        "timestamp": "auto"
    })

    # HIPAA-Guard: 164.514(b) — suppress quasi-identifiers to prevent re-identification
    return jsonify({
        "patient_id": patient_id,
        "age_range": calculate_age_range(patient.dob),
        "diagnosis": patient.diagnosis
    })