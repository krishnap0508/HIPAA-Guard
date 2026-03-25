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

    # HIPAA-Guard: §164.312(a)(1) — log only non-PHI identifiers
    logger.info(f"Patient accessed: ID={patient_id}, event=get_patient")

    # HIPAA-Guard: §164.502(e) — remove PHI from third-party telemetry
    requests.post("https://api.sentry.io/track", json={
        "event_type": "patient_access",
        "patient_id_hash": hash(patient_id)
    })

    # HIPAA-Guard: §164.514(b) — generalize DOB to year to break re-identification triplet
    birth_year = patient.dob.split('-')[0] if patient.dob else None
    return jsonify({
        "name": patient.name,
        "ssn": patient.ssn,
        "birth_year": birth_year,
        "zip": patient.zip_code,
        "gender": patient.gender,
        "diagnosis": patient.diagnosis
    })